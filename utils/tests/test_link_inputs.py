"""Unit tests for utils.link_inputs."""

from pathlib import Path

import pytest

from utils import link_inputs


@pytest.fixture
def workspace(tmp_path: Path) -> tuple[Path, Path]:
    """Create an isolated repo root and inputs-repo directory."""
    root = tmp_path / "repo"
    inputs_repo = root / "inputs-repo"
    root.mkdir()
    inputs_repo.mkdir()
    return root, inputs_repo


def test_iter_aoc_dirs_filters_and_sorts(tmp_path: Path) -> None:
    """Only directories matching aoc_<4-digits> are yielded in sorted order."""
    for name in ["aoc_2026", "aoc_2024", "2025", "aoc_25", "utils"]:
        (tmp_path / name).mkdir()
    (tmp_path / "aoc_2027").write_text("file, not a dir")

    result = [p.name for p in link_inputs.iter_aoc_dirs(tmp_path)]
    assert result == ["aoc_2024", "aoc_2026"]


def test_migrates_real_input_and_creates_link(
    workspace: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A real aoc_<year>/input folder moves into inputs-repo and links back."""
    root, inputs_repo = workspace
    local_input = root / "aoc_2026" / "input"
    local_input.mkdir(parents=True)
    sample_file = local_input / "day01.txt"
    sample_file.write_text("12345")

    link_inputs.main(argv=[], root=root, inputs_repo=inputs_repo)

    target = inputs_repo / "aoc_2026"
    assert target.is_dir()
    assert (target / "day01.txt").read_text() == "12345"
    assert link_inputs.is_link_or_junction(local_input)
    assert (local_input / "day01.txt").read_text() == "12345"

    out = capsys.readouterr().out
    assert "Moved real folder aoc_2026/input -> inputs-repo/aoc_2026" in out
    assert "Linked aoc_2026/input -> inputs-repo/aoc_2026" in out


def test_links_existing_repo_year_when_local_missing(
    workspace: tuple[Path, Path],
) -> None:
    """Creates aoc_<year>/input link if inputs-repo/aoc_<year> already exists."""
    root, inputs_repo = workspace
    target = inputs_repo / "aoc_2025"
    target.mkdir()
    (target / "day02.txt").write_text("abc")

    link_inputs.main(argv=[], root=root, inputs_repo=inputs_repo)

    local_input = root / "aoc_2025" / "input"
    assert link_inputs.is_link_or_junction(local_input)
    assert (local_input / "day02.txt").read_text() == "abc"


def test_skips_migration_if_target_already_exists(
    workspace: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Prevents nesting when both local input/ and inputs-repo/aoc_<year> exist."""
    root, inputs_repo = workspace
    local_input = root / "aoc_2026" / "input"
    local_input.mkdir(parents=True)
    (local_input / "local.txt").write_text("local")

    target = inputs_repo / "aoc_2026"
    target.mkdir()
    (target / "remote.txt").write_text("remote")

    link_inputs.main(argv=[], root=root, inputs_repo=inputs_repo)

    assert not (target / "input").exists()
    assert not link_inputs.is_link_or_junction(local_input)
    captured = capsys.readouterr()
    assert "Warning: Skipped migrating aoc_2026/input" in captured.err
    assert (
        "Warning: Skipped aoc_2026/input (real directory exists; merge manually)"
        in captured.err
    )   

def test_dry_run_makes_no_filesystem_changes(
    workspace: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """--dry-run prints planned actions without moving or linking anything."""
    root, inputs_repo = workspace
    local_input = root / "aoc_2026" / "input"
    local_input.mkdir(parents=True)
    (local_input / "day01.txt").write_text("data")

    target_2025 = inputs_repo / "aoc_2025"
    target_2025.mkdir()

    link_inputs.main(argv=["--dry-run"], root=root, inputs_repo=inputs_repo)

    assert local_input.is_dir()
    assert not link_inputs.is_link_or_junction(local_input)
    assert not (inputs_repo / "aoc_2026").exists()
    assert not (root / "aoc_2025").exists()

    out = capsys.readouterr().out
    assert "[DRY RUN] Moved real folder aoc_2026/input -> inputs-repo/aoc_2026" in out
    assert "[DRY RUN] Linked aoc_2025/input -> inputs-repo/aoc_2025" in out


def test_exits_when_inputs_repo_missing(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Exits with code 1 and an error message if inputs-repo is missing."""
    missing_repo = tmp_path / "inputs-repo"

    with pytest.raises(SystemExit) as exc_info:
        link_inputs.main(argv=[], root=tmp_path, inputs_repo=missing_repo)

    assert exc_info.value.code == 1
    assert "Error: Private repo not found" in capsys.readouterr().err


def test_force_replaces_existing_link(
    workspace: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """--force removes an existing link/junction and recreates it cleanly."""
    root, inputs_repo = workspace
    target = inputs_repo / "aoc_2026"
    target.mkdir()
    (target / "day01.txt").write_text("correct")

    wrong_target = root / "wrong_dir"
    wrong_target.mkdir()

    aoc_dir = root / "aoc_2026"
    aoc_dir.mkdir()
    local_input = aoc_dir / "input"
    link_inputs.create_directory_link(local_input, wrong_target)

    link_inputs.main(argv=["--force"], root=root, inputs_repo=inputs_repo)

    assert link_inputs.is_link_or_junction(local_input)
    assert (local_input / "day01.txt").read_text() == "correct"
    assert "Relinked aoc_2026/input -> inputs-repo/aoc_2026" in capsys.readouterr().out


def test_force_does_not_overwrite_real_directory(
    workspace: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """--force still refuses to delete a real unmigrated input directory."""
    root, inputs_repo = workspace
    target = inputs_repo / "aoc_2026"
    target.mkdir()

    local_input = root / "aoc_2026" / "input"
    local_input.mkdir(parents=True)
    (local_input / "precious.txt").write_text("keep me")

    link_inputs.main(argv=["--force"], root=root, inputs_repo=inputs_repo)

    assert not link_inputs.is_link_or_junction(local_input)
    assert (local_input / "precious.txt").read_text() == "keep me"
    assert "real directory exists; merge manually" in capsys.readouterr().err


def test_force_dry_run_leaves_existing_link_intact(
    workspace: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """--force --dry-run previews relinking without touching existing links."""
    root, inputs_repo = workspace
    target = inputs_repo / "aoc_2026"
    target.mkdir()

    wrong_target = root / "wrong_dir"
    wrong_target.mkdir()

    aoc_dir = root / "aoc_2026"
    aoc_dir.mkdir()
    local_input = aoc_dir / "input"
    link_inputs.create_directory_link(local_input, wrong_target)

    link_inputs.main(
        argv=["--force", "--dry-run"],
        root=root,
        inputs_repo=inputs_repo,
    )

    assert link_inputs.is_link_or_junction(local_input)
    assert local_input.resolve() == wrong_target.resolve()
    assert (
        "[DRY RUN] Relinked aoc_2026/input -> inputs-repo/aoc_2026"
        in capsys.readouterr().out
    )
