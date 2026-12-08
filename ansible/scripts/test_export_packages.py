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


class ParseGoInstallTests(unittest.TestCase):
    def test_normalizes_version_to_latest(self):
        self.assertEqual(
            export_packages.parse_go_install(
                "go install github.com/example/tool@v1.2.3"
            ),
            "go install github.com/example/tool@latest",
        )

    def test_preserves_flags(self):
        self.assertEqual(
            export_packages.parse_go_install(
                'go install -ldflags "-s -w" github.com/tristanisham/zvm@latest'
            ),
            'go install -ldflags "-s -w" github.com/tristanisham/zvm@latest',
        )

    def test_rejects_invalid_module(self):
        self.assertIsNone(export_packages.parse_go_install("go install not-a-module"))


class ParseCargoInstallTests(unittest.TestCase):
    def test_parses_locked_package(self):
        self.assertEqual(
            export_packages.parse_cargo_install("cargo install --locked zellij"),
            [{"type": "locked", "pkg": "zellij"}],
        )

    def test_parses_git_install(self):
        self.assertEqual(
            export_packages.parse_cargo_install(
                "cargo install --git https://github.com/example/repo tool"
            ),
            [{"type": "git", "url": "https://github.com/example/repo", "bin": "tool"}],
        )

    def test_expands_multiple_packages(self):
        self.assertEqual(
            export_packages.parse_cargo_install("cargo install a b --force"),
            [{"type": "force", "pkg": "a"}, {"type": "force", "pkg": "b"}],
        )


class CollectTests(unittest.TestCase):
    def test_collect_go_dedupes_and_sorts(self):
        with tempfile.TemporaryDirectory() as td:
            yaml_path = Path(td) / "go.yaml"
            yaml_path.write_text(
                "    - name: Install Golang Tools\n"
                "      ansible.builtin.shell: |\n"
                "        go install github.com/b/tool@v1.0.0\n"
                "        go install github.com/a/tool@v1.0.0\n"
                "        go install github.com/a/tool@v2.0.0\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(export_packages, "_atuin", return_value=[]),
                mock.patch.object(export_packages, "_zsh_history", return_value=[]),
                mock.patch.object(export_packages, "_bash_history", return_value=[]),
            ):
                self.assertEqual(
                    export_packages.collect_go(yaml_path),
                    [
                        "go install github.com/a/tool@latest",
                        "go install github.com/b/tool@latest",
                    ],
                )

    def test_collect_cargo_prefers_locked_over_force(self):
        with tempfile.TemporaryDirectory() as td:
            yaml_path = Path(td) / "rust.yaml"
            yaml_path.write_text(
                "    - name: Install Cargo Tools\n"
                "      ansible.builtin.shell: |\n"
                "        cargo install --force ripgrep\n"
                "        cargo install --locked ripgrep\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(export_packages, "_atuin", return_value=[]),
                mock.patch.object(export_packages, "_zsh_history", return_value=[]),
                mock.patch.object(export_packages, "_bash_history", return_value=[]),
            ):
                self.assertEqual(
                    export_packages.collect_cargo(yaml_path),
                    ["cargo install --locked ripgrep"],
                )


class UpdateYamlTests(unittest.TestCase):
    def test_updates_block_form_task(self):
        with tempfile.TemporaryDirectory() as td:
            yaml_path = Path(td) / "go.yaml"
            yaml_path.write_text(
                "- name: Example\n"
                "  hosts: 127.0.0.1\n"
                "  tasks:\n"
                "    - name: Install Golang Tools\n"
                "      ansible.builtin.shell: |\n"
                "        go install old/tool@latest\n",
                encoding="utf-8",
            )
            export_packages.update_yaml(
                yaml_path,
                "Install Golang Tools",
                ["go install github.com/new/tool@latest"],
            )
            content = yaml_path.read_text(encoding="utf-8")
            self.assertIn("go install github.com/new/tool@latest", content)
            self.assertNotIn("old/tool@latest", content)

    def test_updates_dict_form_task(self):
        with tempfile.TemporaryDirectory() as td:
            yaml_path = Path(td) / "rust.yaml"
            yaml_path.write_text(
                "- name: Example\n"
                "  hosts: 127.0.0.1\n"
                "  tasks:\n"
                "    - name: Install Cargo Tools\n"
                "      ansible.builtin.shell:\n"
                "        cmd: cargo install --force old\n"
                "        executable: /bin/bash\n",
                encoding="utf-8",
            )
            export_packages.update_yaml(
                yaml_path, "Install Cargo Tools", ["cargo install --locked new"]
            )
            content = yaml_path.read_text(encoding="utf-8")
            self.assertIn("ansible.builtin.shell: |", content)
            self.assertIn("cargo install --locked new", content)
            self.assertIn("executable: /bin/bash", content)


if __name__ == "__main__":
    unittest.main()
