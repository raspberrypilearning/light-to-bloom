"""Browser integration checks. Requires Playwright and an installed Chromium."""

import argparse
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("page", type=Path)
    parser.add_argument("--chromium", default="/usr/bin/chromium")
    parser.add_argument("--live-url")
    args = parser.parse_args()
    html = args.page.read_text()
    hook = """
window.__flowerTest = { state, sensor, camera, controls, followWind, stepOpenness,
  bearing: () => (180 - controls.getAzimuthalAngle() / DEG + 360) % 360 };
"""
    html = html.replace("</script>\n</body>", hook + "</script>\n</body>")
    readings = {"light": 0.25, "wind_direction": 359}
    fail_requests = False
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=args.chromium,
            headless=False,
            args=["--use-angle=gles"],
            env={**os.environ, "DISPLAY": ":0", "XDG_RUNTIME_DIR": "/run/user/1000"},
        )
        page = browser.new_page(viewport={"width": 1000, "height": 750})
        page.on("pageerror", lambda error: errors.append(str(error)))

        def route_request(route):
            if route.request.url.endswith("/data"):
                if fail_requests:
                    route.fulfill(status=503, body="Unavailable")
                else:
                    route.fulfill(content_type="application/json", body=json.dumps(readings))
            else:
                route.fulfill(content_type="text/html", body=html)

        page.route("http://flower.test/**", route_request)
        page.goto("http://flower.test/", wait_until="load", timeout=60000)
        page.wait_for_function("window.__flowerTest && __flowerTest.state.target === 0.25", timeout=60000)
        assert page.locator(".bar").is_hidden()
        assert page.locator(".motion").is_hidden()
        page.evaluate("__flowerTest.stepOpenness(5)")
        assert page.evaluate("lily.openness") == 0.25
        page.keyboard.press("Space")
        page.evaluate("lily.open(); lily.close(); lily.set(0.9)")
        assert page.evaluate("__flowerTest.state.target") == 0.25
        assert page.evaluate("__flowerTest.state.auto") is False
        print("PASS: LDR owns openness; controls, Space and day cycle cannot override it", flush=True)

        motion = page.evaluate("""() => {
          const t = __flowerTest;
          const opening = [], closing = [];
          t.state.open = 0; t.state.target = 0.25;
          for (let i = 0; i < 5; i++) { t.stepOpenness(0.05); opening.push(t.state.open); }
          t.state.open = 1; t.state.target = 0.75;
          for (let i = 0; i < 5; i++) { t.stepOpenness(0.05); closing.push(t.state.open); }
          t.state.target = 0.25;
          return {opening, closing};
        }""")
        assert all(b > a for a, b in zip([0] + motion["opening"], motion["opening"]))
        assert all(b < a for a, b in zip([1] + motion["closing"], motion["closing"]))
        assert all(abs(a + b - 1) < 1e-10 for a, b in zip(motion["opening"], motion["closing"]))
        print("PASS: opening and closing respond symmetrically without stopping between readings", flush=True)

        readings["light"] = 1
        page.wait_for_function("__flowerTest.state.target === 1")
        page.evaluate("__flowerTest.stepOpenness(5)")
        page.wait_for_timeout(500)
        page.screenshot(path="/tmp/light-to-bloom-open.png")
        readings["light"] = 0
        page.wait_for_function("__flowerTest.state.target === 0")
        page.evaluate("__flowerTest.stepOpenness(5)")
        assert page.evaluate("lily.openness") == 0
        page.wait_for_timeout(500)
        page.screenshot(path="/tmp/light-to-bloom-closed.png")
        print("PASS: full light opens and darkness closes the flower", flush=True)

        readings.update(light="invalid", wind_direction=None)
        page.wait_for_timeout(700)
        assert page.evaluate("__flowerTest.state.target === 0 && __flowerTest.sensor.wind === 359")
        fail_requests = True
        page.wait_for_timeout(700)
        assert page.evaluate("__flowerTest.state.target === 0 && __flowerTest.sensor.wind === 359")
        fail_requests = False
        readings.update(light=0.6, wind_direction=1)
        page.wait_for_function("__flowerTest.state.target === 0.6 && __flowerTest.sensor.wind === 1", timeout=10000)
        print("PASS: invalid data and request failures hold readings; polling recovers", flush=True)

        # Set a known camera bearing, then cross north from 359 to 1 degrees.
        result = page.evaluate("""() => {
          const t = __flowerTest;
          t.controls.enableDamping = false;
          const offset = t.camera.position.clone().sub(t.controls.target);
          const radius = Math.hypot(offset.x, offset.z);
          const angle = (180 - 359) * Math.PI / 180;
          t.camera.position.x = t.controls.target.x + Math.sin(angle) * radius;
          t.camera.position.z = t.controls.target.z + Math.cos(angle) * radius;
          t.controls.update();
          const before = { height: t.camera.position.y, distance: t.camera.position.distanceTo(t.controls.target) };
          t.followWind(1); t.controls.update();
          const midway = t.bearing();
          t.followWind(80); t.controls.update();
          return { midway, final: t.bearing(), heightError: t.camera.position.y - before.height,
            distanceError: t.camera.position.distanceTo(t.controls.target) - before.distance };
        }""")
        assert 359 < result["midway"] < 360, result
        assert abs(result["final"] - 1) < 0.01, result
        assert abs(result["heightError"]) < 1e-9 and abs(result["distanceError"]) < 1e-9, result
        print("PASS: shortest route across north preserves camera height and zoom", flush=True)

        page.mouse.move(500, 375)
        page.mouse.down()
        page.mouse.move(700, 420, steps=10)
        assert page.evaluate("__flowerTest.sensor.interacting")
        result = page.evaluate("""() => {
          const t = __flowerTest, before = t.camera.position.clone();
          t.followWind(80);
          return before.distanceTo(t.camera.position);
        }""")
        assert result == 0
        page.mouse.up()
        assert page.evaluate("!__flowerTest.sensor.interacting && __flowerTest.sensor.resumeAt > performance.now()")
        before = page.evaluate("__flowerTest.bearing()")
        page.evaluate("__flowerTest.followWind(80)")
        assert abs(page.evaluate("__flowerTest.bearing()") - before) < 0.01
        page.wait_for_timeout(2200)
        page.evaluate("__flowerTest.followWind(80); __flowerTest.controls.update()")
        assert abs(page.evaluate("__flowerTest.bearing()") - 1) < 0.1
        print("PASS: drag overrides wind; return waits two seconds then settles", flush=True)
        assert not errors, errors

        if args.live_url:
            page.unroute("http://flower.test/**")
            response = page.goto(args.live_url, wait_until="load", timeout=60000)
            assert response.ok
            page.wait_for_function("window.lily && document.getElementById('loading').classList.contains('done')", timeout=60000)
            page.wait_for_timeout(4000)
            assert page.locator(".bar").is_hidden()
            page.screenshot(path="/tmp/light-to-bloom-live.png")
            print("LIVE:", page.evaluate("({openness: lily.openness, canvas: [document.querySelector('canvas').width, document.querySelector('canvas').height]})"), flush=True)
            assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
