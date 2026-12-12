"""Render the 3D portions of the film in separate, resumable bpy processes.
Use BELL_BPY to select a Python interpreter with the bpy wheel installed.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FILM = Path(os.environ.get("BELL_FILM", "/tmp/bell/film")).resolve()
MODELS = ("belfry", "portrait", "keeper", "widow", "saint", "title")


def timeline():
    code = "import {edit} from './trailer/edit.mjs';console.log(JSON.stringify(edit))"
    return json.loads(subprocess.check_output(["node", "--input-type=module", "-e", code], cwd=ROOT))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("shots", nargs="*", help="Shot names, defaults to all six models")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()
    if set(args.shots) - set(MODELS):
        ap.error("Expected one of " + ", ".join(MODELS))
    frames = {s["scene"]: s["frames"] for s in timeline()}
    FILM.mkdir(parents=True, exist_ok=True)
    for shot in args.shots or MODELS:
        print("Shooting", shot, frames[shot], "frames", flush=True)
        cmd = [
            os.environ.get("BELL_BPY", sys.executable),
            "trailer/cinema.py",
            shot,
            "--size",
            "1920",
            "--samples",
            str(args.samples),
            "--threads",
            str(args.threads),
            "--count",
            str(frames[shot]),
            "--out",
            str(FILM),
        ]
        if args.resume:
            cmd.append("--resume")
        if shot == "title":
            cmd += ["--start", "23"]  # the first 23 frames are black
        with (FILM / (shot + ".log")).open("a" if args.resume else "w") as stream:
            subprocess.run(cmd, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, check=True)
        print("Finished", shot, flush=True)


if __name__ == "__main__":
    main()
