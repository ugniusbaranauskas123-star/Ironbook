# Ironbook — notes for Claude

- The app is plain HTML/JS in `index.html`; translations live in `lang/` (one array per language, same order as `lang/master.js`).
- **Every new or changed piece of visible text must be translated into all languages in the same update.**
  1. Add the English text to the end of `lang/master.js` (use `{0}` placeholders for numbers/names, never build sentences with `+`).
  2. Append the translation at the same position in every `lang/*.js` file (not `rev.js`). Natural wording, no gym jargon where the language has a normal word (Lithuanian: "ištvermės treniruotės", not "kardio").
  3. Run `python3 tools/i18n_check.py` — it must report 0 missing for every language before pushing.
- After changing files, bump the version (`Ironbook vNN` in index.html, `?v=NN` in index.html and sw.js, cache name in sw.js) so phones load the update.

## Look and feel — every new screen, sheet or button must match this
The owner wants new features to follow the current design and animations, never the old look.
- **Always black.** Dark theme only (no light mode): the dark variables in the `<style id="unslop">` block. Background `--bg` #09090b, cards `--card`, raised `--card2`/`--field`, hairline borders `--line`.
- **One accent: electric blue** `--ac` (#4d82ff), text-safe `--act`. Primary buttons = `button.pri` (blue). Selected chips/tabs blue. Green `--pos` only for "done/good", red `--neg` only for delete/errors.
- **No** gradients on buttons, no glows, no neon borders, no emoji as icons, no `!` in UI text, no greeting headlines. Icons are thin line SVGs (`class="ico"`, stroke 1.6).
- **Type:** Inter, weights 400–600 only. Numbers/figures (kg, kcal, reps, timers) in `var(--mono)` with tabular figures.
- **Spacing/radius:** 4px grid; cards radius 16 / padding 16; buttons radius 10; small buttons 8.
- **Motion:** one easing `var(--ease)`; press = `button:active` scale .97 (already global); sheets slide up (`#modal .sheet`), full-screen views slide in like `#fm.in`, pop-ups fade+scale like `#rt.in`. Durations 120–300 ms. No looping/bouncy animations.
- **Patterns to reuse:** bottom sheet `openModal(title, html)`; full-screen step view like `#fm`; pickers collect several items (tray + "Add N" button) instead of closing after one; ring progress like the calorie ring / rest timer.
- Translate every new string (see above) and test with `tools/i18n_check.py`; render the new screen in a headless browser and look at it before pushing.
