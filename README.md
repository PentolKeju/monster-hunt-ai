# Monster Hunt

**Adaptive game AI and tactical combat** · Unity 6000.6.0f1 · C# · Windows x64 · Team prototype

Three hunters face Vorgath in a forest arena. At the highest difficulty, the team has to break four crystals before the boss can die. A tank can draw attention while an assassin slips past the guard and an archer covers the approach.

[Decision pipeline](docs/architecture.md) · [Run the C# lab](samples/README.md) · [Read the experiment](results/report.md) · [Engineering notes](docs/engineering-challenges.md)

## Did experience help the boss?

Across **20 paired seeds**, learned Q values changed **79** skill choices in the trained policy. The boss won **5/20** matches with that checkpoint and **8/20** with empty memory. The study shows a measurable change in behavior. It provides no clear evidence that training improved outcomes.

![Vorgath experiment panel comparing fresh and trained policies](media/experiment.png)

*Windows player, AI Experiment view. Left to right, the top row shows boss wins, pooled hit rate and damage. The bottom row shows Q influence, forecast accuracy and coverage.* [Training view](media/training.png) · [Component comparison](media/modes.png)

## Inside the encounter

| Question | Implementation |
| --- | --- |
| Can Vorgath commit to a strike? | [Nested combat states and utility scoring](docs/architecture.md) reject illegal actions before ranking them. |
| What survives between fights? | [Tabular Q-learning and dodge sequences](docs/learning.md) retain experience by context. A sparse history can produce no forecast. |
| Who rescues a fallen ally? | [Utility goals and bounded GOAP](docs/coordination.md) let hunters interrupt individual orders and reassess danger. |
| What changes across five levels? | [Skill access, crystal objectives and decision weights](docs/difficulty.md) change while base HP and damage stay fixed. |

## Try it without Unity

Run a synthetic decision fixture with the .NET 8 SDK and reproduce the study summaries with Python 3.12. The C# lab is an independent adaptation. Its decisions are separate from the recorded matches.

```sh
dotnet restore --configfile NuGet.Config
dotnet build -c Release --no-restore
dotnet run -c Release --no-build -- --test
dotnet run -c Release --no-build
python results/analyze.py
```

[180 match records](results/matches.csv) · [Study design and limitations](results/report.md) · [Validation record](docs/testing.md)

## Scope and credits

Monster Hunt is a collaborative project. My role here includes playtesting, reporting combat and rescue issues, and defining how the team should test adaptive behavior. The source review, analysis tooling and documentation used AI assistance. Individual authorship of shared systems is not assigned here.

The Unity workspace, game art and executable are outside this distribution. This repository contains a runnable decision lab, recorded results and selected experiment screens. See [rights and third-party notices](docs/rights.md). Further work includes testing recovery on unseen routes and evaluating reward design against new seeds and human players.
