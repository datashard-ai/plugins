import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "openai" / "datashard"
EXPECTED = {"plugin.json", "mcp.json", "skills/search-datashard/SKILL.md",
            "skills/save-to-datashard/SKILL.md"}


def png(size):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress((b"\0" * (1 + 3 * size)) * size)) +
            chunk(b"IEND", b""))


class OpenAIPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.logo = self.folder / "logo.png"
        self.logo.write_bytes(png(48))
        self.output = self.folder / "plugin.zip"

    def build(self, mode, *extra):
        host = "https://demo.vendor.example.org"
        return subprocess.run(
            [sys.executable, str(ROOT / "openai/build.py"), "--mode", mode,
             "--mcp-url", host + "/mcp", "--website", host, "--privacy", host + "/privacy",
             "--terms", host + "/terms", "--support", host + "/support",
             "--logo", str(self.logo), "--output", str(self.output), *extra],
            capture_output=True, text=True, timeout=10,
        )

    def test_source_allowlist_and_no_hooks(self):
        paths = list(SOURCE.rglob("*"))
        self.assertFalse(any(p.is_symlink() for p in paths))
        self.assertEqual({p.relative_to(SOURCE).as_posix() for p in paths if p.is_file()}, EXPECTED)
        manifest = json.loads((SOURCE / "plugin.json").read_text())
        self.assertEqual(manifest["name"], "datashard")
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        self.assertNotIn("hooks", manifest["extensions"]["com.openai"])
        self.assertIn("Never autosave", (SOURCE / "skills/save-to-datashard/SKILL.md").read_text())

    def test_template_zip(self):
        result = self.build("template", "--template", "https://{tenant}.vendor.example.org/mcp")
        self.assertEqual(result.returncode, 0, result.stderr)
        with zipfile.ZipFile(self.output) as archive:
            self.assertEqual(set(archive.namelist()), EXPECTED | {"assets/logo.png"})
            self.assertIsNone(archive.testzip())
            manifest = json.loads(archive.read("plugin.json"))
            self.assertEqual(manifest["extensions"]["com.openai"]["interface"]["logo"], "./assets/logo.png")
            server = json.loads(archive.read("mcp.json"))["mcpServers"]["datashard"]
            ext = server["extensions"]["com.openai"]
            self.assertEqual(ext["urlTemplates"], ["https://{tenant}.vendor.example.org/mcp"])
            self.assertEqual(ext["auth"], {"type": "oauth", "client": {"mode": "dcr"}})

    def test_fixed_zip_requires_explicit_oauth(self):
        self.assertNotEqual(self.build("fixed").returncode, 0)
        self.assertFalse(self.output.exists())
        result = self.build("fixed", "--authorization-url", "https://auth.vendor.example.org/authorize",
                            "--token-url", "https://auth.vendor.example.org/token",
                            "--registration-url", "https://auth.vendor.example.org/register")
        self.assertEqual(result.returncode, 0, result.stderr)
        with zipfile.ZipFile(self.output) as archive:
            ext = json.loads(archive.read("mcp.json"))["mcpServers"]["datashard"]["extensions"]["com.openai"]
            self.assertNotIn("urlTemplates", ext)
            self.assertEqual(ext["auth"]["registrationUrl"], "https://auth.vendor.example.org/register")

    def test_refuses_mismatched_or_unsafe_template(self):
        for template in ("https://{tenant}.elsewhere.example.org/mcp",
                         "https://{tenant}.vendor.example.org/mcp?secret=1",
                         "https://{tenant}.{tenant}.example.org/mcp",
                         "https://{tenant}.org/mcp"):
            with self.subTest(template=template):
                self.assertNotEqual(self.build("template", "--template", template).returncode, 0)
                self.assertFalse(self.output.exists())

    def test_refuses_invalid_icon(self):
        self.logo.write_bytes(png(16))
        self.assertNotEqual(self.build("template", "--template",
                                       "https://{tenant}.vendor.example.org/mcp").returncode, 0)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
