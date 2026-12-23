# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""What the test suites share. Not a test itself.

Checks            the checks of one suite: each prints PASS or FAIL as it runs,
                  and finish() prints the SUMMARY line and sets the exit code
fresh_framework   a separate copy of the framework module, with its own globals
                  and ledger, as a second instance of SIRISYS would have
FakeModel         a local stand-in for an Ollama model
ROOT              the repository the suites test
scratch, quiet, environment, raises, read_jsonl   small helpers
"""

import atexit
import contextlib
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Generator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import ModuleType, TracebackType
from typing import Any, final

ROOT = Path(__file__).resolve().parents[1]  # the repository: the framework and its tools
sys.path.insert(0, str(ROOT))
from sirisys_loader import find_framework, quiet

__all__ = [
    "FRAMEWORK",
    "ROOT",
    "Checks",
    "FakeModel",
    "environment",
    "fresh_framework",
    "quiet",
    "raises",
    "read_jsonl",
    "scratch",
]

FRAMEWORK = find_framework(ROOT)[1]  # the newest, or the one SIRISYS_FRAMEWORK pins


class Checks:
    """The checks of one suite, in the order they run."""

    def __init__(self) -> None:
        """Start with no check run."""
        self.results: list[tuple[str, bool, str]] = []

    def section(self, title: str) -> None:
        """Print the title of the checks that follow."""
        print(f"\n== {title}")

    def __call__(self, name: str, ok: object, detail: object = "") -> bool:
        """Record and print one check: PASS if `ok` is truthy, with `detail` (if any) beside it.

        Returns:
            Whether it passed.
        """
        passed = bool(ok)
        detail = str(detail) if detail else ""
        self.results.append((name, passed, detail))
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
        return passed

    def finish(self) -> None:
        """Print the SUMMARY line, then what failed, if anything; exit with 0 only if all passed."""
        failed = [(name, detail) for name, ok, detail in self.results if not ok]
        print(f"\nSUMMARY: {len(self.results) - len(failed)}/{len(self.results)} passed")
        for name, detail in failed:
            print(f"  FAIL: {name}" + (f" — {detail}" if detail else ""))
        sys.exit(1 if failed else 0)


def fresh_framework(**overrides: object) -> ModuleType:
    """Load a separate copy of the framework module: its own globals and ledger.

    Two copies can live side by side. `overrides` set module constants after loading.

    Returns:
        The copy.

    Raises:
        ImportError: the framework file cannot be loaded as a module.
    """
    spec = importlib.util.spec_from_file_location(f"sirisys_copy_{time.time_ns()}", FRAMEWORK)
    if spec is None or spec.loader is None:
        msg = f"{FRAMEWORK.name} cannot be loaded as a Python module"
        raise ImportError(msg)
    module = importlib.util.module_from_spec(spec)
    with quiet():
        spec.loader.exec_module(module)
    for name, value in overrides.items():
        setattr(module, name, value)
    return module


def scratch() -> Path:
    """Return a new temporary folder, removed when the suite ends."""
    folder = Path(tempfile.mkdtemp(prefix="sirisys_test_"))
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    return folder


@contextlib.contextmanager
def environment(**values: str) -> Generator[None, None, None]:
    """Set environment variables for the duration of a block, then put back what was there."""
    saved = {k: os.environ.get(k) for k in values}
    os.environ.update(values)
    try:
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def raises(action: Callable[[], object], error: type[BaseException] = Exception, text: str = "") -> bool:
    """Return True if action() raises `error` with `text` in its message."""
    try:
        action()
    except error as ex:
        return text in str(ex)
    return False


def read_jsonl(path: str | Path) -> list[Any]:
    """Return every line of a JSON-lines file, read back."""
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


@final
class FakeModel:
    """A local stand-in for Ollama: GET /api/tags lists one model, POST /api/chat answers.

    mode "alike"    the answer depends only on the request and its seed: a model
                    with no randomness of its own
         "counter"  "Name <n>", n counting every call: a model whose answers carry state
         "empty"    after `after` answers as "counter", empty answers
         "error"    after `after` answers as "counter", HTTP 500
    Every request body is kept in `requests`. Use it in a `with` block, or close().
    """

    MODEL = "fake-model:latest"

    def __init__(self, mode: str = "alike", after: int = 0) -> None:
        """Start serving on a free port of this machine, in a thread of its own."""
        self._lock = threading.Lock()
        self.reset(mode, after)
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: object) -> None:  # noqa: A002 — the name it overrides
                pass

            def _send(self, obj: object, code: int = 200) -> None:
                body = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self) -> None:
                self._send({"models": [{"name": FakeModel.MODEL}]})

            def do_POST(self) -> None:
                request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                answer = fake.answer(request)
                if answer is None:
                    self._send({"error": "model crashed"}, 500)
                else:
                    self._send({"message": {"role": "assistant", "content": answer}})

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self._server.server_port}"

    def reset(self, mode: str, after: int = 0) -> None:
        """Take a new behaviour, with the call count and the recorded requests cleared."""
        with self._lock:
            self.mode, self.after, self.calls = mode, after, 0
            self.requests: list[dict[str, Any]] = []

    def answer(self, request: dict[str, Any]) -> str | None:
        """Return the answer to one chat request (None: fail with HTTP 500)."""
        with self._lock:
            self.calls += 1
            n = self.calls
            self.requests.append(request)
        if self.mode == "alike":
            key = f"{request['messages'][-1]['content']}::{request.get('options', {}).get('seed')}"
            return "Name " + hashlib.sha256(key.encode()).hexdigest()[:8]
        if n > self.after and self.mode == "error":
            return None
        if n > self.after and self.mode == "empty":
            return ""
        return f"Name {n}"

    @property
    def seeds(self) -> list[Any]:
        """The seed each request carried, in order."""
        return [r.get("options", {}).get("seed") for r in self.requests]

    def close(self) -> None:
        """Stop serving and free the port."""
        self._server.shutdown()
        self._server.server_close()

    def __enter__(self) -> "FakeModel":
        """Return the fake, serving."""
        return self

    def __exit__(
        self, kind: type[BaseException] | None, value: BaseException | None, tb: TracebackType | None
    ) -> None:
        """Close it at the end of the block."""
        self.close()
