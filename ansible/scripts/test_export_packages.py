import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

MODULE_PATH = Path(__file__).with_name("export_packages.py")


def load_module():
    spec = importlib.util.spec_from_file_location("export_packages", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


export_packages = load_module()


class ParseGoTests(unittest.TestCase):
    def test_normalizes_version_to_latest(self):
        self.assertEqual(
            export_packages.parse_go("go install github.com/example/tool@v1.2.3"),
            ["github.com/example/tool@latest"],
        )

    def test_preserves_flags(self):
        self.assertEqual(
            export_packages.parse_go(
                'go install -ldflags "-s -w" github.com/tristanisham/zvm@latest'
            ),
            ['-ldflags "-s -w" github.com/tristanisham/zvm@latest'],
        )

    def test_rejects_invalid_module(self):
        self.assertEqual(export_packages.parse_go("go install not-a-module"), [])

    def test_ignores_non_go_install(self):
        self.assertEqual(export_packages.parse_go("go build ./..."), [])


class ParseCargoTests(unittest.TestCase):
    def test_parses_locked_package(self):
        self.assertEqual(
            export_packages.parse_cargo("cargo install --locked zellij"),
            ["zellij"],
        )

    def test_parses_git_install(self):
        self.assertEqual(
            export_packages.parse_cargo(
                "cargo install --git https://github.com/example/repo tool"
            ),
            ["--git https://github.com/example/repo tool"],
        )

    def test_expands_multiple_packages(self):
        self.assertEqual(
            export_packages.parse_cargo("cargo install a b --force"),
            ["a", "b"],
        )

    def test_excludes_known_non_tool_crates(self):
        self.assertEqual(
            export_packages.parse_cargo("cargo install --locked rustc"), []
        )

    def test_ignores_non_cargo_install(self):
        self.assertEqual(export_packages.parse_cargo("cargo build --release"), [])


class YamlHelperTests(unittest.TestCase):
    def test_yaml_scalar_quotes_unsafe_values(self):
        self.assertEqual(export_packages.yaml_scalar("simple-name"), "simple-name")
        self.assertEqual(
            export_packages.yaml_scalar("--git https://github.com/x/y z"),
            "'--git https://github.com/x/y z'",
        )

    def test_yaml_item_unquotes(self):
        self.assertEqual(
            export_packages.yaml_item("'--git https://github.com/x/y z'"),
            "--git https://github.com/x/y z",
        )
        self.assertEqual(export_packages.yaml_item('"foo"'), "foo")
        self.assertEqual(export_packages.yaml_item("foo"), "foo")


class UpdateTests(unittest.TestCase):
    def test_updates_go_tools_list(self):
        with tempfile.TemporaryDirectory() as td:
            yaml_path = Path(td) / "go.yaml"
            yaml_path.write_text(
                "- name: Example\n"
                "  hosts: 127.0.0.1\n"
                "  vars:\n"
                "    go_tools:\n"
                "      - github.com/b/tool@latest\n"
                "      - github.com/a/tool@latest\n"
                "  tasks: []\n",
                encoding="utf-8",
            )
            with mock.patch.object(
                export_packages,
                "history",
                return_value=[
                    "go install github.com/c/tool@v1.0.0",
                    "go install github.com/a/tool@v2.0.0",
                ],
            ):
                export_packages.update(
                    yaml_path, "go_tools", export_packages.parse_go, "go install"
                )
            content = yaml_path.read_text(encoding="utf-8")
            self.assertIn("      - github.com/a/tool@latest\n", content)
            self.assertIn("      - github.com/b/tool@latest\n", content)
            self.assertIn("      - github.com/c/tool@latest\n", content)
            self.assertLess(
                content.index("github.com/a/tool@latest"),
                content.index("github.com/b/tool@latest"),
            )

    def test_updates_cargo_tools_list_dedupes_by_crate(self):
        with tempfile.TemporaryDirectory() as td:
            yaml_path = Path(td) / "rust.yaml"
            yaml_path.write_text(
                "- name: Example\n"
                "  hosts: 127.0.0.1\n"
                "  vars:\n"
                "    cargo_tools:\n"
                "      - ripgrep\n"
                "  tasks: []\n",
                encoding="utf-8",
            )
            with mock.patch.object(
                export_packages,
                "history",
                return_value=[
                    "cargo install --locked ripgrep",
                    "cargo install --locked fd-find",
                ],
            ):
                export_packages.update(
                    yaml_path,
                    "cargo_tools",
                    export_packages.parse_cargo,
                    "cargo install",
                )
            content = yaml_path.read_text(encoding="utf-8")
            self.assertEqual(content.count("ripgrep"), 1)
            self.assertIn("      - fd-find\n", content)

    def test_preserves_comments_in_list(self):
        with tempfile.TemporaryDirectory() as td:
            yaml_path = Path(td) / "rust.yaml"
            yaml_path.write_text(
                "- name: Example\n"
                "  vars:\n"
                "    cargo_tools:\n"
                "      # keep this\n"
                "      - ripgrep\n"
                "  tasks: []\n",
                encoding="utf-8",
            )
            with mock.patch.object(export_packages, "history", return_value=[]):
                export_packages.update(
                    yaml_path,
                    "cargo_tools",
                    export_packages.parse_cargo,
                    "cargo install",
                )
            content = yaml_path.read_text(encoding="utf-8")
            self.assertIn("      # keep this\n", content)
            self.assertIn("      - ripgrep\n", content)


if __name__ == "__main__":
    unittest.main()
