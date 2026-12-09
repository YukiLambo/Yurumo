# Yurumo ゆるも — project notes for Claude

Yurumo (formerly "Squishy Lab") is Yuki's portrait mobile ASMR de-stress game: squishy toys, slime, tangle, mini games and calming sounds.
It is a **single static web app** — no build step, no framework, no server.

- Live site: https://yukilambo.github.io/squishy-lab/ (GitHub Pages, served from the `gh-pages` branch)
- Source of truth: this repo, branch `main`. Keep `gh-pages` identical to `main` (push both).
- There is also a Claude artifact copy (https://claude.ai/artifact/68tD7yTf8ae3sKyWU6JFgU). It is only updated from claude.ai chats, not from here — the GitHub site is the real one.

**Working style Yuki asked for:** be concise; discuss with Yuki before big UI/design changes; small fixes can just be done. Yuki is happy for Higgsfield (image/3D/audio generation) to be used, credits included, when it gives a better result.

## Files

```
index.html        the whole game: HTML + CSS + JS in one file (~330 KB)
sw.js             service worker, cache-first. BUMP the version string (yurumo-vNN) on every deploy
manifest.json     PWA manifest. Icons: icon.png (512), icon-180.png (iPhone home screen), favicon.png — fluffy winking brown-and-white kitten ("Q-1024.png", chosen by Yuki)
assets/
  sq/<id>.webp    tray / collection sprites for each squishy
  sq3/<id>.webp   24-frame turntable sprites (Play / Listen / Me cards)
  m3/<id>.json    3D model: {"v":1,"b":"<base64 YM1 binary>"}   (+ <id>.webp 1024px texture)
  matcap.webp     Higgsfield-made matcap used for shape-change shading
  glass0-3.webp   glass-wall collection textures (glass4/5 are referenced but missing)
  slime/s1,s3,s5,s7.webp   slime textures (rice cloud, pink butter, chocolate, matcha)
  sfx/            recorded sounds (see Sound)
tools/tests/      Playwright smoke tests (see Testing)
tools/3d/glbmap.json   squishy id -> Higgsfield 3D job id that produced each model
```

Persistent state uses `localStorage` keys prefixed `tidytouch_` (helpers `save(k,v)` / `load(k,default)`).

## App structure (inside index.html)

- Bottom nav: **Toys · Play · Listen · Me**. Toys has 4 tabs: **Crackle** (wax squishies) · **Squish** (soft) · **Slime** · **Tangle** (3D knot).
- Collection screen = the tiled **glass wall** (plum, olive, clear lilac, marble swirl, bubbly glass), squishies "frozen" in a grid.
- Look: macaron soft UI on cream, unisex (not Y2K). Font: **Yomogi** (Google Fonts, handwritten) everywhere in the app, Zen Maru Gothic as fallback — except the top-left "yurumo / ゆるも" logo (`.ylogo`), which keeps its original Helvetica Neue / Noto Sans JP lettering. Logo is a plain dark lowercase "yurumo" wordmark with small grey "ゆるも" under it (MUJI-like).
- Removed on request: custard bun (yolkbun) and strawberry daifuku — do not bring back.

### 3D toys (`View3`, WebGL1)
- Real Higgsfield-generated 3D models (`M3.load(id)`: 12 s timeout + 1 retry, never caches a failure; falls back to the 2D `play2` if WebGL/shader link fails).
- YM1 binary: header `"YM1\0"`, `nv` u32, `ni` u32, min xyz f32, max xyz f32, then u16-quantized positions, u16 uvs, u16 indices.
- Controls: one finger drag = free 360° rotate (with flick inertia, **no auto-rotation**); hold still = press; two fingers = stretch.
- Shader: dents (`dn[4]`, shared press dir `dd[4]`), squash/stretch matrix, soft wall clamp (shapes flatten against the screen edges, never go outside), Voronoi plate map for wax, matcap shading. Avoid GLSL ES 3 functions (e.g. `tanh` — use the custom `th()`).

### Wax squishies (Crackle) — behaviour Yuki signed off
- Each item has one wax shell over **clay** inside (inner colour per item, marbled with the wax colour).
- Crack size follows real pressure (Touch.force / pressure / contact size) or hold time: tap = small crack, ~0.45 s = medium, ~0.95 s = big shatter. Phone vibrates a little, scaled by crack size.
- Cracks do **not** spread by themselves; cracks/plates only move while pressing. A long press must not make cracks wander.
- Wax chips fall **silently** and vanish mid-air (before reaching the floor). Shading sits around the item, not on the floor.
- Peeled spots show matte clay and can't crack again; pressing peeled clay knocks off nearby cracked wax.
- Only fully soft when the wax is mostly gone (>90% → clearWax).
- Clay is **plastic**: dents stay (moulding, no bounce-back). Stretching is allowed only when <50% wax remains, and is baked permanently.
- Fingerprints on bare clay: clean, realistic, drawn in the clay's own colour (not grey/dirty).
- ↻ resets wax, cracks and shape.

### Wax textures
- Every wax squishy's texture has its Higgsfield source picture baked onto the front (tools/3d: fit.py finds the matching view, dobake.py paints it, back side colour-matched). Each opens on that picture side via `START` quaternions in play3. Source picture ids are in the Higgsfield history (gpt_image_2_6, 4–6 Dec).

### Soft squishies (Squish)
- Yuki preferred the earlier soft look: fine surface grain, soft rim light, deeper dent with a slight puffy rim (pushed in one shared direction so patterns never fold/shard). Shader flag `sft`.
- Slow memory-foam rebound. Keep the original texture/pattern and colour when pressed (no folding, no colour wash), especially breads.

### Slime (`playSlime`, full screen)
- WebGL deformable grid filling the whole screen; tabs/name/tray float on top.
- Tap/hold = dent (deeper with time/pressure, rim piles up); drag = material moves with the finger, leaving grooves/swirls that relax slowly; **any number of fingers** — every pair moving apart thins/stretches the slime between them.
- `SLIMES_ALL` holds 8 types with per-type gloss / holo / clear / bounce / viscosity; `SLREADY` sets which show.
  Koi pond, Lost in space (holo), Midsommar (sequin) and Lavender meadow currently load their textures from Higgsfield's CDN (`url:` field, CORS ok, cached by sw.js). **TODO:** download those 4 PNGs, shrink to 720×1280 webp (Koi: crop to the middle 78%), save as `assets/slime/s0,s2,s4,s6.webp`, and drop the `url:`/`crop:` fields.

## Sound
- Web Audio. `SFX` object loads recorded samples from `assets/sfx/` (falls back to the CDN, then to the synth). `SFX.play(name,{off,dur,gain,rate,lp,pan,att})`.
- `clay1.mp3`, `clay2.mp3`: earlier soft clay squishes. `claySpr.mp3`: 8 clay presses (sprite, offsets in `SFX.spr`) — current clay sound, played **soft**: lowpass ~1.5–2.2 kHz, 35 ms attack, slightly lower pitch, random clip/no repeat, pitch varies a little with press position/angle.
- Wax crack = the original crisp synth crackle (`waxSnap`) **plus** a quiet recorded snap underneath (`crkS` small / `crkL` big). Yuki wants the crisp crack kept, quieter overall, small vs big slightly different.
- Clay must sound clearly different from the crack: smooth, soft, wet — no ticking, no punchy hits, no "liquid bubbly" effects.
- `slime.mp3`: hands-on-slime foley sprite (segments listed in `SEG` inside `playSlime`: poke / pop / gpop), generated with Higgsfield Seed Audio from Yuki's reference reel.
- iPhone haptics use the iOS 18 `<input switch>` tick trick and only fire inside gesture events; Android uses `navigator.vibrate`.

## Review rule
Yuki wants to **see test results before anything goes live**: build a separate test page (e.g. the private "Yurumo TEST" artifact) or screenshots, get approval, then deploy.

## Deploy checklist
1. Edit `index.html` (and assets).
2. Bump `const V='yurumo-vNN'` in `sw.js` (currently v36), or phones keep the old cached version.
3. Run the tests (below).
4. Commit, then `git push origin main && git push origin main:gh-pages`.

## Testing
Headless Chrome via Playwright with software WebGL:
```
pip install playwright && playwright install chromium
python3 tools/tests/tdbg.py      # shader compile/link errors -> prints [] when clean
python3 tools/tests/t3e.py       # 24 wax presses + hold on a 3D wax item
python3 tools/tests/tslime5.py   # slime with 5 fingers
python3 tools/tests/twall.py     # stretch against walls + reset
python3 tools/tests/tv2.py       # every tab
```
Env vars: `YURUMO_URL` (default: this repo's index.html), `CHROME` (path to a Chrome binary), `OUT` (screenshot folder, default /tmp).
Missing-file errors for glass4/5 and a few `assets/sq/s*.webp` are known and harmless.

## Still open
- Bundle the 4 CDN slime textures (see Slime TODO).
- Marble and bubbly glass textures (glass4/glass5) were never finished.
- Some soft squishies still have no 3D model (mangosteen, watermelon sorbet, mochi, pineapple bun, pudding, marshmallow…).
