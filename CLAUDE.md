# Ironbook — notes for Claude

- The app is plain HTML/JS in `index.html`; translations live in `lang/` (one array per language, same order as `lang/master.js`).
- **Every new or changed piece of visible text must be translated into all languages in the same update.**
  1. Add the English text to the end of `lang/master.js` (use `{0}` placeholders for numbers/names, never build sentences with `+`).
  2. Append the translation at the same position in every `lang/*.js` file (not `rev.js`). Natural wording, no gym jargon where the language has a normal word (Lithuanian: "ištvermės treniruotės", not "kardio").
  3. Run `python3 tools/i18n_check.py` — it must report 0 missing for every language before pushing.
- After changing files, bump the version (`Ironbook vNN` and `?v=NN` in index.html, `V` in sw.js) so phones load the update.

## Look and feel — every new screen, sheet or button must match this
The owner wants new features to follow the current design and animations, never the old look.
- **Always black.** Dark theme only (no light mode). Background `--bg` #0a0b10, cards `--card` #15171f, blocks inside a card `--card2`/`--field` #1e212b, frames `--line` rgba(255,255,255,.08). All colours: see "Colours and empty states" at the end.
- **One accent: blue.** Filled buttons `--ac` #2b66f0 with white text (`button.pri`, selected chips), blue text `--act` #8ab0ff, blue lines and marks `--hi` #4d82ff. Green `--pos` only for "done/good", red `--neg` only for errors and delete text, amber `--over` for "over the target".
- **No** gradients on buttons, no glows, no neon borders, no emoji as icons, no `!` in UI text, no greeting headlines. Icons are thin line SVGs (`class="ico"`, stroke 1.6).
- **Type:** Inter only (the owner does NOT want a square/monospace font), weights 400–600. Numbers use Inter with `tabular-nums`.
- **No "tap again to confirm".** Local deletes happen at once and show an Undo toast (`arm()` does this). Only irreversible online actions (delete account, delete photo, remove client, leave coach, reset profile, replace with a backup) ask once in a bottom sheet.
- **Spacing/radius:** 4px grid; cards radius 16 / padding 16; buttons radius 10; small buttons 8.
- **Motion:** one easing `var(--ease)`; press = `button:active` scale .97 (already global); sheets slide up (`#modal .sheet`), full-screen views slide in like `#fm.in`, pop-ups fade+scale like `#rt.in`. Durations 120–300 ms. No looping/bouncy animations.
- **Patterns to reuse:** bottom sheet `openModal(title, html)`; full-screen step view like `#fm`; pickers collect several items (tray + "Add N" button) instead of closing after one; ring progress like the calorie ring; the rest timer is big numbers with a shrinking line (v78).
- **Supersets:** `ex.ss === true` = done together with the exercise above it (templates and sessions). Remove exercises with `exDrop()`, never a bare `splice`, so links stay right. The guide works in rounds (`fmSteps()`).
- **Workout editor:** `edOpen(id)` / `edNew()` is the only place where workout days are edited. Meal plans changed by hand get `edited=true` so a profile change does not delete them.
- **Day screen:** the Today screen shows any day. Everything on it must read and write `day()`, never `today()` (`VD` = the open day, see "The open day and planned food"). Workouts for an earlier day get `past=true` (no rest timer).
- **Number fields:** `type="text"` + `inputmode`, never `type="number"` (iPhone cannot select inside it); the first tap selects the whole number.
- Translate every new string (see above) and test with `tools/i18n_check.py`; render the new screen in a headless browser and look at it before pushing.

## Home screen (Today) — new design system, v64
The owner approved this look. Screens that have it: the `NEW_UI` list (today, diet, train since v68, body since v69, coach since v70, more (Me) since v71). The step-by-step guide `#fm` and the rest timer since v78. The sign-in screen since v79, the first setup since v82. No screen is left in the old look.
- Code: `<style id="home">` (tokens + rules), `V.today`, `rings()`/`ringsRun()`, `homeSkel()`, `homeIn()`, `homeLeave()`; tap feedback and springs in `motion.js`. Everything is scoped to `html[data-scr]` (set only for `NEW_UI` screens), `.hm`, `#modal.h` (sheets opened from them) and `.toast.h`, so other screens are untouched.
- One blue button per screen once something is eaten (nothing eaten yet: see v110) (`.pri`): the workout; "Add food" only when there is no workout to start. Macro rings: protein blue, carbs cyan, fat violet. Type 12/14/16/20/30/44, space 4/8/12/16/24/32, radius 12 controls / 20 cards, touch targets 44px+.
- Motion: enter 240 ms + 12px, 45 ms apart, max 8 · exit 160 ms · press .97 in 120 ms, spring back (350/32) · sheets spring 350/32 · success pop spring 400/18 · rings 320 ms by rotation. Animate transform and opacity only, no animation library. Reduced motion = fades.
- **Keep it smooth (v65):** never change text, size or SVG on every frame while cards move. Rings are HTML halves rotated with `element.animate` (graphics chip), the number counts only after a change on the same day, only blocks on screen animate (`homeSeen`), the new day is built while the old one fades (`homePre`), no `backdrop-filter` on this screen. Check with a 6x slowed processor: under 16 ms of work per frame.
- A redraw of the same day must not replay the entrance; only new items move (`homeIn`).
- Loading = skeleton built from the real layout (`homeSkel`). Empty and error texts say what to do next.

## Diet and Train in the same system (v68)
- Wrapper `.hm.dt` (Train adds `.tr`). Blocks that enter: class `en` + `--n`; things that should move when they are new: `data-key` (never `data-k`, the actions use it). `scrState()`/`scrIn()` compare before and after a redraw; tabs are `segN()`, bars `barsN()`, empty states `emptyN(icon, text)`.
- Deletes fade first with `goneThen(b, selector, run)`; it handles one delete at a time on purpose, because the buttons carry list positions.
- Unfinished workout: the one blue button is "Step by step", "Finish workout" when every set is ticked, "+ Add exercise" when there are no exercises. Ticked sets are green.
- Long Train lists use `lazyList` with smaller portions (`LZ_N`: exercises, history, workout days). A finished list stays complete after a redraw, so the scroll never jumps.

## Body and photos (v69)
- Wrapper `.hm.dt.bd`. The trend line is drawn after `settleIn()` and fades in once (`svg.late`); `.fig` keeps its place and never takes touches.
- The photo grid uses small copies: same folder, name `.t_<photo name>` (`thName()`), made on upload and for older photos by `thumbsFor()` while Body is open. Names that start with a dot are never photos. Whoever deletes a photo must delete its copy too. If a copy is missing or fails, the photo itself is shown.
- Signed links are reused for 50 minutes (`signed`); pictures already on screen are moved into the new drawing (`phKeep`), so nothing downloads twice or blinks.
- `PHERR` = photos could not be loaded: say so and offer "Refresh", never "No photos yet".

## Clients (v70)
- Wrapper `.hm.dt.cl`; list `clCard()`, loading places `clSkel()` (as many as last time, `clCount`), one client `coachDetail()`. There is no search or filter on this screen.
- A client's data is only valid inside `withS(c.data, fn)`. Anything drawn later (a lazy row, an opened meal plan) must use ready values or call `withS` again.
- `CLERR` / `coachPH[id]===null` = could not be loaded: say so and offer "Refresh", never "No clients yet".
- `loadClients()` draws only after `settleIn()`. Photo tiles are shared with Body: `phTiles(list, own)`.

