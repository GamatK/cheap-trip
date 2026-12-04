import json
import os
import re
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


class VersionTest(unittest.TestCase):
    def test_versions_agree(self):
        """The plugin manifest, the skill and the changelog must name the same version."""
        manifest = json.loads(read(".claude-plugin", "plugin.json"))["version"]
        skill = re.search(r"^Version (\d+\.\d+\.\d+)\.", read("skills", "cheap-trip", "SKILL.md"), re.M)
        changelog = re.search(r"^## (\d+\.\d+\.\d+) ", read("CHANGELOG.md"), re.M)
        self.assertIsNotNone(skill, "SKILL.md has no Version line")
        self.assertIsNotNone(changelog, "CHANGELOG.md has no version heading")
        self.assertEqual(skill.group(1), manifest)
        self.assertEqual(changelog.group(1), manifest)
        self.assertEqual(read("skills", "cheap-trip", "SKILL.md").count("cheap-trip " + manifest), 1)


if __name__ == "__main__":
    unittest.main()
