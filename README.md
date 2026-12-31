# Monster Hunt

**Unity · C# · Game AI · Windows x64 prototype**

Three hunters face Vorgath, a boss that learns from combat. At Level 5, four crystals keep him alive. You can draw him away as Bastion, send Shade after a crystal and order Windrunner to cover the approach.

[Explore the AI](docs/architecture.md) · [Run the C# demo](samples/README.md) · [Inspect the results](results/report.md) · [See the experiment screen](media/experiment.png)

![Level 5 tactical diagram. Bastion pulls Vorgath east while Shade approaches the Life crystal in the northwest under Windrunner’s cover.](media/split-attack.svg)

## My role

As the sole programmer, I wrote the gameplay code in C# and integrated the systems in Unity. I built the boss AI, hunter coordination, tactical commands and combat mechanics, then set up simulations to test how experience changed Vorgath’s decisions. My teammate created the 3D characters.

## How the encounter works

| In the arena | Under the hood |
| --- | --- |
| **Vorgath picks an attack** | A [hierarchical state machine](docs/architecture.md) controls when he can act. Range, cooldowns and terrain filter the options before utility scoring ranks them. |
| **Vorgath remembers past fights** | [Q-learning and N-gram prediction](docs/learning.md) adjust skill scores using past rewards and recent dodge sequences. With too little evidence, the predictor skips a forecast. |
| **A teammate falls mid-mission** | [Each hunter plans independently](docs/coordination.md) using goal-oriented action planning (GOAP). A hunter can interrupt an order for a rescue and resume it if the target still matters. |
| **The difficulty goes up** | Across [five levels](docs/difficulty.md), Vorgath gains skills and reacts faster. Starting health stays at 3,500 HP and base damage stays at 1×. |

## Did learning help Vorgath win?

I compared the same boss with empty memory and with experience from training round 30. Both versions faced AI hunters under the same 20 starting seeds. I froze learning for the comparison.

![Paired outcomes for seeds 14001 through 14020. Empty memory produced 8 boss wins, 11 hunter wins and one timeout. Round 30 produced 5 boss wins and 15 hunter wins.](results/paired.svg)

**Q-learning changed 79 skill choices** when I rescored the same available attacks with and without the learned values. The trained boss won 5 of 20 matches, down from 8 of 20 with empty memory. This experiment shows that learning affected decisions. It gives no evidence of a higher win rate.

One reason worth testing is the reward design. Vorgath earns points for landing an attack, even when defending a crystal might matter more to the outcome.

[Study design and five-way comparison](results/report.md) · [20 paired comparisons](results/pairs.csv) · [180 match records](results/matches.csv) · [Validation notes](docs/testing.md)

## Why Bastion got stuck

In one simulation, Bastion got stuck on the way to the last crystal. The nearest surface returned by a broad navigation search was **5.64 metres above him**. I added elevation and movement checks, then retested six cave and ledge routes that had failed. All six passed the focused retest. The original timeout stays in the study.

[Read the navigation case study and other engineering decisions](docs/engineering-challenges.md)

## Run the decision lab

The standalone [C# demo](samples/README.md) uses synthetic inputs. Watch Ground Slam overtake Sweep after twelve rewards, then inspect how the [scoring code](samples/Decision.cs) and [dodge predictor](samples/DodgeHistory.cs) work.

From the repository root with the **.NET 8 SDK** installed, run the demo and its [17 checks](tests/Checks.cs).

```sh
dotnet restore --configfile NuGet.Config
dotnet build -c Release --no-restore
dotnet run -c Release --no-build
dotnet run -c Release --no-build -- --test
```

To regenerate the study tables and charts from the recorded matches, run `python results/analyze.py` with **Python 3.12**. Neither step requires Unity.

## Inside the Windows prototype

![In-game experiment screen comparing boss wins, hit rate, damage, Q-learning influence and prediction metrics.](media/experiment.png)

[Training screen](media/training.png) · [AI modes A–D](media/modes.png) · [Publication history](CHANGELOG.md)

The full Unity project, character assets and Windows build are outside this public portfolio. I used AI assistance during development, code review, analysis and documentation. See [credits and usage rights](docs/rights.md).
