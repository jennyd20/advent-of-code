# Advent of Code

Solutions for [Advent of Code](https://adventofcode.com).

## Setup & Private Inputs

Puzzle inputs are stored in a separate private repository (`inputs-repo/`) and linked into each year's directory (`aoc_<year>/input`) via `utils/link_inputs.py` (using directory junctions on Windows and symbolic links on Linux/macOS).

This repository also uses a shared `utils` package across solution scripts, installed in editable mode so imports work regardless of which directory you run scripts from.

### Cloning on a New Machine

1. **Clone this repository:**

   ```bash
   git clone https://github.com/jennyd20/advent-of-code
   cd advent-of-code
   ```

2. **Create a virtual environment and install the shared `utils` package:**

   ```bash
   # Windows (PowerShell):
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   # Note: If PowerShell blocks activation, run:
   # Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

   # Linux / macOS:
   python3 -m venv .venv
   source .venv/bin/activate

   # Install local package with dev tools (pytest and ruff):
   python -m pip install -e ".[dev]"
   ```

   > **VS Code Tip:** Open the Command Palette (`Ctrl+Shift+P` or `Cmd+Shift+P`), run **Python: Select Interpreter**, and choose the `.venv` environment so VS Code's Play button, debugger, and new terminals automatically use it.

   _(Note: Using `-e` links the `utils/` folder directly, so edits to utility modules take effect immediately without reinstalling.)_

3. **Clone your personal inputs repository into `inputs-repo`:**

   ```bash
   git clone <your-inputs-repo-url> inputs-repo
   ```

4. **Link the input folders (run this before creating new files):**

   ```bash
   # Preview changes without modifying folders:
   python utils/link_inputs.py --dry-run

   # Create junctions/symlinks for all aoc_<year> folders:
   python utils/link_inputs.py

   # Recreate existing links if any point to an outdated path:
   python utils/link_inputs.py --force
   ```

### Scaffolding a New Day

Use `utils/new_day.py` to generate a new solution file from `utils/solution.py.template`, create an empty sample file, and automatically download your puzzle input:

```bash
# Scaffold today's puzzle:
python utils/new_day.py

# Scaffold a specific day and year:
python utils/new_day.py 5 -y 2026

# Store inputs directly in aoc_<year>/input/ instead of aoc_<year>/input/dayXX/:
python utils/new_day.py 5 -y 2026 --flat
```

_(Optional: To enable automatic input downloads, create a `.env` file in the project root containing `AOC_SESSION=<your-session-cookie>`.)_

### Running Solutions, Tests, and Linting

With the virtual environment active (or selected in VS Code), scripts and tests can be run from any directory:

```bash
# Run a solution:
python aoc_2026/day01.py

# Run the test suite:
python -m pytest

# Check linting and formatting (no edits):
ruff check
ruff format --check

# Auto-fix lint rules and auto-format files:
ruff check --fix
ruff format
```

### Adding a New Year

You can add a new year automatically or manually:

- **Automatic (via `new_day.py`):** Run `python utils/new_day.py 1 -y 2027`—this creates `inputs-repo/aoc_2027`, links `aoc_2027/input`, and scaffolds Day 1 in one step.
- **Manual Option A (from `inputs-repo`):** Create a new year folder inside `inputs-repo/` (e.g., `mkdir inputs-repo/aoc_2027`) and run `python utils/link_inputs.py` to generate `aoc_<year>/input`.
- **Manual Option B (from the year folder):** Create `aoc_<year>/input` directly and run `python utils/link_inputs.py` to migrate it into `inputs-repo/aoc_<year>` and replace it with a link automatically.

### Troubleshooting

- **`link_inputs.py` warns `Skipped aoc_<year>/input (real directory exists)`:**
  This happens if files were created inside `aoc_<year>/input` on a new machine before linking `inputs-repo`. Copy any new files from `aoc_<year>/input` into `inputs-repo/aoc_<year>`, delete the unlinked `aoc_<year>/input` directory, and re-run `python utils/link_inputs.py`.
- **Files don't show up in VS Code after linking:**
  Click the **Refresh Explorer** button at the top of VS Code's file sidebar—VS Code caches newly created Windows directory junctions until refreshed.
- **`ModuleNotFoundError: No module named 'utils'`:**
  Ensure your `.venv` is activated in your terminal (or selected via **Python: Select Interpreter** in VS Code) and run `python -m pip install -e ".[dev]"`.
