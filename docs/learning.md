# Decisions with memory

## Tabular Q-learning

GuardianCombat captures the decision key before issuing a skill. BossAI/BossLearner stores a value and counts per state and skill. The r3 key combines range (under 8 m, under 15 m, otherwise far), phase, outward radial motion above 1.5 and a crowd flag. That makes 36 contexts before action masking. A skill name identifies the action. A new entry starts at zero.

```mermaid
flowchart LR
  Pick[Save state and skill] --> Cast[Perform cast]
  Cast --> Outcome[Measure result]
  Outcome --> End{Terminal?}
  End -->|Yes| Zero[No bootstrap]
  End -->|No| Valid[Max Q over next legal actions]
  Zero --> TD[Update saved pair if writable]
  Valid --> TD
```

The update is genuine one-step tabular Q-learning. It runs separately from the utility policy that executes actions.

```text
Q(s,a) += alpha * (reward + 0.8 * future - Q(s,a))
future = 0 at terminal, otherwise max Q(next state, valid skill)
```

A successful offensive cast earns 0.35 plus up to 0.55 for damage scaled to 40 and up to 0.10 for extra hits. A successful defense of a threatened crystal can add 0.15, capped at 1. A miss costs 0.35. Guard uses absorption divided by 100, capped at 1, with a 0.25 penalty for waste. An abort normally costs 0.20 and can be neutral at match end. This reward emphasizes short-term effectiveness. It does not optimize victory directly.

A local estimate with n visits gets weight n/(n+6). The remainder uses 0.35 times a skill-wide estimate, itself shrunk by uses/(uses+12). The policy applies tanh to the blend divided by 0.65 and multiplies by the level weight. Level 5 Enrage scales learned contributions by 1.2. Writable Q-enabled play explores at a fixed 8% among legal candidates with at least half the highest utility. Frozen evaluation disables exploration and updates. There is no epsilon decay on this path.

**Recorded decision.** In training seed 12004, decision 13 at 7.01 m, the score without Q favored Tail Sweep. A Q contribution of about +0.080 brought Ground Slam to 1.04 against 1.01. The cast dealt 8.48 damage and earned about 0.47. Its Q estimate moved from 0.195 to 0.258. The unchosen attack has no observed reward.

## Predicting the next dodge

```mermaid
flowchart TD
  Past[Per-hunter observed moves] --> Context[Two previous directions]
  Context -->|Sparse, tied or uncertain| Short[One previous direction]
  Short -->|Insufficient| Abstain[No influence]
  Context -->|Valid| Forecast[Forecast before the next dodge]
  Short -->|Valid| Forecast
  Forecast --> Aim[Score or lead before cast lock]
  Forecast --> Judge[Judge on observed action within 12 seconds]
```

Forecast uses hunter-specific bigrams and trigrams. Direction is relative to the boss-to-target axis, with away, toward, left and right buckets. The latest 96 observations per identity support long-term counts. Sequence boundaries prevent invented transitions between matches. For four categories, confidence is (largest count + 0.25)/(total + 1). A tie or insufficient evidence triggers backoff. See [thresholds](difficulty.md).

Sideways predictions favor Sweep and Slam and penalize Charge. Radial predictions can favor Charge and Leap. A bounded positional lead can affect feasibility or aim. The score-only counterfactual does not isolate this geometric effect. Pending predictions can expire or remain unresolved. Accuracy uses judged forecasts only. Coverage uses judged forecasts divided by observed dodges. A dominant-direction baseline uses information available when the forecast was issued.

## Persistence

```mermaid
flowchart LR
  Context[Profile, level, role and mode] --> Load[Validate primary or previous JSON]
  Load --> Working[Match state and prior experience]
  Working -->|Writable completed match| Commit[Replace file with backup]
  Working -->|Periodic journal| Partial[Separate partial file]
  Working -->|Frozen| Report[Metrics only]
```

HuntRules, HuntMemory, MemoryLibrary and BossLearner use version 2 JSON. The validator accepts structures in versions 0–2 subject to bounds on fights, values, rows and traces. Limits include 4,096 state entries and 64 skill-wide entries. Player progression, simulations, lab work and automated checks use distinct contexts. A valid save retains counts, experience and traces. Target locks and pending predictions start fresh. A missing profile can start cold. Invalid loads trigger fallback and write protection. A partial journal every 45 seconds is separate from completed-match data. Back up the selected profile before using the confirmed reset controls. No player data is needed to run the public sample.

[See the actual evaluation](../results/report.md) for the gap between learned values and outcomes.
