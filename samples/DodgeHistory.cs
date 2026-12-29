namespace DecisionLab;

public enum Move { Away, Toward, Left, Right }

public sealed class DodgeHistory
{
    private readonly Dictionary<(Move? First, Move Last), int[]> counts = new();
    private Move? previous, last;

    public void BeginMatch() => previous = last = null;

    public void Observe(Move move, bool frozen = false)
    {
        if (!frozen && last is Move recent)
        {
            Add((null, recent), move);
            if (previous.HasValue) Add((previous, recent), move);
        }
        previous = last;
        last = move;
    }

    private void Add((Move?, Move) context, Move move)
    {
        if (!counts.TryGetValue(context, out var row)) counts[context] = row = new int[4];
        row[(int)move]++;
    }

    public (Move Direction, double Confidence)? Predict()
    {
        if (last is not Move recent) return null;
        // Try two prior moves, then back off to one.
        foreach (var prefix in new Move?[] { previous, null }.Distinct())
        {
            if (!counts.TryGetValue((prefix, recent), out var row)) continue;
            int best = row.Max(), total = row.Sum();
            double confidence = (best + 0.25) / (total + 1);
            if (total >= 4 && confidence >= 0.60 && row.Count(v => v == best) == 1)
                return ((Move)Array.IndexOf(row, best), confidence);
        }
        return null;
    }
}
