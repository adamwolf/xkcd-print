# xkcd-print

# Usage

xkcd-print is a Python script.  If you already have a favorite way to run Python scripts, you can use that.  Otherwise, I recommend [uv](https://pypi.org/project/uv/).

If you have `uv` installed, you can `uv run xkcd-print.py`.  `uv` sees the embedded PEP 723 metadata, installs the script's dependencies into a temporary virtual environment, and runs the script there.

# Building binaries

I wanted to build a binary, so I could use this on systems without Python.

I created a pyproject.toml that looked like this:

```
[project]
name = "xkcd-print"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
  'requests'
]
```

Then I ran `pyinstaller`.

```
uv run --with pyinstaller pyinstaller --onefile xkcd-print.py
```
