"""Development-only integration checks for input devices, UI and encounters.

Start the development server with npm start, then run this with Playwright.
The release smoke test is independent and does not use the test hook.
"""

import os
import shutil
from playwright.sync_api import sync_playwright
from smoke import SHOTS

URL = "http://127.0.0.1:" + os.environ.get("PORT", "3000") + "/?test"
CONTROLLER = """()=>{
  window.pad={axes:[0,0,0,0],buttons:Array.from({length:16},()=>({pressed:false})),connected:true};
  Object.defineProperty(navigator,'getGamepads',{value:()=>[pad],configurable:true});
}"""


def visit(browser, touch=False):
    page = browser.new_page(
        viewport={"width": 390, "height": 844} if touch else {"width": 1440, "height": 810},
        has_touch=touch,
        is_mobile=touch,
    )
    page.errors_found = []
    page.on("pageerror", lambda e: page.errors_found.append(str(e)))
    page.on(
        "console", lambda msg: page.errors_found.append(msg.text[:180]) if msg.type == "error" else None
    )
    page.goto(URL)
    page.wait_for_function("!!globalThis.testApp")
    return page


def shot(page, name):
    page.wait_for_timeout(651)
    # Surface accidental menu overflows that a screenshot might miss.
    bad = page.evaluate("""() => {
       const limits=document.querySelector('#stage').getBoundingClientRect();
       return [...document.querySelectorAll('button:enabled')].filter(el=>{
         const rect=el.getBoundingClientRect();
         return rect.bottom>limits.bottom+1||rect.top<limits.top-1||rect.left<limits.left-1||rect.right>limits.right+1;
       }).map(el=>el.dataset.act)
    }""")
    assert not bad, (name, bad)
    assert "undefined" not in page.locator("#ui").inner_text().lower(), name
    page.screenshot(path=SHOTS / (name + ".jpg"), quality=91)


def action(page, cmd):
    page.locator(f'button[data-act="{cmd}"]:enabled').first.click()


def finish(page):
    assert not page.errors_found, page.errors_found
    page.close()


def controller(browser):
    p = visit(browser)
    p.evaluate(CONTROLLER)

    def press(i):
        p.evaluate(f"pad.buttons[{i}].pressed=true")
        p.wait_for_function(f"testApp.controls.held[{i}]===true")
        p.evaluate(f"pad.buttons[{i}].pressed=false")
        p.wait_for_function(f"testApp.controls.held[{i}]===false")

    press(0)
    p.wait_for_function("testApp.screen==='play'")
    p.evaluate("pad.axes=[1,0,0,-1]")
    p.wait_for_function("testApp.game.player.x>1010 && testApp.game.player.count>1")
    p.evaluate("pad.axes=[0,0,0,0]")
    press(0)
    press(1)
    press(3)
    assert p.evaluate("testApp.game.player.armed===1 && testApp.game.player.charge<50")
    press(9)
    assert p.evaluate("testApp.screen==='pause'")
    for _ in range(3):
        press(13)
    press(0)
    assert p.evaluate("testApp.screen==='options'")
    press(13)
    press(13)
    assert p.evaluate("document.activeElement.dataset.range==='music'")
    initial = p.evaluate("testApp.settings.music")
    press(15)
    assert p.evaluate("testApp.settings.music") == round(initial + 0.05, 2)
    press(14)
    assert p.evaluate("testApp.settings.music") == initial
    press(13)
    press(14)
    assert p.evaluate("testApp.settings.sound===.74")
    press(13)
    press(15)
    assert p.evaluate("testApp.settings.shake===.57")
    press(1)
    press(1)
    p.evaluate("testApp.game.present()")
    press(3)
    assert p.evaluate("testApp.game.player.armed===0")
    press(0)
    p.wait_for_function("testApp.game.state==='gates'")
    dest = p.evaluate("testApp.game.gates[1].area")
    press(15)
    assert p.evaluate("testApp.game.area") == dest
    shot(p, "pad")
    finish(p)
    print("Controller movement, attacks, sliders, menus, swap and branching gates passed", flush=True)


