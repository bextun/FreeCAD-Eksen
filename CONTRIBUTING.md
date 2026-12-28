# Taking part

The best help is telling us what is in your way. Nobody has to write code for that.

**An idea or a fault?** Open an [issue](https://github.com/bextun/FreeCAD-Eksen/issues). For a question or a picture of what you made there are the [discussions](https://github.com/bextun/FreeCAD-Eksen/discussions). Say what you wanted to do, what happened instead, and add a picture if you can. The report of the program (menu, *Report*) helps as well.

**A better word in your language?** The texts are in `freecad/eksen/data/`: `en.json`, and one file for every other language in `languages/`. The key is the Turkish original.

## Running it from the source

You need FreeCAD 26.3. This makes a profile of its own and leaves yours alone:

```bash
EKSEN_FREECAD=/path/to/freecad install/linux.sh      # or install/mac.sh
```

For Windows, `install/windows/build.sh` makes the setup on Linux.

`freecad/eksen/` is an ordinary FreeCAD add-on. It changes nothing in FreeCAD itself; everything is done through its Python interface. In somebody's own FreeCAD `freecad/eksen/guest.py` keeps the settings of both sides apart.

## Before you send a change

```bash
python3 tests/check_texts.py && python3 tests/check_names.py && python3 tests/check_languages.py && python3 tests/check_install.py
tests/run.sh              # everything, in a hidden FreeCAD (Linux with kwin_wayland); tests/run.sh view for one
tests/run.sh --light
tools/screen.sh 600 python3 tests/guest.py /path/to/freecad out      # as an add-on in somebody's own FreeCAD: every setting has to be as it was
```

Each hidden FreeCAD takes about a gigabyte of memory; `JOBS=2 tests/run.sh` runs two at a time instead of four.

Every pull request is tested on Windows, macOS and Ubuntu as well. A new button needs its text in `en.json` and, where it does something, a test.

The web page is built with `python3 site/build.py out`; the pictures come from `tools/pictures.sh`.

## Branches and releases

Work goes to `dev`. `main` is what people have: the Addon Manager takes the add-on from there, so it moves only with a release.

1. The version stands in `freecad/eksen/__init__.py` and `package.xml`, the news in `freecad/eksen/data/news.json`.
2. When the tests of `dev` have passed: `tests/guest.py … manager` installs the add-on from `dev` with the real Addon Manager.
3. A tag `vX.Y.Z` on `dev` builds the installers, tests them and publishes the release.
4. After that `git push origin dev:main`. This also publishes the web page.

## What you send

What you send stays yours, and your name stays with it. By sending it you let it be published under the
[licence](LICENSE) of this project, and you let the owner of the project publish it under another licence as well. That way
one answer is enough when somebody asks about the licence, and nobody has to be looked for years later. Eksen stays free for
everyone.
