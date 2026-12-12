import sys, argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import add, look, render, replace, setup, studio
from sculpt import Mesh, R
from math import cos, pi, sin, tau
from vesper import vesper


def model(name, t, detail):
    m = Mesh()
    if name in ["hero", "run", "strafe"]:
        vesper(m, t, int(name != "hero"), pi / 2 if name == "strafe" else 0, detail)
    else:
        from choir import choir

        choir(m, name, t, detail)
    return m


def main():
    p = argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("--dir", default="/tmp/bell/models")
    p.add_argument("--size", type=int, default=256)
    p.add_argument("--samples", type=int, default=6)
    p.add_argument("--angles", type=int, default=8)
    p.add_argument("--frames", type=int, default=1)
    p.add_argument("--zoom", type=float, default=3.5)
    p.add_argument("--height", type=float, default=1.21)
    p.add_argument("--elevation", type=float, default=36)
    p.add_argument("--rotate", type=float, default=0)
    p.add_argument("--quality", action="store_true")
    p.add_argument("--skip", action="store_true")
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    sc, cam = setup(args.size, args.size, args.samples, args.quality)
    studio()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = args.zoom
    el = R(args.elevation)
    look(cam, (0, -10 * cos(el), args.height + 10 * sin(el)), (0, 0, args.height))
    root = Path(args.dir) / args.name
    root.mkdir(exist_ok=True, parents=True)
    ob = None
    for j in range(args.frames):
        m = model(args.name, j * tau / args.frames, args.quality)
        if ob is None:
            ob = add(m)
        else:
            replace(ob, m)
        for i in range(args.angles):
            path = root / f"{j:02d}-{i:02d}.png"
            if args.skip and path.exists():
                continue
            ob.rotation_euler[2] = tau * i / args.angles + R(args.rotate)
            render(sc, path)


if __name__ == "__main__":
    main()
