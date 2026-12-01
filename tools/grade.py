"""Run the shared public cases against a local learner submission."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "tests" / "samples.json"
RUN = """
import runpy
import socket
import sys
from pathlib import Path

def offline(*args, **kwargs):
    raise ConnectionError("Network is disabled during public grading")

socket_pair = socket.socketpair
socket_methods = {name: getattr(socket.socket, name) for name in ("connect", "connect_ex", "bind")}

def event_loop_pair(*args, **kwargs):
    # Windows builds socketpair on an ephemeral loopback port.
    for name, method in socket_methods.items():
        setattr(socket.socket, name, method)
    try:
        return socket_pair(*args, **kwargs)
    finally:
        for name in socket_methods:
            setattr(socket.socket, name, offline)

socket.socket.connect = offline
socket.socket.connect_ex = offline
socket.socket.bind = offline
socket.socketpair = event_loop_pair
mode, target, data_path, *args = sys.argv[1:]
sys.argv = [target, *args]
if mode == "module":
    runpy.run_module(target, run_name="__main__", alter_sys=True)
elif mode == "script":
    runpy.run_path(target, run_name="__main__")
else:
    data = Path(data_path)
    exec(compile(target, "<public probe>", "exec"))
"""


def read_json(text):
    def invalid(value):
        raise ValueError(f"Non-finite JSON number: {value}")

    return json.loads(text, parse_constant=invalid)


def same_json(expected, actual):
    if isinstance(expected, bool) or isinstance(actual, bool):
        return expected is actual
    if isinstance(expected, dict) and isinstance(actual, dict):
        return expected.keys() == actual.keys() and all(
            same_json(value, actual[key]) for key, value in expected.items()
        )
    if isinstance(expected, list) and isinstance(actual, list):
        return len(expected) == len(actual) and all(
            same_json(one, two) for one, two in zip(expected, actual)
        )
    return expected == actual


def path_in(workdir, relative):
    path = (workdir / relative).resolve()
    if not path.is_relative_to(workdir.resolve()):
        raise ValueError(f"Public fixture path leaves work directory: {relative}")
    return path


def check_samples(cases):
    ids = [f"Q{number:02d}" for number in range(1, 61)]
    if sorted(cases) != ids:
        raise ValueError("Expected Q01 through Q60")
    for question, variants in cases.items():
        if len(variants) < 2:
            raise ValueError(f"{question} needs at least two public cases")
        names = set()
        for case in variants:
            name = case["name"]
            steps = case["steps"]
            if name in names or not any(step["kind"] in {"script", "module", "probe"} for step in steps):
                raise ValueError(f"{question}: duplicate or empty case {name}")
            names.add(name)
            for step in steps:
                kind = step["kind"]
                if kind in {"write", "file"}:
                    path_in(ROOT, step["path"])
                    if kind == "write":
                        step["text"].encode("utf-8")
                elif kind == "probe":
                    compile(step["target"], f"{question}/{name}", "exec")
                elif kind not in {"script", "module"}:
                    raise ValueError(f"{question}/{name}: unknown step {kind}")
                if "stdout" in step and "json" in step:
                    raise ValueError(f"{question}/{name}: competing stdout expectations")


def check_result(step, result):
    if result.returncode != step.get("code", 0):
        return f"exit {result.returncode}, expected {step.get('code', 0)}; stderr {result.stderr!r}"
    actual = result.stdout.replace("\r\n", "\n")
    if "json" in step:
        if actual.count("\n") != 1 or not actual.endswith("\n"):
            return f"expected one JSON line, got {actual!r}"
        try:
            matched = same_json(step["json"], read_json(actual))
        except ValueError:
            matched = False
        if not matched:
            return f"stdout {actual!r}, expected JSON {step['json']!r}"
    elif actual != step.get("stdout", ""):
        return f"stdout {actual!r}, expected {step.get('stdout', '')!r}"
    if result.stderr.replace("\r\n", "\n") != step.get("stderr", ""):
        return f"stderr {result.stderr!r}, expected {step.get('stderr', '')!r}"
    return None


def run_step(step, workdir, submission, timeout):
    kind = step["kind"]
    if kind in {"write", "file"}:
        path = path_in(workdir, step["path"])
        if kind == "write":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(step["text"], encoding="utf-8", newline="\n")
            return None
        if step.get("missing", False):
            return f"expected {step['path']} to be absent" if path.exists() else None
        if not path.is_file() or path.read_bytes() != step["text"].encode("utf-8"):
            return f"unexpected file content: {step['path']}"
        return None

    data = ROOT / "datasets"
    target = step["target"]
    if kind == "script":
        target = str(path_in(submission, target))
    args = [arg.replace("{data}", str(data)) for arg in step.get("args", [])]
    env = os.environ.copy()
    for key in ("DEEPSEEK_API_KEY", "DASHSCOPE_API_KEY", "DASHSCOPE_BASE_URL", "PYTHONOPTIMIZE"):
        env.pop(key, None)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = os.pathsep.join((str(submission), str(ROOT / "tools")))
    try:
        result = subprocess.run(
            [sys.executable, "-c", RUN, kind, target, str(data), *args],
            cwd=workdir,
            env=env,
            input=step.get("stdin", ""),
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return f"exceeded {timeout:g} seconds"
    return check_result(step, result)


def run_case(case, submission, timeout):
    with tempfile.TemporaryDirectory(prefix="ai-noob-") as folder:
        workdir = Path(folder)
        for index, step in enumerate(case["steps"], start=1):
            failure = run_step(step, workdir, submission, timeout)
            if failure:
                return f"step {index}: {failure}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", type=str.upper)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="submission directory")
    parser.add_argument("--timeout", type=int, default=10, help="seconds per test step")
    parser.add_argument("--check", action="store_true", help="validate all public case definitions")
    args = parser.parse_args()
    cases = read_json(SAMPLES.read_text(encoding="utf-8"))["cases"]
    check_samples(cases)
    if args.check:
        print(f"{len(cases)} questions, {sum(map(len, cases.values()))} public cases")
        return 0
    if args.question not in cases or args.timeout <= 0 or not args.root.is_dir():
        parser.error("specify Q01 through Q60, an existing directory, and a positive timeout")
    submission = args.root.resolve()
    passed = 0
    for case in cases[args.question]:
        error = run_case(case, submission, args.timeout)
        print(f"{'FAIL' if error else 'PASS'} {case['name']}" + (f" — {error}" if error else ""))
        passed += error is None
    total = len(cases[args.question])
    print(f"{args.question}: {passed}/{total}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
