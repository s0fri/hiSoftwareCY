"""Command-line mode: python -m wifi_qr --hotspot -o hotspot.png"""
import argparse
from pathlib import Path

from . import core, windows


def build_parser():
    p = argparse.ArgumentParser(prog="wifi_qr", description="Make Wi-Fi QR codes. Run with no options for the app.")
    p.add_argument("--hotspot", action="store_true", help="read the Windows Mobile Hotspot and make its QR code")
    p.add_argument("--all", action="store_true", help="make a QR code for every saved Wi-Fi network")
    p.add_argument("--ssid", help="network name (manual mode)")
    p.add_argument("--password", default="", help="network password (manual mode)")
    p.add_argument("--security", choices=core.SECURITY_TYPES, default="WPA")
    p.add_argument("--hidden", action="store_true")
    p.add_argument("-o", "--output", default="wifi_qr.png", help="output file for a single code")
    p.add_argument("-d", "--directory", default="WifiQR", help="output folder for --all")
    return p


def run(args) -> int:
    if args.all:
        nets = windows.get_saved_networks()
        out = Path(args.directory)
        out.mkdir(exist_ok=True)
        for n in nets:
            core.network_qr(n).save(out / f"{core.safe_filename(n.ssid)}.png")
            print("Saved:", n.ssid)
        return 0
    if args.hotspot:
        net = windows.get_hotspot()
        if not net:
            print("Could not read the hotspot. Connect to a network, or use --ssid/--password.")
            return 1
    else:
        net = core.Network(args.ssid, args.password, args.security, args.hidden)
    core.network_qr(net).save(args.output)
    print(f"Saved {args.output} for '{net.ssid}'")
    return 0
