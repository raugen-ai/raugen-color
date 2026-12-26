# Package Raugen Color

The desktop build bundles the [studio interface](../raugen_color/web) with Python. Windows and Linux use PyInstaller. The macOS app includes a private CPython runtime. End users need a browser but do not need a separate Python installation.

## Prepare the checkout

Use Python 3.11 or later. On Linux and macOS, `make test` creates the local environment and runs the regression suite. On Windows use the [Python development commands](../README.md#develop-and-test).

If you changed [studio/app](../studio/app) or the bundled files are missing, rebuild with Node.js 22.13 or later before packaging. Run these commands from the repository root.

```bash
npm ci --prefix studio
npm run typecheck --prefix studio
npm run build --prefix studio
```

Open `python3 run.py` and check that the new toolbar and status bar appear. The studio includes a sample photo and a built-in color library, so you can explore without importing a file.

## Build a target

| Target | Command from the repository root |
| --- | --- |
| Linux | `make package` |
| Windows in PowerShell | `.\packaging\build_windows.ps1` |
| Windows from Linux with Docker | `bash packaging/build_windows_docker.sh` |
| macOS disk images | `bash packaging/build_macos.sh` |

`make package` installs the packaging extra before invoking [build.py](build.py). Collect the finished artifacts from `dist/release/`. The two Mac images require macOS 15 or later. Each includes `raugen-color.app` and a shortcut to Applications.

| System | Package |
| --- | --- |
| Windows | `raugen-color.exe` |
| Linux | `raugen-color-linux` |
| Apple Silicon Mac | `raugen-color-macos-arm64.dmg` |
| Intel Mac | `raugen-color-macos-x86_64.dmg` |

## Verify a release

1. On Windows and Linux the build checks the unpacked artifact for the builder’s home and checkout paths. To repeat the Linux check, run `.venv/bin/python packaging/build_privacy.py dist/release/raugen-color-linux`.
2. Launch the artifact on its target system. On Linux run `chmod +x dist/release/raugen-color-linux` followed by `./dist/release/raugen-color-linux`.
3. Follow [Check a text and background pair](../docs/DESKTOP.md) with a disposable input. Check that the downloaded file opens correctly. Switch themes and restore the side panels from **View**.
4. Verify that the [screenshots](../docs/ui/README.md) match the packaged interface. Building locally does not publish a release.