def mobile(browser):
    p = visit(browser, True)
    p.locator('[data-act="begin"]').tap()
    p.wait_for_function("testApp.screen==='play'")
    assert p.evaluate("testApp.controls.fit.rotate && testApp.controls.touch")

    def tap(x, y):
        xy = p.evaluate(
            """([x,y])=>{
         const {scale,rotate}=testApp.controls.fit;
         const dx=(x-960)*scale,dy=(y-540)*scale;
         return [innerWidth/2+(rotate?-dy:dx),innerHeight/2+(rotate?dx:dy)]
        }""",
            [x, y],
        )
        p.touchscreen.tap(*xy)

    tap(1808, 983)
    p.wait_for_function("testApp.game.player.charge<10")
    tap(1631, 984)
    p.wait_for_function("testApp.game.player.charges===0")
    tap(101, 983)
    p.wait_for_function("testApp.game.player.armed===1")
    tap(1839, 69)
    p.wait_for_function("testApp.screen==='pause'")
    shot(p, "phone-portrait")
    p.set_viewport_size({"width": 844, "height": 390})
    p.wait_for_function("testApp.controls.fit.rotate===false")
    p.locator('[data-act="unpause"]').tap()
    cdp = p.context.new_cdp_session(p)

    def drag(points, kind):
        cdp.send(
            "Input.dispatchTouchEvent",
            {"type": kind, "touchPoints": [{"id": i, "x": x, "y": y} for i, (x, y) in enumerate(points)]},
        )

    n = p.evaluate("testApp.game.player.count")
    drag([(170, 211), (612, 215)], "touchStart")
    drag([(116, 211), (627, 144)], "touchMove")
    p.wait_for_function(f"testApp.game.player.count>{n} && testApp.game.player.vx<-50")
    shot(p, "phone-landscape")
    drag([], "touchEnd")
    assert p.evaluate("testApp.controls.touches.size===0")
    finish(p)
    print("Phone rotation, tap targets and two simultaneous virtual sticks passed", flush=True)


def prologue(browser):
    p = visit(browser)
    shot(p, "title-film")
    action(p, "movie:prologue")
    p.wait_for_function("testApp.screen==='intro'&&document.querySelector('video').currentTime>.2")
    assert p.evaluate("testApp.audio.prologue && !testApp.game && !testApp.profile.runs")
    assert p.evaluate("Math.abs(document.querySelector('video').duration-12)<.06")
    p.evaluate("document.querySelector('video').currentTime=6.5")
    p.wait_for_function("!document.querySelector('video').seeking")
    shot(p, "prologue")
    p.keyboard.press("m")
    assert p.evaluate("document.querySelector('video').muted")
    p.keyboard.press("m")
    p.keyboard.press("Escape")
    assert p.evaluate("!testApp.audio.prologue && testApp.screen==='title' && !testApp.movie")
    action(p, "movie:prologue")
    p.wait_for_function("document.querySelector('video')?.currentTime>.1")
    p.evaluate("document.querySelector('video').currentTime=11.25")
    p.wait_for_function("testApp.screen==='title' && !testApp.movie")
    assert p.evaluate("!testApp.profile.runs && testApp.audio.song==='title' && !testApp.audio.prologue")
    finish(p)
    print("Prologue playback, title mix, mute, skip and natural return passed", flush=True)


def cinema(browser):
    p = visit(browser)
    action(p, "options")
    shot(p, "settings")
    action(p, "toggle:cinema")
    assert p.evaluate("!testApp.settings.cinema")
    action(p, "toggle:cinema")
    action(p, "back")
    action(p, "begin")

    def first(area):
        p.evaluate("name=>testApp.game.enter(name,'boss')", area)
        p.wait_for_function("testApp.screen==='intro' && document.querySelector('video')?.readyState>=2")
        # Freeze film time while the HTML nameplate fades in. Duelling the
        # guardian must never start in the background.
        p.evaluate("document.querySelector('video').pause()")
        assert p.evaluate("testApp.game.roomTime===0")

    first("foundry")
    p.evaluate("document.querySelector('video').currentTime=2.3")
    p.wait_for_function("!document.querySelector('video').seeking")
    p.keyboard.press("m")
    assert p.evaluate("document.querySelector('video').muted")
    p.keyboard.press("m")
    shot(p, "intro")
    p.keyboard.press("Space")
    p.wait_for_function("testApp.screen==='play' && testApp.game.roomTime>0")
    assert not p.evaluate("!!document.querySelector('video')")
    p.evaluate("testApp.game.enter('foundry','boss')")
    assert p.evaluate("testApp.screen==='play' && testApp.profile.encounters.keeper")
    first("ice")
    p.evaluate("testApp.suspend()")
    assert p.evaluate("testApp.screen==='pause'")
    action(p, "unpause")
    first("spire")
    p.evaluate("document.querySelector('video').play()")
    p.wait_for_function("testApp.screen==='play'", timeout=15000)
    p.keyboard.press("Escape")
    action(p, "guide")
    action(p, "tab:foes")
    action(p, "page:1")
    p.wait_for_selector(".replay")
    assert p.locator(".replay").count() == 3
    shot(p, "archive")
    action(p, "movie:widow")
    p.wait_for_function("document.querySelector('video')?.currentTime>0")
    action(p, "skip")
    assert p.evaluate("testApp.screen==='guide'&&testApp.page===1")
    action(p, "back")
    assert p.evaluate("testApp.screen==='pause'")
    action(p, "quit")
    action(p, "guide")
    action(p, "tab:foes")
    action(p, "page:1")
    action(p, "movie:keeper")
    p.wait_for_function("document.querySelector('video')?.currentTime>0")
    p.keyboard.press("Escape")
    assert p.evaluate("testApp.screen==='guide'&&!testApp.game")
    finish(p)
    print(
        "Guardian films, muted playback, skip, suspension, archive and first-time gating passed",
        flush=True,
    )


