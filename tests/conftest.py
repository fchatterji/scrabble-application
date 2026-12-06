import os

# Let the GUI tests build windows without a display (CI, headless shells).
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
