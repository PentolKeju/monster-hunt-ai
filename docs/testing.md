# Validation record · 29 December 2026

| Scope | Evidence | What it establishes |
| --- | --- | --- |
| Decision Lab | .NET SDK 8.0.318, Windows, Release | 17 checks passed, zero failures or skips. Custom executable runner. |
| Refined01 | Offline event audit and fresh CSV analysis | 180 matching records, 130 frozen validation or final matches, no discrepancy in the local audit. |
| Unity controlled runs | Six retained Editor QA reports | 268 lines explicitly marked OK. These are logged assertions with shared setup, not 268 independent test cases. |
| Windows | AI Refined 0.1.0 player and reopen logs | Final passes ended with zero reported errors. A separate earlier candidate failed an early learning snapshot. |
| Unity Test Framework | No dedicated project test assemblies identified | No Edit Mode or Play Mode NUnit count claimed. |

## What was exercised

The six reports covered basic level checks and physical routes (166 OK), squad assignments (57), patterns (14), ledge and cave edges (8), cave rescue (2) and rescue cases (21). The successful candidate separated the seal check from the early learning snapshot. In the earlier run, scripted early boss damage sent Vorgath toward healing before it made a qualifying attack. Zero updates were a possible outcome of that test setup.

A final Windows QA pass recorded a 2,625 HP seal floor, 350 HP Life recovery, a cancelled channel and 40 absorbed damage. On reopening, the normal QA role loaded 6 updates and 14 dodge observations. The separately exercised simulation profile loaded 18 updates and 6 observations. Automated testing used isolated storage.

A short rendered QA capture used a hidden 1920 × 1080 Windows window with a render target. The six-second combat segment recorded 869 frames, approximately 145 FPS and 11.66 ms p95 frame time. This is a short internal measurement. It cannot predict fullscreen performance across machines. Headless match timing is excluded.

## Limits

The Unity observations above are archived checks, separate from the newly executed Decision Lab and offline audit. The historical player build had 17 obsolete-API warnings. Depth-of-field shader availability, full-match frame pacing, perceived audio balance, camera comfort and recovery outside tested routes still require verification. A real human playtest is needed to assess difficulty and legibility.
