<a href=https://github.com/C0m3b4ck/PythonPoPolsku/blob/main/README.md>README po polsku</a>
<br>![GitHub All Releases](https://img.shields.io/github/downloads/C0m3b4ck/PythonPoPolsku/total)
# PythonPoPolsku
CPython with full support of Polish-language syntax - does not require importing any external libraries, since Polish support is built into Python itself.

# ⚠️ Important: incompatible with the Python ecosystem

This is an experimental language fork, not a drop-in CPython replacement.
Built-in functions, types, exceptions and messages have Polish names
(`wyświetl`, `długość`, `tekst`, `BłądWartości`, …), so the English names
(`print`, `len`, `list`, `ValueError`, …) no longer exist. Therefore:

* **PyPI packages will not work** — the code inside them uses English builtins,
  which this interpreter rejects;
* **most existing English code will not run**;
* the project is for learning and experimenting with the language, not for
  production work that depends on PyPI packages.

# Supported operating systems
Supports the same operating systems as normal Python:
* Android
* Microsoft Windows (the older the version of PythonPoPolsku, the older the version of Windows supported)
* iOS
* macOS
* Dystrybucje Linuxa (including Ubuntu)
# Bugs
Currently none.
# To-do:
* ~~translate Python syntax to Polish~~ — done: keywords, builtins, types, constants and exceptions have Polish names
* translate the standard library — error messages and templates: waves 1–25/25b done in `Lib/`; C-level messages and the remaining message waves pending; keywords inside `Lib/` bodies done (faza 3: 670 files, 135 119 replacements, keyword checker = 0)
* running test of the new translated version — in progress: syntax, scenario and audit tests are all green (`narzedzia/`, 268 assertions); the full CPython suite is not a meaningful check here because `Lib/test` stays English while the interpreter has Polish-only builtins
* automating the translation process in order to support past and future versions
# Author
Started by C0m3b4ck on December 11th, 2026. Inspired by <a href=https://www.youtube.com/@krzysiekcode>KrzysiekCode</a>

