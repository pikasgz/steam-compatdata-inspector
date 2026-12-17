# Steam Compatdata Inspector

A read-only command-line utility that inventories Steam Proton `compatdata` prefixes and reports their disk usage and filesystem paths.

## Features

- Identifies installed Steam games and non-Steam shortcuts when metadata is available.
- Scans the primary Steam library and additional libraries listed in `libraryfolders.vdf`.
- Recognizes common native, Flatpak, and Snap Steam locations.
- Displays each prefix's full path on disk.
- Does not modify or delete Steam games, prefixes, or configuration.

## Requirements

- Linux
- Python 3.9+
- `python3-venv` and pip
- `du` (GNU coreutils)
- Steam, for prefix discovery
- Python dependency: `vdf`

## Install

Clone this repository over SSH and run the installer as your regular desktop user:

```bash
git clone git@github.com:pikasgz/steam-compatdata-inspector.git
cd steam-compatdata-inspector
./install.sh
```

The application and its isolated virtual environment are installed under `~/.local/share/steam-compatdata-inspector`. The command is placed in `~/.local/bin/steam-compatdata-inspector`.

## Usage

```bash
steam-compatdata-inspector
steam-compatdata-inspector --steam-root "$HOME/.local/share/Steam"
STEAM_ROOT="$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam" steam-compatdata-inspector
```

Use `--help` for command-line options. The tool also reads `STEAM_ROOT` from the environment.

## Example output

The following is an illustrative run using real Steam app IDs, game titles, and Proton tool names. Disk usage values and filesystem locations are examples; actual values depend on your Steam libraries and prefixes.

```text
STEAM COMPATDATA PREFIX INVENTORY
============================================================================================================
APPID   TYPE          NAME                  SIZE  PATH
------------------------------------------------------------------------------------------------------------
1086940 Steam Game    Baldur's Gate 3       145G  /mnt/games/SteamLibrary/steamapps/compatdata/1086940
1091500 Steam Game    Cyberpunk 2077         68G  /mnt/games/SteamLibrary/steamapps/compatdata/1091500
1245620 Steam Game    ELDEN RING             60G  /home/user/.local/share/Steam/steamapps/compatdata/1245620
1493710 Proton        Proton - Experimental 1.2G  /home/user/.local/share/Steam/steamapps/compatdata/1493710
2055280 Proton        Proton 9.0            1.1G  /home/user/.local/share/Steam/steamapps/compatdata/2055280
2180100 Proton        Proton Hotfix         1.1G  /home/user/.local/share/Steam/steamapps/compatdata/2180100
0       Global Prefix Default               4.0K  /home/user/.local/share/Steam/steamapps/compatdata/0
===============================================================
Steam libraries scanned: 2
Total prefixes: 7
```

The `APPID` column is the numeric Steam app ID. `TYPE` distinguishes regular Steam games, non-Steam shortcuts, Proton tools, the global prefix, and unidentified prefixes. `SIZE` is the disk usage reported by `du -sh`. `PATH` shows the absolute path of each compatdata prefix.

## Uninstall

Run the uninstaller from the cloned repository:

```bash
./uninstall.sh
```

Uninstallation removes only the application files, its virtual environment, and its launcher. Steam data and prefixes are never removed.

## License

No license has been assigned yet. All rights remain with their respective owners.
