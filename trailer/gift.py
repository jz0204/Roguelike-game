"""Record the actual gift selection menu in the browser, one CSS frame at a time.
Run after capture.mjs gate and with the local development server running.
"""

import os, json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(os.environ.get("BELL_FILM", "/tmp/bell/film"))
url = "http://127.0.0.1:" + os.environ.get("PORT", "3000") + "/?test"
out = root / "gift"
out.mkdir(parents=True, exist_ok=True)
saved = json.loads((root / "gift.json").read_text())
assert saved["save"]["state"] == "offer"
assert saved["save"]["offers"][saved["choice"]] == {"kind": "spell", "id": 5}

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True,
        executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium"),
        args=["--disable-dev-shm-usage"],
    )
    page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    page.set_default_timeout(75000)
    page.goto(url)
    page.wait_for_function("!!globalThis.testApp")
    page.evaluate(
        """({save})=>{
       const a=testApp;
       a.settings.mute=true;
       a.saved=save;
       a.start(true);
       if (a.screen!=='offer')throw Error('Bad gift checkpoint');
       window.seek=(frame,selected)=>{
         for(const anim of document.getAnimations()){
           anim.pause();
           const t=anim.transitionProperty?frame-selected:frame;
           anim.currentTime=Math.max(0,t)*1000/30;
         }
       };
       seek(0,0);
    }""",
        saved,
    )
    page.evaluate("document.fonts.ready")
    count = 75
    selection = 32
    previous = None
    for frame in range(count):
        path = out / f"{frame:04d}.png"
        if frame == selection:
            page.evaluate("i=>testApp.navigate(1,i)", saved["choice"])
        if frame < 16 or selection <= frame <= selection + 8:
            page.evaluate("([f,s])=>seek(f,s)", [frame, selection])
            page.screenshot(path=path)
            previous = path
        else:
            shutil.copyfile(previous, path)
    page.keyboard.press("Enter")
    assert page.evaluate("testApp.game.state==='gates'&&testApp.game.weapon.id===5")
    browser.close()
    print("Captured the selection of Black Star on", saved["save"]["seed"])
