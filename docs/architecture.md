# An encounter, from perception to a hit

The player and the simulation enter the same encounter through different routes. Both use `HuntRules` and `HuntFlow`. The diagram follows the active gameplay code in the private Unity project. The public [C# decision lab](../samples/README.md) isolates scoring and prediction for a smaller, runnable example.

```mermaid
flowchart TD
  Menu["Main menu"] --> Rules["HuntRules"]
  Series["Trial series"] --> Rules
  Rules --> World["WorldHunt"]
  World --> Boss["VorgathBoss"]
  World --> Brain["AllyBrain per companion"]
  Brain --> Motor["Actions and navigation"]
  Boss --> Cast["GuardianCombat"]
  Cast --> Health["Health and objectives"]
  Motor --> Health
  Health --> Desk["BattleDesk"]
  Desk --> Results["Summary and analysis"]
```

## Who can act?

BossAI/BossStates.cs supplies the state machine and lifecycle methods. GuardianCombat.cs implements the hunt-specific hierarchy. Dormant yields to HuntObserve. Observe updates the target and waits for the level reaction delay. HuntCombat owns one HuntPhase child at a time. A child calls Think only outside active actions, healing and recovery. Cast, movement and cooldown labels inside the phase are tactical steps. They are not all separate state classes.

```mermaid
stateDiagram-v2
  [*] --> Dormant
  Dormant --> HuntObserve : encounter wakes
  HuntObserve --> HuntCombat : reaction delay
  state HuntCombat {
    [*] --> P1
    P1 --> P2 : lowest HP at most 70 percent
    P2 --> P3 : lowest HP at most 35 percent
  }
  HuntCombat --> Staggered : stagger
  Staggered --> HuntCombat : timer ends
  HuntCombat --> Dead : lethal damage
  Dead --> [*]
```

Phase advancement waits for a legal break, stops movement and Life channeling, advances one step, then imposes a 1.3 s pause. The lowest HP reached prevents healing from reversing progress. Entering P3 calls the brood once. A fresh match resets the encounter. Enrage modifies behavior within P3. Interrupting a cast and killing the boss are separate outcomes.

## How does the boss choose?

```mermaid
flowchart TD
  Sense[Visible targets, aggro, Taunt and crystal alarms] --> Goal{Need to move}
  Goal -->|Yes| Route[Score destinations and validate routes]
  Goal -->|No| Mask[Skill, phase, cooldown and geometry masks]
  Mask -->|Empty| Move[Reposition or observe]
  Mask -->|Candidates| Rank[Relative utility plus Q and prediction]
  Rank --> Choose[Choose and lock telegraph]
  Choose --> Resolve[Impact, interruption or miss]
  Resolve --> Rest[Recovery and next decision]
```

AggroTable and VorgathBoss select a target. ShadeTactics handles loss of sight, smoke and decoy. A crystal alarm conveys the objective position. When sight is lost the boss can investigate a trace, defend a threatened objective or search the last visible point. This is a perception contract. A few controlled stealth tests cannot prove every tracking path is correct.

VorgathTactics considers travel cost, pressure, healing and alternative positions before a cast. A complete NavMesh path is only an initial check. Actual movement and recovery need separate monitoring. The [navigation case study](engineering-challenges.md) explains why.

| Candidate | Selection constraint or consideration |
| --- | --- |
| Claw and Sweep | Facing favors Claw. Sweep gains when the target is behind. |
| Charge and Leap | Charge needs 8–20 m and an unobstructed agent ray. Leap needs 10–24 m and a sampled landing with a clear arc. |
| Slam, Roar and Shockwave | Crowd, distance and wind-up exposure matter. Roar also requires a crowd check. |
| Root Prison and Nature’s Wrath | Available from P2 at eligible levels. Root checks target lockout. |
| Crystal Guard | Requires Guardian crystal, remaining grants, pressure or nearby hunters, no current shield and distance at most 22 m. Valid in P1. |
| World Tree Resonance | Requires P3, no shield, range under 26 m and a viable safe pattern. |

```mermaid
flowchart TD
  Feasible[Same valid candidates] --> U[Base score]
  U --> T[Fatigue, motion, combo, Rage and Enrage]
  T --> Norm[Divide by highest utility]
  Norm --> Sum[Final score]
  Q[Confidence weighted Q] --> Sum
  N[Forecast modifier] --> Sum
  Sum --> Best[Highest score or permitted exploration]
```

For example, base Slam utility is 0.52 plus 0.15 per nearby detected hunter. Retreating targets can move beyond reach during wind-up. Four skills receive a penalty based on projected excess distance. Repetition penalties do not rewrite Q. Ties retain the first best candidate. The inspector compares scores on the same candidates, removing one learned term at a time. A changed choice demonstrates influence. Measuring the alternate outcome would require a separate intervention.

Continue with [learning](learning.md), [hunter coordination](coordination.md) and [difficulty](difficulty.md).
