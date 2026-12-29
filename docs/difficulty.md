# Difficulty through decisions

HuntRules.Profile is the live normal-play source. Every row uses **3,500 starting HP, 1× base damage, three phases** and HFSM with utility scoring. HP thresholds are 70% and 35%. These are progression settings for the arena. Forced lab modes can override learning and prediction gates.

| Level | Skills | Crystals / guards | P3 brood | Max chain after P1 | Reaction | Q rate / weight | Forecast weight · min / confidence |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 · Awakening | 3 | 0 / 0 | 2 | 1 | 0.75 s | Off | Off |
| 2 · Learner | 5 | 1 / 1 | 3 | 2 | 0.60 s | 0.10 / 0.16 | Off |
| 3 · Predictor | 7 | 2 / 2 | 4 | 2 | 0.50 s | 0.12 / 0.23 | 0.075 · 5 / 70% |
| 4 · Strategist | 9 | 3 / 3 | 6 | 3 | 0.40 s | 0.14 / 0.29 | 0.10 · 5 / 65% |
| 5 · Ancient Guardian | 11 | 4 / 4 | 8 | 4 | 0.35 s | 0.16 / 0.35 | 0.14 · 4 / 60% |

P1 limits chains to one strike. Levels 4 and 5 can enter Enrage at 20%. The brood is independent of Summoning. The active population ceiling combines the brood with up to four crystal summons from level 3 and a retreat allowance of level minus one.

| First available | Added skills | Added objective |
| --- | --- | --- |
| 1 | Claw, Tail Sweep, Charge | Survive the telegraphs |
| 2 | Ground Slam, Roar | Life in the northwest supplies interruptible healing |
| 3 | Leap Strike, Shockwave | Summoning in the southwest creates more enemies |
| 4 | Root Prison, Crystal Guard | Guardian in the northeast enables a finite shield |
| 5 | Nature’s Wrath, World Tree Resonance | Rage in the southeast raises offensive pressure |

Life offers 140 / 210 / 280 / 350 HP at levels 2–5 with three uses, a 24 s interval, a 3 s channel and an 80 damage interrupt threshold. Natural healing starts after a quiet period (10 / 8 / 7 / 6 s). Combined healing is capped at four Life amounts. Guard grants up to 100 shield for 5 s. Timing and cap checks mean nominal values may exceed effective gains.

Only level 5 has the World Tree Seal. Four, three, two and one surviving crystals set minimum HP to 2,625, 2,100, 1,750 and 1,400. Breaking the final crystal removes the floor. A direct boss rush cannot finish the encounter. This creates a reason to split the team across the map.
