# Ironbook — beginner program generator: sources (v58)

The beginner plan is built from the sign-up answers: **How do you train?** (gym / cardio + which cardio) and **Your experience → New to training** (ACSM: under ~6 months of training, or restarting after a long break). Workouts are 30 or 45 min.

Week layout: gym only → 2–4 strength days; cardio only → cardio days with the picked types (running = NHS Couch to 5K); gym + cardio → 2 strength days (3 on 4 days if the goal is muscle/strength/toned) + the rest cardio. Strength stays at 2+ days a week (ACSM, WHO).

## Science
| Rule in the app | Source |
|---|---|
| Beginners: 2–3 whole-body days a week; loads you can lift 8–12 times; 1–2 min rest; multi-joint exercises before single-joint | ACSM position stand "Progression models in resistance training for healthy adults" (2009) — https://pubmed.ncbi.nlm.nih.gov/19204579/ |
| Every major muscle group 2+ days a week; 2–3 sets; failure not needed; machines = free weights; bodyweight/home works | ACSM 2026 position stand (resistance training prescription) — https://acsm.org/wp-content/uploads/2026/03/Pronouncement-ppt-deck_resistance-training-ps.pdf |
| Short workouts are enough: ≥4 weekly sets per muscle, multi-joint, 6–15 reps | Iversen, Norum, Schoenfeld, Fimland 2021, "No Time to Lift?" Sports Med — https://pmc.ncbi.nlm.nih.gov/articles/PMC8449772 |
| More sets → more growth (dose–response) — reason for "add 1 set after 3–4 weeks" | Schoenfeld, Ogborn, Krieger 2017 (meta-analysis) |
| Health goal: 150–300 min moderate activity a week + strength 2+ days | WHO 2020 guidelines — https://www.ncbi.nlm.nih.gov/books/NBK566048/ |
| Running weeks 1–9 exactly as NHS (3 runs/week, rest days between, 5 min walk before/after) | NHS Couch to 5K — https://www.nhs.uk/better-health/get-active/get-running-with-couch-to-5k/couch-to-5k-running-plan |

## Popular coaches (checked against the science above)
| Coach | What they say for beginners | How the app follows it |
|---|---|---|
| Jeff Nippard | Beginners don't need much gym time: 1–5 sets per muscle per week, two full-body workouts are enough; with more time 4–8 sets, later 8–12 (jeffnippard.com/blogs/news/how-many-sets-do-you-need). Fundamentals program = 3 full-body days, then upper/lower | 2–3 full-body or 4 upper/lower days; big muscles get 4–9 sets a week |
| Dr Mike Israetel (RP) | 1–3 weekly sets per muscle is a good start for beginners; start low and add sets | Small muscles 1–2 sets; "add 1 set after 3–4 weeks" |
| Greg Nuckols (Stronger by Science) | Beginner program: 3 full-body days a week | 3-day option is full body |
| Jeff Galloway / Nike Run Club coaches | Run-walk method, 3 days a week, easy conversational pace | Running goal = NHS run-walk plan, "easy pace" note |

## Checks done (v57)
1. Every rule above compared with its source.
2. Automatic test: Muscle + Health × 2/3/4 days × gym/dumbbells/home × 30/45 min × 8 random plans — no day over the chosen time, all 11 muscle groups every week, big muscles 4–9 sets/week.
3. Screens in English and Lithuanian, translations 29/29.
