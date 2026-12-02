import os
import subprocess
import sys
from pathlib import Path

import pytest

from git_sandbox import HOOKS, git, isolate_git, new_repository

BLOCKING_STATUS = 2


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    isolate_git(monkeypatch)
    root = new_repository(tmp_path / "repo")
    git(root, "switch", "-q", "-c", "feature/work")
    (root / "test_sample.py").write_text(
        "def test_ok() -> None:\n    assert True\n", encoding="utf-8"
    )
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "add test")
    return root


def stop(root: Path, payload: str = "{}") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOKS / "stop_tests.py")],
        input=payload,
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(root)},
    )


def break_test(root: Path) -> None:
    (root / "test_sample.py").write_text(
        "def test_ok() -> None:\n    assert False\n", encoding="utf-8"
    )


def test_stop_is_allowed_with_a_clean_tree(repository: Path) -> None:
    assert stop(repository).returncode == 0


def test_stop_is_blocked_by_a_failing_test_in_a_dirty_tree(repository: Path) -> None:
    break_test(repository)

    result = stop(repository)

    assert result.returncode == BLOCKING_STATUS
    assert "fix before stopping" in result.stderr


def test_stop_is_allowed_when_tests_pass_in_a_dirty_tree(repository: Path) -> None:
    (repository / "extra.txt").write_text("x\n", encoding="utf-8")

    assert stop(repository).returncode == 0


def test_stop_does_not_loop_when_the_hook_is_already_active(repository: Path) -> None:
    break_test(repository)

    assert stop(repository, '{"stop_hook_active": true}').returncode == 0
