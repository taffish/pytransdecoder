"""Offline command and file checks using a periodic, artificial input."""

from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory


def invoke(*args):
    print("+", *args, flush=True)
    p = run(args, capture_output=True, text=True)
    if p.returncode:
        print(p.stdout[-2000:], p.stderr[-2000:], file=sys.stderr)
        raise SystemExit(p.returncode)
    return p.stdout


def check(condition, message):
    if not condition:
        raise SystemExit(message)


for program in ("pyTransdecoder", "pytransdecoder"):
    version = invoke(program, "--version").strip()
    check(version == program + " 0.4.1", f"unexpected version {version!r}")
    if sys.argv[1] == "full":
        check("usage" in invoke(program, "--help"), "missing help")

with TemporaryDirectory() as root:
    d = Path(root)
    src = d / "toy.fa"
    src.write_text(">toy\nATG" + "GCTAACTTTGAA" * 80 + "TAA\n")
    args = ["-t", str(src), "-O", root, "-S", "--complete-orfs-only"]
    if sys.argv[1] == "short":
        invoke("pytransdecoder", "longorfs", *args)
    elif sys.argv[1] == "full":
        invoke("pyTransdecoder", *args)
        for ext in ("gff3", "bed", "pep", "cds"):
            result = (d / ("toy.fa.transdecoder." + ext)).read_text()
            check("toy" in result, f"no toy record in {ext}")
    else:
        raise SystemExit("expected short or full")
    work = d / "toy.fa.transdecoder_dir"
    check(">toy.p1 " in (work / "longest_orfs.pep").read_text(), "missing phase 1 record")
    print("verified", sys.argv[1], "0.4.1")