## Me (v71)
- Wrapper `.hm.dt.pf`. Language, account, profiles and goals are drawn at once; the cards in `ME_LOW` come after `settleIn()`, one per frame (`meFill`), into empty places of the same height (`mep`; heights remembered per language and width). A new lower card needs an entry in `ME_LOW` and in `meCard()`.
- Once everything is drawn (`meFull`), a redraw draws everything at once, so the scroll never jumps. Values never depend on the lower cards: fields read `S` and save on `change`.
- Keep the version text exactly `Ironbook vNN`.

## Saving, sign-in rule, restart during a workout (v72)
- `store()` is the only place that writes the data to the phone. If it fails, `#savew` stays on screen until it works. Never write `KEY` anywhere else and never swallow the error.
- Fields with `data-c` are saved on every keystroke (`typed()`), so `C[...]` must be safe to call often; only `change` may redraw. Empty is never saved while typing. On leaving, an empty field gets its old value back, except `mayClear()` (notes, program name, "auto" fields).
- Guide numbers are drafts (`x.dw`, `x.dr`) until "Done", because reps in `x.r` make a set count when the workout is finished. Finishing removes drafts and `t0`.
- **Sign-in rule (owner's decision):** without "Remember me" closing the app or 2+ minutes in the background signs out, but never during a workout (`wkLive()`: started under 6 hours ago, not an earlier day). `authMove()` moves the sign-in between session and phone storage when that changes. Sign out only with `outNow()`: it works at once and without a connection; `authDead` stops an old sign-in from coming back.
- Guide and rest timer live in `ironbook.workout` (this phone only, not synced): `wkKeep()` after every change, `wkResume()` once after the first draw. `tDone` = the rest ended while nobody was looking: shown until dismissed. The timer always stops when the workout is finished or discarded and after the last set (v74).

## Every day starts fresh (v73, owner's decision)
- `S.active` = the workout open now. `S.open` = unfinished ones, each shown only on the page of its own day (`openCard(a)`). Never block today because of an older workout, and never delete one silently.
- `wkDay()` parks an old `S.active` and brings back today's; it runs when Today is drawn, on every menu tap, on start and when the date changes (`newDay()`). It must not run before the account data is loaded (its `save()` would look newer than the server). `wkTake(id)` opens a parked one, `wkPark()` puts the current one away.
- A workout that runs past midnight stays open until 4 in the morning (`wkOld`).

## Finished by mistake (v75)
- `A.finish` keeps the workout as it was in `S.last` (a copy from before "I did every set" changed it: `finCopy`). `wkReopen(id)` puts it back; without a copy it is rebuilt from the saved sets and the workout day. Offered as Undo in the message and as "Continue this workout" (`reBtn`) on today's finished workouts only.

## Back in the guide (v76)
- `fmHist` = steps in the order they were done or skipped (kept in `ironbook.workout`), `fmAt` = the step the person went back to. `fmback` turns a done step into drafts, so it does not count until "Done" again. Every new way to finish or skip a step must call `fmLog(key)`.

## Step-by-step guide and rest timer (v78, approved in a preview)
- Styles: `<style id="guide">`. Everything that is pressed is in `.fmdock` at the bottom (numbers, Done, Back/Skip, rest buttons `#fmrb`); reading is above it in `.fmbody`. Nothing important at the very top. A superset keeps its numbers beside each exercise, in the scrolling part.
- Numbers `.stp`: "102.5" must be whole at 320–430 px, also with the keyboard open. `fmFit()` gives the guide the free part of the screen (`visualViewport`): `.kb` = keyboard open, `.low` = little room left; Back/Skip and the rest buttons are hidden meanwhile.
- Rest: `#fmrt` in the guide, `#rt` (sheet, shows what comes next, `rtNext`) and `#timer` (bar) in the list. The line is one animation for the whole rest (`restBar`), started again only when the end time changes; never redraw it in `tick()`. `fmRest()` shows and hides the rest, the exercise slides.
- Tapping an exercise opens its sets (`fmSets`): `fmpick` chooses one (`fmAt`), `fmdel` removes one with Undo. A finished set that is opened stays finished (`fmRe`), its numbers are saved directly and "Done" starts no rest. Step keys are `first exercise-set`: whoever adds or removes a set in the guide must call `fmShift()`, otherwise Back and Skip point at the wrong set.
- The timer has no pause and the guide has no notes field (notes are in the list): do not add them unless he asks.

## Sign-in and sign-up (v79, card design and all states v80)
- Styles `<style id="gate">`, screen `V.gate()`, drawn by `gateDraw()` (keeps what was typed, the entrance plays once). `gateMode`: in, up, fp (forgot password), fs (link sent), cf (confirm the e-mail). `newLook()` gives sheets and messages over it the new look. Every e-mail or password field has its name above it: `fld()` / `pwf()` (with the eye); never a placeholder alone.
- in <-> up: only parts marked `data-gx` change (`gateSwap()`), the fields are never replaced. Every other change: `gateTo(mode)`.
- Errors: `fErr(id, text)` under the field, `gErr(text)` above the blue button, server answers through `signErr()`. Each one says what to do next. Never show the server's own words. A brand name inside a translated pattern needs the invisible mark (`Apple\u2060`), otherwise Lithuanian shows the fruit.
- Waiting: `gWait(button, text)`. The sign-in screen stays, with "Signing in…", until the data is here. `gateSkel()` = the screen is not ready yet.
- Keyboard: `gateFit()` gives the screen the free part; `.kb` keeps the fields and the blue button, `.low` = little room.
- Language sheet (`langModal`): chosen language first, then the phone's languages, then the rest in two columns.
- There is no guest mode (owner's decision: an account is required).
- **Terms and privacy**: 36 pieces per language at the end of `lang/*.js` (`LEGAL_T`), drawn by `legalHtml()`. Change all 30 languages and the date in `LEGAL` together; `{me}`, `{bk}`… are filled with the app's own menu names. `privacy.html` and `terms.html` are the public English copies: change them too.

## First setup and "Edit goals" (v82)
- Styles `<style id="setup">`, screen `V.onb`, wrapper `.wz`; `W.edit` = opened from Me. One question per screen, see the last section. The blue button is in `.wzd`, errors above it through `wErr(text, ids)`, never a toast.
- Answers of an unfinished first setup are kept in `ironbook.setup`, one draft for each account (or profile): `wKeep()` after every change, `wInit()` restores, `wDrop()` when it is finished or the account is removed. Never in edit mode. With a draft the setup also opens and can be finished without a connection.
- Steps change through `wLeave(fn)` (160 ms); `wBusy` stops double taps. Keyboard: `gateFit()` works for `.wz` too.
- Beginner plans choose exercises at random: to compare versions, fix `Math.random` first.

## Larger text, delete and finish sheets (v81)
- `textScale()` (first script in the page) reads the phone's text size, 100–130 %: `--fs` for ordinary text, `--fb` for titles and numbers from 24 px (half the growth). **Every font size is written `calc(Npx*var(--fs))`, never plain px.** `html.txl` = larger than 110 %: things side by side move to their own rows (`<style id="fine">`, block `@fit`). Test new screens with `textScale(1.3)` at 320 px. Do not name a state class on `<html>` like an existing class (`big` was one).
- Menu labels: `fitNav()` gives each label the room it needs and lowers the size only when all together do not fit. Tabs (`.seg`) wrap to a second row, words are never cut.
- Irreversible actions: `arm()` + `HARDT` say exactly what goes away and what stays; red `.kill` (`--kill` #c8323f, white text), dark `.keep` = Cancel. "Finish workout" uses the same `.ask` layout: blue = main choice, outline = back to the workout.
- Activity in Me opens a list (`actpick`/`actset`), because a select cuts the text.

## Opening without internet and syncing (v77)
- **The phone's copy opens first, always.** `bootOpen()` sets `USER`/`ME` from the phone (`ironbook.me`, saved by `setMe`) and draws; the server is asked afterwards (`sync()`). Never wait for the network before the first drawing, never show sign-up when the phone knows an account (`ironbook.known`).
- `NOTOK` = no usable sign-in: the data stays, "Sign in to sync". `NOCON` = no connection or no answer for 4 s. Both, and `S.conf`, are shown by `netDraw()` as the thin line on top of the menu; a tap opens `netSheet()`. No connection must never sign anyone out.
- Without "Remember me": offline (or the server silent for 3 s on the sign-in screen, `gateProbe`) the data opens; online the old rule holds.
- Every read checks `authed()` first: without a sign-in the server answers "empty", not "error". Network answers go through `late()` (time limit).
- `sync.js` joins data record by record against a base of fingerprints (`ironbook.sync.<account>`). Changed on one side: that side. Changed on both: this phone's version is used and the other is kept in `S.conf` for the person to choose; food of one day is joined item by item. A new list in `S` must be added to `LISTS`/`MAPS` there, otherwise it is joined as one value.
- The server takes a write only if `updated_at` is unchanged (compare and set). What was sent is remembered (`m.s`) in case the answer is lost. The base is never written when the data itself could not be saved. `save()` is still the only way to mark a change (`_t`).
- Joining waits while a sheet, a field, an Undo message or the goal setup is open (`uiBusy`).
- Sign out by the person = `leaveNow()`: synced data is removed from the phone, unsynced changes stay hidden (bound by `cloud`) until the same account signs in. Sign out by the rule = `outNow()`: data stays. Another account never sees them; `myAll()` keeps them out of the backup file.
- Data that cannot be read: `DEAD` blocks `store()` and shows `deadScreen()`; never replace it silently.
- `sw.js` answers from the phone's copy; a new version is downloaded whole, checked (`Ironbook vNN` in the page) and then takes over. A new file must be added to `F` there. Bump `V` in sw.js (one place).

## Reset and backup stay with the account (v83)
- A profile belongs to the account in `.cloud`. Whoever replaces `S` with other content must use `keepOf(old, new)` (keeps the account, the reset time, the photo consent). Never put a profile without `.cloud` on screen while somebody is signed in.
- `.rst` = when the profile was reset. `inUse(p)` (= finished setup or reset) is the test for "this is real data, sync and open it", not `.onb` alone. A reset goes to the server at once as an empty profile; other phones join it through the base: old records go, their own new ones stay.
- Who signs in gets only their own profile, an empty one (`unused`) or data made before the first sign-in on this phone (`.pre`). A leftover profile without an account is never given away, shown or deleted.
- `restore()` only opens a sheet (whose backup, when saved, now / in the backup); `bkok` replaces. Only a backup of the signed-in account can be restored; another or an unknown one is refused with the reason. Backups hold `acc` (account, e-mail, date) and only the own profile.
- `.ask` sheets scroll; test long ones at 320x568 with larger text.

## Small fixes (v84)
- Messages on screens with the menu sit at the bottom (`toastAt`), above the menu, `#timer` and `#netb`; those are fixed, so use `offsetTop`, never `offsetParent`. `toastMove()` runs when they appear. Messages never take taps except their button.
- Numbers shown to people go through `nf()`, dates through `fmtD()` / `NLOC()` (Gregorian, Latin digits). English numbers inside translated patterns ("5,000") are reformatted by `trFind`.
- The client's nutrition table is stacked by `clFit()` when the numbers or a word do not fit; `#btt` hides over fields and small buttons (`under()` in motion.js).

## Small fixes (v85)
- Guide sets list: name, numbers and "Now" are in `.fmt` (wraps); a name keeps at least its longest word (`min-width:min-content`), never `overflow-wrap:anywhere`.
- New food form: names above the fields (`label.f for=…`), inside only a unit; one column at ≤374 px with larger text. `html[data-scr] #scr` has a bottom scroll padding so a focused field stays above the menu.
- Measure placeholders with their own font (`getComputedStyle(input,'::placeholder')`) against the inner width (minus padding).

## Screen changes (v66) — keep them smooth
- `render()` builds and translates the new screen off screen, then inserts it once. Never insert first and translate after; call `trFlush()` before `trObs.takeRecords()` so waiting messages still get translated.
- `trText` remembers results per language table (`trMem`); `setLang` clears it. Do not cache translated text anywhere else.
- `go()` scrolls to the top before drawing. Heavy extras wait for `settleIn()` (450 ms): more foods (`lazyWatch`/`lazyMore`), photos (`photoSrc`). Search, filter and sorting always use all foods; only the drawing is in portions.
- Photo places use the remembered number of photos (`phCount`), so nothing below moves.
- `reveal()` in motion.js: measure all cards first, then change them; only visible cards animate, max 8; hidden ones must not animate (`.card.rv:not(.in)`). `html.moving` switches the menu blur off for 600 ms.

## Sheets (v67) — keep them smooth on iPhone
- **Never use CSS `linear(...)` curves for movement.** iPhone (WebKit) runs them on the page thread, so they stutter whenever the page works; Chrome does not show this. Springs are written as plain keyframes by `spring()` in motion.js. To imitate iPhone in Chrome, start it with `--disable-threaded-animation`.
- `openModal` builds, translates and paints the sheet while it is invisible (`.prep`), then moves it two frames later. Nothing may be added while it moves: use `sheetAfter(fn)`. Open the keyboard with one plain `setTimeout(..., KEYB_MS)`.
- Long lists in sheets and on Foods use `lazyList`/`lazyWatch` (14 rows, then 30 at a time). After replacing a list's HTML, always call `lazyWatch(id)`.
- Animate only transform and opacity: never background colour, blur, shadow or height.

## Every update — fixed routine (the owner relies on this)
1. Make the change following the rules above.
2. Run `python3 tools/i18n_check.py` (0 missing everywhere) and a headless-browser pass over the changed screens (no old colours/emoji/console errors); look at the screenshots.
3. Bump the version, push, and add a row at the top of `CHANGELOG.md`: version, date, what changed, which checks ran and their result, phone status ⏳.
4. Tell the owner (in Lithuanian): the version number, what changed, screenshots of changed screens, what was checked, what could NOT be checked, and what to try on the phone.
5. When he replies that it works on his phone ("Patikrinta vNN"), mark that row ✅; if he reports a problem, mark ❌ with a short note and fix it in the next version.

## Beginner plans (v86 preview, branch `pavyzdys-treniruotes-pradedantiesiems`)
- Exercises a beginner plan may use are in `BG_POOL` (per place) and `BG_META` ('pattern|joints|kind'). A new exercise needs both. "Home" = body only (no dumbbells, no rope).
- `bgStrength()` fills slots (K knee, P push, H hip, R pull, V/U vertical, …); a slot with nothing left takes the next pattern in `BG_ALT`. Pain joints are never used; dislikes only when there is another choice. Never the same exercise twice in one day. Sets: `bgBudget()` = (T−8)/2.75, max 12; 2 days × 30 min uses supersets so each main movement gets 6 sets a week.
- No generated plan without `bgAllowed(p)`: `genOk(p)` (see the age rule), health check answered, a "yes" only with the doctor tick. Existing plans are never rebuilt because of this.
- **Health stays on the phone:** the result (`hc`) and painful areas (`pain`) live in `ironbook.health` per account/profile (`hGet`/`hSet`/`hDrop`), never in `S`; `noHealth()` strips them from every upload and from client data a coach loads. Answers and painful areas are never saved in the setup draft (`IB_FLOW.draft`). Edit mode does not ask again unless "Check again" (`hre`); the date changes only when answered again or the doctor tick is added.
- **No silent plan change:** in Edit goals a changed beginner key only opens `bgPropose()` (diff + reasons from `bgWhy`); `bgnew` applies with Undo (keeps template ids and locks), `bgkeep` keeps. `bgKeep()` keeps main exercises while the plan is <28 days old (`gen`) and locked ones (`e.lock`, editor button `edlock`) always.
- `BEG()` (= beginner program) gates the new progression, `brk()`, the RIR rows and the pain button; everyone else keeps the v85 rule (`STEP0`). Unknown RIR is stored as `'?'` and never counts as reaching the target.
- Pain replacement (`painAlt`) = same pattern only, not loading any painful place, not disliked, from the person's own place; otherwise none. In a superset only the painful exercise is stopped (`x.off`, `stDone` ignores it).
- Minutes = `bgParts()` (warm-up 5+3, 45 s per set, 2 / 1.5 min rest, superset round + 30 s change + 1.5 min rest, no rest after the last set); `bgStrength` cuts sets, never the time.
- Progression: `progress()` +2.5 % upper / +5 % lower, rounded to `STEP()`, at least one step; RIR under `RIRT()` = stay; first set under the range twice = −10 %. `brk()` = break advice. Guide RIR is a draft (`x.dq`) until Done (`x.q`). Pain "strong" marks the rest of the exercise `x.off` (not steps, dropped on finish).

## Finished workouts never disappear (v87)
- `wkReopen` puts `fin` into the open workout: the finished record and the exercises as they were at that moment. When it is put aside (`wkPark`: new day, another workout) `wkBack` returns it to `S.sessions` by itself: untouched = exactly the finished record, changed = with the changes (`wkFinal`): each set knows its place in the finished record (`fk`, set by `wkTag`, removed by `wkClean`), so a set that is only unticked gets its finished numbers back and only a removed one stays away. An earlier day's workout undone today stays open until tomorrow (`fin.d`). `fin` must be in the record, not in `S.last` (not synced). Discard after reopening = back as it was finished.
- A workout that was never finished still waits in `S.open` on its own day (v73). It is shown, not changed: `histView` lists `wkUnf()` with the tag "Unfinished", the day page lists its exercises (`exLines`).
- Last weights come from `lastInfo` / `lastInfo2` / `lastSets`, all through `wkDone()` = finished workouts + ticked sets of `S.open`. Never read only `S.sessions` for them. `did(x)` = the set counts: reps, or the weight of a ticked set. `setsTxt` shows "60 kg" when there are no reps.
- Test before every release that touches workouts or syncing: `python3 tools/workout_test.py <folder with v86, git archive origin/backup-v86>` (it needs a version with the old bug) (made-up server, two phones, two accounts, offline, midnight, real upgrade through `sw.js`).

## Age rule (v88, owner's decision)
- One rule, in `planner.js`: `ageState(a)` = none (empty, 0, over 100) / low (under 16) / teen (16–17) / ok (18–100); `genOk(p)` = 18+ and no `u18`. `targets()`, `generate()` and `swapMeal()` return `null` without it, so pass `age` and `u18` and handle `null`. Never write another age test.
- Under 18: only the person's own log (training, food, weight, photos, coach, own workout days and own meal plans). No generated plans, targets, deficit or ready-made programs, also not on the coach's screen. A new screen or action that generates or shows a target must check `genOk`; `ageBox()` is what is shown instead.
- `S.profile.u18` = was under 18 here (`uMark`, set in `migrate` and `save`). It goes away only in `onbsave` after the health questions and the last button ("Turn on plans and targets"). A new setup after a reset asks the same questions while the mark is there (`wUp`). Old plans, own days, log and saved targets are never changed by a lower or higher age; saved targets are only hidden.
- Setup under 18: age and what they log, nothing else (`IB_FLOW.path`). In Me (`setAge`): 0 or over 100 is not taken, under 18 counts at once when the field is left; while typing only 18+ is saved.
- **The mark and syncing:** data from the server goes through `migrateR`, never `migrate`: a mark added there would get into the base as if the server had it, would never be sent and would later count as deleted. The phone's copy is marked after joining (`sync1`, `loadMe`, at start `migrateP`) as a change of its own, so it is sent once. In `sync.js` a missing `profile:u18` is only lost by an older version and stays 1; taking it off writes 0. It is never a question in `S.conf`.
- **Age before an account:** in sign-up mode the card `#gagc` (field `#gage`) is above the ways to sign up; under 16 or an impossible age: no `signUp`, Google and Apple do not open. The card is always in the page and only hidden or shown by `gateSwap` (never replaced, not `data-gx`). **In sign-in mode Google and Apple can still make an account for someone new**, because nobody knows it before they answer; there the setup stops under 16 (`W.step='low'`): nothing is saved, "Delete account" only by the person's own tap.
- The typed age waits in `ironbook.signupage` (this phone only, with the e-mail it was typed for): `ageHold`, `ageHeld`. The setup fills it in and removes it as soon as its own draft has it; it is also removed when the account already has data, the e-mail is another one, or sign-up fails.
- Test: `python3 tools/age_test.py <folder of the version before>` (17 → 18 is walked 5 times for each answer, `AGE_REPEAT`) and `python3 tools/age_sync_test.py <folder of the version before>` (two and three phones, one of them old, one offline).

## Typed weights, last weights, another program (v89)
- `x.ty` on a set of an open workout = the person typed its weight (value = the number that was there before; `wkTy(x)` sets it in `setw`, `fmDraft`, `usew`, `fmback`). Every new way to type a weight must call `wkTy`. A weight filled in by `mkEx` has no `ty`.
- Finishing (`wkClean`) keeps a typed weight without tick and reps as `{w, r:'', done:false}`: shown as "60 kg", never a done set, volume, progress or record. "Save only the ticked sets" keeps it too. A workout with nothing ticked still cannot be finished. Never set `done=true` for all sets of a finished record: use `wkUntick()`.
- `lastInfo(n)`: `e`/`date` = the last time the exercise was done (shown as "Last time"); `we`/`wdate` = the last time it had a weight, `old` = that was an earlier workout ("Last weight"). Suggested weights come from `we`, advice (`progress`) only from `e`. Never a weight = empty; cardio looks only at the last time; "0" counts as a weight, so it ends the search.
- Another program goes through `pgAsk()` (Edit goals and Train): what goes away, what comes, `pguse` with Undo, `pgkeep`. `onbsave` saves the other goals first and asks only when the person changed level, gym or split. First setup never asks.
- Long sheets: the list scrolls (`flex:1 1 auto;min-height:0;overflow-y:auto`), the buttons stay below it.
- Test: `python3 tools/finish_test.py <folder of the version before>`.

## "Edit goals" and generated meal plans (v90, owner's decision: never silently)
- `onbsave` recalculates the targets and leaves `S.plans` alone. `mpCheck()` looks at generated plans that were not edited (`mpMine`); `mpWhy(x)` = why one does not fit (`day` no training, `t` calories/macros, `diet`, `no` foods not eaten, `n` number of meals). `mpShow()` shows old -> new; `mpuse` / `mpkeep` answer. A new food rule belongs in `prefBlocked` + `prefsOf`: `notEaten()` and the sheet then follow.
- One sheet at a time: `closeModal()` calls `mpNext()`, so this sheet follows the beginner one (`bgPropose`). Proposal sheets: changes in `.prp` (scrolls), answers in `.prb` (always in view).
- `S.profile.mp` = `{k: answered, off: ids made for earlier goals}`; `off` shows the note in `planView`. Same reasons and targets within 5 % = not asked again. In `sync.js` this answer never makes a conflict.
- `S.planBak` = the last replaced plans, one value (not a list in `LISTS`), replaced by the next set, gone after "Generate plan", "Delete all" or "Bring back earlier plans" (`mpback`). Keep it free of dates and new ids, so two phones that replaced the same plans hold the same value.
- The generator cannot reach every target (one meal a day, low-carb, vegan): a plan that is only off target and cannot be built clearly closer is not offered.
- Test: `python3 tools/goals_test.py [folder of the version before]`.

## Calories and macros (v91, owner's decisions)
- `targets(p)` in planner.js: one number for every day, `targets.train` and `targets.rest` both stay and are equal. Protein 1.8 g/kg for everyone, 2.0 (`lose_s`, `tone`) or 2.2 (`lose`) when losing, vegans +10 %, never over 2.4 (`PMAX`); BMI over 27: at most 1 g per cm of height. A typed g/kg stays as typed, counts up to 2.4. No percent cap, no body-fat formula for protein. No room: carbs to 0 first, then fat to its minimum (20 %, 0.5 g/kg).
- **Steps never add calories.** Counting steps and the step goal stay. `dayTarget()` = the saved targets, `fill()` = the grams of the plan. `p.extra` is old data: ignored, never deleted.
- Saved targets change only through `reT()` (Recalculate, real maintenance on/off, Edit goals when an answer that counts was changed: `reEd`), never by an update or by a food choice on Diet. Targets typed by hand (`p.tgh` 1) survive Edit goals every time; it becomes 2, so the note on Diet offers the new ones. Only `reT()` removes it. `tNew()` = the calculation differs clearly (50 kcal, 5 g protein, 20 g carbs, 10 g fat) and `tNewCard()` offers it in Me and Diet; `reU()` = Undo. `p.tgh` = typed by hand: Diet stays quiet.
- Typed calories: never under `kcalFloor(p)`; while typing a smaller number is not saved, on leaving the lowest one is taken with a message.
- Test: `python3 tools/nutrition_test.py [folder of the version before]`. The rules are written a second time inside it: change both.

## Meals (v92)
- Number of meals: the person chooses 1–6 (`mealN()` in the setup and on Diet); 4–5 are only marked (dot + sentence), default 4. Never change an existing choice or plan because of it.
- Vegans have their own dishes in `planner.js` (`VEG_POOL`; `poolsOf(o)` picks the lists, `VGN_OK` = foods only their plans may use). A new vegan dish goes there, never into `B`/`M`/`SN`, otherwise everybody else's plans change. Lists marked `first` (`SOYM`) are strictly in order. No condiments; oil and hummus are counted.
- `generate()` and `swapMeal()` return `null` and set `IB_PLAN.why`: 'age' or 'food' (no main dish is left). On `null` nothing changes and `noDish()` says it once.
- A generated vegan plan under 95 % of the protein target says so in one sentence (`vgnShort`).
- "Never suggest this" (`dislikefood`) rebuilds the tapped meal and generated, not edited plans only, with Undo.
- Test: `python3 tools/meals_test.py <folder of the version before>` (numbers alone: `node tools/meals_check.js`).

## No allergies (v94, owner's decision)
- The app has no allergy feature: no table, question, storage or text. Do not propose or add one unless he asks. `AVOID` is taste only.

## The open day and planned food (diet date)
- `day()` = the open day, one for Today and the food log (`VD`, null = today and follows the clock). Only `dayShow(d)` changes it; `dayNav(d)` is the header, `calSheet(cb, selected, title)` the calendar (with `cb` it picks a day for something). Changing tabs keeps the day, a new start and another account begin at today.
- A day ahead is only for looking and planning: no workout, steps, cardio or weight there. Whatever saves "done" must refuse `d > today()` (`NOTYET`).
- `pl:1` on an item of `S.log[d]` = planned. **Every total reads `eaten(d)` / `eatSum(d)`, never `S.log[d].items`**; `planned(d)` = the rest. It stays planned when the day comes, until "I ate this" (`ateit`). An item without `pl` on a day ahead (older versions) counts only when that day is here.
- A meal plan never overwrites a day (`usePlan`, see "Planned and eaten meals"). Single planned items (`pl:1`) are never replaced; if there are some, the person is asked whether to mark them or add the plan too.
- Forms and buttons that save to a day carry it in `data-d` and show the date, because midnight may pass while they are open.
- In `sync.js` the same planned item marked as eaten on two phones is one item (`foods`).
- Test: `python3 tools/date_test.py <folder of v94>`.

## Every screen fits (screens test)
- `python3 tools/screens_test.py` opens every screen, tab and common sheet with full data (320–430 px, 100/130 % text, 8 languages + the 40 % longer pseudo language `zz`) and must end with 0 kinds of problems. While working: `lt zz --only=diet --shots=/tmp/x`; `--all` = 30 languages; `--fast` = texts only, no browser. **A new screen or sheet needs a line in `SC`.**
- Sheets: `#mbody` scrolls when a sheet is higher than the screen; `sheetFit()` puts the sheet on the keyboard (`#modal.kb`), like `gateFit()` and `fmFit()`. Heights inside a sheet in % or flex, never `vh`.
- Tap areas under 44 px are made larger with `::before` and a negative `inset` (menu line, number of meals, calendar days), not by moving things.
- Every field has a name (`label` or `aria-label`), a placeholder is not one. Letters in fields are never under 16 px.
- Right-to-left: `rtlNum()` in `trTextNode` keeps "+30 s", "60×8", "8–10" in order; names and e-mails of people go in `<bdi>`; charts are drawn left to right (`.fig svg`); arrows that mean a direction turn round in the last lines of `<style id="fine">`.
- `maximum-scale=1` stays until zooming was tried on a real iPhone.

## Daily movement and sport (activity model 2)
- `p.am=2`: `p.act` = one of `MOVE` (1.25/1.38/1.52/1.65, daily movement without planned sport), `p.sport` = `[{k,n,min,i,on}]`. Maintenance = `upkeep(p)` in planner.js = BMR × act + net sport kcal of a week / 7. `on:false` (planning to start) is never counted. Never add steps, logged workouts, place or equipment.
- No `am` = the old level (`ACT`), calculated as in v94 forever. `am:2` with a level that is not in `MOVE` = chosen on an older phone: the old rule and the question again.
- An older profile changes only in the sheet that shows both targets (`amuse`, with Undo); "Keep mine" = `p.amNo=2`. If both travel together (two phones offline), `am:2` counts. `amCard` replaces `tNewCard` until answered, never both. Typed targets (`tgh`) and measured maintenance (`tdee`) get no card and stay (`amFix`).
- Questions are separate functions over an answer object `{act,nosp,sport}`: `aqMove`, `aqSports`, `aqDet` (one sport), `aqSum`, check `aqErr`, values `aqVal`. `W.O` in the setup, `AQ` in the sheet; `aqSet` redraws. Question 1 must not mention the gym or running. `onbsave` without these answers goes back to step 2, so tests that jump over it need `act:1.38,nosp:'y'` in `W.O`.
- Test: `python3 tools/activity_test.py <folder of v94> [folder for pictures]` (the translated layouts run only when the texts are in `lang/`).

## Planned and eaten meals: data (`meals.js`)
- Template `S.plans` -> meals of a date `S.eat` -> eaten `S.log`. Only `S.log` counts; status is calculated by `MEALS.list()`, never stored. The fields are described at the top of `meals.js`.
- Change `S.eat` only through `MEALS`. After anything else changed `S.log`, call `MEALS.fix(S)`: it keeps one entry per `x` and turns missing ones into tombstones.
- `u` and `x` in a meal are tombstones: never clear them. A missing meal is not a deletion (v94 loses `S.eat`), only `del` or a profile reset is.
- `alt` = two phones disagree: one version is counted, nothing more can be marked until `MEALS.solve()`.
- Look foods up with a function that returns null for a missing one, so the person sees an error and not 0 kcal.
- Screens: `mealCard()` (food log), `mc()` (Today), sheets through `mSheet(title, body, foot)`, actions `m…`, `ly…`, `tb…`; styles only in `<style id="meals">`. The blue button is "I ate this" of the next open meal, all others are normal.
- `mealsDay()` lays out today once: only with no meals and no food yet, and only when it is clear which plan (the only one of that type or the one used last). It never makes a training day by itself: `trainBar()` asks, the answer is `S.log[d].tb`.
- Every new entry in `S.log` gets a key: `fkey({...})` (`x` + `o` = grams). Undo of anything on a day = `snap(d)`. Planned kcal = `planSum(d)`; "Eaten + planned" only with `genOk`.
- Test: `python3 tools/eaten_test.py <folder of v95> [folder for screenshots]`.
- Test: `node tools/meals_data_test.js [v94 sync.js] [random rounds] [seed]`, and `node tools/sync_test.js`.

## One question per screen (setup and "Edit goals")
- `flow.js` (`IB_FLOW`, no screen, no storage) decides which questions, in which order, what is missing and what is made; `node tools/flow_test.js` walks every combination. Screens: `WQ[id]()` = [title, why, answers, skip button], summary `wSum()`, rows `WS`. A new question needs `DONE` + `path()` in flow.js, `WQ`, `WS`, `wVal`, `WF` (if its key is not its id) and `wPut`.
- Every question says why it is asked, and is only asked when an answer changes something. One answer = goes on by itself. Scales (`wRng`, `WR`) always have − / + or a field.
- "Edit goals" opens on the summary and writes only what differs from `W.o0` (`wCh`): opened and saved without a change = the same bytes. Never write a default there.
- Nothing is guessed: `IB_PLAN.tMiss(p)` = what is missing for a target; `targets()` is `null` then. Show a target only with `tgOn(p)`, otherwise `noTgt()`. `p.want` = all / train / food / log; without it the older rule (`wantOf`).
- `p.rate` = % of body weight a week (losing 0.25–0.5, never more; building 0.2–0.35), old goal keys stay for older phones. `p.ageAt` = when the age was typed, `p.setAt` = setup finished.
- Later questions: `laterQ()` / `laterCard()`, one a day at the end of Today, answers in `p.later` (joined key by key in sync.js). Never write what hurts there.
- Tests: `python3 tools/wizard_test.py <folder of v97> [pictures]` (`PART=walk,edit,phones,layout`; layouts need the texts in `lang/`); tests that open a question set answers with `ANS` from `tools/answers.py`.
- The key of a beginner plan (`p.bgKey`) never holds painful areas: they are compared through `pk` in `ironbook.health` (`bgSet`, `bgClean`). In Edit goals the program is asked only after a training answer was changed (`wFull`).

## Start = the day plus last time's exercises (v101, owner's wish)
- `start` builds the workout with `withLast(t, newSession(t))`: exercises really done in this day the last time (`lastEx`: same day id, or same name when the old day is gone) that are not in the day are added after the one they followed, with last weights. The workout day itself never changes. Removed during a workout = not back next time. After another program nothing old comes along (`near`: at least half the same).
- v102: `b` in a workout = the day's exercises when it was started. What was in `b` and is not in the day any more was taken out on purpose and never comes back; before v102 `t.no` (editor) says it and a beginner plan keeps its own exercises. An empty day takes everything. Unwanted exercises and those that load a painful place are never added.

## Launch: deleting, coach, help, consent
- `acctDelete()` = `photosWipe()` (lists again until nothing is left, because the server can refuse without an error), then `delete_my_account`. Never the account while a photo is left. The sheet (`delSheet`) says what goes, what stays and what went wrong; every step can be repeated.
- `coachSees()` is the exact list of what a coach gets. `loadClients()` asks for the whole synced profile, so change the list, the privacy text (`LEGAL_T` 29) and the help together with `coachDetail()`.
- Help: `HELP` in index.html and `help.html` hold the same words (`consent_test.py` compares them). An answer must be true in the code. `repInfo()` never holds an account, a name or health data.
- Legal texts: inside a piece, lines are paragraphs and `# ` is a small heading (`legalHtml`); still 36 pieces. A new address the app contacts must be named in piece 29 and privacy.html.
- Consent `p.hcon={v,at,on,d}` (only the decision; `d:1` = "and delete", done once on every phone by `hcArrive`). No `hcon` = not asked yet. **Whatever saves new weight, height, sex, body fat, photos or health answers goes through `hNeed(fn)`**; `calcTargets()` is null after a no. Removing data never needs consent.
- In the setup the permission is the question `con` (`O.con` y/n, `O.conAt`), just before the first question about the body or health; not for a log, at 16–17, or when it was given. After a no: no health questions, pain, sex, height, weight, target or beginner plan; all other questions stay. A new question about the body or health must stand behind `con()` in `path()`; in Edit goals its row goes through `hNeed`. `hcOnce()`: at most once a day, only somebody who has such data.
- Legal texts say only what the app does or asks the server to do, never what the server guarantees.
- Tests: `python3 tools/account_test.py . [--only=delete]`, `python3 tools/consent_test.py <folder of v101>`. Made-up people in tests need `hcon`, otherwise the question opens after the first sync.

## One answer in every place (question count, scales, goal names, sync state)
- `IB_FLOW.place()` is the only source of "question i of n". n = 0 while an open answer can still change it ("Question 5"), then "8/19"; the summary is not a question. A new question that opens or closes others belongs in `ASK` in flow.js. Never write a number of questions in a text.
- Scales: `wrAt(k)` decides what the scale shows. It grows for a typed value outside it (limits `IB_FLOW.SIZE`); no or an impossible answer = hollow and in the middle. Change values only through `wrSet`. An impossible number (`IB_FLOW.bad`) is never saved, also after "I don't know".
- Goal names come only from `GOALS` in planner.js through `gNames()`; `lose_s` / `gain_s` are the same goals, slower, with the same name.
- Sync state: `syState()` / `syLine()` / `syNote()` for Me, the menu line, the sheet and the backup card. "Synced" only when the server confirmed the newest data; `ask` (before the first answer) says "Last synced". Never write another sentence about where the data is without asking `syState()`; `syDraw()` updates Me without a redraw.
- Tests: `node tools/flow_test.js`, `PART=count python3 tools/wizard_test.py <folder of v97>`, `python3 tools/state_test.py [folder of v101]`.

## Colours and empty states (v102, owner's decision)
- Every colour is a variable in ONE place, the `:root` line in `<style id="unslop">`; no other block sets one, nothing is hard-coded (change `theme-color`, `manifest.json`, `privacy.html`, `terms.html` together with `--bg`). Protein `--rp` #4d82ff, carbs `--rc` #35c4dc, fat `--rf` #9b8cff on every screen, always beside a name (`mDot(q)`) or a letter with a spoken name (`pcf()`), never colour alone.
- Calorie ring and bar `--rk` #2b66f0; over the target `--over` #f5c451 with a text that says by how much. Macros over 105 %: amber too. Never red. Steps `--steps` #2dd4bf, record `--pr` #ffc94d, done `--pos` #4cc38a, errors and delete text `--neg` #ff8589.
- **At most three vivid colours are visible at once** (390x844, the blues count as one, a colour counts from 0.1 % of the screen). Status colours only where that status is real; steps beside macros = the small icon only.
- Text is at least 4.5:1: white on `--ac`, dark on `--pos`; `--rp` on `--raise` and `--rk` anywhere are too dark for small text, so use neutral text beside a coloured mark.
- Nothing logged = no rings, bars, zeros or dashes: `goalBox(g)` (the target) and the way to add food; without a target `noTgtDay()`; under 18 neither. The first food brings the rings (they turn from 0). New stats and charts: hide what has no data and say what to do.
- Test: `python3 tools/colors_test.py [--shots=<folder>] [--lang=lt] [--w=320] [--scale=1.3]`.

## Signs, names, numbers and dates (small things)
- No letters as icons (✓ × ‹ › ▾ ⚡): use `CK`, `XI`, `AL`/`AR`, `MI`, `CHEV`; a message that says "done" = `toast(text, undo, 1)`. `Back\u2060` with the invisible mark = "go back" ("Back" is the muscle). Old texts with signs keep their place in `lang/` and are listed in `UNUSED` in `tools/i18n_check.py` ("⚡ {0}" too).
- Numbers people read: `n0` (whole), `n1` (one decimal), `nt` (a saved number), `sg` (with its sign), `pct`; units as patterns with a space (`{0} g`, `{0} s`), lists with `lsep()`. `data-to`, `data-v`, `value` stay raw. Fields keep the point; a comma typed there is accepted.
- Dates only through `fmtD(day, form)`: the year is added by itself when it is another year; `DFULL` = whole date, `DTAB` = numbers for tables.
- A button that repeats in a list says which one: `nmOf('Remove', name)`. Chosen = `aria-pressed` together with the class (`onSt`), never the class alone.
- Right to left: `rtlNum()` keeps ratios ("204 / 198"), ranges and signs together; text in `data-noi18n` needs `rng()`.
- Tests: `python3 tools/format_test.py` (numbers, units, dates) and `tools/screens_test.py` (also names and states for the screen reader).

## Change numbers (v105)
- `S._t` only through `nextT()`: unique on every phone, also with a late clock. Two equal numbers made a phone take the other's data for its own and lose a change. Never `Date.now()` or `+1` alone.

## Goal: low weight and two phones (v109, owner's decisions)
- "Lose" with a body mass index under 18.5 is **never blocked**: `wLow(O)` shows one short warning at the top of the summary (setup and Edit goals), the button works as usual. The calorie floor (`kcalFloor`) stays. Never write the index into `S`.
- The setup may ask a beginner up to 22 questions, but only ones whose answer is used.
- `profile.goalAt` = when the goal or its speed was chosen (`wPut`). When both phones chose another goal, `merge()` takes the newer one whole (goals, speed, targets, `tgh`) without a question; targets typed by hand on the losing phone go to `S.conf`, and after "stop and delete" calculated targets do not come back. A new way to change the goal must set `goalAt`.

## Empty state with colour (v110, approved in a preview)
- Nothing eaten yet: `goalBox(g, day)` = the target in a thin blue outline (`.gring`, a button that opens "Add food"; thin on purpose, a thick one would look like a finished day) and the macros on 12 % of their own colour (`--rpt`, `--rct`, `--rft`). The ring grows with the text size; the text must stay inside it (`screens_test.py` checks this).
- Block titles on Today have an icon on a light plate: `hH(colour, path, title)`; blue = food and training, violet = weight, `--steps` = steps (also without steps). The icons stay when food is logged.
- While nothing is eaten two buttons are blue: the workout and "Add food"; "I ate this" is calm. With food logged the rule of one blue button holds.
- There is no water tracking (owner's decision): do not add it or its icon.

## Rest timer and gym mode (v111)
- The rest is only its end time (`tEnd`). `tBack()` runs when the app is seen again: the number and the line are taken again from it, because iPhone stops timers and animations in the background. Ended unseen = "Rest is over" until dismissed, without a late sound. `wkKeep()` also remembers that the workout list was open (`tr`), so a restart returns to it.
- Gym mode (`gymSheet`, button `gymBtn` in the list, `.gymg` in the guide): the screen stays on (`wakeSync()`) only during a live workout of today, at most `WK_MS`; released on finish, discard and when switched off. The phone may refuse: `gymTxt()` says why. After anything that ends a workout in a new way `wakeSync()` must run (a tap does it by itself).
- Sound (`beep`) and vibration when the rest ends: `restCall()`. The sound is prepared by a tap (`acOn`) and thrown away in the background (`acOff`), because iPhone leaves an old one silent. The choices are in `ironbook.gym` on this phone only, never in `S`.
- Notifications (Web Push) are not made: they need a server that sends them. Never ask for the permission before it exists, and only after a tap. No floating timer (a web app cannot).
- Test: `python3 tools/gym_test.py [folder for pictures]`.

## Small fixes (v112)
- Setup header: "Question 5 · 24%" while the total is open (percent = the line, `i/max`, rounded down), "8/19" when it is known. Both only from `IB_FLOW.place()`.
- `dayKnown(d)` = somebody chose the type of the day or a workout was finished. Without it Today says "Set day type" (sheet `dtask`), never "Rest day"; plan and target still use `dayType()`. Rest day chosen = the start button is calm; starting anyway today sets the type to `train`.
- `hcList0` / `hcWhy` say what really happens: change them together with `noHealth()`, `coachSees()` and what `loadClients()` loads.
- "Synced · 14:32" comes from `syLine('ok')`. The restore sheet warns in its first line (`.rwarn`), the backup card before a backup is chosen (`#impn`).
- Test: `python3 tools/small_test.py`.

## Warm-up and plates (v113)
- `lift.js` (`IB_LIFT`, numbers only): `KIND` = which exercises use a loaded bar (s straight, z EZ, t trap; Smith and machines are not here), `load(w,kind,gear)` = plates of one side, the closest weight (equal = the lighter one), fewest plates, `warm(name,w,gear,few)` = warm-up steps. A new barbell exercise belongs in `KIND`.
- The typed weight is the total with the bar. The line `.wup` (`wuIn`, guide `#fmwu…`, list `#wku…`) shows steps until the first set is done, then only the plates; typing changes only the line (`wuDraw`). It is hidden with the keyboard open.
- **Warm-up sets are never stored**: not in `S.active`, volume, progress or records. Never add them as sets.
- `S.profile.gear={bars:{s,z,t},pl:{kg:pairs},at}`, saved only through `gearSave` (newer `at` wins in `sync.js`, never a question). No gear or damaged = the usual set (`LIFT.gear`).
- Beginners (`wuFew`): two steps at most, nothing over about 80 %.
- Tests: `node tools/plates_test.js [rounds]` (against brute force), `python3 tools/plates_ui_test.py [folder for pictures]`.


## What to eat now? (v114)
- `eatNow(q)` in planner.js chooses (pure, no storage): open planned meals, then dishes of the person's own plans, then dishes made only of foods they have (eaten in 14 days, favourites, own foods), then the app's dishes. Always three different ones, sorted by fit. A new source of food must go through `eatable()`: diet, "what I don't eat" and "never again" hold for every source. Own foods carry no diet marks, so they are left out when there is a diet or "what I don't eat".
- New dishes are sized to fit beside what is still planned. No room: they take the place of the next planned meal (`rep`: it is skipped). `tight` = less is left than is planned.
- Screen: `enBtn(d)` (only today, `genOk` and `tgOn`), `enSheet()`, `A.enadd`. A planned meal is marked through `MEALS.eat`, single planned food loses `pl`, new food gets `fkey`. Nothing new is stored. Under 100 kcal left or over the target nothing is offered.
- Tests: `node tools/eatnow_check.js [rounds]` (random people and days), `python3 tools/eatnow_test.py [folder for pictures]`.

## Shopping list (v115)
- `shopNeed()` makes the list each time from the meals of the coming days (`S.eat`, otherwise the plan of the day type; training days that are not chosen are spread, `trWeek()` or the person's number). Only the ticks are stored: `S.shop[food id] = {g, d, e, at}` and `S.shop['@']` = when the marks were cleared, number of days, training days. The comment above the code explains every field.
- Missing = still needed + planned meals eaten since the tick − bought. So eating, skipping or undoing a planned meal opens nothing; a changed meal opens only what is missing (a few grams, up to 15 g or 5 %, do not count).
- The list holds 7 days from its first tick; older ticks do not count any more, nothing is deleted. A tick taken off is `g:0`, never a missing key.
- `sync.js`: `shop:` records, `shopJoin` = the newest tap for each food, never a question; missing = not known there, except after a reset. v112 carries `S.shop` as one value and never changes it. Whoever replaces `S` (restore, its Undo) calls `shopOver(next, cur)`, otherwise newer ticks come back from the server.
- Sections: `SECT` + `sectOf(f)`; amounts `shopAmt(f, g)` round up, never down. A new food category needs a section.
- Never use a translated pattern as short as "{0} of {1}": it would also translate names people typed.
- Test: `python3 tools/shop_test.py <folder of v112> [folder for pictures]`.


## Weekly rhythm (v116)
- Instead of a streak: workout days of a week (Monday to Sunday) against a number, and how many weeks in a row it was reached. `rhythm.js` (`RHYTHM`, no screen, no storage) calculates everything from the dates of finished workouts, so nothing about weeks is ever stored. Card `rhyCard()` (today only, who trains), sheet `rhySheet()`, styles `<style id="rhythm">`.
- Rules: a day counts once; the running week never takes anything away; one quieter week keeps the count, two in a row end it; a week with a pause and the first week never break it. Words stay kind: never "lost", "broken", "streak", no red, no push. The end is only mentioned the week after, and not to somebody who sees the rhythm for the first time (`ended`).
- Stored, one key each in `S.profile`: `rhn:<monday>` = {n, t, at} (days a week from that week; `t:1` chosen by the person, otherwise taken from the plan, `rhyPlan()`), `rhp:<id>` = {a, b, at, x} (pause; `x:1` = removed, never delete the key). In `sync.js` the later `at` wins, never a question. Change them only through `rhyPut()` / `rhyNote()`. An earlier week keeps its number (`RHYTHM.put` writes it down first).
- **Never ask or store why somebody pauses** (illness is health data).
- A new way to finish a workout must call `rhyNote()` before `save()`.
- Tests: `node tools/rhythm_test.js` (also with `TZ=Pacific/Kiritimati`), `python3 tools/rhythm_test.py <folder of v112> [folder for pictures]`.


## Equipment busy (v117)
- `IB_LIFT.busy(name, {place, pain, no, has, only})` in `lift.js`: the same movement on another station (`MOVE`: joints, station, kind). A new exercise that belongs to a movement needs an entry there; no honest match = not there. Beginner plans offer only exercises of `BG_META`.
- `busyUse(i,x)` changes only `S.active`: the entry of today gets `sub:'<exercise of the plan>'`, its own last weight or nothing. Done sets stay with the original, placed in front of the superset; rounds that are over are places with `off:2` in the substitute (never shown, dropped by `wkClean`), so supersets stay in step.
- **A substitute never counts for the plan**: `lastInfo(n)`, `lastInfo2`, `progress` skip it (`lastInfo(n,1)` = for a substitute), `subBack()` gives "next time" the original again. Whatever reads "last time" for a new workout must do the same.
- Tests: `node tools/busy_test.js [--list]`, `python3 tools/busy_ui_test.py [folder for pictures]`.

## Personal record (v118)
- `prSets(workout)` = Map(set -> 'w' heavier / 'r' more reps), **always worked out from the workouts, never stored**, so editing, deleting and Undo need nothing. Markers: `prLine` (list, history, day), cup `.prc` in the guide. `prSay(sets)` says it once, right when a set is done; every new way to tick a set must call it.
- Heavier = above everything before, with at least the lowest reps of the goal; more reps = more than ever with this weight or a heavier one. The first workout with an exercise is only the base. Never for cardio, seconds, assisted machines, or jumps over 50 % (a slip of the finger). A substitute (v117) counts as its own exercise.
- Beginners (`prBeg`): only from 5 reps, and Progress shows the heaviest set instead of an estimated 1RM. Never write a text that invites to try a heavy single.
- `--pr` colours only the cup, always beside the words. Test: `python3 tools/record_test.py [folder for pictures]` (the rule is written a second time there: change both).
- The list has 288 px of room below while `#timer` is shown (`@fit`, `<style id="fine">`): a message above the timer must never cover "Finish workout". `screens_test.py` puts the message in its place before it measures.

## Plans for a client (v119)
- The coach builds workout days and meal plans on the client's page ("Plans from you", `coCard`); they are drafts on this phone (`ironbook.coplans.<account>`, `CW` = open in the editor) until "Send to client". Table `coach_plans`, rules and columns: `docs/supabase-coach-plans.sql` (the owner runs it once; without it `COP` = 'off' and clients notice nothing).
- `coach.js` (`COACH`, no screen, no network) puts the rows into the client's data: a normal day / plan with `co` and id `co_<row>`. `S.profile['co:<row>']` = the version taken over (later one wins in `sync.js`): what the client deletes stays deleted until a newer version comes. A plan the client changed is kept as a copy.
- Own days are never touched: whoever replaces `S.templates` writes `coT().concat(new)` and asks about `ownT()` only. `rotT()` = the coach's days lead "Next". `planFor()` prefers a coach's plan from the day it came, until another one is used.
- No calorie targets are ever sent; 16–17 get days and meals without them. After leaving the coach the plans stay as the client's own.
- `ED.co` = the workout editor works on a coach's draft: save there only with `edSave()`. Everything from the server goes through `COACH.clean()`.
- Test: `python3 tools/coach_test.py [folder for pictures]`.
