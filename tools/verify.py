#!/usr/bin/env python3
"""Run every example in the course with the real compiler.

    python3 tools/verify.py            compare with the recorded output
    python3 tools/verify.py --record   run everything and record the output

Each examples/manifest.txt line is: NAME MODE [expected-code] [args=a,b] [files=x,y] [of=NAME] [exit=N] [caps=.X,.Y]

    of=NAME runs the source of another example in a different way; exit=N is the
    status a run must end with; caps= limits the package to those services.

    run       builds, runs and exits 0          test      every test passes
    trap      stops while running with CODE     testfail  at least one test fails
    refuse    blood check refuses it with CODE  check     blood check accepts it
    lint      blood lint mentions CODE, or finds nothing if there is no CODE

The compiler must be exactly VERSION. Set BLOOD to use one that is not on PATH.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VERSION = "0.0.26"
ROOT = Path(__file__).resolve().parent.parent
BLOOD = os.environ.get("BLOOD") or shutil.which("blood") or str(Path.home() / ".blood/bin/blood")
PACKAGE = 'Package {\n    name: "hello"\n    version: "0.1.0"\n    entry: "hello.main"\n}\n'


def clean(text):
    """Drop what changes from run to run: stack addresses."""
    text = re.sub(r"backtrace:\n(?:  #.*\n?)+", "", text)
    return text.strip("\n") + "\n"


def blood(cwd, *args):
    done = subprocess.run([BLOOD, *args], cwd=cwd, capture_output=True, text=True, timeout=120)
    return done.returncode, clean(done.stdout + done.stderr)


def run_example(job):
    folder, name, mode, rest, record = job
    code = next((r for r in rest if "=" not in r), None)
    opts = dict(r.split("=", 1) for r in rest if "=" in r)
    source, where = folder / f"{opts.get('of', name)}.blood", f"{folder.parent.name}/{name}"
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "hello"
        project.mkdir()
        caps = "    caps: [%s]\n}" % opts["caps"].replace(",", ", ") if "caps" in opts else "}"
        (project / "package.blood").write_text(PACKAGE.replace("}", caps))
        shutil.copy(source, project / "main.blood")
        for extra in filter(None, opts.get("files", "").split(",")):
            shutil.copy(folder / extra, project / extra)
        status, out = blood(project, "check")
        checked = status == 0
        if mode == "refuse":
            ok = not checked and code is not None and f"rejected {code}" in out
        elif mode == "check":
            ok = checked
        elif not checked:
            ok = False
        elif mode == "lint":
            status, out = blood(project, "lint")
            ok = f"lint[{code}]" in out if code else out == "ok: 0 lint findings\n"
        elif mode in ("run", "trap"):
            args = opts.get("args", "")
            status, out = blood(project, "run", *(["--", *args.split(",")] if args else []))
            wanted = int(opts.get("exit", 0))
            ok = status == wanted if mode == "run" else status == 101 and f"blood trap: {code}" in out
        else:
            status, out = blood(project, "test")
            ok = (status == 0) == (mode == "test") and (code is None or code in out)
    recorded = folder / f"{name}.out"
    if not ok:
        return f"FAIL {where}: expected {mode} {code or ''}\n{out}"
    if record:
        recorded.write_text(out)
    elif not recorded.exists() or recorded.read_text() != out:
        return f"FAIL {where}: output differs from {recorded.name}\n{out}"
    return None


def main():
    version = subprocess.run([BLOOD, "--version"], capture_output=True, text=True).stdout
    if not version.startswith(f"blood {VERSION} "):
        raise SystemExit(f"these examples target blood {VERSION}, found: {version.strip()}")
    jobs, only = [], [a for a in sys.argv[1:] if not a.startswith("--")]
    for manifest in sorted(ROOT.glob("**/manifest.txt")):
        folder = manifest.parent
        if only and not any(o in f"{folder}/" for o in only):
            continue
        listed = set()
        for line in manifest.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                name, mode, *rest = line.split()
                listed.add(name)
                jobs.append((folder, name, mode, rest, "--record" in sys.argv))
        for stray in {p.stem for p in folder.glob("*.blood")} - listed:
            raise SystemExit(f"{folder / stray}.blood is not in the manifest")
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        problems = [p for p in pool.map(run_example, jobs) if p]
    print("\n".join(problems + [f"{len(jobs) - len(problems)} of {len(jobs)} examples behave as recorded"]))
    raise SystemExit(bool(problems))


if __name__ == "__main__":
    main()
