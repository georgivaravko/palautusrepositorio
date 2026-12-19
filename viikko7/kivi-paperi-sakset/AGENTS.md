# Agent Guide

## Project and run

- This is a small Python 3.14 rock-paper-scissors CLI with no third-party dependencies.
- Run the CLI from the repository root with `uv run python src/index.py`.
- Run the web interface from the repository root with `uv run python src/web.py`; it uses `127.0.0.1:8080`, not port 5000.
- Run focused smoke checks and the unit tests for changes that affect Python game behavior or the web interface.
- Keep imports compatible with running `src/index.py`: modules in `src/` import sibling modules as top-level names; do not change them to package-relative imports unless the run layout is also updated.
- This is a uv project. Use uv commands and the existing uv environment when running or managing the project.
- Reuse the existing code and game logic as much as possible. Do not reimplement existing game logic.
- On macOS, applications must not use port 5000 because that port is reserved on Mac. Use another available port when a port is needed.

## Architecture

- `src/index.py` owns the interactive menu and starts game variants.
- `src/peli.py` is the factory (`luo_peli`) for selecting player-vs-player, basic AI, or improved AI games.
- `src/kivi_paperi_sakset.py` contains the shared game loop and scoring setup. Subclasses customize `_toisen_siirto` and, when AI memory needs updating, `_paivita_tiedot`.
- `src/kps_pelaaja_vs_*.py` contain the game-mode subclasses.
- `src/tekoaly.py` and `src/tekoaly_parannettu.py` contain AI behavior.
- `src/tuomari.py` owns scoring, draws, and result text.
- always make minimal changes to the projects code.

## Conventions

- Preserve Finnish names and the existing `snake_case` method/variable style with `PascalCase` classes.
- Valid moves are exactly `"k"`, `"p"`, and `"s"`. Any move outside this set ends the game.
- Keep the base class's protected hooks (`_toisen_siirto`, `_paivita_tiedot`, `_onko_ok_siirto`) unless a change explicitly redesigns the game loop.
- The improved AI in `TekoalyParannettu` is memory-bounded; preserve bounded memory behavior when editing it.
- Keep changes small and consistent with the existing procedural, object-oriented style.

## Validation

- Compile the touched Python files with `python -m py_compile <files>`.
- Smoke-test the CLI from the repository root with `uv run python src/index.py` and provide valid and invalid moves as prompted.
- Run the Python unit tests with `uv run python -m unittest discover -s tests -v`.
- Run the client-readable web acceptance suite with `uv run robot tests/robot`.
