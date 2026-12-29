"""Recalculate Refined01 tables and charts with Python's standard library."""
import csv
import json
import statistics
from pathlib import Path

root = Path(__file__).resolve().parent
protocol = json.loads((root / 'protocol.json').read_text())
with (root / 'matches.csv').open() as source:
    data = list(csv.DictReader(source))

finals = ['Fresh', 'ModeA', 'ModeB', 'ModeC', 'Trained']
validation = [f'Val{n}' for n in protocol['validation_rounds']]
groups = ['Training'] + validation + finals
assert len(data) == 180 and {r['group'] for r in data} == set(groups)
output = []
for group in groups:
    rows = [row for row in data if row['group'] == group]
    part = 'training' if group == 'Training' else 'validation' if group in validation else 'final'
    start, end = protocol[part]
    assert sorted(int(row['seed']) for row in rows) == list(range(start, end + 1))
    mode = group[-1] if group.startswith('Mode') else 'D'
    for row in rows:
        assert row['mode'] == mode and int(row['level']) == protocol['level']
        assert row['winner'] in {'Boss', 'Hunter', 'Timeout'}
        if part != 'training':
            assert row['qUpdates'] in {'0', 'N/A'}
            expected = int(group[3:]) if group in validation else 0 if group == 'Fresh' else protocol['selected']
            assert int(row['checkpoint']) == expected
        assert 0 <= int(row['connected']) <= int(row['attacks'])

    def total(name):
        return sum(int(row[name]) for row in rows if row[name] != 'N/A')

    def mean(name):
        return round(statistics.mean(float(row[name]) for row in rows), 2)

    def percent(hits, attempts):
        return round(100 * hits / attempts, 2) if attempts else 'N/A'

    wins, losses, timeouts = [sum(row['winner'] == result for row in rows)
                              for result in ('Boss', 'Hunter', 'Timeout')]
    output.append(dict(group=group, n=len(rows), wins=wins, losses=losses, timeouts=timeouts,
                       win_pct=percent(wins, len(rows)), hit_pct=percent(total('connected'), total('attacks')),
                       seconds=mean('duration'), median_s=round(statistics.median(float(r['duration']) for r in rows), 2),
                       dealt=mean('bossOut'), received=mean('bossIn'), hp=mean('hp'),
                       q_changes=total('qChanged') if mode in 'BD' else 'N/A',
                       n_changes=total('nChanged') if mode in 'CD' else 'N/A',
                       forecast_pct=percent(total('correct'), total('judged')),
                       dominant_pct=percent(total('baselineCorrect'), total('judged')),
                       coverage_pct=percent(total('judged'), total('observed')) if mode in 'CD' else 'N/A',
                       route_failures=total('bossRouteFailures'), hunter_incidents=total('navFailures')))

with (root / 'summary.csv').open('w', newline='') as target:
    writer = csv.DictWriter(target, fieldnames=output[0].keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerows(output)


def chart(path, title, subtitle, items, metric, end, unit):
    height = len(items) * 44 + 118
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" role="img">',
           f'<title>{title}</title><rect width="100%" height="100%" rx="12" fill="#0d1b25"/>',
           '<g fill="#ebf2ef" font-family="Arial,sans-serif" font-size="16">',
           f'<text x="26" y="36" font-size="22" font-weight="bold">{title}</text>',
           f'<text x="26" y="62" fill="#b2c6ce" font-size="14">{subtitle}</text>']
    for index, row in enumerate(items):
        label = row['group'].replace('Trained', 'D / R30').replace('Fresh', 'D / fresh').replace('Mode', 'Mode ').replace('Val', 'Round ')
        y = 86 + 44 * index
        x = 520 * row[metric] / end
        color = '#eabd72' if row['group'] == 'Trained' else '#56c7b0'
        svg.extend([f'<text x="26" y="{y+17}">{label}</text>',
                    f'<rect x="140" y="{y}" width="520" height="20" rx="3" fill="#263e49"/>',
                    f'<rect x="140" y="{y}" width="{x:.2f}" height="20" rx="3" fill="{color}"/>',
                    f'<text x="676" y="{y+16}">{row[metric]:g}{unit}</text>'])
    svg.append('</g></svg>')
    (root / path).write_bytes(('\n'.join(svg) + '\n').encode())


chart('wins.svg', 'How often did Vorgath win?', '20 matched seeds per row   /   0 to 100%   /   timeouts remain in the denominator',
      output[-5:], 'win_pct', 100, '%')
chart('duration.svg', 'Mean encounter duration', 'Seconds of game time   /   0 to 480 s   /   includes timeouts',
      output[-5:], 'seconds', 480, ' s')
chart('validation.svg', 'Attack accuracy by training checkpoint', 'Frozen validation   /   five seeds per checkpoint   /   pooled hit rate, 0 to 100%',
      output[1:7], 'hit_pct', 100, '%')
print('Validated 180 rows across 12 groups.')
