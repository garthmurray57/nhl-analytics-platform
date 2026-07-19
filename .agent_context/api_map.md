# NHL Web API Reference Data Map

This file provides the exact structural and JSON key definitions for the modern `api-web.nhle.com` endpoints utilized across this platform. Use this as a strict schema reference for validation and mapping layers.

---

## 🛑 1. Player Game Logs Endpoint
- **URL Pattern:** `https://api-web.nhle.com/v1/player/{playerId}/game-log/{season}/2`
- **HTTP Method:** GET
- **Top-Level Key:** The payload returns a dictionary where all individual game records are nested inside an array called `"gameLog"`.

### Game Log Object Keys (`gameLog` array items):
| JSON Key | Type | Description / Constraints | Database Target |
| :--- | :--- | :--- | :--- |
| `gameId` | int | Unique identifier for the specific game. | `game_id` (PK) |
| `gameDate` | str | Date of the game (Format: `YYYY-MM-DD`). | `game_date` |
| `teamAbbrev` | str | 3-letter abbreviation of the player's team. | `team_abbr` |
| `opponentAbbrev` | str | 3-letter abbreviation of the opposing team. | `opponent_abbr` |
| `homeRoadFlag` | str | `"H"` for Home, `"R"` for Road. | `home_road_flag` |
| `goals` | int | Total goals scored by the player in this game. | `goals` |
| `assists` | int | Total assists recorded by the player in this game. | `assists` |
| `points` | int | Total points (goals + assists). | `points` |
| `shots` | int | Total shots on goal taken by the player. | `shots` |
| `pim` | int | Penalty minutes served. | `pim` |
| `plusMinus` | int | Game plus/minus rating. | `plus_minus` |
| `toi` | str | Time on ice for the game (Format string: `"MM:SS"`). | `time_on_ice` |
| `shifts` | int | Total shifts taken by the player in this game. | `shifts` |
| `powerPlayGoals` | int | Goals scored on the power play. | `power_play_goals` |
| `powerPlayPoints` | int | Total points (goals + assists) on the power play. | `power_play_points` |
| `shorthandedGoals` | int | Goals scored while shorthanded. | `shorthanded_goals` |
| `gameWinningGoals` | int | Goals that were the game-winning goal. | `game_winning_goals` |
| `otGoals` | int | Goals scored in overtime. | `ot_goals` |

> **Note:** The `player_id` column is NOT present in the API payload. It must be injected from the ingestion script's input parameters (the requested player ID).

---

## 🛑 2. Team Roster / Roster Lookup (For Ingestion Pipelines)
To get a list of active player IDs for a team to populate the database:
- **URL Pattern:** `https://api-web.nhle.com/v1/roster/{teamAbbrev}/{season}`
- **Top-Level Keys:** Returns arrays grouped by position: `"forwards"`, `"defensemen"`, `"goalies"`.

### Roster Player Object Keys:
| JSON Key | Type | Description | Database Target |
| :--- | :--- | :--- | :--- |
| `id` | int | Unique NHL Player ID. | `id` (PK) |
| `firstName` | dict | Nested name string, extracted via `["default"]` | `first_name` |
| `lastName` | dict | Nested name string, extracted via `["default"]` | `last_name` |
| `positionCode` | str | Position abbreviation (e.g., `"C"`, `"L"`, `"R"`, `"D"`, `"G"`). | `position` |
| `sweaterNumber` | int | Player's jersey number. | `sweater_number` |
| `shootsCatches` | str | `"L"` or `"R"` — shooting/catching hand. | `shoots_catches` |
| `birthDate` | str | Date of birth (Format: `YYYY-MM-DD`). | `birth_date` |

> **Note:** The roster endpoint is grouped into three top-level arrays: `"forwards"`, `"defensemen"`, and `"goalies"`. All three share the same object schema above.