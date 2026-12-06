"""Smoke tests for the PyQt6 window: it builds, shows the board and saves it."""

from pathlib import Path

import pytest

QtWidgets = pytest.importorskip("PyQt6.QtWidgets")

import GUI  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    main = GUI.Main()
    yield main
    main.close()


def test_board_is_drawn_row_by_row(window):
    grid = window.gridLayout
    assert (grid.rowCount(), grid.columnCount()) == (5, 17)
    row = "".join(grid.itemAtPosition(3, column).widget().text() for column in range(17))
    assert row == "|GUY....F.H...L.|"


def test_icons_load(window):
    assert not window.windowIcon().isNull()
    assert not window.saveAction.icon().isNull()


def test_clicking_a_square_shows_its_position(window):
    window.gridLayout.itemAtPosition(1, 14).widget().click()
    assert window.statusBar().currentMessage() == "Square (14, 1)"


def test_save_writes_board_like_sample_file(window, tmp_path):
    window.filename = str(tmp_path / "board")
    window.save()
    saved = tmp_path / "board.scrabble"
    assert window.filename == str(saved)
    assert saved.read_text(encoding="utf-8") == (ROOT / "test.scrabble").read_text(encoding="utf-8")


def test_new_keeps_the_new_window_alive(window):
    window.new()
    assert len(window.windows) == 1
    assert window.windows[0].isVisible()
    window.windows[0].close()
