import importlib.machinery
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader(
    "web_os", str(ROOT / "bin/vdr-suite-os-web"))
spec = importlib.util.spec_from_loader(loader.name, loader)
web = importlib.util.module_from_spec(spec)
loader.exec_module(web)


class WebTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for directory in ("etc/nginx/sites-available", "etc/nginx/sites-enabled",
                          "etc/nginx/snippets", "etc/ssl"):
            (self.root / directory).mkdir(parents=True)
        for name in ("etc/nginx/snippets/vdr-suite.conf", "etc/ssl/site.crt", "etc/ssl/site.key"):
            (self.root / name).touch()
        self.site = self.root / "etc/nginx/sites-available/vdr-suite-os"
        self.link = self.root / "etc/nginx/sites-enabled/vdr-suite-os"
        self.other = self.site.parent / "default"
        self.other.write_text("existing custom site\n")
        self.calls = []

    def runner(self, fail_test=0, reload_rc=0, active=0):
        def run(argv):
            self.calls.append(argv)
            if argv[0] == "nginx":
                return int(self.calls.count(["nginx", "-t", "-q"]) == fail_test)
            if argv[:2] == ["systemctl", "is-active"]:
                return active
            if argv[:2] == ["systemctl", "reload"]:
                return reload_rc
            raise AssertionError(argv)
        return run

    def apply(self, runner=None):
        return web.apply("192.168.1.20", 8443, "/etc/ssl/site.crt",
                         "/etc/ssl/site.key", runner or self.runner(), self.root)

    def test_create_and_repeat_without_overwriting_other_sites(self):
        self.assertEqual(self.apply()["status"], "configured")
        self.assertIn("listen 192.168.1.20:8443 ssl;", self.site.read_text())
        self.assertIn("include /etc/nginx/snippets/vdr-suite.conf;", self.site.read_text())
        self.assertEqual(self.other.read_text(), "existing custom site\n")
        self.assertTrue(self.link.is_symlink())
        self.calls.clear()
        self.assertEqual(self.apply()["status"], "already-configured")
        self.assertNotIn(["systemctl", "reload", "nginx.service"], self.calls)

    def test_existing_site_is_not_overwritten(self):
        self.site.write_text("custom")
        self.assertEqual(self.apply()["status"], "existing-site-preserved")
        self.assertEqual(self.site.read_text(), "custom")
        self.assertFalse(self.calls)

    def test_existing_enabled_link_is_preserved(self):
        self.link.symlink_to("../sites-available/default")
        self.assertEqual(self.apply()["status"], "existing-site-preserved")
        self.assertFalse(self.site.exists())

    def test_config_error_rolls_back_only_new_entries(self):
        self.assertEqual(self.apply(self.runner(fail_test=2))["status"], "new-nginx-config-invalid")
        self.assertFalse(self.site.exists())
        self.assertFalse(self.link.is_symlink())
        self.assertEqual(self.other.read_text(), "existing custom site\n")

    def test_reload_failure_rolls_back(self):
        self.assertEqual(self.apply(self.runner(reload_rc=1))["status"], "nginx-reload-failed")
        self.assertFalse(self.site.exists())
        self.assertFalse(self.link.is_symlink())

    def test_inactive_nginx_is_not_started(self):
        result = self.apply(self.runner(active=3))
        self.assertEqual(result["reload"], "not-active")
        self.assertNotIn(["systemctl", "reload", "nginx.service"], self.calls)

    def test_missing_certificate_does_not_change_config(self):
        (self.root / "etc/ssl/site.crt").unlink()
        self.assertEqual(self.apply()["status"], "snippet-or-tls-files-unavailable")
        self.assertFalse(self.site.exists())

    def test_ipv6_and_literal_path_validation(self):
        self.assertIn("listen [::1]:8443 ssl;",
                      web.render("::1", 8443, "/a.crt", "/a.key"))
        for address, cert in (("0.0.0.0", "/a.crt"), ("127.0.0.1", "/a;include x")):
            with self.assertRaises(ValueError):
                web.render(address, 8443, cert, "/a.key")


if __name__ == "__main__":
    unittest.main()
