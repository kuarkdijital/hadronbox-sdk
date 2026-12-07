"""Package metadata: version in pyproject.toml == hadronbox.__version__, httpx as the only dependency, 0.x before GA."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import hadronbox

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


class PackageTest(unittest.TestCase):
    def test_version_matches_pyproject_and_stays_0x(self) -> None:
        text = PYPROJECT.read_text(encoding="utf-8")
        match = re.search(r'^version = "([^"]+)"$', text, re.MULTILINE)
        self.assertIsNotNone(match)
        assert match is not None
        self.assertEqual(match.group(1), hadronbox.__version__)
        self.assertTrue(hadronbox.__version__.startswith("0."), "SDK stays 0.x until the API is GA")

    def test_httpx_is_the_only_runtime_dependency(self) -> None:
        self.assertRegex(PYPROJECT.read_text(encoding="utf-8"), r'(?m)^dependencies = \["httpx>=0\.27,<1"\]$')
        self.assertRegex(PYPROJECT.read_text(encoding="utf-8"), r'(?m)^name = "hadronbox"$')

    def test_public_names_are_exported(self) -> None:
        for name in hadronbox.__all__:
            with self.subTest(name):
                self.assertTrue(hasattr(hadronbox, name))


if __name__ == "__main__":
    unittest.main()
