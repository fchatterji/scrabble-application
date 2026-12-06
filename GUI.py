"""PyQt6 main window that draws the board as a grid of buttons."""

from pathlib import Path

from PyQt6 import QtGui, QtWidgets
from PyQt6.QtPrintSupport import QPrintDialog, QPrintPreviewDialog

from functions import BOARD

# ----------------------------#
# GUI interface               #
# ----------------------------#

ICONS = Path(__file__).resolve().parent / "icons"


def icon(name):
    """Load an icon from the icons folder next to this file."""
    return QtGui.QIcon(str(ICONS / name))


class Main(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.filename = ""
        self.windows = []
        self.initUI()

    def initToolbar(self):
        self.newAction = QtGui.QAction(icon("new.png"), "New", self)
        self.newAction.setStatusTip("Create a new document from scratch.")
        self.newAction.setShortcut("Ctrl+N")
        self.newAction.triggered.connect(self.new)

        self.openAction = QtGui.QAction(icon("open.png"), "Open file", self)
        self.openAction.setStatusTip("Open existing document")
        self.openAction.setShortcut("Ctrl+O")
        self.openAction.triggered.connect(self.open)

        self.saveAction = QtGui.QAction(icon("save.png"), "Save", self)
        self.saveAction.setStatusTip("Save document")
        self.saveAction.setShortcut("Ctrl+S")
        self.saveAction.triggered.connect(self.save)

        self.printAction = QtGui.QAction(icon("print.png"), "Print document", self)
        self.printAction.setStatusTip("Print document")
        self.printAction.setShortcut("Ctrl+P")
        self.printAction.triggered.connect(self._print)

        self.previewAction = QtGui.QAction(icon("preview.png"), "Page view", self)
        self.previewAction.setStatusTip("Preview page before printing")
        self.previewAction.setShortcut("Ctrl+Shift+P")
        self.previewAction.triggered.connect(self.preview)

        self.toolbar = self.addToolBar("Options")

        self.toolbar.addAction(self.newAction)
        self.toolbar.addAction(self.openAction)
        self.toolbar.addAction(self.saveAction)
        self.toolbar.addSeparator()

        self.toolbar.addAction(self.printAction)
        self.toolbar.addAction(self.previewAction)
        self.toolbar.addSeparator()

    def initMenubar(self):
        menubar = self.menuBar()
        file = menubar.addMenu("File")
        menubar.addMenu("Edit")
        menubar.addMenu("View")

        file.addAction(self.newAction)
        file.addAction(self.openAction)
        file.addAction(self.saveAction)
        file.addAction(self.printAction)
        file.addAction(self.previewAction)

    def initStatusbar(self):
        self.statusbar = self.statusBar()

    def initLayout(self):
        self.centralWidget = QtWidgets.QWidget()
        self.setCentralWidget(self.centralWidget)

        self.gridLayout = QtWidgets.QGridLayout()
        self.gridLayout.setSpacing(0)

        self.centralWidget.setLayout(self.gridLayout)

        # setup the board and the different styles
        self.setStyleSheet(
            """
            QLineEdit
            {
            background: green;
            color:green;
            font-size:20px;
            margin: 0;
            padding: 0;
            border-width: 5px;
            }
            """
        )

        # extract names and positions from global variable board
        # (by default scrabble board)
        board = [(name, (i, j)) for j, line in enumerate(BOARD) for i, name in enumerate(line)]

        for name, position in board:
            self.button = QtWidgets.QPushButton(name)
            self.button.clicked.connect(self.on_click(position))

            if name == "3":
                self.button.setStyleSheet("background-color: red;")

            elif name == "2":
                self.button.setStyleSheet("background-color: orange;")

            elif name == ";":
                self.button.setStyleSheet("background-color: darkblue;")

            elif name == ":":
                self.button.setStyleSheet("background-color: blue;")

            elif name == "*":
                self.button.setStyleSheet("background-color: yellow;")

            elif name == "|":
                self.button.setStyleSheet("background-color: brown;")

            # QGridLayout takes (row, column); position is (column, row)
            column, row = position
            self.gridLayout.addWidget(self.button, row, column)

    def on_click(self, position):
        """Return a click handler that shows the clicked square's (column, row)."""
        return lambda: self.statusBar().showMessage(f"Square {position}")

    def initUI(self):
        self.setWindowTitle("Scrabble")
        self.setWindowIcon(icon("icon.png"))

        self.initLayout()
        self.initToolbar()
        self.initMenubar()
        self.initStatusbar()

    def new(self):
        # Keep a reference so the new window is not garbage-collected at once
        spawn = Main()
        self.windows.append(spawn)
        spawn.show()

    def open(self):
        # Get filename and show only .scrabble files; Save then writes back to it
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Open File", ".", "(*.scrabble)")

        if filename:
            self.filename = filename

    def save(self):
        # Only open dialog if there is no filename yet
        if not self.filename:
            self.filename, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Save File")

        # Dialog cancelled
        if not self.filename:
            return

        # Append extension if not there yet
        if not self.filename.endswith(".scrabble"):
            self.filename += ".scrabble"

        # Store the board one row per line, as the repr of the row list
        try:
            with open(self.filename, "w", encoding="utf-8") as file:
                for line in BOARD:
                    file.write(f"{line}\n")
        except OSError as error:
            QtWidgets.QMessageBox.warning(self, "Save failed", str(error))

    def preview(self):
        # Open preview dialog and draw the board onto each page
        preview = QPrintPreviewDialog()
        preview.paintRequested.connect(self.render_board)
        preview.exec()

    def _print(self):
        # Open printing dialog
        dialog = QPrintDialog()

        if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            self.render_board(dialog.printer())

    def render_board(self, printer):
        """Paint the board widget onto a printer (or print preview) page."""
        painter = QtGui.QPainter(printer)
        self.centralWidget.render(painter)
        painter.end()
