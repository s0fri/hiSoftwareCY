import unittest

from wifi_qr import core, windows


class CoreTests(unittest.TestCase):
    def test_payload_wpa(self):
        self.assertEqual(core.wifi_payload("Home", "pass"), "WIFI:T:WPA;S:Home;P:pass;;")

    def test_payload_escapes_special_characters(self):
        self.assertEqual(core.wifi_payload("A;B", "x:y,z\\"), r"WIFI:T:WPA;S:A\;B;P:x\:y\,z\\;;")

    def test_payload_caret_and_space(self):
        self.assertEqual(core.wifi_payload("DESKTOP-DKHJ4E8 6919", "7u7^A775"),
                         "WIFI:T:WPA;S:DESKTOP-DKHJ4E8 6919;P:7u7^A775;;")

    def test_open_and_hidden(self):
        self.assertEqual(core.wifi_payload("Cafe", "", "nopass", True), "WIFI:T:nopass;S:Cafe;H:true;;")

    def test_validation(self):
        with self.assertRaises(ValueError):
            core.wifi_payload("")
        with self.assertRaises(ValueError):
            core.wifi_payload("x", "y", "bogus")

    def test_qr_image(self):
        self.assertGreater(core.make_qr("WIFI:T:WPA;S:a;P:b;;").size[0], 100)


class WindowsParsingTests(unittest.TestCase):
    PROFILES = "    All User Profile     : DESKTOP-DKHJ4E8 6919\n    All User Profile     : Cafe\n"
    DETAIL = ("    Network broadcast     : Connect only if this network is broadcasting\n"
              "    Authentication         : WPA2-Personal\n    Key Content            : 7u7^A775\n")
    OPEN = "    Authentication         : Open\n"

    def test_names(self):
        self.assertEqual(windows.parse_profile_names(self.PROFILES), ["DESKTOP-DKHJ4E8 6919", "Cafe"])

    def test_detail(self):
        n = windows.parse_profile_detail("X", self.DETAIL)
        self.assertEqual((n.password, n.security, n.hidden), ("7u7^A775", "WPA", False))

    def test_open_network(self):
        self.assertEqual(windows.parse_profile_detail("Cafe", self.OPEN).security, "nopass")

    def test_hostednetwork(self):
        n = windows.parse_hostednetwork('    SSID name              : "Hot"\n', "    User security key      : secret1\n")
        self.assertEqual((n.ssid, n.password, n.source), ("Hot", "secret1", "hotspot"))


if __name__ == "__main__":
    unittest.main()
