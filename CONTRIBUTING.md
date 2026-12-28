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

`freecad/eksen/` is an ordinary FreeCAD add-on. It changes nothing in FreeCAD itself; everything is done through its Python interface.

## Before you send a change

```bash
python3 tests/check_texts.py && python3 tests/check_names.py && python3 tests/check_languages.py && python3 tests/check_install.py
tests/run.sh              # everything, in a hidden FreeCAD (Linux with kwin_wayland); tests/run.sh view for one
tests/run.sh --light
```

Every pull request is tested on Ubuntu as well. A new button needs its text in `en.json` and, where it does something, a test.

The web page is built with `python3 site/build.py out`; the pictures come from `tools/pictures.sh`.

## What you send

What you send stays yours, and your name stays with it. By sending it you let it be published under the
[licence](LICENSE) of this project, and you let the owner of the project publish it under another licence as well. That way
one answer is enough when somebody asks about the licence, and nobody has to be looked for years later. Eksen stays free for
everyone.
