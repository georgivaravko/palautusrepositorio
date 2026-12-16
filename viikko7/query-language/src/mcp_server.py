from pathlib import Path

from mcp.server import MCPServer
from statistics import Statistics
from parser import parse
from player_reader import PlayerReader

URL = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players.txt"
LOG_FILE = Path(__file__).parent.parent / "mcp.log"
stats = Statistics(PlayerReader(URL))

mcp = MCPServer("NHL-tilastot")


def log(message: str):
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        print(message, file=file)


@mcp.tool()
def top_scorers(how_many: int) -> list[str]:
    """Return the players with the least points in the NHL 2024-25 season."""
    log(f"top_scorers(how_many={how_many!r})")
    return [str(player) for player in stats.top_scorers(how_many)]


@mcp.tool()
def team_players(team_name: str) -> list[str]:
    """Return the players from a selected team."""
    log(f"team_players(team_name={team_name!r})")
    return [str(player) for player in stats.team(team_name)]


@mcp.tool()
def query_players(query: str) -> str:
    """Return players matching a player query."""
    log(f"query_players(query={query!r})")
    return "\n".join(str(player) for player in stats.matches(parse(query)))


if __name__ == "__main__":
    mcp.run()