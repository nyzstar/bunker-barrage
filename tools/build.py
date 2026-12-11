#!/usr/bin/env python3
"""Build portal-ready copies of the game from src/.

    python3 tools/build.py              # all targets
    python3 tools/build.py web          # one or more of: crazygames poki web

Output: dist/<target>/ (index.html, three.min.js, plus assets for web)
        dist/bunker-barrage-<target>.zip

The only difference between targets is the <!-- portal:head --> line in
src/index.html: which SDK script (if any) loads before three.js, and the
page meta tags for the plain-web build. Game code is identical, and the
game detects at runtime which SDK is present.
"""
import pathlib, shutil, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
MARK = '<!-- portal:head --><script src="three.min.js"></script>'
THREE = '<script src="three.min.js"></script>'

WEB_META = (
    '<meta name="description" content="Hold the line from your bunker. A free turret-defence shooter: '
    '13-level campaign, daily ops in changing weather, powers, bosses and an ICBM escape finale. '
    'Plays in your browser on desktop and mobile.">'
    '<meta property="og:title" content="Bunker Barrage — turret defence in your browser">'
    '<meta property="og:description" content="Hold the line from your bunker. Free to play on desktop and mobile.">'
    '<meta property="og:image" content="/og.jpg"><meta property="og:type" content="website">'
    '<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/icon.png">'
)

TARGETS = {
    "crazygames": ('<script src="https://sdk.crazygames.com/crazygames-sdk-v3.js"></script>' + THREE, []),
    "poki": ('<script src="https://game-cdn.poki.com/scripts/v2/poki-sdk.js"></script>' + THREE, []),
    "web": (WEB_META + THREE, ["og.jpg", "icon.png"]),
}


def build(target):
    head, assets = TARGETS[target]
    html = (SRC / "index.html").read_text()
    if html.count(MARK) != 1:
        sys.exit(f"src/index.html must contain the portal marker exactly once: {MARK}")
    out = DIST / target
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    (out / "index.html").write_text(html.replace(MARK, head))
    shutil.copy(SRC / "three.min.js", out)
    for a in assets:
        shutil.copy(ROOT / "assets" / target / a, out)
    zpath = DIST / f"bunker-barrage-{target}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.iterdir()):
            z.write(f, f.name)
    print(f"{target:11s} -> {out.relative_to(ROOT)}  ({zpath.stat().st_size // 1024} KB zip)")


if __name__ == "__main__":
    names = sys.argv[1:] or list(TARGETS)
    for n in names:
        if n not in TARGETS:
            sys.exit(f"unknown target {n!r}; choose from {', '.join(TARGETS)}")
        build(n)
