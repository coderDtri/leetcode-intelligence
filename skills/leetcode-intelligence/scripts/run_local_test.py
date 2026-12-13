#!/usr/bin/env python3
"""Portable, timeout-enforced local test runner for user-owned DSA solutions.

Run ONLY on user-provided local workspace files when the learner explicitly
asks to verify or stress-test their code. Never run untrusted snippets copied
from external problem statements without inspecting them first.
"""

from __future__ import annotations

import argparse
import math
import os
import shlex
import signal
import subprocess
import sys
import time
from pathlib import Path

MAX_TIMEOUT_S = 30.0
MAX_EXPECTED_BYTES = 10 * 1024 * 1024
SAFE_ENV_KEYS = (
    "PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP",
    "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA",
    "LANG", "LC_ALL", "LC_CTYPE", "PYTHONIOENCODING",
)


def safe_env() -> dict[str, str]:
    env = {k: os.environ[k] for k in SAFE_ENV_KEYS if k in os.environ}
    env.setdefault("PYTHONIOENCODING", "utf-8")
    return env


def normalize_output(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.rstrip().splitlines())


def split_command(cmd: str) -> list[str]:
    """Split a CLI command cleanly across POSIX and Windows (preserving backslashes)."""
    if sys.platform != "win32":
        parts = shlex.split(cmd, posix=True)
    else:
        raw_parts = shlex.split(cmd, posix=False)
        parts = [
            tok[1:-1] if len(tok) >= 2 and tok[0] == tok[-1] and tok[0] in ('"', "'") else tok
            for tok in raw_parts
        ]
    if not parts:
        raise ValueError("Command string is empty")
    return parts


def _kill_process_tree(proc: subprocess.Popen[str]) -> None:
    try:
        if sys.platform == "win32":
            proc.kill()
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except OSError:
        proc.kill()


def run_once(cmd: list[str], stdin_path: Path | None, timeout_s: float) -> tuple[str, str, str, float]:
    stdin_handle = None
    proc: subprocess.Popen[str] | None = None
    t0 = time.perf_counter()
    try:
        stdin_handle = stdin_path.open("rb") if stdin_path else None
        popen_kw: dict[str, object] = {
            "stdin": stdin_handle,
            "stdout": subprocess.PIPE,
            "stderr": subprocess.PIPE,
            "text": True,
            "encoding": "utf-8",
            "errors": "replace",
            "shell": False,
            "env": safe_env(),
        }
        if sys.platform != "win32":
            popen_kw["start_new_session"] = True
        proc = subprocess.Popen(cmd, **popen_kw)  # noqa: S603
        stdout, stderr = proc.communicate(timeout=timeout_s)
        elapsed = time.perf_counter() - t0
    except subprocess.TimeoutExpired:
        elapsed = time.perf_counter() - t0
        if proc is not None:
            _kill_process_tree(proc)
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass
        return "TLE", "", "", elapsed
    except (OSError, ValueError) as exc:
        return "EXEC_ERROR", "", str(exc), 0.0
    finally:
        if stdin_handle is not None:
            stdin_handle.close()

    if proc.returncode != 0:
        return "RE", stdout, stderr[-800:], elapsed
    return "OK", stdout, stderr, elapsed


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Run a local DSA solution with timeout and optional expected-output diff.")
    parser.add_argument("--cmd", required=True, help="Command to execute, e.g. 'python sol.py' or './sol'")
    parser.add_argument("--input", type=Path, help="Optional path to stdin file")
    parser.add_argument("--expected", type=Path, help="Optional path to expected stdout file")
    parser.add_argument("--timeout", type=float, default=6.0, help=f"Timeout in seconds (default: 6.0, max: {MAX_TIMEOUT_S})")
    args = parser.parse_args(argv)

    if not math.isfinite(args.timeout) or args.timeout <= 0 or args.timeout > MAX_TIMEOUT_S:
        print(f"ERROR: --timeout must be in (0, {MAX_TIMEOUT_S}], got {args.timeout}", file=sys.stderr)
        return 2
    if args.input and (args.input.is_symlink() or not args.input.is_file()):
        print(f"ERROR: input file not found or not a regular file: {args.input}", file=sys.stderr)
        return 2
    if args.expected and (args.expected.is_symlink() or not args.expected.is_file()):
        print(f"ERROR: expected file not found or not a regular file: {args.expected}", file=sys.stderr)
        return 2
    if args.expected and args.expected.stat().st_size > MAX_EXPECTED_BYTES:
        print(f"ERROR: expected file exceeds {MAX_EXPECTED_BYTES} bytes limit", file=sys.stderr)
        return 2

    try:
        cmd_parts = split_command(args.cmd)
    except ValueError as exc:
        print(f"ERROR: invalid --cmd: {exc}", file=sys.stderr)
        return 2

    status, stdout, stderr, elapsed = run_once(cmd_parts, args.input, args.timeout)

    if status != "OK":
        print(f"STATUS: {status} ({elapsed:.3f}s)")
        if stderr:
            print(stderr.strip(), file=sys.stderr)
        return 1

    if args.expected:
        try:
            want_raw = args.expected.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"ERROR: could not read expected file: {exc}", file=sys.stderr)
            return 2
        got = normalize_output(stdout)
        want = normalize_output(want_raw)
        if got != want:
            print(f"STATUS: WA ({elapsed:.3f}s)")
            print("--- EXPECTED ---")
            print(want[:500])
            print("--- ACTUAL ---")
            print(got[:500])
            return 1
        print(f"STATUS: AC ({elapsed:.3f}s)")
        return 0

    print(f"STATUS: OK ({elapsed:.3f}s)")
    print(stdout.rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
