# Player Query Language

Use the `parse` function to write player searches as strings. It returns a matcher that you can pass to `Statistics.matches`:

```python
from parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")
for player in stats.matches(matcher):
    print(player)
```

This example finds players on NYR with at least 10 goals and fewer than 20, matching the equivalent chained `QueryBuilder` query.

## Syntax

A query contains one or more conditions. Join conditions with `and` or `or`. The `and` operator has higher precedence, so it is evaluated first.

| Condition | Meaning | Example |
| --- | --- | --- |
| `team = CODE` | Player's team matches the code | `team = NYR` |
| `attribute >= number` | Attribute value is at least the number | `assists >= 10` |
| `attribute < number` | Attribute value is less than the number | `goals < 20` |

Supported numeric player attributes are `goals`, `assists`, and `points`. Values must be whole numbers. Use `=` to match a team. Parentheses are not supported.

For example:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

This means `(team = PHI and assists >= 10 and goals < 10) or (team = EDM and points >= 50)`, because `and` has higher precedence than `or`.

```mermaid
flowchart TD
    Q["Query"] --> A["Condition and condition ..."]
    Q --> O["And group or And group ..."]
    A --> C["team = NYR"]
    A --> N["goals >= 10"]
    A --> L["goals < 20"]
    O --> P["Process and first"]
```

## Implementation

`src/parser.py` tokenizes the query and processes operators by precedence: it first builds complete `and` groups, then combines those groups with `or`. To build each condition, the parser calls methods on `QueryBuilder`. `src/querybuilder.py` assembles the existing `PlaysIn`, `HasAtLeast`, `HasFewerThan`, `And`, and `Or` matchers. The comparison logic remains in `src/matchers.py`.

```mermaid
flowchart LR
    T["Query text"] --> P["parser.parse"]
    P --> QB["QueryBuilder"]
    QB --> M["Matcher objects"]
    M --> S["Statistics.matches"]
    S --> R["Matching players"]
```

An empty or invalid query raises `ValueError`. For example, unsupported operators and incomplete conditions are rejected during parsing.

## Tests

Parser unit tests are in the `tests/` directory. Run them from the repository root:

```sh
python3 -m unittest discover -s tests -v
```
