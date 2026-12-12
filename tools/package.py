"""Build a portable source archive with the game's ready-to-use assets."""

from pathlib import Path
from zipfile import ZIP_STORED, ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist/Bellworn-Source.zip"
TOP = (
    ".gitignore",
    ".vercelignore",
    "vercel.json",
    "docs/Bellworn-Trailer.mp4",
    ".prettierignore",
    ".prettierrc.json",
    "README.md",
    "CREDITS.md",
    "PRODUCTION.md",
    "eslint.config.mjs",
    "index.html",
    "style.css",
    "package-lock.json",
    "package.json",
    "requirements-media.txt",
    "ruff.toml",
)
CODE = {".py", ".mjs", ".js", ".json", ".txt"}
MEDIA = {".hdr", ".svg", ".ttf", ".mp3", ".webm", ".webp", ".jpg"}


def files():
    for filename in TOP:
        yield ROOT / filename
    for folder in ("art", "assets", "docs", "src", "tests", "tools", "trailer"):
        for path in sorted((ROOT / folder).rglob("*")):
            if path.suffix not in CODE | MEDIA or path.is_symlink() or ".part." in path.name:
                continue
            if any(part.startswith(".") for part in path.relative_to(ROOT).parts):
                continue
            yield path


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".part.zip")
    paths = {"Bellworn/" + p.relative_to(ROOT).as_posix(): p for p in files()}
    with ZipFile(temporary, "w") as bundle:
        for name, path in paths.items():
            data = path.read_bytes()
            assert data, name
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = ZIP_STORED if path.suffix in {".webp", ".mp3", ".webm"} else ZIP_DEFLATED
            bundle.writestr(info, data)
    with ZipFile(temporary) as bundle:
        assert len(bundle.namelist()) == len(paths)
        for name, path in paths.items():
            assert bundle.read(name) == path.read_bytes(), name
    temporary.replace(OUTPUT)
    print(f"Verified {len(paths)} files in {OUTPUT.name} ({OUTPUT.stat().st_size / 1048576:.1f} MiB)")


if __name__ == "__main__":
    main()
