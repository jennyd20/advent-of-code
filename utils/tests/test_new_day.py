"""Unit tests for utils.new_day."""

import io
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from utils import link_inputs, new_day


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """Create an isolated repo root and inputs-repo with AOC_SESSION cleared."""
    monkeypatch.delenv("AOC_SESSION", raising=False)
    root = tmp_path / "repo"
    inputs_repo = root / "inputs-repo"
    root.mkdir()
    inputs_repo.mkdir()
    return root, inputs_repo


def test_scaffolds_day_with_subdirectory_layout(
    workspace: tuple[Path, Path],
) -> None:
    """Creates solution file and nested dayXX input/sample files by default."""
    root, inputs_repo = workspace
    (inputs_repo / "aoc_2026").mkdir()

    new_day.main(
        argv=["5", "-y", "2026"],
        root=root,
        inputs_repo=inputs_repo,
        open_editor=False,
    )

    aoc_dir = root / "aoc_2026"
    assert (aoc_dir / "day05.py").is_file()
    assert (aoc_dir / "input" / "day05" / "day05_sample1.txt").is_file()
    assert (aoc_dir / "input" / "day05" / "day05_input.txt").is_file()
    # Verify files were written into inputs-repo through the junction/symlink
    assert (inputs_repo / "aoc_2026" / "day05" / "day05_input.txt").is_file()


def test_scaffolds_day_with_flat_layout(
    workspace: tuple[Path, Path],
) -> None:
    """--flat stores sample and puzzle inputs directly inside aoc_<year>/input."""
    root, inputs_repo = workspace
    (inputs_repo / "aoc_2026").mkdir()

    new_day.main(
        argv=["3", "-y", "2026", "--flat"],
        root=root,
        inputs_repo=inputs_repo,
        open_editor=False,
    )

    input_dir = root / "aoc_2026" / "input"
    assert (input_dir / "day03_sample1.txt").is_file()
    assert (input_dir / "day03_input.txt").is_file()
    assert not (input_dir / "day03").exists()


def test_does_not_overwrite_existing_solution_or_input(
    workspace: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Re-running new_day preserves existing solution code and non-empty inputs."""
    root, inputs_repo = workspace
    year_inputs = inputs_repo / "aoc_2026" / "day01"
    year_inputs.mkdir(parents=True)
    (year_inputs / "day01_input.txt").write_text("existing-puzzle-input")

    aoc_dir = root / "aoc_2026"
    aoc_dir.mkdir()
    solution_file = aoc_dir / "day01.py"
    solution_file.write_text("# my custom solution")

    new_day.main(
        argv=["1", "-y", "2026"],
        root=root,
        inputs_repo=inputs_repo,
        open_editor=False,
    )

    assert solution_file.read_text() == "# my custom solution"
    assert (year_inputs / "day01_input.txt").read_text() == "existing-puzzle-input"
    out = capsys.readouterr().out
    assert "Skipped ->" in out
    assert "Input already exists ->" in out


def test_fetches_input_when_session_present_in_env_file(
    workspace: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reads AOC_SESSION from root/.env and downloads puzzle input."""
    root, inputs_repo = workspace
    (inputs_repo / "aoc_2026").mkdir()
    (root / ".env").write_text('AOC_SESSION="secret-cookie-value"\n')

    captured_request: list[urllib.request.Request] = []

    def fake_urlopen(req: urllib.request.Request, timeout: int = 10) -> io.BytesIO:
        captured_request.append(req)
        return io.BytesIO(b"line1\nline2\n")

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)

    new_day.main(
        argv=["2", "-y", "2026"],
        root=root,
        inputs_repo=inputs_repo,
        open_editor=False,
    )

    input_file = root / "aoc_2026" / "input" / "day02" / "day02_input.txt"
    assert input_file.read_text() == "line1\nline2\n"
    assert len(captured_request) == 1
    assert captured_request[0].full_url == "https://adventofcode.com/2026/day/2/input"
    assert captured_request[0].get_header("Cookie") == "session=secret-cookie-value"


def test_auto_creates_and_links_brand_new_year(
    workspace: tuple[Path, Path],
) -> None:
    """Scaffolding a year not yet in inputs-repo creates and links it cleanly."""
    root, inputs_repo = workspace

    new_day.main(
        argv=["1", "-y", "2027"],
        root=root,
        inputs_repo=inputs_repo,
        open_editor=False,
    )

    assert (inputs_repo / "aoc_2027").is_dir()
    assert link_inputs.is_link_or_junction(root / "aoc_2027" / "input")
    assert (inputs_repo / "aoc_2027" / "day01" / "day01_input.txt").is_file()


def test_retries_download_when_existing_input_file_is_empty(
    workspace: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An empty 0-byte placeholder input file is populated on re-run."""
    root, inputs_repo = workspace
    day_dir = inputs_repo / "aoc_2026" / "day04"
    day_dir.mkdir(parents=True)
    (day_dir / "day04_input.txt").write_text("")
    (root / ".env").write_text("AOC_SESSION=valid-session\n")

    monkeypatch.setattr(
        urllib.request,
        "urlopen",
        lambda req, timeout=10: io.BytesIO(b"downloaded-content\n"),
    )

    new_day.main(
        argv=["4", "-y", "2026"],
        root=root,
        inputs_repo=inputs_repo,
        open_editor=False,
    )

    assert (day_dir / "day04_input.txt").read_text() == "downloaded-content\n"


def test_falls_back_to_empty_file_on_download_error(
    workspace: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Network or HTTP errors fall back to creating an empty placeholder file."""
    root, inputs_repo = workspace
    (inputs_repo / "aoc_2026").mkdir()
    (root / ".env").write_text("AOC_SESSION=expired-session\n")

    def raise_url_error(req: urllib.request.Request, timeout: int = 10) -> None:
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(urllib.request, "urlopen", raise_url_error)

    new_day.main(
        argv=["6", "-y", "2026"],
        root=root,
        inputs_repo=inputs_repo,
        open_editor=False,
    )

    input_file = root / "aoc_2026" / "input" / "day06" / "day06_input.txt"
    assert input_file.is_file()
    assert input_file.stat().st_size == 0
    assert "Could not fetch input" in capsys.readouterr().out


def test_env_var_session_takes_precedence_over_dotenv_file(
    workspace: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """os.environ['AOC_SESSION'] overrides a value stored in .env."""
    root, _ = workspace
    (root / ".env").write_text("AOC_SESSION=from-dotenv\n")
    monkeypatch.setenv("AOC_SESSION", "  from-environ  ")

    assert new_day.load_session(root=root) == "from-environ"


@pytest.mark.parametrize("invalid_day", ["0", "26", "-1"])
def test_rejects_out_of_range_day_argument(invalid_day: str) -> None:
    """parse_args exits with status 2 when day is outside 1..25."""
    with pytest.raises(SystemExit) as exc_info:
        new_day.parse_args([invalid_day, "-y", "2026"])

    assert exc_info.value.code == 2