def reduced(browser):
    page = browser.new_page(viewport={"width": 1024, "height": 576}, reduced_motion="reduce")
    page.goto(URL)
    page.wait_for_function("!!globalThis.testApp")
    action(page, "begin")
    page.wait_for_function("testApp.game.roomTime>0")
    assert page.evaluate(
        "!document.querySelector('.curtain')&&!testApp.settings.flash&&testApp.settings.shake===0"
    )
    page.evaluate("testApp.game.enter('foundry','boss')")
    assert page.evaluate(
        "testApp.screen==='play'&&!testApp.settings.cinema&&testApp.profile.encounters.keeper"
    )
    page.close()
    print("Reduced motion and direct entry passed", flush=True)


def loadout(browser):
    p = visit(browser)
    action(p, "begin")
    p.evaluate("""async()=>{
       const {relics}=await import('/src/data.js');
       const g=testApp.game;
       for(const r of relics)g.grant({kind:'relic',id:r.id});
       g.player.arsenal=[{id:2,level:3},{id:5,level:2}];
       g.present();
    }""")
    initial = p.evaluate("testApp.game.save()")
    shot(p, "review-offer")
    action(p, "pause")
    action(p, "inspectSpell:2")
    shot(p, "review-spell")
    assert p.locator(".details .refrain").count()
    assert p.locator(".tray button").count() == 18
    action(p, "inspect:wick")
    shot(p, "review-relic")
    p.set_viewport_size({"width": 844, "height": 390})
    action(p, "inspectSpell:5")
    shot(p, "review-mobile")
    action(p, "guide")
    action(p, "tab:relics")
    assert p.locator(".found").count() == 6
    shot(p, "found")
    action(p, "back")
    p.keyboard.press("Escape")
    p.wait_for_function("testApp.screen==='offer'")
    assert p.evaluate("testApp.game.save()") == initial
    p.keyboard.press("p")
    p.wait_for_function("testApp.screen==='pause'")
    action(p, "unpause")
    assert p.evaluate("testApp.game.save()") == initial
    finish(p)
    print("All 18 relics, both spell details and return to unmodified choices passed", flush=True)


def limited(browser):
    p = browser.new_page(viewport={"width": 1280, "height": 720})
    p.errors_found = []
    p.on("pageerror", lambda e: p.errors_found.append(str(e)))
    p.add_init_script("""(() => {
       const denied=()=>{throw new DOMException('unavailable','SecurityError')};
       Object.defineProperty(navigator,'getGamepads',{value:denied});
       Object.defineProperty(window,'localStorage',{get:denied});
       HTMLMediaElement.prototype.canPlayType=()=>'';
    })()""")
    p.goto(URL)
    p.wait_for_function("!!globalThis.testApp")
    assert p.locator(".temporary").is_visible()
    assert p.locator('[data-act="movie:prologue"]').count() == 0
    action(p, "begin")
    p.keyboard.down("j")
    p.wait_for_function("testApp.game.player.count>2")
    p.keyboard.up("j")
    p.keyboard.press("Escape")
    p.wait_for_function("testApp.screen==='pause'")
    action(p, "quit")
    action(p, "continue")
    p.evaluate("testApp.game.enter('foundry','boss')")
    p.wait_for_function("testApp.screen==='play' && testApp.game.roomTime>.12")
    assert p.evaluate("testApp.game.area==='foundry'&&!testApp.canSave && !testApp.movie")
    finish(p)
    print(
        "Keyboard and tab-local checkpoint fallback without storage, gamepad access or video passed",
        flush=True,
    )


