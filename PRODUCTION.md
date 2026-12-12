# Production notes

The [main guide](README.md) covers running and rebuilding the game. **No media tools are needed to play or bundle it.** The game ships with finished art, audio, and WebM scenes. This page covers regenerating those assets, capturing the trailer, and testing the result. Run commands from the project root.

## Reproducible checks

Node 24 and npm 11 were used for the release. The pinned dependency graph is in `package-lock.json`.

```sh
npm ci
npm run check
node tools/balance.mjs 6 vigil 0.86
```

The balance pilot issues game inputs and makes decisions through the normal run API. Its completion rates describe that specific policy. They do not predict how difficult a run will be for a person.

Browser QA uses Python Playwright. In a Python 3.12 virtual environment, install it with `python -m pip install playwright==1.62.0`. Install a Chromium build with `python -m playwright install chromium` or set CHROMIUM to a compatible local executable.

```sh
python tools/smoke.py --final
```

This loads the built HTML into a fresh browser context with networking disabled. It checks real input, audio decoding, the prologue and three guardian movies, and a save across a full reload. The default mode supplies the file bytes at an isolated local origin. The `--file` flag opens the file URL directly where permitted. The optional `--firefox` flag requires Playwright Firefox.

With `npm start` running in a second terminal, run the development checks.

```sh
python tools/browser_checks.py
```

The source game exposes a test object only at `http://127.0.0.1:3000/?test`. These checks exercise simultaneous touch inputs, rotation, controller navigation, settings, the archive, cinematics, progression and endings. Set PORT on both processes if needed. Screenshots go to `/tmp/bell/checks` or BELL_SHOTS.

## Asset pipeline

The commands below assume a POSIX shell, FFmpeg and ffprobe 7 with x264, VP9, Opus, AAC, and MP3 support, plus ImageMagick 7 for atlas work. The default work area is `/tmp/bell`. Reserve tens of gigabytes for full-resolution image sequences and lossless clips. Use absolute paths for custom work directories.

```sh
export BELL_CACHE=/tmp/bell
export BELL_AUDIO="$BELL_CACHE/audio"
export BELL_FILM="$BELL_CACHE/film"
mkdir -p "$BELL_CACHE" "$BELL_AUDIO" "$BELL_FILM"
```

### Animated characters and props

The hero, monsters, and props are procedural meshes under `art/models/`. Coordinates use metres, Z up, with the unrotated figures facing negative Y. In the browser, animation chooses a direction and phase from a transparent sheet. The renderer projects moving silhouettes, reflections, and lighting separately. The title artwork and arena backgrounds are the supplied WebP originals.

Blender 4.3.2 on PATH was used for the sheets. To rebake a few named sheets or all of them, run one of the following.

```sh
python art/render/atlas.py hero run strafe
python art/render/atlas.py
```

This writes `assets/art/*.webp` and `src/atlases.js`. Existing turntable frames are reused. Choose a fresh BELL_CACHE after changing any source rig. BELL_THREADS defaults to four.

### Music and sound design

Use Python 3.12 and `requirements-media.txt` for the audio environment. The library command is the only production step here that fetches instrument samples. It retrieves the notes listed in the pinned manifest and checks each Git blob hash. The original music and effects are rendered locally.

```sh
python -m pip install -r requirements-media.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python art/audio/library.py
python art/audio/score.py
python art/audio/effects.py
python art/audio/air.py
python trailer/anthem.py
python trailer/foley.py
```

The game receives three musical loops, a bank of 40 effects, and four ambient loops. CD-rate intermediate WAVs stay in BELL_AUDIO. The trailer has its own 35-bar arrangement at 120 BPM. The guardian scenes use separate short mixes.

### Film and replay capture

The edit in `trailer/edit.mjs` is the shared timebase. Each entry specifies the start frame and shot length, with optional camera and retiming curves. The gameplay pilot replays seeded inputs at the game's fixed simulation step. Some shots show the normal HUD. Others use a closer moving camera and omit the HUD. Slow motion advances the replay clock and keeps the sound log synchronized.

```sh
node --expose-gc trailer/capture.mjs
python trailer/gift.py
python trailer/soundtrack.py --rebuild
```

Keep the development server running for `gift.py`. It records the real browser menu at the checkpoint made by the gate replay. For a single capture, pass a shot name such as `reflect` to `capture.mjs`. WIDTH and SKIP can make small scouting frames. Use the default width and frame step for production.

### 3D shots

The high-detail shots are built from geometry with animated materials, articulated rigs, procedural atmospheres, and moving cameras. They use a separate Python 3.13 environment with the Blender 5.1.2 Python module and OpenImageDenoise. These are CPU-intensive renders.

```sh
python3.13 -m venv "$BELL_CACHE/blend"
export BELL_BPY="$BELL_CACHE/blend/bin/python"
"$BELL_BPY" -m pip install bpy==5.1.2
python trailer/shoot.py --resume
```

The shooter runs each set in a separate process and logs to BELL_FILM. It accepts a subset of `belfry portrait keeper widow saint title`. A single small proof can be rendered independently.

```sh
"$BELL_BPY" trailer/cinema.py portrait --frame 70 --count 120 --size 960 --samples 4 --out "$BELL_CACHE/proof"
```

### Finishing and delivery

```sh
node --expose-gc trailer/finish.mjs
python trailer/release.py all
python trailer/release.py check
npm run check
python tools/smoke.py --final
python tools/package.py
```

Finishing develops each shot to a lossless RGB clip. Use `--resume` only when existing clips are current. Pass shot names without that flag to redevelop just those clips. The release script joins the 23 shots, converts once to limited-range BT.709, and encodes the master and the in-game films. It validates the decoded frame counts, dimensions, formats, duration, and audio properties.

| Output | Format |
|---|---|
| `trailer/Bellworn-Trailer.mp4` | 70 seconds, 1920 × 1080, 30 fps, H.264 High, 48 kHz stereo AAC, fast start |
| `assets/scenes/*.webm` | 1440 × 720, 30 fps, VP9 and stereo Opus |
| `dist/Bellworn.html` | Standalone browser game |
| `dist/Bellworn-Source.zip` | Source and ready-to-use game assets, excluding build output and render caches |
