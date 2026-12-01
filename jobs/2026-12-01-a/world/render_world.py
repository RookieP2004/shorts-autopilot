"""Render the native 3D world (world.html, three.js in headless Chromium) to frames / stills.
  python jobs/2026-12-01-a/world/render_world.py frames OUT_DIR [--only 1,40,200]
  python jobs/2026-12-01-a/world/render_world.py stills ASSET_DIR
"""
import http.server, json, os, socketserver, sys, threading, time
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
REL = "jobs/2026-12-01-a/world/world.html"
STILLS = {   # name: (camera pos, target, lens, with Ved)
    "plate_parlor_wide": ((0.2, -2.3, 1.45), (0.0, 1.7, 0.95), 22, False),
    "plate_parlor_close": ((0.55, -0.35, 1.45), (0.05, 2.0, 1.25), 32, False),
    "plate_parlor_low": ((-0.35, -0.6, 0.35), (0.0, 2.0, 1.6), 20, False),
}


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *a, **k):
            super().__init__(*a, directory=ROOT, **k)

        def log_message(s, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Q)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def main():
    mode, out = sys.argv[1], sys.argv[2]
    only = None
    if "--only" in sys.argv:
        only = [int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")]
    os.makedirs(out, exist_ok=True)
    port = serve()
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                                    "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("console", lambda m: print("console:", m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: print("pageerror:", e))
        pg.goto(f"http://127.0.0.1:{port}/{REL}?w=1080&h=1920")
        pg.wait_for_function("window.READY === true", timeout=120000)
        cv = pg.locator("canvas")
        if mode == "stills":
            for name, (pos, tgt, lens, wv) in STILLS.items():
                cam = pg.evaluate(f"renderStill({list(pos)}, {list(tgt)}, {lens}, {str(wv).lower()})")
                cv.screenshot(path=os.path.join(out, name + ".png"))
                json.dump(cam, open(os.path.join(out, name + ".json"), "w"))
                print("still", name)
            return
        total = pg.evaluate("window.TOTAL")
        n = int(round(total * 30))
        t0 = time.time()
        for f in (only or range(1, n + 1)):
            pg.evaluate(f"renderAt({(f - 1) / 30.0})")
            cv.screenshot(path=os.path.join(out, f"{f:04d}.png"))
            if f % 30 == 0:
                print(f"frame {f}/{n} {time.time() - t0:.0f}s", flush=True)
        print(f"done {len(only or range(n))} frames in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
