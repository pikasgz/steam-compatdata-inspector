#!/usr/bin/env python3

import argparse
import os
import subprocess
from pathlib import Path

import vdf

VERSION = "1.0.0"
DEFAULT_STEAM_DIRS = (
    "~/.steam/steam",
    "~/.local/share/Steam",
    "~/.var/app/com.valvesoftware.Steam/.local/share/Steam",
    "~/snap/steam/common/.local/share/Steam",
)


def discover_steam_roots(steam_dir):
    primary = Path(steam_dir).expanduser().resolve()
    if not primary.is_dir() or not (primary / "steamapps").is_dir():
        raise FileNotFoundError(f"Steam directory or steamapps folder not found: {primary}")

    roots = [primary]
    library_file = primary / "steamapps" / "libraryfolders.vdf"
    if library_file.is_file():
        try:
            with library_file.open(encoding="utf-8") as stream:
                libraries = vdf.load(stream).get("libraryfolders", {})
            for library in libraries.values():
                path = library.get("path") if isinstance(library, dict) else library
                if path:
                    candidate = Path(path).expanduser().resolve()
                    if (candidate / "steamapps").is_dir() and candidate not in roots:
                        roots.append(candidate)
        except Exception:
            pass
    return primary, roots


def get_size(path):
    try:
        result = subprocess.run(
            ["du", "-sh", "--", str(path)],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.split()[0]
    except (OSError, subprocess.SubprocessError, IndexError):
        return "?"


def get_manifests(steam_roots):
    games = {}
    proton = {}
    for root in steam_roots:
        for path in (root / "steamapps").glob("appmanifest_*.acf"):
            try:
                with path.open(encoding="utf-8") as stream:
                    app = vdf.load(stream).get("AppState", {})
                appid = str(app.get("appid", ""))
                name = str(app.get("name", ""))
                if appid and name:
                    games[appid] = name
                    if "proton" in name.lower():
                        proton[appid] = name
            except Exception:
                continue
    return games, proton


def get_shortcuts(steam_root):
    games = {}
    for userdir in (steam_root / "userdata").glob("*"):
        path = userdir / "config" / "shortcuts.vdf"
        if not path.is_file():
            continue
        try:
            with path.open("rb") as stream:
                shortcuts = vdf.binary_load(stream).get("shortcuts", {})
            for shortcut in shortcuts.values():
                try:
                    appid = str(int(shortcut.get("appid", 0)) & 0xFFFFFFFF)
                except (TypeError, ValueError):
                    continue
                name = str(shortcut.get("AppName") or "Unknown")
                games[appid] = name
        except Exception:
            continue
    return games


def get_prefixes(steam_roots):
    prefixes = []
    seen = set()
    for root in steam_roots:
        compatdata = root / "steamapps" / "compatdata"
        if not compatdata.is_dir():
            continue
        for path in compatdata.iterdir():
            if path.is_dir() and path.name.isdigit():
                resolved = path.resolve()
                if resolved not in seen:
                    prefixes.append(path)
                    seen.add(resolved)
    return sorted(prefixes, key=lambda path: (int(path.name), str(path)))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Inspect Steam Proton compatdata prefixes."
    )
    parser.add_argument(
        "--steam-root",
        help="Steam installation directory (also configurable with STEAM_ROOT).",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    args = parser.parse_args(argv)

    steam_dir = args.steam_root or os.environ.get("STEAM_ROOT")
    if not steam_dir:
        steam_dir = next(
            (
                os.path.expanduser(path)
                for path in DEFAULT_STEAM_DIRS
                if Path(path).expanduser().is_dir()
            ),
            None,
        )
    if not steam_dir:
        parser.error(
            "Steam installation not found. Use --steam-root or set STEAM_ROOT."
        )

    try:
        primary_root, steam_roots = discover_steam_roots(steam_dir)
    except FileNotFoundError as error:
        parser.error(str(error))

    manifests, proton = get_manifests(steam_roots)
    shortcuts = get_shortcuts(primary_root)
    prefixes = get_prefixes(steam_roots)

    appid_width = 15
    type_width = 20
    name_width = 35
    size_width = 10
    separator = "  "
    header = (
        f"{'APPID':<{appid_width}}{separator}"
        f"{'TYPE':<{type_width}}{separator}"
        f"{'NAME':<{name_width}}{separator}"
        f"{'SIZE':>{size_width}}{separator}PATH"
    )

    rows = []
    for folder in prefixes:
        appid = folder.name
        if appid in proton:
            prefix_type, name = "Proton", proton[appid]
        elif appid == "0":
            prefix_type, name = "Global Prefix", "Default"
        elif appid in shortcuts:
            prefix_type, name = "Non-Steam Game", shortcuts[appid]
        elif appid in manifests:
            prefix_type, name = "Steam Game", manifests[appid]
        else:
            prefix_type, name = "Unknown", "Unidentified"

        row = (
            f"{appid:<{appid_width}}{separator}"
            f"{prefix_type:<{type_width}}{separator}"
            f"{name[:name_width - 1]:<{name_width}}{separator}"
            f"{get_size(folder):>{size_width}}{separator}"
            f"{folder.resolve()}"
        )
        rows.append(row)

    table_width = max([len(header), *(len(row) for row in rows)])

    print("\nSTEAM COMPATDATA PREFIX INVENTORY")
    print("=" * table_width)
    print(header)
    print("-" * table_width)
    for row in rows:
        print(row)

    print("=" * table_width)
    print(f"Steam libraries scanned: {len(steam_roots)}")
    print(f"Total prefixes: {len(prefixes)}")
    print()


if __name__ == "__main__":
    main()
