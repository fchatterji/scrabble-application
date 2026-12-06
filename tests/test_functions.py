"""Tests for the move finder in functions.py (word list, board, plays, scoring)."""

import pytest

import functions as f

# ---------------------------------------------------------------- helpers


def test_removed_takes_each_letter_out_once():
    assert f.removed("LETTERS", "TE") == "LTERS"
    assert f.removed("ABC", "") == "ABC"
    assert f.removed("ABC", "Z") == "ABC"


def test_prefixes_exclude_the_full_word():
    assert f.prefixes("WORD") == ["", "W", "WO", "WOR"]
    assert f.prefixes("") == []


def test_transpose_swaps_rows_and_columns():
    assert f.transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]


def test_mirror_does_not_repeat_the_centre():
    assert f.mirror("ab*") == "ab*ba"
    assert f.mirror(["r1", "r2"]) == ["r1", "r2", "r1"]


@pytest.mark.parametrize("bonus", [f.SCRABBLE, f.WWF])
def test_bonus_boards_are_17_by_17_and_mirrored(bonus):
    assert len(bonus) == 17
    assert all(len(row) == 17 for row in bonus)
    assert bonus[8][8] == "*"
    assert bonus == bonus[::-1]
    assert all(row == row[::-1] for row in bonus)


def test_scrabble_board_is_symmetric_about_the_diagonal():
    assert f.transpose(f.SCRABBLE) == [list(row) for row in f.SCRABBLE]


def test_wwf_board_is_symmetric_about_the_diagonal_except_one_square():
    # Kept as written in the original quadrant: row 4, col 8 is DW but row 8,
    # col 4 is DL (and their mirror images). Vertical plays are scored on the
    # transposed board, so these squares score differently across and down.
    asymmetric = [(j, i) for j in range(17) for i in range(j + 1, 17) if f.WWF[j][i] != f.WWF[i][j]]
    assert asymmetric == [(4, 8), (8, 12)]
    assert (f.WWF[4][8], f.WWF[8][4]) == (f.DW, f.DL)


def test_scrabble_board_corners_are_triple_word():
    assert f.SCRABBLE[1][1] == f.TW
    assert f.SCRABBLE[15][15] == f.TW


# ---------------------------------------------------------------- word list


def test_letter_values():
    assert sum(f.POINTS[letter] for letter in "QUIZ") == 22
    assert f.POINTS["_"] == 0
    assert set(f.POINTS) == set(f.LETTERS) | {"_"}


def test_readwordlist_uppercases_and_collects_prefixes(tmp_path):
    wordfile = tmp_path / "words.txt"
    wordfile.write_bytes(b"cat\r\ncar\r\n")
    words, prefixes = f.readwordlist(wordfile)
    assert words == {"CAT", "CAR"}
    assert prefixes == {"", "C", "CA"}


@pytest.mark.parametrize("word", ["JACK", "QUIZ", "AA", "ZYZZYVA"])
def test_real_words_are_valid(word):
    assert word in f.WORDS


@pytest.mark.parametrize("word", ["XQZ", "JACKK", "jack", ""])
def test_non_words_are_rejected(word):
    assert word not in f.WORDS


def test_prefixes_of_words_are_known():
    assert "JAC" in f.PREFIXES
    assert "" in f.PREFIXES
    assert "XQ" not in f.PREFIXES


# ---------------------------------------------------------------- board squares


def test_is_letter_and_is_empty():
    assert f.is_letter("A")
    assert not f.is_letter(".")
    assert not f.is_letter({"A"})
    assert f.is_empty(".")
    assert f.is_empty("*")
    assert f.is_empty({"A"})
    assert not f.is_empty("|")
    assert not f.is_empty("A")


def test_sample_board_shape():
    board = f.a_board()
    assert len(board) == 5
    assert all(len(row) == 17 for row in board)
    assert "".join(board[3]) == "|GUY....F.H...L.|"


def test_find_cross_word():
    board = f.a_board()
    assert f.find_cross_word(board, 1, 1) == (1, "JAG")
    assert f.find_cross_word(board, 2, 2) == (2, ".U")


def test_legal_prefix():
    row = f.a_board()[2]  # |A.....BE.C...D.|
    assert f.legal_prefix(9, row) == ("BE", 2)
    assert f.legal_prefix(6, row) == ("", 4)


def test_set_anchors_restricts_squares_by_cross_words():
    board = f.a_board()
    row = board[2]
    f.set_anchors(row, 2, board)
    # (2, 2) sits above the U of GUY: only letters forming ?U are allowed
    assert row[2] == {"M", "N", "X"}
    assert all(letter + "U" in f.WORDS for letter in row[2])
    # Squares next to a letter with nothing above or below take any letter
    assert row[9] is f.ANY
    # Squares with no neighbouring letter are not anchors
    assert row[4] == "."


# ---------------------------------------------------------------- scoring


def test_score_with_triple_word_bonus():
    # J is already on the board; A, C, K are new and K lands on a TW square.
    board = f.a_board()
    assert f.BONUS[1][4] == f.TW
    assert f.calculate_score(board, (1, 1), f.ACROSS, "JACK") == (8 + 1 + 3 + 5) * 3


def test_score_counts_cross_word():
    # BA across at (3, 2): B on a double-letter square also makes BY downwards.
    board = f.a_board()
    f.set_anchors(board[2], 2, board)
    assert f.BONUS[2][3] == f.DL
    main_word = 3 * 2 + 1
    cross_word = 3 * 2 + 4
    assert f.calculate_score(board, (3, 2), f.ACROSS, "BA") == main_word + cross_word


def test_letters_already_on_board_get_no_bonus():
    board = f.a_board()
    board[1][4] = "K"
    assert f.calculate_score(board, (1, 1), f.ACROSS, "JACK") == 8 + 1 + 3 + 5


# ---------------------------------------------------------------- finding plays


def test_row_plays_extend_existing_letters():
    board = f.a_board()
    row = board[1]
    f.set_anchors(row, 1, board)
    plays = f.row_plays("ACK", row)
    assert (1, "JACK") in plays
    assert all(word in f.WORDS for _, word in plays)


def test_all_plays_are_words_in_both_directions():
    plays = f.all_plays("ABCEHKN", f.a_board())
    assert {direction for _, _, direction, _ in plays} == {f.ACROSS, f.DOWN}
    assert all(word in f.WORDS for *_, word in plays)
    assert (17, (3, 2), f.ACROSS, "BA") in plays
    assert (10, (8, 1), f.DOWN, "KEF") in plays


def test_best_play_on_sample_board():
    assert f.best_play("ABCEHKN", f.a_board()) == (51, (1, 1), f.ACROSS, "JACK")


def test_best_play_is_repeatable():
    results = {f.best_play("ABCEHKN", f.a_board()) for _ in range(3)}
    assert len(results) == 1


def test_no_letters_means_no_play():
    assert f.best_play("", f.a_board()) is f.NOPLAY


def test_make_play_puts_word_on_board():
    board = f.make_play((51, (1, 1), f.ACROSS, "JACK"), f.a_board())
    assert "".join(board[1][1:5]) == "JACK"
    board = f.make_play((10, (8, 1), f.DOWN, "KEF"), f.a_board())
    assert [board[j][8] for j in (1, 2, 3)] == ["K", "E", "F"]
