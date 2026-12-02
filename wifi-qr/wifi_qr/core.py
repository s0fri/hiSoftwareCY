"""Platform-independent logic: build the Wi-Fi payload and render the QR image."""
import re
from dataclasses import dataclass

SECURITY_TYPES = ("WPA", "WEP", "nopass")


@dataclass
class Network:
    ssid: str
    password: str = ""
    security: str = "WPA"   # WPA (covers WPA2/WPA3), WEP, or nopass
    hidden: bool = False
    source: str = "manual"  # "hotspot", "saved" or "manual"


def escape(value: str) -> str:
    """Escape the characters that have a special meaning in the Wi-Fi QR format."""
    return re.sub(r'([\\;,:"])', r"\\\1", value)


def wifi_payload(ssid: str, password: str = "", security: str = "WPA", hidden: bool = False) -> str:
    if not ssid:
        raise ValueError("Network name (SSID) is required.")
    if security not in SECURITY_TYPES:
        raise ValueError(f"Security must be one of {SECURITY_TYPES}.")
    parts = [f"T:{security}", f"S:{escape(ssid)}"]
    if security != "nopass":
        parts.append(f"P:{escape(password)}")
    if hidden:
        parts.append("H:true")
    return "WIFI:" + ";".join(parts) + ";;"


def make_qr(payload: str, box_size: int = 10, border: int = 4):
    """Return a PIL image of the QR code."""
    import qrcode
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=box_size, border=border)
    qr.add_data(payload)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white").get_image()


def network_qr(net: Network, **kwargs):
    return make_qr(wifi_payload(net.ssid, net.password, net.security, net.hidden), **kwargs)


def safe_filename(name: str) -> str:
    return re.sub(r"[^\w.-]", "_", name).strip("_") or "network"
