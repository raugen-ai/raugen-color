# Packaging raugen-color

Windows and Linux packages freeze the studio with PyInstaller. Mac packages include a private CPython runtime and the studio's Python libraries. Each package includes Python, so users can open it without installing Python separately.

| System | Package |
| --- | --- |
| Windows | `raugen-color.exe` |
| Linux | `raugen-color-linux` |
| Apple Silicon Mac | `raugen-color-macos-arm64.dmg` |
| Intel Mac | `raugen-color-macos-x86_64.dmg` |

The packages include the studio and Python.

## Requirements

- Python 3.11 or later
- Make, on Linux and macOS

## Build

From the repository root:

```bash
make package
```

`make package` creates `.venv` if needed, installs the pack extra, and builds the package for this system.

## Linux

On Linux:

```bash
make package
```

The build writes `dist/release/raugen-color-linux`. Make the file executable, then open it:

```bash
chmod +x dist/release/raugen-color-linux
./dist/release/raugen-color-linux
```

The frozen builds replace personal home directories in Python's build settings with `/opt/build`. Windows and Linux builds inspect the decompressed package for the builder's home directory and checkout path before copying it to `dist/release`. To repeat that check locally, run

```bash
.venv/bin/python packaging/build_privacy.py dist/release/raugen-color-linux
```

## Windows

On Windows:

```powershell
packaging/build_windows.ps1
```

On Linux, with Docker:

```bash
packaging/build_windows_docker.sh
```

The Windows build writes `dist/release/raugen-color.exe`.

## macOS

On a Mac, or on Linux with the disk-image tools the script prepares:

```bash
packaging/build_macos.sh
```

The Mac build writes `dist/release/raugen-color-macos-arm64.dmg` and `dist/release/raugen-color-macos-x86_64.dmg`. Each disk image contains `raugen-color.app` and an Applications shortcut. Open the image and drag **raugen-color** to Applications. These packages require macOS 15 or newer.
