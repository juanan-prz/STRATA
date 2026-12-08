# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""sirisys_loader.py — finds and loads the newest SIRISYS framework in a folder.

A program asks for "the framework" instead of a specific file. The loader
looks in its own folder for files named

    Sirisys_Framework_v<MAJOR>_<MINOR>.py

and loads the highest version it finds. The strict naming convention is kept:
it is exactly what makes the newest version identifiable.

    v13_17 beats v13_9 (compared as numbers, not text); names that do not
    match exactly (e.g. Sirisys_Framework_v13_17_backup.py) are ignored

To pin an exact file (to reproduce an experiment, or to keep a long-lived
instance on the framework it was born with), set the environment variable:

    export SIRISYS_FRAMEWORK="Sirisys_Framework_v13_17.py"

Usage, from any program in the same folder:

    from sirisys_loader import load_framework, quiet
    S = load_framework()
    print(S.__sirisys_file__, S.__sirisys_version__)
    with quiet():                     # the framework's own printing, discarded
        ...

The cycle (new_session, run_cycle) and continuity (resume_session,
save_session_atomic) live in the framework itself, so every program runs the
same loop by construction. This file only finds and loads the framework, and
silences it for the programs that measure it.
"""

import contextlib
import importlib.util
import io
import os
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import NamedTuple

PATTERN = re.compile(r"^Sirisys_Framework_v(\d+)_(\d+)\.py$")
MODULE_NAME = "sirisys_framework"  # the name the loaded framework takes in sys.modules

Version = tuple[int, int]


class FrameworkFile(NamedTuple):
    """Which framework file a loaded module came from."""

    file: str  # its name
    path: Path  # where it is
    version: str  # the version it states (before v13.6, the one its name gives)


class _Discard(io.TextIOBase):
    """A text stream that keeps nothing."""

    def write(self, s: str) -> int:
        """Discard `s`, as if written.

        Returns:
            The length of `s`, as a stream that wrote it would.
        """
        return len(s)


def quiet() -> contextlib.redirect_stdout[io.TextIOBase]:
    """Discard the framework's own printing.

    Discarded, not buffered: memory and the cost of a cycle then measure the
    field alone.

    Returns:
        A context manager that sends standard output nowhere while it lasts.
    """
    return contextlib.redirect_stdout(_Discard())


def _version(name: str) -> Version | None:
    """Return the (major, minor) version a framework file's name gives, or None if it does not match."""
    m = PATTERN.match(name)
    return (int(m.group(1)), int(m.group(2))) if m else None


def find_framework(folder: str | Path | None = None) -> tuple[Version, Path]:
    """Find the newest framework file in `folder` (by default, this file's own), or the pinned one.

    Returns:
        (version, path): the version as (major, minor), compared as numbers,
        and the file. A pinned file whose name does not follow the convention
        is version (0, 0).

    Raises:
        FileNotFoundError: SIRISYS_FRAMEWORK names a file that is not there, or
            the folder holds no framework file.
    """
    folder = Path(folder) if folder else Path(__file__).resolve().parent

    pinned = os.environ.get("SIRISYS_FRAMEWORK")
    if pinned:
        p = Path(pinned)
        p = p if p.is_absolute() else folder / p
        if not p.exists():
            msg = f"SIRISYS_FRAMEWORK points to {p.name}, which is not in {folder}"
            raise FileNotFoundError(msg)
        return _version(p.name) or (0, 0), p

    found = sorted((v, p) for p in folder.iterdir() if (v := _version(p.name)))
    if not found:
        msg = (
            f"No file named Sirisys_Framework_vX_Y.py found in {folder}.\n"
            "Put the framework file in the same folder as this program."
        )
        raise FileNotFoundError(msg)
    return found[-1]


def load_framework(folder: str | Path | None = None, silent: bool = True) -> ModuleType:
    """Load the newest framework (or the pinned one) as a module.

    The module is registered in sys.modules as MODULE_NAME, and records which
    file it came from: __sirisys_file__, __sirisys_path__ and __sirisys_version__.
    Without a framework file, find_framework's FileNotFoundError reaches the caller.

    Returns:
        The framework module.

    Raises:
        ImportError: the file cannot be loaded as a module.
    """
    version, path = find_framework(folder)
    spec = importlib.util.spec_from_file_location(MODULE_NAME, path)
    if spec is None or spec.loader is None:
        msg = f"{path.name} cannot be loaded as a Python module"
        raise ImportError(msg)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[MODULE_NAME] = mod
    try:
        with quiet() if silent else contextlib.nullcontext():
            spec.loader.exec_module(mod)
    except BaseException:
        del sys.modules[MODULE_NAME]  # never leave a half-loaded framework behind
        raise
    vars(mod).update(
        __sirisys_file__=path.name,
        __sirisys_path__=str(path),
        # the version the file states (v13.6 on); before it, the one its name gives
        __sirisys_version__=getattr(mod, "__version__", f"{version[0]}.{version[1]}"),
    )
    return mod


def framework_file(framework: ModuleType) -> FrameworkFile:
    """Return which file `framework`, a module load_framework returned, came from."""
    return FrameworkFile(
        str(framework.__sirisys_file__), Path(framework.__sirisys_path__), str(framework.__sirisys_version__)
    )


if __name__ == "__main__":
    v, p = find_framework()
    print(f"newest framework: {p.name}  (version {v[0]}.{v[1]})")
