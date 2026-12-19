---
description: Perform a full-project read-only code review across design, tests, and security
argument-hint: Optional scope notes or exclusions (e.g., ignore vendor/ or generated/)
agent: agent
---

# Full-Project Code Review

Review the entire project—**do not** restrict the review to `git diff` or recent changes.

## Rules & Constraints
- **Read-only:** Do **not** create, modify, or delete any files.
- **Direct execution:** Perform the review directly yourself; do **not** delegate the review to subagents.
- **Exhaustive coverage:** First list all relevant source code and test files in the project (excluding standard dependency, lockfile, cache, and build directories such as `node_modules/`, `.git/`, `dist/`, `build/`, `__pycache__/`, or `.venv/`), and inspect every listed file. If the file count is very large, inspect all of them systematically in batches without skipping files.
- **Grounded claims only:** Only report issues you directly observed in the code. Do not guess line numbers or claim tests were executed unless you actually ran them.

## Review Perspectives
Evaluate the codebase across these three perspectives, each in its own section:

1. **Design Principles:** Check code duplication/repetition, unnecessary dependencies, tight coupling, and overly complex or unclear responsibilities. *(Clarify or replace "Part 4 design principles" with your exact team/course rules if applicable.)*
2. **Test Coverage & Quality:** Identify untested critical paths or edge cases, brittle/trivial tests, missing assertions, or lack of isolation.
3. **Security:** Check for unsafe configuration (such as `debug=True` in production/app entrypoints), hardcoded secrets/credentials/tokens, missing or weak input validation, injection risks, and unsafe defaults.

## Required Output Format
- **Section per perspective:** Create a dedicated section for **Design Principles**, **Test Coverage & Quality**, and **Security**.
- **When no issues are found:** Explicitly state that no issues were found for that perspective and briefly explain why based on what you checked.
- **Findings format:** For each finding, include:
  - **File & Lines:** Exact file path and line number(s)
  - **Issue:** Clear description of the problem and impact
  - **Suggested Fix:** Concrete code or configuration change
- **Reviewed Files Manifest:** At the end of the report, list **all** reviewed source and test files (and note any excluded paths/patterns).