# Packaging raugen-color

Windows and Linux packages freeze the studio with PyInstaller. Mac packages include a private CPython runtime and the studio's Python libraries. Each package includes Python and Qt, so users can open it without installing those separately.

| System | Package |
| --- | --- |
| Windows | `raugen-color.exe` |
| Linux | `raugen-color-linux` |
| Apple Silicon Mac | `raugen-color-macos-arm64.dmg` |
| Intel Mac | `raugen-color-macos-x86_64.dmg` |

The packages include the studio, Python, and Qt.

## Requirements

- Python 3.11 or later
- The project pack extra, which installs PyInstaller

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[pack]"
```

On Windows, create the environment with `py -3 -m venv .venv` and install with `.venv\Scripts\pip install -e ".[pack]"`.

## Linux

On Linux:

```bash
.venv/bin/python packaging/build.py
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

The Windows build writes `dist/release/raugen-color.exe`. It also downloads the ICU libraries Qt needs on Windows and stores them in `packaging/windows-icu/`.

## macOS

On a Mac, or on Linux with the disk-image tools the script prepares:

```bash
packaging/build_macos.sh
```

The Mac build writes `dist/release/raugen-color-macos-arm64.dmg` and `dist/release/raugen-color-macos-x86_64.dmg`. Each disk image contains `raugen-color.app` and an Applications shortcut. Open the image and drag **raugen-color** to Applications. These packages require macOS 15 or newer.
