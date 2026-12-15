# Ironbook — meal plan generator: sources (v61)

Main video: **Huberman Lab #97, Dr. Layne Norton, "The Science of Eating for Health, Fat Loss & Lean Muscle"** (youtu.be/K4Ze-Sp6aUE, 2022, 3 h 49 min). Read through extracts of the official transcript on hubermanlab.com plus podcastnotes.org; the video picture itself was not viewed.

| Norton / science | Before (v59) | Now (v60) |
|---|---|---|
| Fiber about 15 g per 1000 kcal; each +10 g a day was linked to ~10 % lower mortality (cohort data) | target 14 g, often missed | target 15 g, weighted more; higher-fiber version of the same carb picked more often |
| Saturated fat about 7–10 % of calories; unsaturated fat instead is probably better | not checked | kept under ~10 %; olive oil before butter |
| Mostly minimally processed food (he gives no exact share) | not checked | deli meat, granola, white bread etc. aimed at ≤ 10 % of calories (our number) |
| Protein about 1.6 g/kg; the daily total matters most | 1.8–2.2 lifters, 1.7–2.0 cardio, **1.4 not training** | lifters and cardio unchanged; **1.6 not training** |
| 2–3 good protein meals a day are enough | min. per main meal | + 3 meals with ~0.3 g/kg (our number) |
| Low-carb and low-fat work the same when calories and protein match | diet is the person's choice | unchanged |
| Potatoes, protein and fiber fill you up | favoured when losing fat | unchanged |
| 400 g fruit and vegetables a day (WHO, not from the video) | not checked | aimed for |

Not used: sweeteners, creatine and other supplements (the app does not plan them).

Check: `generate()` for 4 goals × 6 diets × 3/4/5 meals × training/rest day × 10 = 1,440 plans, old vs new.

## v61 — two more interviews
- **Prof. Giles Yeo** on the Jay Shetty Podcast, 2025 (youtu.be/RPVR8PqC_NQ) — read through extracts of the transcript on ulisten.ai.
- **Alan Aragon** on Huberman Lab, 2025 (youtu.be/h_1zlead9ZU) — extracts of the official transcript on hubermanlab.com.
- youtu.be/4rTTRl-tuAs — **not used**: the page and a transcript could not be opened. Other sites label it "Volume Science", so it may be about training volume.

| Advice | Before (v60) | Now (v61) |
|---|---|---|
| Yeo: about 30 g of fiber a day | 15 g per 1000 kcal only, low on small days | at least 30 g a day, up to 19 g per 1000 kcal when calories are low |
| Yeo: free sugar 5 % of energy or less (Aragon: added sugar up to 10 %) | not checked, but already ~1 % | checked, kept under 5 %, shown on the plan card |
| Aragon & Schoenfeld: 0.4-0.6 g/kg protein per meal | 3 meals with 0.3 g/kg | 3 meals with ~0.4 g/kg when the day allows it |
| Aragon: 1.6-2.2 g/kg protein a day; timing around training matters little | 1.8-2.2 lifters | unchanged |
| Yeo: about 16 % of energy from protein | at or above | unchanged |
| Aragon: butter raises LDL, seed and olive oil are fine | olive oil first | unchanged |
| Yeo: whole fruit, not juice | plans never use juice | unchanged |

Disagreements, decided by us: Yeo says not to count calories; the app still does, because Norton and Aragon both put energy balance first, but the card now also shows fiber, saturated fat and sugar. Aragon suggests ~10 % above maintenance for recomposition; the app keeps a small deficit for "Get toned", because that goal also includes losing fat.
Sugar and saturated fat values per food are rough typical values, not label data.
