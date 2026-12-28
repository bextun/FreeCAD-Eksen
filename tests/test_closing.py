"""Designs come and go while large pages are opened and closed. A Python side of a closed 3D view that is still known to PySide would break the
memory here, and the program would go down within a few rounds."""
from kit import *


def job():
    from freecad.eksen import settings
    from freecad.eksen.shell import shell
    for n in range(24):
        for _ in range(4):
            d = App.newDocument(); yield 60
            check("the hands find the view", shell.hands.gl is not None) if n == 0 else None
            App.closeDocument(d.Name); yield 20
        if n % 4 == 0:
            s = settings.Settings(shell.box); s.open("look"); yield 80
            click(s.cross); yield 60
            continue
        s = QtWidgets.QWidget(shell.box)
        rows = QtWidgets.QVBoxLayout(s)
        for _ in range(120):
            w = QtWidgets.QWidget()
            line, text = QtWidgets.QHBoxLayout(w), QtWidgets.QVBoxLayout()
            text.addWidget(QtWidgets.QLabel("a"))
            line.addLayout(text)
            line.addWidget(QtWidgets.QPushButton("b"))
            rows.addWidget(w)
        s.show(); yield 60
        s.hide(); s.deleteLater(); yield 60
    check("still there after 96 designs", True)


test(job)
