# Ironbook — meal plan generator: sources (v60)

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
