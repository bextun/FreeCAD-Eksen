"""What FreeCAD says goes into its report, which nobody has open, and into a black box over the window, which is turned off here.
What went wrong right after a command is said in our own place, once; an open card says for itself what is missing."""
import re
import time

from PySide6 import QtWidgets

from .core import Later, guard, params, tr

AFTER = 3.0     # seconds: later errors do not answer what was just done
FRONT = re.compile(r"^(\d\d:\d\d:\d\d\s+)?(<[^>]*>\s*)?([\w./\\-]+\.(cpp|py|h)\(\d+\):\s*)?")
SILENT = ("FreeCAD Eksen,", "Traceback", "  File ", "OCCT", "skip edge", "skip face", "libpyside", "DEBUG")


class Voice:
    def __init__(self, shell):
        self.shell, self.asked, self.seen, self.said = shell, 0.0, 0, ""
        self.report = shell.mw.findChild(QtWidgets.QTextEdit, "Report view")
        self.read = Later(self._read, 60, shell)
        if self.report is not None:
            self.seen = self.report.document().blockCount()
            self.report.document().contentsChanged.connect(self.read)

    def expect(self):
        """A command was started: what FreeCAD complains about now is an answer to it."""
        self.asked, self.said = time.monotonic(), ""

    def _read(self):
        doc = self.report.document()
        n, start = doc.blockCount(), max(0, min(self.seen, doc.blockCount()) - 1)
        self.seen = n
        if time.monotonic() - self.asked > AFTER or self.shell.card.dialog is not None:
            return
        block = doc.findBlockByNumber(start)
        while block.isValid():
            if not self.said and self._red(block):
                self.tell(block.text())
            block = block.next()

    @staticmethod
    def _red(block):
        """FreeCAD tells an error from other lines by its colour only."""
        f = block.layout().formats()
        return bool(f) and f[0].format.foreground().color().rgb() & 0xFFFFFF == params("OutputWindow").GetUnsigned("colorError", 0xFF0000FF) >> 8

    @guard
    def tell(self, line):
        text = FRONT.sub("", line).strip()
        text = re.sub(r"^[\w]+#[\w]+:\s*", "", text)      # the inner name of a document and an object
        if len(text) < 4 or any(s in line for s in SILENT):
            return
        self.said = text
        from .sheets import dock
        self.shell.say(tr("Olmadı: {}").format(text if len(text) < 110 else text[:108] + "…"), "uyari", action=tr("Ayrıntı"), run=lambda: dock("Report view"), ms=7000)
