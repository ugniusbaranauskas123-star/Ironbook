# Steps → calories you can eat (design)

## Why
Ugnius wants to type in his daily steps and see how many calories he can still eat today; walking more should let him eat more.

## Goals / non-goals / anti-goals
- Goal: manual daily step entry; "You can still eat X kcal" on Today; extra calories only for steps above what the activity level already assumes.
- Non-goal: automatic or live step counting (user asked to remove it: a web app can't read Apple Health).
- Anti-goal: double counting steps that the activity multiplier already covers (would break a fat-loss deficit).

## Approaches considered
1. Bonus only above the activity-level baseline (picked by user).
2. Add every step (double counts ~180+ kcal/day).
3. Display only, never change target (no "eat more").

## Decided
- Steps typed in on the Today card (one number per day, editable).
- Each activity level shows the steps it already counts (setup screen + Me calculator): Sedentary 4,000 · Lightly 6,000 · Moderately 8,500 · Active 11,000 · Very 14,000 · Extremely 15,000.
- Step kcal = steps × stride (height × 0.415 m / 0.413 f) × 0.5 kcal/kg/km × weight (ACSM net walking cost).
- Bonus = max(0, steps − baseline) step kcal; fewer steps never lowers the target.
- Day target = base target + bonus; bonus goes 70% to carbs, 30% to fat; protein unchanged. Used everywhere a day's target is shown (Today, log, calendar, day modal, coach view).
- Today card shows: You can still eat X kcal; Target (base + steps); Eaten.

## Builder's calls
- Step goal line on calendar and a step goal setting (default 8,000) — proposed earlier, not objected to.
- One-tap plan logging scales grams up on bonus days.
- Translations of all new strings into the 29 languages.
