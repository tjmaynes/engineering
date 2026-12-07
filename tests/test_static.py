from pathlib import Path

import yaml
from jinja2 import Environment, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]


def test_policy_renders():
    source = (ROOT / "template/AGENTS.md.jinja").read_text()
    result = Environment(undefined=StrictUndefined).from_string(source).render(
        project_name="example-project"
    )
    assert "Engineering instructions for example-project" in result
    assert "AGENTS.local.md" in result
    assert "just check" in result
    assert "Do not expose private repository names" in result
    assert "\u2014" not in result


def test_config_and_workflows():
    config = yaml.safe_load((ROOT / "copier.yml").read_text())
    assert config["_subdirectory"] == "template"
    assert config["_answers_file"] == ".copier-answers.yml"
    assert "_tasks" not in config
    for file in [ROOT / ".github/workflows/ci.yml",
                 ROOT / "template/.github/workflows/engineering.yml"]:
        workflow = yaml.safe_load(file.read_text())
        assert workflow["permissions"] == {"contents": "read"}
        assert workflow["jobs"]



def test_nix_shell_bootstrap():
    import re

    flake = (ROOT / "flake.nix").read_text()
    assert re.search(r'github:NixOS/nixpkgs/[0-9a-f]{40}"', flake)
    assert "git just uv python312" in flake
    assert "devShells" in flake
    assert "nix develop -c just check" in (ROOT / "README.md").read_text()
