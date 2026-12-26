from playwright.sync_api import sync_playwright
from pathlib import Path
import base64, sys

with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path="/usr/bin/chromium",
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
        ],
    )
    page = b.new_page()
    page.on("pageerror", lambda e: print(e, file=sys.stderr))
    page.route("https://**/*", lambda r: r.abort())
    page.route("http://**/*", lambda r: r.abort())
    page.route(
        "http://127.0.0.1:8942/**",
        lambda r: r.fulfill(path="Blue_Studio.html", content_type="text/html"),
    )
    page.goto("http://127.0.0.1:8942/?w=540")
    page.wait_for_function("!!window.draw", timeout=12000)
    for j, t in enumerate([0, 0.65, 2, 4.5, 7.1, 10.3, 20.2, 21.15]):
        s = page.evaluate("t=>draw(t)", t)
        Path("/tmp/mb%d.jpg" % j).write_bytes(base64.b64decode(s.split(",")[1]))
    b.close()
