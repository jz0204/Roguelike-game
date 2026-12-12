"""Drive the standalone release through real browser input, offline.

Run npm run build first. Requires Python Playwright and Chromium.
No server or repository-only test hook is used for the release check.
"""

import os
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "dist/Bellworn.html"
SHOTS = Path(os.environ.get("BELL_SHOTS", "/tmp/bell/checks"))

# Observe sounds at the Web Audio API boundary. A failed decode should fail QA
# even if the browser is headless with no physical output device.
AUDIO = """(() => {
  window.footage=[];
  window.addEventListener('playing',e=>{
    if(e.target.tagName==='VIDEO'){
      const {duration,videoWidth,videoHeight}=e.target;
      window.footage.push([duration,videoWidth,videoHeight]);
    }
  },true);
  window.decoded = [];
  window.starts = [];
  const decode = AudioContext.prototype.decodeAudioData;
  AudioContext.prototype.decodeAudioData = async function(...args) {
    const buffer = await decode.apply(this,args);
    window.decoded.push([buffer.numberOfChannels,buffer.duration]);
    return buffer;
  };
  const start = AudioBufferSourceNode.prototype.start;
  AudioBufferSourceNode.prototype.start = function(...args) {
    window.starts.push([this.loop,...args]);
    return start.apply(this,args);
  };
})()"""


def check(browser, use_file=False):
    failures = []
    page = browser.new_page(viewport={"width": 1360, "height": 765})
    page.set_default_timeout(60000)
    page.add_init_script(AUDIO)
    page.on("pageerror", lambda err: failures.append(str(err)))
    page.on("console", lambda c: failures.append(c.text[:280]) if c.type == "error" else None)
    url = BUILD.as_uri() if use_file else "http://127.0.0.1/Bellworn.html"
    # A managed browser may forbid all direct file URLs. Feed it the same
    # bytes at a synthetic local origin, with networking off for every test.
    if not use_file:
        page.route(url, lambda route: route.fulfill(path=BUILD, content_type="text/html"))
    page.on(
        "request",
        lambda r: (
            failures.append("Unexpected request " + r.url[:80])
            if r.url.startswith("http") and r.url != url
            else None
        ),
    )
    page.context.set_offline(True)

    def action(cmd):
        return page.locator(f'button[data-act="{cmd}"]:enabled').first.click()

    def shot(name):
        page.wait_for_timeout(505)
        page.screenshot(path=SHOTS / (name + ".jpg"), quality=92)

    def save():
        return page.evaluate("JSON.parse(localStorage.getItem('bellworn:1:run'))")

    def movie(id, seconds, back):
        page.evaluate("window.footage.length=0")
        action("movie:" + id)
        page.wait_for_function("window.footage.length>0")
        duration, w, h = page.evaluate("window.footage[0]")
        assert abs(duration - seconds) < 0.08, (id, duration)
        if "--final" in sys.argv:
            assert (w, h) == (1440, 720), (id, w, h)
        if page.locator("video").count():
            page.keyboard.press("Space")
        page.wait_for_selector(back)

    try:
        page.goto(url, timeout=240000)
        page.wait_for_selector(".title", timeout=90000)
        shot("offline")
        print("Title loaded offline. Browser time in ms", page.evaluate("performance.now()"), flush=True)
        movie("prologue", 12, ".title")
        action("guide")
        action("tab:foes")
        shot("foes")
        action("tab:relics")
        action("page:1")
        action("tab:spells")
        action("tab:record")
        action("back")
        action("options")
        action("toggle:lite")
        action("back")
        action("setup")
        assert page.locator('[data-act="kit:1"]').is_disabled()
        action("mode:pilgrim")
        page.locator("#seed").fill("test-1")
        action("begin")
        page.wait_for_function("window.decoded.length >= 4 && window.starts.filter(x=>x[0]).length >= 3")
        page.keyboard.down("j")
        page.keyboard.down("a")
        page.wait_for_timeout(1240)
        page.keyboard.up("a")
        page.keyboard.press("Space")
        page.wait_for_timeout(693)
        page.keyboard.press("e")
        shot("battle")
        page.keyboard.up("j")
        page.keyboard.press("q")
        page.wait_for_timeout(325)
        page.keyboard.press("Escape")
        page.wait_for_selector(".pause")
        record = save()
        assert record["seed"] == "TEST-1" and record["mode"] == "pilgrim", record.keys()
        assert record["time"] > 1 and record["player"]["armed"] == 1
        assert page.evaluate("window.starts.some(x=>x[3] > 3.6 && x[3] < 3.7)")
        print(
            "Combat, spell swap and bell verified. Decoded channel counts and seconds",
            page.evaluate("decoded"),
            flush=True,
        )
        action("quit")
        before = save()
        # Mark the three guardians as encountered on this isolated test profile.
        # Verify their movies use standalone bytes, without modifying the run.
        page.evaluate("""()=>{
          const key='bellworn:1:profile',profile=JSON.parse(localStorage.getItem(key));
          profile.encounters={keeper:true,widow:true,saint:true};
          localStorage.setItem(key,JSON.stringify(profile));
        }""")
        page.reload(timeout=240000)
        page.wait_for_selector(".title", timeout=90000)
        assert before == save()
        action("guide")
        action("tab:foes")
        action("page:1")
        for boss, length in [("keeper", 3), ("widow", 3), ("saint", 4)]:
            movie(boss, length, ".guide")
        action("back")
        print("Offline prologue and three archived films played", flush=True)
        action("begin")
        page.wait_for_selector('[data-act="replace"]')
        action("back")
        action("continue")
        page.wait_for_timeout(622)
        page.keyboard.press("Escape")
        page.wait_for_selector(".pause")
        assert save()["time"] > before["time"] and save()["seed"] == before["seed"]
        shot("continued")
        print("Save survived reload and continued from the same seed", flush=True)
    finally:
        if failures:
            print("Browser errors", failures, flush=True)
        page.close()
    assert not failures, failures


if __name__ == "__main__":
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        path = os.environ.get("CHROMIUM") or shutil.which("chromium")
        if "--firefox" in sys.argv:
            b = pw.firefox.launch(headless=True)
        else:
            b = pw.chromium.launch(executable_path=path, headless=True, args=["--disable-dev-shm-usage"])
        try:
            check(b, "--file" in sys.argv)
        finally:
            b.close()
