# One team, independent orders

A player can control Bastion, Shade or Windrunner. In simulation all three act through AI. Their jobs differ even when they share a destination.

```mermaid
flowchart TD
  Team[WorldHunt assignments and rescue state] --> Tank[Bastion]
  Team --> Shade[Shade]
  Team --> Archer[Windrunner]
  Tank --> Goals[Per-agent utility goals]
  Shade --> Goals
  Archer --> Goals
  Local[InfluenceMap and visible threats] --> Goals
  Goals --> Plan[GOAP plan]
  Plan --> Actions[Actions, ability use and movement]
  Actions --> Team
```

**Bastion** can draw aggro with Taunt and protect the party. **Shade** can approach a crystal under Veil, exploit a rear angle, escape or switch to rescue. Its C# type still uses the legacy RavagerHero name. **Windrunner** can provide ranged cover for Shade while maintaining line of sight.

## Planning and interruption

AllyAI/Goap.cs stores boolean facts in a sorted world state. Missing facts evaluate false. AllyBrain ranks desired goals. A better goal normally needs an advantage greater than 0.1 to displace the current goal. The planner searches forward over usable actions, tests preconditions, applies effects and sorts by accumulated adjusted cost plus unmet facts. It caps depth at five and expansion attempts at 400. Costs can be fractional, so this heuristic does not guarantee the shortest plan.

For example, MoveToPosition costs 1 and supplies InPosition. AttackBoss costs 2 and requires InPosition to supply BossDamaged. Shade may instead have a usable ShadowStep at cost 0.6. AllyMemory can modify costs. AllyActions handles execution, timeouts and failures. A failure can schedule reconsideration after 0.16 s. Some command goals are single GOAP actions with internal route and ability logic. The system does not search a joint plan over all three hunters.

InfluenceMap samples a 64 × 64 grid of 2 m cells around the boss every 0.2 s. The grid combines local danger, timed zones and team information. It complements NavMesh reachability. Its footprint and planar representation limit its usefulness on vertically overlapping paths.

## Directing a split attack

```mermaid
flowchart LR
  Pick[Map waypoint and command wheel] --> Slot[Assignment per recipient]
  Slot --> Priority{Safety or rescue first}
  Priority -->|Yes| Suspend[Interrupt then reassess]
  Suspend --> Slot
  Priority -->|No| Order[Route and execute]
  Order --> Result[Complete, retreat or replan]
```

Mark Life on M. Hold H, scroll to Shade and release on Infiltrate & Destroy. Assign Windrunner to Support Shade. As Bastion, approach the boss and use Q. HuntWheel filters recipients. HuntOrder and SquadAction install command goals. Shade evaluates route length and approach time before using Veil. Attacking a crystal breaks concealment and triggers an alarm. The Windows QA recorded a Life hit and an alert while the two orders remained distinct.

TeamRescue reserves a helper, checks safety and permits interruption. A hunter has a 30 s rescue window. Revives take 3, 4, then 5 s at most, restore 35% HP and provide 2 s of protection. Manual assistance uses E. A helper change or a gap over 0.35 s resets progress. Orders can resume if still relevant. Controlled checks demonstrate individual cases, not guaranteed arrival across all surfaces.
