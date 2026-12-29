namespace DecisionLab;

// Independent teaching implementation. Geometry and phase eligibility come from the caller.
public readonly record struct Candidate(string Skill, double Utility, bool Valid, double Prediction = 0);
public readonly record struct Rank(string Skill, double Base, double Q, double Prediction)
{
    public double Score => Base + Q + Prediction;
}

public sealed class Policy
{
    private readonly Dictionary<(int State, string Skill), (double Value, int Visits)> table = new();
    public (double Value, int Visits) Read(int state, string skill) => table.GetValueOrDefault((state, skill));

    public void Resolve(int state, string skill, double reward, int nextState,
                        IEnumerable<Candidate> next, bool terminal = false, bool frozen = false)
    {
        if (frozen) return;
        var future = terminal ? 0 : next.Where(c => c.Valid)
            .Select(c => Read(nextState, c.Skill).Value).DefaultIfEmpty(0).Max();
        var (old, n) = Read(state, skill);
        table[(state, skill)] = (old + 0.16 * (reward + 0.8 * future - old), n + 1);
    }

    public Rank[] RankActions(int state, IEnumerable<Candidate> options, bool useQ, bool usePrediction)
    {
        var usable = options.Where(c => c.Valid && c.Utility > 0).ToArray();
        if (usable.Length == 0) return [];
        double best = usable.Max(c => c.Utility);
        return usable.Select(c =>
        {
            var (value, n) = Read(state, c.Skill);
            double adjustment = 0.35 * Math.Tanh(value * n / (n + 6.0) / 0.65);
            return new Rank(c.Skill, c.Utility / best, useQ ? adjustment : 0,
                            usePrediction ? c.Prediction : 0);
        }).OrderByDescending(c => c.Score).ToArray();
    }
}
