# Repository Guidelines

## Project Structure & Module Organization

This is a small Python project for filtering NHL player statistics with composable matchers. Application modules live in `src/`: `player.py` models a player, `player_reader.py` loads player data, `statistics.py` provides filtering, `matchers.py` defines query predicates, and `querybuilder.py` builds queries. `index.py` contains a runnable example. There is currently no test or assets directory; add tests under `tests/` if the project grows.

## Build, Test, and Development Commands

The project declares Python `>=3.14` in `pyproject.toml` and has no external dependencies. From the repository root:

- `python --version` — confirm the interpreter meets the requirement.
- `python src/index.py` — run the example; it reads NHL data from the configured URL, so it needs network access.
- `python -m compileall src` — check that source files compile.

No build, lint, or test runner is currently configured. If you add tests, use `pytest` and document any new setup here.

## Coding Style & Naming Conventions

Use Python's standard four-space indentation. Follow existing naming patterns: `PascalCase` for classes (such as `QueryBuilder`), `snake_case` for functions and variables, and descriptive matcher names such as `HasAtLeast`. Keep query operations composable and return new `QueryBuilder` instances rather than mutating the existing builder. Prefer focused modules and avoid adding dependencies without a clear need.

## Testing Guidelines

There are no committed tests or coverage requirements yet. When adding behavior, create `test_*.py` files in `tests/`, with test functions named `test_<behavior>`. Cover matcher combinations, boundary values, and query-builder chaining. Run them with `python -m pytest` after adding pytest as a development dependency.

## Commit & Pull Request Guidelines

Recent commits use short, informal Finnish exercise labels (for example, `viikko 6 tehtävä 2`); no stricter convention is established. Keep commits concise and focused. A pull request should explain the behavior changed, list validation commands and results, and link any related issue or exercise. Include sample output when changing the CLI example; screenshots are not usually useful for this code-only project.

## Security & Configuration

`src/index.py` currently embeds the public NHL statistics URL. Keep credentials and private data out of source control; use configuration or environment variables if a future data source requires secrets.
