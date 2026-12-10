#!/usr/bin/env python3
"""Portable, timeout-enforced local test runner for user-owned DSA solutions.

Run ONLY on user-provided local workspace files when the learner explicitly
asks to verify or stress-test their code. Never run untrusted snippets copied
from external problem statements without inspecting them first.
"""

from __future__ import annotations

import argparse
import math
import shlex
import subprocess
import sys
import time
from pathlib import Path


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


def run_once(cmd: list[str], stdin_path: Path | None, timeout_s: float) -> tuple[str, str, str, float]:
    stdin_handle = None
    t0 = time.perf_counter()
    try:
        stdin_handle = stdin_path.open("rb") if stdin_path else None
        proc = subprocess.run(
            cmd,
            stdin=stdin_handle,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
            shell=False,
        )
        elapsed = time.perf_counter() - t0
    except subprocess.TimeoutExpired:
        elapsed = time.perf_counter() - t0
        return "TLE", "", "", elapsed
    except (OSError, ValueError) as exc:
        return "EXEC_ERROR", "", str(exc), 0.0
    finally:
        if stdin_handle is not None:
            stdin_handle.close()

    if proc.returncode != 0:
        return "RE", proc.stdout, proc.stderr[-800:], elapsed
    return "OK", proc.stdout, proc.stderr, elapsed


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Run a local DSA solution with timeout and optional expected-output diff.")
    parser.add_argument("--cmd", required=True, help="Command to execute, e.g. 'python sol.py' or './sol'")
    parser.add_argument("--input", type=Path, help="Optional path to stdin file")
    parser.add_argument("--expected", type=Path, help="Optional path to expected stdout file")
    parser.add_argument("--timeout", type=float, default=6.0, help="Timeout in seconds (default: 6.0)")
    args = parser.parse_args(argv)

    if not math.isfinite(args.timeout) or args.timeout <= 0:
        print(f"ERROR: --timeout must be a positive finite number, got {args.timeout}", file=sys.stderr)
        return 2
    if args.input and not args.input.is_file():
        print(f"ERROR: input file not found or not a regular file: {args.input}", file=sys.stderr)
        return 2
    if args.expected and not args.expected.is_file():
        print(f"ERROR: expected file not found or not a regular file: {args.expected}", file=sys.stderr)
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
