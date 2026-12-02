# Wi-Fi QR Code Maker

A small Windows app that turns your Wi-Fi into a QR code. Guests scan it and join, with no typing.

- **Auto:** reads your Windows **Mobile Hotspot** and every **saved Wi-Fi network** and makes their codes.
- **Manual:** type any network name and password yourself.
- **Private:** everything runs on your PC. Nothing is uploaded.

## Run it

1. Install [Python 3.9+](https://python.org/downloads) and tick **Add python.exe to PATH**.
2. Double-click `run.bat` (or run `py -m pip install -r requirements.txt` then `py -m wifi_qr`).

The app opens, detects your networks, and shows the QR code. Click **Save PNG...** to keep it, or **Save all as PNG...** for every network.

## Command line

```
py -m wifi_qr --hotspot -o hotspot.png          # Mobile Hotspot
py -m wifi_qr --all -d WifiQR                   # every saved network
py -m wifi_qr --ssid "My Wi-Fi" --password "secret" --security WPA -o wifi.png
```

## Make an .exe

Double-click `build_exe.bat`. The app appears in `dist\WiFiQR.exe`.

## Notes

- Reading the hotspot needs your PC to be connected to a network (a Windows limit). If it can't be read, the app falls back to saved networks and manual entry.
- Detection expects an English-language Windows, because it reads `netsh` output.
- Enterprise (work/school) networks have no stored password, so they are skipped.
- Every code is made as WPA, which also covers WPA2 and WPA3.
- **QR images contain your Wi-Fi password.** `.gitignore` excludes `*.png` and `WifiQR/` so they aren't committed. Never push them.

## Tests

```
py -m unittest discover tests
```

## License

MIT
