# Advent of Code

Solutions for [Advent of Code](https://adventofcode.com).

## Setup & Private Inputs

Puzzle inputs are stored in a separate private repository (`inputs-repo/`) and linked into each year's directory (`<year>/input`) via `utils/link_inputs.py` (using directory junctions on Windows and symbolic links on Linux/macOS).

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

   # Linux / macOS:
   python3 -m venv .venv
   source .venv/bin/activate

   pip install -e .
   ```

   > **VS Code Tip:** Open the Command Palette (`Ctrl+Shift+P` or `Cmd+Shift+P`), run **Python: Select Interpreter**, and choose the `.venv` environment so VS Code's Play button, debugger, and new terminals automatically use it.

   > **Testing:** If running the tests, also run `pip install pytest`

   _(Note: Using `-e` links the `utils/` folder directly, so edits to utility modules take effect immediately without reinstalling.)_

3. **Clone your personal inputs repository into `inputs-repo`:**

   ```bash
   git clone <your-inputs-repo-url> inputs-repo
   ```

4. **Link the input folders:**

   ```bash
   python utils/link_inputs.py
   ```

### Scaffolding a New Day

Use `utils/new_day.py` to generate a new solution file from `utils/solution.py.template`, create an empty sample file, and automatically download your puzzle input:

```bash
# Scaffold today's puzzle:
python utils/new_day.py

# Scaffold a specific day and year:
python utils/new_day.py 5 -y 2026
```

_(Optional: To enable automatic input downloads, create a `.env` file in the project root containing `AOC_SESSION=<your-session-cookie>`.)_

### Running Solutions

With the virtual environment active (or selected in VS Code), scripts can be run from any directory:

```bash
python 2026/day01.py
```

### Adding a New Year

You can add a new year in either of two ways:

- **Option A (from `inputs-repo`):** Create a new year folder inside `inputs-repo/` (e.g., `mkdir inputs-repo/2027`) and run `python utils/link_inputs.py` to generate `<year>/input`.
- **Option B (from the year folder):** Create `<year>/input` directly and run `python utils/link_inputs.py` to migrate it into `inputs-repo/<year>` and replace it with a link automatically.