def screens(browser):
    p = visit(browser)
    action(p, "guide")
    shot(p, "guide")
    action(p, "tab:spells")
    shot(p, "spells")
    action(p, "tab:foes")
    action(p, "page:1")
    shot(p, "guardians")
    action(p, "back")
    action(p, "begin")
    p.wait_for_function("testApp.screen==='play'")
    p.keyboard.down("j")
    p.wait_for_function("testApp.game.player.count>=4")
    p.evaluate("Object.assign(testApp.game.player,{chargedSlot:1,refrain:1})")
    shot(p, "charged")
    p.keyboard.press("q")
    p.wait_for_function("testApp.game.player.refrain<1")
    p.keyboard.up("j")
    p.evaluate("testApp.game.gold(100);testApp.game.present()")
    shot(p, "reward")
    action(p, "roll")
    assert p.evaluate("testApp.game.player.gold>=85 && testApp.game.rerolls===1")
    p.evaluate("testApp.checkpoint()")
    p.reload()
    p.wait_for_function("!!globalThis.testApp")
    action(p, "continue")
    p.wait_for_function("testApp.screen==='offer'")
    shot(p, "restored-reward")
    action(p, "take:0")
    shot(p, "gates")
    p.keyboard.press("1")
    p.wait_for_function("testApp.game.depth===2")
    p.evaluate("testApp.settings.cinema=false")
    p.evaluate("""()=>{
      const g=testApp.game;
      g.enter('foundry','boss');
      g.gold(250);
      g.present();
    }""")
    action(p, "take:1")
    shot(p, "sanctuary")
    action(p, "buy:1")
    assert p.evaluate("testApp.game.shop[1].sold")
    action(p, "leave")
    p.keyboard.press("1")
    p.wait_for_function("testApp.game.depth===4")
    p.evaluate("""()=>{
      const g=testApp.game;
      Object.assign(g.player,{hp:1,ward:0,invincible:0});
      g.hitPlayer({x:0,y:0},1);
    }""")
    p.wait_for_function("testApp.screen==='defeat'")
    assert p.evaluate("!localStorage.getItem('bellworn:1:run')")
    shot(p, "lost")
    action(p, "retry")
    p.wait_for_function("testApp.game.depth===1")
    p.evaluate("""()=>{
      const g=testApp.game;
      g.depth=8;
      g.enter('spire','boss');
      g.startWave();
      g.kill(g.boss);
    }""")
    p.wait_for_function("testApp.screen==='victory'")
    shot(p, "daybreak")
    assert p.evaluate("testApp.profile.wins===1 && testApp.profile.bestiary.saint===1")
    assert p.evaluate("testApp.audio.playing==='guardian'")
    action(p, "endless")
    p.evaluate("testApp.game.gold(500)")
    p.evaluate("testApp.refresh()")
    shot(p, "endless")
    curse = p.evaluate("testApp.game.endless.curse")
    action(p, "curse")
    assert p.evaluate("testApp.game.endless.curse") != curse
    action(p, "quit")
    action(p, "continue")
    assert p.evaluate("testApp.screen==='rite' && testApp.game.endless.won===0")
    p.keyboard.press("3")
    p.wait_for_function("testApp.screen==='play' && testApp.game.endless.round===1")
    assert p.evaluate("testApp.game.wardMax===testApp.game.player.maxWard+3")
    p.wait_for_function("testApp.game.boss?.spawn<=0")
    shot(p, "endless-fight")
    p.evaluate("testApp.game.kill(testApp.game.boss)")
    p.wait_for_function("testApp.screen==='rite' && testApp.profile.streak===1")
    p.keyboard.press("1")
    p.wait_for_function("testApp.game.endless.round===2")
    p.evaluate("""()=>{
       Object.assign(testApp.game.player,{hp:1,ward:0,invincible:0});
       testApp.game.hitPlayer({x:0,y:0},1);
    }""")
    assert p.evaluate(
        "testApp.profile.wins===1 && testApp.profile.streak===1 && testApp.screen==='defeat'"
    )
    shot(p, "vigil-end")
    action(p, "title")
    action(p, "guide")
    action(p, "tab:record")
    shot(p, "records")
    finish(p)
    print(
        "Field guide, Refrain, reward reload, purchases, defeat, victory and soundtrack transitions passed",
        flush=True,
    )


if __name__ == "__main__":
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium"),
            headless=True,
            args=["--disable-dev-shm-usage"],
        )
        try:
            prologue(b)
            controller(b)
            mobile(b)
            screens(b)
            cinema(b)
            reduced(b)
            limited(b)
            loadout(b)
        finally:
            b.close()
