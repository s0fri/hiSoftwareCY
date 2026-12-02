"""Windows-only helpers: read the Mobile Hotspot and saved Wi-Fi profiles.

Nothing here is sent anywhere; it only runs local `netsh` / PowerShell commands.
Parsing assumes an English-language Windows (netsh labels are localised).
"""
import json
import re
import subprocess
import sys
from typing import List, Optional

from .core import Network

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

HOTSPOT_PS = r"""
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$null = [Windows.Networking.Connectivity.NetworkInformation, Windows.Networking.Connectivity, ContentType=WindowsRuntime]
$null = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager, Windows.Networking.NetworkOperators, ContentType=WindowsRuntime]
$p = [Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile()
if (-not $p) { exit 2 }
$m = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($p)
$c = $m.GetCurrentAccessPointConfiguration()
@{ ssid = $c.Ssid; password = $c.Passphrase } | ConvertTo-Json -Compress
"""


def is_windows() -> bool:
    return sys.platform == "win32"


def _oem_encoding() -> str:
    try:
        import ctypes
        return f"cp{ctypes.windll.kernel32.GetOEMCP()}"
    except Exception:
        return "utf-8"


def _run(args, encoding: Optional[str] = None) -> str:
    result = subprocess.run(args, capture_output=True, creationflags=NO_WINDOW, timeout=30)
    return result.stdout.decode(encoding or _oem_encoding(), errors="replace")


# ---- pure parsing helpers (unit-tested) -------------------------------------

def parse_profile_names(text: str) -> List[str]:
    return [n.strip() for n in re.findall(r"All User Profile\s*:\s*(.+)", text)]


def parse_profile_detail(name: str, text: str) -> Optional[Network]:
    auth = re.search(r"Authentication\s*:\s*(.+)", text)
    auth = auth.group(1).strip().lower() if auth else ""
    key = re.search(r"Key Content\s*:\s*(.+)", text)
    hidden = bool(re.search(r"Connect even if this network is not broadcasting", text))
    if "open" in auth and not key:
        return Network(name, "", "nopass", hidden, "saved")
    if not key:
        return None  # enterprise / no stored key: cannot make a QR code
    security = "WEP" if "wep" in auth else "WPA"
    return Network(name, key.group(1).strip(), security, hidden, "saved")


def parse_hostednetwork(info: str, security_info: str) -> Optional[Network]:
    ssid = re.search(r'SSID name\s*:\s*"(.*)"', info)
    key = re.search(r"User security key\s*:\s*(.+)", security_info)
    if ssid and key:
        return Network(ssid.group(1), key.group(1).strip(), "WPA", False, "hotspot")
    return None


# ---- system calls -----------------------------------------------------------

def get_hotspot() -> Optional[Network]:
    """Mobile Hotspot settings (Windows 10/11). Needs an active internet connection."""
    try:
        out = _run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", HOTSPOT_PS], "utf-8")
        data = json.loads(out.strip())
        if data.get("ssid") and data.get("password"):
            return Network(data["ssid"], data.get("password", ""), "WPA", False, "hotspot")
    except Exception:
        pass
    try:  # older "hosted network" fallback
        info = _run(["netsh", "wlan", "show", "hostednetwork"])
        sec = _run(["netsh", "wlan", "show", "hostednetwork", "setting=security"])
        return parse_hostednetwork(info, sec)
    except Exception:
        return None


def get_saved_networks() -> List[Network]:
    networks = []
    for name in parse_profile_names(_run(["netsh", "wlan", "show", "profiles"])):
        detail = _run(["netsh", "wlan", "show", "profile", f"name={name}", "key=clear"])
        net = parse_profile_detail(name, detail)
        if net:
            networks.append(net)
    return networks


def detect_all() -> List[Network]:
    """Hotspot first (if found), then saved profiles without duplicates."""
    found = []
    hotspot = get_hotspot()
    if hotspot:
        found.append(hotspot)
    for net in get_saved_networks():
        if not any(n.ssid == net.ssid for n in found):
            found.append(net)
    return found
