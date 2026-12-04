"""Run the published shell examples on temporary files."""

import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "desktop-archive-organizer"
DECK = "keynote-apple-deck"
ASSETS = ("viewport-base.css", "html-template.md", "scripts/export-pdf.sh")


def shell_examples(document):
    source = document.read_text(encoding="utf-8")
    return re.findall(r"^```sh\n(.*?)^```$", source, re.MULTILINE | re.DOTALL)


class SkillSmokeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="skill-smoke-")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name) / "test home"
        self.home.mkdir()

    def run_shell(self, command, cwd, reply=b"", **variables):
        return subprocess.run(
            ["/bin/sh", "-c", command],
            cwd=cwd,
            env={"HOME": str(self.home), "PATH": os.defpath, "LC_ALL": "C", **variables},
            input=reply,
            capture_output=True,
        )

    def run_example(self, skill, **variables):
        blocks = shell_examples(ROOT / skill / "SKILL.md")
        self.assertEqual(len(blocks), 1)
        return self.run_shell(blocks[0], self.home, **variables)

    def good_output(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def assert_lookup_failed(self, result):
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr)
        self.assertEqual(result.stdout, b"")

    def test_instruction_files(self):
        for skill in (ARCHIVE, DECK):
            with self.subTest(skill=skill):
                folder = ROOT / skill
                self.assertEqual([p.name for p in folder.iterdir()], ["SKILL.md"])
                source = (folder / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(source.startswith("---\n"))
                metadata, body = source[4:].split("\n---\n", 1)
                self.assertIn(f"name: {skill}", metadata.splitlines())
                self.assertRegex(metadata, r"(?m)^description: \S[^\n]*$")
                self.assertTrue(body.strip())

    def test_readme_install(self):
        archive_install, deck_install, _ = shell_examples(ROOT / "README.md")
        for skill, config, commands in (
            (ARCHIVE, ".agents", archive_install),
            (DECK, ".claude", deck_install),
        ):
            with self.subTest(skill=skill):
                self.good_output(self.run_shell(commands, ROOT))
                installed = self.home / config / "skills" / skill / "SKILL.md"
                self.assertEqual(installed.read_bytes(), (ROOT / skill / "SKILL.md").read_bytes())
                installed.write_bytes(b"local edits")
                declined = self.run_shell(commands, ROOT, reply=b"n\n")
                self.assertIn(b"overwrite", declined.stderr)
                self.assertEqual(installed.read_bytes(), b"local edits")

    def test_desktop_inventory(self):
        desktop = self.home / "Desktop"
        desktop.mkdir()
        samples = {
            "draft with spaces.txt": b"draft\n",
            ".hidden": b"settings\n",
            "-odd ['file']\ncopy": b"\xff\xfe\x00\x80",
        }
        for name, content in samples.items():
            (desktop / name).write_bytes(content)
        output = self.good_output(self.run_example(ARCHIVE))
        for name, content in samples.items():
            self.assertIn(os.fsencode(desktop / name) + b":", output)
            self.assertEqual((desktop / name).read_bytes(), content)
        self.assertEqual({p.name for p in desktop.iterdir()}, set(samples))

    def test_empty_directory(self):
        desktop = self.home / "empty desktop"
        desktop.mkdir()
        self.assertEqual(self.good_output(self.run_example(ARCHIVE, DESKTOP_DIR=desktop)), b"")

    def test_invalid_desktop(self):
        desktop = self.home / "Desktop"
        desktop.mkdir()
        ordinary_file = desktop / "item"
        ordinary_file.touch()
        for value in ("", "Desktop", ordinary_file, self.home / "missing"):
            with self.subTest(value=value):
                self.assert_lookup_failed(self.run_example(ARCHIVE, DESKTOP_DIR=value))

    def test_linked_desktop(self):
        desktop = self.home / "original"
        desktop.mkdir()
        selected = self.home / "linked desktop"
        selected.symlink_to(desktop, target_is_directory=True)
        other = self.home / "other"
        other.mkdir()
        (other / "nested.txt").touch()
        (desktop / "shortcut").symlink_to(other, target_is_directory=True)
        output = self.good_output(self.run_example(ARCHIVE, DESKTOP_DIR=selected))
        self.assertIn(os.fsencode(selected / "shortcut") + b":", output)
        self.assertIn(b"symbolic link", output)
        self.assertNotIn(b"nested.txt", output)

    def make_plugin(self, directory, assets=ASSETS):
        for name in assets:
            asset = directory / name
            asset.parent.mkdir(parents=True, exist_ok=True)
            asset.write_bytes(b"fixture\n")
        return directory

    def test_plugin_cache(self):
        config = self.home / "frontend-slides" / "custom config"
        cache = config / "plugins"
        versions = cache / "frontend-slides"
        chosen = [self.make_plugin(versions / name) for name in ("v1", "v2")]
        self.make_plugin(versions / "incomplete", ASSETS[:1])
        self.make_plugin(cache / "unrelated")
        output = self.good_output(self.run_example(DECK, CLAUDE_CONFIG_DIR=config))
        self.assertCountEqual(output.splitlines(), [os.fsencode(p / ASSETS[0]) for p in chosen])

    def test_plugin_override(self):
        explicit = self.make_plugin(self.home / "-local 'plugin' [1]")
        self.make_plugin(self.home / ".claude" / "plugins" / "frontend-slides")
        output = self.good_output(self.run_example(DECK, FRONTEND_SLIDES_DIR=explicit))
        self.assertEqual(output, os.fsencode(explicit / ASSETS[0]) + b"\n")

    def test_incomplete_plugin_override(self):
        self.make_plugin(self.home / ".claude" / "plugins" / "frontend-slides")
        explicit = self.home / "chosen"
        self.assert_lookup_failed(self.run_example(DECK, FRONTEND_SLIDES_DIR=explicit))
        for name in ASSETS:
            with self.subTest(asset=name):
                self.make_plugin(explicit)
                (explicit / name).write_bytes(b"")
                self.assert_lookup_failed(self.run_example(DECK, FRONTEND_SLIDES_DIR=explicit))

    def test_missing_plugin(self):
        config = self.home / ".claude"
        self.assert_lookup_failed(self.run_example(DECK))
        self.make_plugin(config / "plugins" / "unrelated")
        self.assert_lookup_failed(self.run_example(DECK))
        self.make_plugin(config / "plugins" / "frontend-slides", ASSETS[:2])
        self.assert_lookup_failed(self.run_example(DECK))

    def test_plugin_path_with_line_break(self):
        explicit = self.make_plugin(self.home / "line\nbreak")
        self.assert_lookup_failed(self.run_example(DECK, FRONTEND_SLIDES_DIR=explicit))

    def test_default_plugin_cache(self):
        plugin = self.make_plugin(self.home / ".claude" / "plugins" / "frontend-slides")
        output = self.good_output(self.run_example(DECK, FRONTEND_SLIDES_DIR=""))
        self.assertEqual(output, os.fsencode(plugin / ASSETS[0]) + b"\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
