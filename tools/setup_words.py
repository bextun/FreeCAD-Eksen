"""Writes words.h for the Windows setup and starter: their texts in every language of the program, from install/windows/words.json.
setup_words.py > words.h      (English and Turkish stand in the source itself: t(L"Install", L"Kur"))"""
import json
import os
import re

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "install", "windows")
# the language as Windows numbers it, and a font that has its letters where Inter has not
WINDOWS = {"de": ("LANG_GERMAN", ""), "fr": ("LANG_FRENCH", ""), "es": ("LANG_SPANISH", ""), "pt-BR": ("LANG_PORTUGUESE", ""), "it": ("LANG_ITALIAN", ""), "pl": ("LANG_POLISH", ""),
           "ru": ("LANG_RUSSIAN", ""), "zh-CN": ("LANG_CHINESE", "Microsoft YaHei UI"), "ja": ("LANG_JAPANESE", "Yu Gothic UI")}
CALL = re.compile(r'\b(?:t|fail|stop)\((?:[^"()]*,\s*)?L"((?:[^"\\]|\\.)*)",\s*L"((?:[^"\\]|\\.)*)"')
HOLE = re.compile(r"%(?:ls|\.0f|%)")


def wanted():
    out = {}
    for name in ("setup.cpp", "launcher.c"):
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            out.update(CALL.findall(f.read()))
    return out


def words():
    with open(os.path.join(HERE, "words.json"), encoding="utf-8") as f:
        return json.load(f)


def faults():
    """What is missing or would not fit, for the check of the texts."""
    need, have = wanted(), words()
    out = [f"{l}: not in words.json" for l in WINDOWS if l not in have]
    for l, table in have.items():
        out += [f"{l}: {e!r} is missing" for e in need if not table.get(e)] + [f"{l}: {e!r} is not used" for e in table if e not in need]
        out += [f"{l}: {e!r} and {x!r} have other places for numbers" for e, x in table.items() if HOLE.findall(e) != HOLE.findall(x)]
    return out + [f"tr: {e!r}" for e, x in need.items() if HOLE.findall(e) != HOLE.findall(x)]


def header():
    c = lambda s: 'L"' + s.replace('"', '\\"') + '"'
    have, need = words(), wanted()
    rows = "".join("    {" + ", ".join([c(e)] + [c(have[l][e]) for l in WINDOWS]) + "},\n" for e in need)
    return (f"/* made by tools/setup_words.py */\nstatic const int LANGUAGES[] = {{{', '.join(n for n, _ in WINDOWS.values())}}};\n"
            f"static const wchar_t *const CODES[] = {{{', '.join(map(c, WINDOWS))}}};\n"
            f"static const wchar_t *const FAMILIES[] = {{{', '.join(c(f) if f else 'NULL' for _, f in WINDOWS.values())}}};\n"
            f"static const wchar_t *const WORDS[][{len(WINDOWS) + 1}] = {{\n{rows}}};\n")


if __name__ == "__main__":
    if wrong := faults():
        raise SystemExit("\n".join(wrong))
    print(header(), end="")
