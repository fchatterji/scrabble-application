#!/usr/bin/env python3
"""Start the Scrabble board window."""

import sys

from PyQt6 import QtWidgets

from GUI import Main

# ----------------------------#
# Main scrabble loop          #
# ----------------------------#


def main():
    app = QtWidgets.QApplication(sys.argv)
    main = Main()
    main.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
