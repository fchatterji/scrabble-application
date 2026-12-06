# Scrabble application

Scrabble move finder (Peter Norvig CS212 style) plus a PyQt6 window showing a sample board. Python 3.12, uv, PyQt6, pytest, ruff.

## Commands
- Install: `uv sync`
- Run: `uv run python Main.py` (desktop Qt window; no server, no browser)
- Test: `uv run pytest` (GUI tests use `QT_QPA_PLATFORM=offscreen`, set in `tests/conftest.py`)
- Lint / format: `uv run ruff check .` and `uv run ruff format .`

## Architecture
- `functions.py`: everything game-related. Loads `words-english.txt` at import into `WORDS` and `PREFIXES` (uppercased). `BONUS` is the active bonus layout (`WWF`; `SCRABBLE` also defined), built by mirroring a quadrant. A board is a list of rows, each a list of squares: letters, `.` empty, `*` centre, `|` border, or a set of allowed letters once `set_anchors` has run (`ANY` = unrestricted).
- Play flow: `best_play(hand, board)` -> `all_plays` -> `horizontal_plays` on the board and on `transpose(board)` (vertical plays) -> per row `set_anchors`, `row_plays` (`legal_prefix`, `find_prefixes`, `add_suffixes`) -> `calculate_score` (+ `cross_word_score` for restricted anchors). A play is `(score, (column, row), direction, word)` with `ACROSS = (1, 0)`, `DOWN = (0, 1)`.
- `all_plays` mutates the board it is given (anchor sets); `find_prefixes` caches the last hand in module globals.
- `GUI.py`: `Main(QMainWindow)` draws `functions.BOARD` (the `a_board()` sample) as a `QGridLayout` of buttons coloured by square type, with New / Open / Save / Print / Page view actions. Save writes each row's Python list repr, one per line (see `test.scrabble`).
- `Main.py`: creates the `QApplication` and shows `Main`.

## Conventions
- ruff (line length 100, rules E F W I B UP) and ruff format; keep formatting-only changes in their own commit.
- Positions are `(column, row)` = `(i, j)`; boards are indexed `board[row][column]`. `QGridLayout.addWidget` takes `(row, column)`.
- Load files relative to the module (`Path(__file__).parent`), not the current directory.
- Keep the original camelCase Qt method names (`initUI`, `initToolbar`, ...).

## Rules
- Keep `words-english.txt`, `small subset.txt`, `test.scrabble` and `icons/` byte-for-byte as they are.
- Don't change scoring or bonus layouts (including the WWF diagonal quirk noted in README) without being asked; tests pin current scores.
- No randomness exists in the code; if a tile bag is added, take a seedable `random.Random`.
- Default branch is `master`: commit on it and push. Never force-push.
