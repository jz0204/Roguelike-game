"""Make the four in-game films and the 1080p H.264 trailer from RGB negatives."""

import argparse
import json
import os
import subprocess
from pathlib import Path
from shoot import timeline, ROOT, FILM

EDITS = timeline()
FILMS = {"prologue": 360, "keeper": 90, "widow": 90, "saint": 120}
DEST = ROOT / "trailer/Bellworn-Trailer.mp4"
AUDIO = Path(os.environ.get("BELL_AUDIO", "/tmp/bell/audio")).resolve()
SCENES = ROOT / "assets/scenes"
FF = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-hide_banner"]
RENDER = ["-filter_threads", "2"]
COLOR = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
SCALE = "scale={size}:out_color_matrix=bt709:in_range=full:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1"


def clip(name):
    return FILM / "negatives" / (name + ".mkv")


def info(path, count=True):
    args = ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams"]
    if count:
        args += ["-count_frames"]
    return json.loads(subprocess.check_output(args + [path]))


def verify(path, n, w, h, codec=None, audio=None):
    data = info(path)
    stream = next(item for item in data["streams"] if item["codec_type"] == "video")
    assert (stream["width"], stream["height"]) == (w, h), path
    assert stream["r_frame_rate"] == "30/1", (path, stream["r_frame_rate"])
    assert int(stream["nb_read_frames"]) == n, (path, stream["nb_read_frames"], n)
    assert abs(float(data["format"]["duration"]) - n / 30) < 0.035, (
        path,
        data["format"]["duration"],
        n / 30,
    )
    if codec:
        assert stream["codec_name"] == codec and stream["pix_fmt"] == "yuv420p", path
        assert stream.get("color_space") == "bt709", path
    if audio:
        sound = next(item for item in data["streams"] if item["codec_type"] == "audio")
        assert (
            sound["codec_name"] == audio and sound["channels"] == 2 and sound["sample_rate"] == "48000"
        ), path
        subprocess.run(FF + ["-xerror", "-i", path, "-map", "0:a:0", "-f", "null", "-"], check=True)
    print(
        "Verified",
        path.name,
        f"{w}×{h}",
        n,
        "frames,",
        round(path.stat().st_size / 1048576, 2),
        "MiB",
        flush=True,
    )


def assemble(items, name, length):
    # Matroska timestamps are milliseconds, so reseat the cuts on a 30 Hz
    # timeline before encoding to avoid gaining a frame between short cuts.
    assembly = FILM / "negatives" / (name + ".ffconcat")
    files = ["ffconcat version 1.0"]
    total = 0
    for item in items:
        p = clip(item["scene"])
        n = item["frames"]
        verify(p, n, 1920, 1080)
        assert total == item["first"]
        total += n
        files.extend(["file " + p.name, "duration %.8f" % (n / 30)])
    assert total == length
    assembly.write_text("\n".join(files) + "\n")
    return ["-f", "concat", "-safe", "1", "-i", assembly]


def scenes(names):
    SCENES.mkdir(parents=True, exist_ok=True)
    for name in names:
        frames = FILMS[name]
        if name == "prologue":
            source = assemble(EDITS[:3], name, frames)
            track = AUDIO / "film.wav"
            filters = ["-af", "atrim=duration=12,afade=t=out:st=11.23:d=0.76"]
            fade = 16
        else:
            src = clip(name)
            verify(src, frames, 1920, 1080)
            source = ["-i", src]
            track = AUDIO / (name + "-stinger.wav")
            filters = []
            fade = 5
        tmp = SCENES / (name + ".part.webm")
        vf = (
            "settb=1/30,setpts=N,crop=1920:960:0:60,"
            + SCALE.format(size="1440:720")
            + f",fade=in:0:4,fade=out:{frames - fade}:{fade}"
        )
        subprocess.run(
            FF
            + RENDER
            + source
            + [
                "-i",
                track,
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-vf",
                vf,
                *filters,
                "-r",
                "30",
                "-c:v",
                "libvpx-vp9",
                "-threads",
                "4",
                "-row-mt",
                "1",
                "-tile-columns",
                "1",
                "-cpu-used",
                "2",
                "-deadline",
                "good",
                "-crf",
                "22",
                "-b:v",
                "0",
                "-g",
                "90",
                "-lag-in-frames",
                "25",
                "-auto-alt-ref",
                "1",
                "-c:a",
                "libopus",
                "-ar",
                "48000",
                "-b:a",
                "144k",
                "-metadata",
                "title=Bellworn · " + name.title(),
                *COLOR,
                "-t",
                str(frames / 30),
                tmp,
            ],
            check=True,
        )
        verify(tmp, frames, 1440, 720, "vp9", "opus")
        tmp.replace(SCENES / (name + ".webm"))


def trailer():
    source = assemble(EDITS, "order", 2100)
    target = DEST.with_suffix(".part.mp4")
    vf = "settb=1/30,setpts=N," + SCALE.format(size="1920:1080")
    starts = ",".join(str(item["at"]) for item in EDITS)
    subprocess.run(
        FF
        + RENDER
        + source
        + [
            "-i",
            AUDIO / "film.wav",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-vf",
            vf,
            "-r",
            "30",
            "-fps_mode",
            "cfr",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-profile:v",
            "high",
            "-level:v",
            "4.1",
            "-preset",
            "slow",
            "-tune",
            "film",
            "-crf",
            "17",
            "-maxrate",
            "10500k",
            "-bufsize",
            "15800k",
            "-g",
            "90",
            "-force_key_frames",
            starts,
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-b:a",
            "256k",
            "-ac",
            "2",
            "-movflags",
            "+faststart+write_colr",
            "-metadata",
            "title=Bellworn · Gameplay Trailer",
            "-metadata",
            "comment=Original music, 3D cinematic animation and in-game footage.",
            *COLOR,
            target,
        ],
        check=True,
    )
    verify(target, 2100, 1920, 1080, "h264", "aac")
    target.replace(DEST)
    print("Ready", DEST, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("task", nargs="?", choices=["scenes", "trailer", "all", "check"], default="all")
    ap.add_argument("--only", nargs="+", choices=FILMS)
    args = ap.parse_args()
    if args.task in ("scenes", "all"):
        scenes(args.only or FILMS)
    if args.task in ("trailer", "all"):
        trailer()
    if args.task == "check":
        for name, n in FILMS.items():
            verify(SCENES / (name + ".webm"), n, 1440, 720, "vp9", "opus")
        verify(DEST, 2100, 1920, 1080, "h264", "aac")


if __name__ == "__main__":
    main()
