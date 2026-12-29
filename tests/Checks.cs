using DecisionLab;

internal static class Checks
{
    public static int Run()
    {
        int total = 0, failed = 0;
        void Check(string name, bool ok)
        {
            total++;
            if (!ok) { failed++; Console.Error.WriteLine($"FAIL {name}"); }
        }
        static bool Near(double x, double y) => Math.Abs(x - y) < 1e-10;
        var p = new Policy();
        Candidate[] next = [new("blocked", 2, false), new("open", 1, true)];
        Check("cold start", p.Read(0, "open") == (0, 0));
        p.Resolve(1, "blocked", 1, 0, [], true);
        p.Resolve(1, "open", -0.5, 0, [], true);
        p.Resolve(0, "sweep", 0, 1, next);
        Check("negative valid future, masked positive action", Near(p.Read(0, "sweep").Value, -0.01024));
        p.Resolve(0, "slam", 0.5, 1, next, true);
        Check("terminal bootstrap", Near(p.Read(0, "slam").Value, 0.08));
        var old = p.Read(0, "slam");
        p.Resolve(0, "slam", -1, 1, next, frozen: true);
        Check("freeze values and visits", old == p.Read(0, "slam"));
        Check("mask at selection", p.RankActions(1, next, true, true).Single().Skill == "open");
        Check("no valid skill", p.RankActions(1, next.Take(1), true, false).Length == 0);
        Candidate[] close = [new("sweep", 1, true), new("slam", 0.95, true, 0.1)];
        Check("disabled components", p.RankActions(0, close, false, false)[0].Skill == "sweep");
        Check("prediction only", p.RankActions(0, close, false, true)[0].Skill == "slam");
        Check("rare state shrinkage", p.RankActions(0, close, true, false)[0].Skill == "sweep");
        for (int i = 0; i < 12; i++) p.Resolve(0, "slam", 0.55, 1, [], true);
        Check("experience breaks close tie", p.RankActions(0, close, true, false)[0].Skill == "slam");
        var h = new DodgeHistory();
        Check("no observation", h.Predict() is null);
        for (int i = 0; i < 4; i++) h.Observe(Move.Left);
        Check("insufficient history", h.Predict() is null);
        h.Observe(Move.Left);
        Check("bigram fallback", Near(h.Predict()!.Value.Confidence, 0.85));
        h.BeginMatch();
        Check("no cross-match context", h.Predict() is null);
        h.Observe(Move.Left, true);
        Check("frozen recall", h.Predict()?.Direction == Move.Left);
        h.Observe(Move.Right, true);
        h.Observe(Move.Left, true);
        Check("frozen counts", Near(h.Predict()!.Value.Confidence, 0.85));
        var alt = new DodgeHistory();
        for (int i = 0; i < 14; i++) alt.Observe(i % 2 == 0 ? Move.Left : Move.Right);
        Check("trigram", alt.Predict()?.Direction == Move.Left && Near(alt.Predict()!.Value.Confidence, 6.25 / 7));
        Console.WriteLine($"{total - failed}/{total} passed, {failed} failed, 0 skipped");
        return failed == 0 ? 0 : 1;
    }
}
