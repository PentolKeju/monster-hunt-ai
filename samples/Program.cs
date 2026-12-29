using DecisionLab;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
if (args.SequenceEqual(new[] { "--test" })) return Checks.Run();

Console.WriteLine("Controlled fixture | synthetic inputs | level 5 weights");
var policy = new Policy();
Candidate[] choices = [new("Sweep", 1, true), new("Slam", 0.95, true), new("Charge", 2, false)];
Console.WriteLine($"Without experience: {policy.RankActions(1, choices, false, false)[0].Skill}");
for (int i = 0; i < 12; i++)
    policy.Resolve(1, "Slam", 0.55, 0, [], terminal: true);
foreach (var row in policy.RankActions(1, choices, true, false))
    Console.WriteLine($"{row.Skill,-6} utility {row.Base:F3}   Q contribution {row.Q:F3}   score {row.Score:F3}");

var history = new DodgeHistory();
for (int i = 0; i < 14; i++) history.Observe(i % 2 == 0 ? Move.Left : Move.Right);
if (history.Predict() is { } forecast)
    Console.WriteLine($"Before dodge 15: {forecast.Direction}, confidence {forecast.Confidence:P1}");
return 0;
