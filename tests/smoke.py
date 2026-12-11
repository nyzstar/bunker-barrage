#!/usr/bin/env python3
"""Smoke test for a built target: boots the game headless, starts the campaign,
plays a few seconds and fails on any page error.

    python3 tools/build.py web && python3 tests/smoke.py web

Needs: pip install playwright, and Chrome (or `playwright install chromium`).
Portal SDK scripts are blocked, so this checks the game runs without them.
"""
import asyncio, functools, http.server, os, pathlib, shutil, sys, threading
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = shutil.which("google-chrome") or shutil.which("chromium")
ARGS = ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
        "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]


def serve(folder):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=str(folder))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


async def run(target):
    folder = ROOT / "dist" / target
    if not (folder / "index.html").exists():
        sys.exit(f"build first: python3 tools/build.py {target}")
    srv = serve(folder)
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=ARGS) if CHROME else await p.chromium.launch(args=ARGS)
        for vp, name in (({"width": 1280, "height": 720}, "desktop"), ({"width": 390, "height": 844}, "phone")):
            pg = await b.new_page(viewport=vp)
            pg.on("pageerror", lambda e: errors.append(f"{name} pageerror: {e}"))
            pg.on("console", lambda m: errors.append(f"{name} console: {m.text}")
                  if m.type == "error" and "GL Driver" not in m.text else None)
            await pg.route(lambda u: "crazygames.com" in u or "poki.com" in u, lambda r: r.fulfill(status=200, content_type="application/javascript", body=""))
            await pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
            await pg.wait_for_timeout(2500)
            btn = pg.locator("button", has_text="START CAMPAIGN")
            if await btn.count() == 0:
                btn = pg.locator("button", has_text="Start Campaign")
            if await btn.count() == 0:
                errors.append(f"{name}: no Start Campaign button on the title screen")
            else:
                await btn.first.click()
                await pg.wait_for_timeout(6000)
            print(f"{name}: ok so far, {len(errors)} error(s)")
            await pg.close()
        await b.close()
    srv.shutdown()
    for e in errors:
        print("  " + e)
    print("PASS" if not errors else "FAIL")
    return not errors


if __name__ == "__main__":
    ok = all(asyncio.run(run(t)) for t in (sys.argv[1:] or ["web"]))
    sys.exit(0 if ok else 1)
