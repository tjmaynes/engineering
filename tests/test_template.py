from pathlib import Path
import os
import shutil
import subprocess

import pytest
import yaml
from copier import run_copy, run_update

ROOT = Path(__file__).resolve().parents[1]


def git(repo, *args):
    env = os.environ | {
        "GIT_AUTHOR_NAME": "Template Test",
        "GIT_AUTHOR_EMAIL": "test@example.invalid",
        "GIT_COMMITTER_NAME": "Template Test",
        "GIT_COMMITTER_EMAIL": "test@example.invalid",
    }
    subprocess.run(["git", "-C", str(repo), *args], check=True, env=env,
                   capture_output=True, text=True)


def commit(repo, message):
    git(repo, "add", "-A")
    git(repo, "commit", "-m", message)


@pytest.fixture
def source(tmp_path):
    repo = tmp_path / "source"
    repo.mkdir()
    shutil.copytree(ROOT / "template", repo / "template")
    shutil.copy(ROOT / "copier.yml", repo)
    git(repo, "init", "-b", "main")
    commit(repo, "Initial template")
    git(repo, "tag", "v0.1.0")
    return repo


def test_copy(source, tmp_path):
    dst = tmp_path / "new"
    run_copy(str(source), str(dst), data={"project_name": "example-project"},
             defaults=True, vcs_ref="v0.1.0")
    assert "example-project" in (dst / "AGENTS.md").read_text()
    assert "just check" in (dst / "AGENTS.md").read_text()
    answers = yaml.safe_load((dst / ".copier-answers.yml").read_text())
    assert answers["project_name"] == "example-project"
    assert answers["_commit"] == "v0.1.0"
    assert answers["_src_path"]
    workflow = yaml.safe_load((dst / ".github/workflows/engineering.yml").read_text())
    assert workflow["jobs"]["check"]["steps"][-1]["run"] == "just check"
    assert not (dst / "Justfile").exists()


def test_adopt_and_upgrade(source, tmp_path):
    dst = tmp_path / "existing"
    dst.mkdir()
    git(dst, "init", "-b", "main")
    local = {"README.md": "# Existing project\n", "Justfile": "check:\n    true\n",
             "AGENTS.local.md": "# Local instructions\n"}
    for name, content in local.items():
        (dst / name).write_text(content)
    commit(dst, "Existing project")
    run_copy(str(source), str(dst), data={"project_name": "website"},
             defaults=True, vcs_ref="v0.1.0")
    commit(dst, "Adopt standards")
    policy = source / "template/AGENTS.md.jinja"
    policy.write_text(policy.read_text() + "\n- New shared policy.\n")
    commit(source, "Update policy")
    git(source, "tag", "v0.2.0")
    run_update(str(dst), defaults=True, vcs_ref="v0.2.0")
    assert "New shared policy" in (dst / "AGENTS.md").read_text()
    answers = yaml.safe_load((dst / ".copier-answers.yml").read_text())
    assert answers["_commit"] == "v0.2.0"
    for name, content in local.items():
        assert (dst / name).read_text() == content
