# Scrabble application

A Scrabble move finder (word list, anchors, cross-words, scoring) with a PyQt6 window that draws the board as a grid of buttons.

## Status
Paused. Started in 2016 as an unfinished Python 2 / PyQt4 project; revived on Python 3.12 + PyQt6. The move finder works and is tested; the window only shows a fixed sample board and does not play moves yet.

## Quick start
```powershell
uv sync
uv run python Main.py
```

## Usage
- `uv run python Main.py` opens the board window (a 5 x 17 sample board, `|` squares are the border).
- Click a square to see its `(column, row)` in the status bar.
- File menu / toolbar: New (another window), Open (pick a `.scrabble` file; Save then writes to it), Save (writes the board to a `.scrabble` file, one row per line as a Python list, like `test.scrabble`), Print and Page view (print or preview the board).
- The move finder is used from Python:
  ```powershell
  uv run python -c "import functions as f; print(f.best_play('ABCEHKN', f.a_board()))"
  ```
  prints `(51, (1, 1), (1, 0), 'JACK')`: score, start `(column, row)`, direction (`ACROSS` = `(1, 0)`, `DOWN` = `(0, 1)`), word.

## Project structure
```
Main.py             entry point: starts the Qt app and the main window
GUI.py              PyQt6 main window (board grid, toolbar, menu, save/print)
functions.py        move finder: word list, bonus boards, anchors, play generation, scoring
words-english.txt   word list (one word per line), loaded at import
small subset.txt    tiny word list sample (not used by the code)
test.scrabble       sample saved board
icons/              toolbar and window icons (iconmonstr, see icons/iconmonstr-license.pdf)
tests/              pytest tests (move finder + offscreen window smoke tests)
```

## Development
```powershell
uv run pytest            # tests
uv run ruff check .      # lint
uv run ruff format .     # format
```
Tests cover word validation and prefixes, the bonus boards, anchors and cross-words, scoring (bonus squares, letters already on the board, cross-word points), play generation and `best_play`, and the window (board drawn row by row, icons, click handler, save format, New). The GUI tests run Qt offscreen. CI (`.github/workflows/ci.yml`) runs lint and tests on push and PR to `master`.

There is no tile bag or hand dealing in the code (hands are passed in as strings), so nothing is random.

## Notes
- The move-finding code follows Peter Norvig's Scrabble lesson from Udacity's CS212 course.
- What was broken in the 2016 version and was fixed:
  - Python 2 only (`file()`, `map()` used as lists, `print` statement) and PyQt4, which no longer installs; ported to Python 3.12 and PyQt6.
  - `GUI.py` imported a `functions.on_click` that did not exist, so the window never started; clicks now show the square in the status bar.
  - Print and Page view used a missing `self.text`; they now print the board widget.
  - `cross_word_score` flipped the direction back to across, so `best_play` recursed forever on any play next to a vertical word.
  - The grid was filled with `(column, row)` as `(row, column)`, drawing the board sideways.
  - The word list was loaded relative to the current directory; it is now loaded next to `functions.py`.
  - `testing.py`, an unrelated Python 2 web scraper for a 2011 Chicago Reader page, was removed.
- Known quirk kept as is: the active bonus layout is `WWF`, whose quadrant is not symmetric about the diagonal at one square (row 4, column 8 is double word; row 8, column 4 is double letter). Vertical plays are scored on the transposed board, so those squares score differently down than across.
- `best_play` / `all_plays` write anchor sets into the board they are given; pass a fresh board (`a_board()`) for each call.
- The default branch is `master`.
