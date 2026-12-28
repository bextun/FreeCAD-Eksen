"""What a hand does with the mouse, as one word that can be kept in a table and in a file.

    M  L  R  X1 … X24     a button that is held while the mouse moves; X is every other button, wherever a mouse has it
    M+L                   two of them together
    Shift+M  [X]+M        with a key held down; keys that are no Shift, Ctrl or Alt stand in brackets
    X1!  Shift+M!         a click
    Shift+W  X1+W         the wheel, turned while something is held
    [F13]  Ctrl+[F13]     a key alone: only on the page where one shows it, it becomes the shortcut of a command"""
import functools
import re

from PySide6.QtCore import Qt

B, M = Qt.MouseButton, Qt.KeyboardModifier
HELD = ((M.ControlModifier, "Ctrl"), (M.AltModifier, "Alt"), (M.ShiftModifier, "Shift"))
BUTTONS = ((B.MiddleButton, "M"), (B.LeftButton, "L"), (B.RightButton, "R"), (B.BackButton, "X1"), (B.ForwardButton, "X2"),
           *((getattr(B, f"ExtraButton{i}"), f"X{i}") for i in range(3, 25)))
MODS, NAMES = tuple(n for _, n in HELD), tuple(n for _, n in BUTTONS)
DRAG, CLICK, WHEEL, MOVE = "drag", "click", "wheel", "move"

# what the view can do; everything else is the name of a command
WAYS = {DRAG: ("orbit", "pan", "zoom", "roll", "step"), MOVE: ("orbit", "pan", "zoom", "roll", "step"), WHEEL: ("updown", "sideways", "spin", "roll", "zoom")}
_part = re.compile(r"\[(.[^\]]*)\]|([^+\[\]]+)")


def name(buttons, mods, key="", kind=DRAG):
    return word([n for m, n in HELD if mods & m], key, [n for b, n in BUTTONS if buttons & b], kind)


def word(mods, key, buttons, kind):
    """The same from the names of the parts, in whatever order they come."""
    parts = [n for n in MODS if n in mods] + ([f"[{key}]"] if key else []) + [n for n in NAMES if n in buttons] + (["W"] if kind == WHEEL else [])
    return "+".join(parts) + ("!" if kind == CLICK else "")


@functools.lru_cache(256)
def split(way):
    """(held keys, key of the keyboard or "", buttons, kind)"""
    kind = CLICK if way.endswith("!") else DRAG
    found = [(m[1], m[2]) for m in _part.finditer(way.removesuffix("!"))]
    mods, buttons = tuple(p for _, p in found if p in MODS), tuple(p for _, p in found if p in NAMES)
    if any(p == "W" for _, p in found):
        kind = WHEEL
    elif not buttons:
        kind = MOVE
    return mods, next((k for k, _ in found if k), ""), buttons, kind


def alone(way):
    """The shortcut that a key without the mouse stands for ("Ctrl+F13"), or ""."""
    mods, key, buttons, kind = split(way)
    return "+".join((*mods, key)) if kind == MOVE and key else ""


def well_written(way):
    """Is this a word of ours, and in the order in which we look it up?"""
    mods, key, buttons, kind = split(way)
    return bool(way) and word(mods, key, buttons, kind) == way


def always(way):
    """What nobody can take away, so that nobody locks himself out: the click that selects, the one that opens the ring, and the wheel."""
    mods, key, buttons, kind = split(way)
    if kind == WHEEL:
        return not (mods or key or buttons)
    return kind == CLICK and not key and (buttons == ("L",) and "Alt" not in mods or buttons == ("R",) and not mods)


def fits(way, what, commands):
    """May this stand in the table? It can come from a file that somebody else has written."""
    if not (isinstance(way, str) and isinstance(what, str) and well_written(way)) or always(way):
        return False
    _, key, buttons, kind = split(way)
    if kind == CLICK:
        return len(buttons) == 1 and (what in commands or what == "none")
    if kind == WHEEL and set(buttons) & {"L", "R"} or kind == MOVE and key:
        return False
    return what == "none" or what in WAYS[kind] or way == "L" and what == "box" or way == "R" and what == "ring"
