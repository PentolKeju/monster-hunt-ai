# Refined01 · what changed after training?

**The learned policy changed decisions. It did not demonstrate a win-rate improvement.** The study used the RefinedStudy01 player before the later terrain recovery and Resonance visibility patches. These results describe that binary only.

![Final results](wins.svg)

| Policy | Boss / hunter / timeout | Connected | Mean damage out / in | Mean seconds | Q / prediction switches |
| --- | --- | ---: | ---: | ---: | ---: |
| Fresh D | 8 / 11 / 1 | 48.37% | 144.07 / 3510.01 | 231.18 | 0 / 0 |
| A · HFSM + Utility | 11 / 9 / 0 | 49.21% | 155.65 / 3097.59 | 231.72 | — / — |
| B · A + Q | 7 / 12 / 1 | 50.36% | 155.50 / 3660.34 | 254.67 | 73 / — |
| C · A + prediction | 11 / 9 / 0 | 46.35% | 139.02 / 3520.89 | 241.74 | — / 0 |
| Trained D · A + both | 5 / 15 / 0 | 48.09% | 134.60 / 3490.43 | 231.35 | 79 / 0 |

## What changed on the same seeds?

![Two outcomes per seed for the same policy, first with empty memory and then with the round 30 checkpoint.](paired.svg)

Read each column vertically. At seed 14009 the hunters won against the fresh boss and lost against the trained one. At 14013 the result went the other way.

| Outcome with empty memory | Trained boss won | Hunters won against trained boss |
| --- | ---: | ---: |
| Boss win | 2 | 6 |
| Hunter win | 3 | 8 |
| Timeout | 0 | 1 |

Vorgath gained three wins and lost six across the paired conditions. The one timeout became a hunter win. The matches can diverge after the first changed decision, so these pairs cannot tell us which individual skill caused a win.

### Reproduce the paired hit rate

Open [pairs.csv](pairs.csv) to compare both policies side by side. Each row uses one seed. The final column subtracts the fresh hit rate from the trained hit rate in percentage points. For seed 14001, the difference is 100 × (22/47 − 20/43), or +0.30 points.

Seed 14017 timed out with empty memory. It stays in the outcome totals and has a blank difference. Averaging the 19 complete differences gives **−1.28 percentage points**. Each seed has equal weight here. Pooling the casts gives more weight to longer fights with more attacks.

## Protocol

```mermaid
flowchart LR
  Learn[50 sequential training matches] --> Select[Six checkpoints times five validation seeds]
  Select --> R30[Choose trained round 30]
  R30 --> Modes[Freeze and ablate A through D]
  Cold[Round zero] --> Compare[20 final seed blocks]
  Modes --> Compare
```

Level 5, all AI hunters, 3,500 boss HP, 1× damage, 11 skills, four crystals, 480 game-second limit, 25 ms game step. Training used seeds 12001–12050 and produced 2,460 Q updates, 125 final entries, 150 Q switches in 1,700 contested exploitation decisions, and two prediction switches. It won 23 matches. Of 812 dodge observations, 470 forecasts were issued and 225 of 366 judged were right (61.48% against 62.02% for dominant direction). Headless throughput is unrelated to display FPS.

Validation used 13001–13005 at rounds 0, 5, 10, 20, 30 and 50. Select among trained rounds by most wins, then highest pooled hit rate, then earliest round. Round 30 won 2/5 with 49.58% accuracy. The fresh reference won 3/5. This small selection set makes the ranking unstable.

![Validation](validation.svg)

Final seeds 14001–14020 were reused across the five policies. Modes A–D ablate parts of one jointly trained checkpoint. Fresh D has the same algorithms with empty experience. A includes utility. There is no HFSM-only group. The trained D matches count once. The local audit checked 180 match records against event files and frozen memory fingerprints. The public export omits logs, record IDs, file paths and model weights.

## Reading the metrics

- Win rate uses all matches. Timeout is its own outcome. Connected is the total number of offensive casts that connected divided by total offensive casts. Damage and duration are means per match.
- On 19 completed fresh/trained pairs the mean **per-match** hit-rate difference was −1.28 percentage points. The local paired bootstrap interval was −4.42 to +1.71 points. This differs from subtracting the pooled percentages. Outcomes still depend on timing, navigation and interactions among agents.
- For D, 97/166 judged predictions were correct (58.43%), equal to the dominant baseline. Coverage was 53.72% of observed dodges. C achieved 53.89% against 63.47%. A missing denominator is N/A. Switch counts remove one score term on fixed candidates and exclude exploration.
- Trained D recorded 59 hunter navigation incidents and one failed boss route request. Incidents include recoveries. The data cannot establish a human difficulty curve or generalization to other hunter policies.

![Duration](duration.svg)

## Recalculate

From the repository root run `python results/analyze.py` with Python 3.12. The script validates seed sets, modes, checkpoints and reported update counts before rebuilding the [summary](summary.csv) and charts from [match records](matches.csv) and the [protocol](protocol.json). It reproduces the descriptive statistics. Unity simulation, the raw-event audit and paired bootstrap are separate internal procedures.
