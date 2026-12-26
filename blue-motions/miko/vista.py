from playwright.sync_api import sync_playwright
import base64, sys, zipfile, json, urllib.parse
from pathlib import Path
from personalizar import source

html = (
    "<meta charset=utf-8>"
    + source("index.html").decode().splitlines()[2]
    + '<script type=module src="vista.js"></script>'
)


def serve(r):
    key = urllib.parse.urlparse(r.request.url).path[1:]
    if not key:
        return r.fulfill(body=html, content_type="text/html")
    body = (
        Path(key).read_bytes() if key in ("Blue_Miko.glb", "vista.js") else source(key)
    )
    r.fulfill(
        body=body,
        content_type="application/javascript"
        if key.endswith(".js")
        else "model/gltf-binary",
    )


with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path="/usr/bin/chromium",
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
        ],
    )
    page = b.new_page()
    page.on("pageerror", lambda e: print(e, file=sys.stderr))
    page.route(
        "**/*",
        lambda r: (
            serve(r)
            if r.request.url.startswith("http://127.0.0.1:8942/")
            else r.abort()
        ),
    )
    page.goto("http://127.0.0.1:8942/")
    page.wait_for_function("!!window.shot", timeout=15000)

    def grab(*args):
        return base64.b64decode(
            page.evaluate("args=>shot(...args)", list(args)).split(",")[1]
        )

    if "video" in sys.argv:
        import math

        for i in range(96):
            sys.stdout.buffer.write(
                grab(
                    1,
                    i / 24,
                    0.19 + math.tau * (i / 96 - math.sin(math.tau * i / 96) / math.tau),
                )
            )
    else:
        for j, args in enumerate(
            [
                (0, 0.18, 0.2),
                (1, 0.18, 0.2),
                (1, 0.18, 3.33),
                (1, 0.18, -1.24),
                (1, 0.18, 0.23, "Idle", True),
            ]
            + [
                (1, 0.2, 0.14, name)
                for name in (
                    "Walk",
                    "Run",
                    "Kick",
                    "React_Shock",
                    "Shaolin_Balance",
                    "Shrug",
                )
            ]
        ):
            Path("/tmp/mk%d.jpg" % j).write_bytes(grab(*args))
    b.close()
