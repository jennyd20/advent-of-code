# Advent of Code

Solutions for [Advent of Code](https://adventofcode.com).

## Setup & Private Inputs

Puzzle inputs are stored in a separate private repository (`inputs-repo/`) and linked into each year's directory (`<year>/input/`) using Windows directory junctions.

### Cloning on a New Machine

1. **Clone this repository:**

   ```powershell
   git clone https://github.com
   cd advent-of-code
   ```

2. **Clone the private inputs repository into `inputs-repo`:**

   ```powershell
   git clone https://github.com inputs-repo
   ```

3. **Link the input folders:**
   ```powershell
   .\link-inputs.ps1
   ```
   _(If PowerShell blocks script execution, run `powershell -ExecutionPolicy Bypass -File .\link-inputs.ps1`.)_

### Adding a New Year

1. Create a new year folder inside `inputs-repo/`:
   ```powershell
   mkdir inputs-repo\2026
   ```
2. Run `.\link-inputs.ps1` to generate the `2026\input` junction automatically.
