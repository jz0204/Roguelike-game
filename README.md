# Bellworn

![Bellworn with the Tidekeeper overlooking the flooded cathedral](docs/Title.jpg)

*The city drowned. The bells never stopped.*

An original single-player, top-down action roguelike. Climb from the flooded Tide Court to Eclipse Spire. When the Choir fills the screen with fire, ring your bell and send the whole volley back.

**[Play Bellworn](https://jz0204.github.io/Roguelike-game/)** · [Watch the 70-second gameplay trailer](https://raw.githubusercontent.com/jz0204/Roguelike-game/main/docs/Bellworn-Trailer.mp4)

## Play

Open **Bellworn.html** in a current desktop browser. The standalone release contains all the art, audio, fonts, and films. It works offline. If a downloads panel shows a preview of the code, save the file and open it in the browser itself. Use a keyboard, mouse, standard gamepad, or a touchscreen in landscape.

Click **Begin descent** for a fresh run. The line beneath Settings opens the difficulty, starting spells, and seed picker. **Pilgrim** gives you more room to learn, **Vigil** is the default, and **Eclipse** speeds up the Choir. The Daily button uses the UTC date as a common seed. A blank seed gives you a new route.

**Watch prologue** plays a short opening film. The three guardian reveals play on first encounter. Skip them with Space, Enter, Esc, a click, or a tap. Replay a guardian from **Field guide → Choir → page 2**. Movies use VP9 and Opus. The game bypasses them if the browser lacks support.

### Controls

| Action | Keyboard and mouse | Controller | Touch |
|---|---|---|---|
| Move | W A S D | Left stick | Drag left side |
| Aim and cast | Hold left click, or use arrow keys | Right stick | Drag right side |
| Auto-aim and cast | Hold J | Right trigger | Hold still on right |
| Dash | Space or Shift | A or left trigger | Tap the chevrons |
| Ring the bell | E or right click | B or right bumper | Tap the bell |
| Swap spells | Q or mouse wheel | Y or left bumper | Tap a spell |
| Pick a gate | Walk in, click, or press 1 or 2 | Walk in or use D-pad | Tap the gate |
| Pause | Esc or P | Start | Tap Ⅱ |

Use **1–3** to choose a card, **R** to reroll offers, **M** to mute, and **F** for fullscreen where supported. In menus, move with the arrows or D-pad, accept with Enter or A, and go back with Esc or B. On a settings slider, use left and right to adjust.

![The Tidekeeper dodging a spiral of fire in the Bell Foundry](docs/Foundry.jpg)

### Your first run

- Keep moving. Red segments are health. The blue ward absorbs hits and recovers after a few safe seconds. Dash through rings and sweeping rays.
- Cast freely to charge the second spell. When the small diamond lights up, swap. Your next cast becomes an empowered **Refrain** unique to that spell.
- Wait for a dense volley, then ring the gold bell. It reverses hostile shots and clears active hazards. Dealing damage helps recharge it.
- Shatter red crystals near foes. Collect obols from urns and fallen enemies for rerolls and sanctuary purchases.
- A new spell replaces the active slot. Switch slots before taking it to protect a favorite spell. Repeated spells upgrade to rank III.
- Trial gates add elite enemies and give two rewards. Defeating the first two guardians unlocks two more starting vows for later runs.
- Clear nine chambers for Daybreak. Continue into **Endless Vigil** to keep the build and face successive guardians under changing hazards. A loss there leaves your victory intact.

The pause menu shows your current seed, spells, and relics. Choose **View build** while looking at gifts, shopping, or preparing for another vigil to review a spell or relic without changing your choices. **Save & leave** keeps a single checkpoint, including open reward choices. The game also saves during play. Records, unlocks, and settings live in local browser storage. Use the same browser profile and file path to resume. Moving the HTML file, private browsing, or clearing site data can make the old save unavailable. When storage is unavailable, keep the tab open.

The game and trailer contain bright spell effects and lightning. In Settings you can disable lightning and screen flashes, turn camera shake down to zero, turn off automatic films, and change aim assistance, damage numbers, hints, or performance mode. Reduced motion is honored on first launch.

## Run from source

The source distribution includes the finished game assets. Use Node.js 22.13 or newer. The local server uses only Node built-ins.

```sh
npm start
```

Open [http://127.0.0.1:3000/](http://127.0.0.1:3000/). Set HOST and PORT to use another interface or port. The source entry point uses ES modules and needs HTTP. The standalone file can be opened directly.

```sh
npm ci
npm run check
```

The check command runs ESLint, the Node test suite, and the offline build. **npm run build** writes `dist/Bellworn.html`. **npm test** runs the simulation and media checks. **npm run format:check** checks source formatting.

### Deploy on Vercel

Import this repository on Vercel with the project root set to the repository root. The included `vercel.json` runs `node tools/site.mjs` with no dependency installation. The game loads at `/` and the web trailer is available separately at `/trailer.mp4`. To test locally, run `node tools/site.mjs` and serve `dist/site` over HTTP. The downloadable offline build remains separate.

### Developer map

| Location | Purpose |
|---|---|
| `src/game.js`, `world.js`, `enemies.js`, `endless.js` | Seeded runs, 120 Hz simulation, attacks, encounters, and rewards |
| `src/data.js`, `progress.js` | Balance, unlock rules, checkpoint and preference validation |
| `src/render.js`, `scenery.js`, `effects.js`, `ink.js`, `hud.js` | Projected 2.5D combat, animation, light, reflections, particles, and interface |
| `src/main.js`, `menus.js`, `controls.js`, `quality.js` | Game states, input, accessibility, and adaptive rendering |
| `src/audio.js`, `reveals.js`, `assets.js` | Adaptive music and ambience, sound effects, and skippable movies |
| `assets/` | Runtime art, music, fonts, and embedded movies |
| `tools/`, `tests/` | Local server, packaging, simulation pilot, and browser checks |
| `art/`, `trailer/` | Source rigs, procedural score, effects, 3D film sets, replay capture, and final edit |

For the optional media toolchain and browser tests, see [Production notes](PRODUCTION.md). Asset provenance and open licenses are listed in [Credits](CREDITS.md).

## License

The original game code is available under the [MIT License](LICENSE). Third-party assets and fonts retain the licenses listed in [Credits](CREDITS.md).
