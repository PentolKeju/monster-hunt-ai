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


def paired_export():
    """Keep all seeds, but leave the rate difference blank for incomplete pairs."""
    rows = {(row['group'], int(row['seed'])): row for row in data}
    start, end = protocol['final']
    changes = []
    with (root / 'pairs.csv').open('w', newline='') as target:
        writer = csv.writer(target, lineterminator='\n')
        writer.writerow(['seed', 'fresh_winner', 'trained_winner', 'fresh_connected',
                         'fresh_attacks', 'trained_connected', 'trained_attacks', 'delta_pp'])
        for seed in range(start, end + 1):
            fresh, trained = rows['Fresh', seed], rows['Trained', seed]
            delta = ''
            if all(r['winner'] != 'Timeout' and int(r['attacks']) for r in (fresh, trained)):
                a, b = (int(r['connected']) / int(r['attacks']) for r in (fresh, trained))
                changes.append(100 * (b - a))
                delta = f'{changes[-1]:.6f}'
            writer.writerow([seed, fresh['winner'], trained['winner'], fresh['connected'],
                             fresh['attacks'], trained['connected'], trained['attacks'], delta])
    if changes:
        print(f'{len(changes)} complete pairs, mean hit rate change {statistics.mean(changes):+.2f} pp')


def paired_chart():
    """Align the two frozen D policies by seed, regardless of CSV row order."""
    start, end = protocol['final']
    seeds = range(start, end + 1)
    cases = [('Fresh', 'Empty memory'), ('Trained', f"Round {protocol['selected']}")]
    outcomes = {group: {int(r['seed']): r['winner'] for r in data if r['group'] == group}
                for group, _ in cases}
    width = 310 + 33 * len(seeds)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="232" '
        f'viewBox="0 0 {width} 232" role="img" aria-labelledby="title desc">',
        '<title id="title">Vorgath vs. the hunters, by starting seed</title>',
        f'<desc id="desc">Each column pairs two battles with the same seed, from {start} to {end}. '
        'Gold diamonds mark boss wins, blue circles mark hunter wins and a dash marks a timeout.</desc>',
        f'<rect width="{width}" height="232" rx="16" fill="#0a1d28"/>',
        '<g font-family="Arial,Helvetica,sans-serif" fill="#f1f7f6" font-size="20">',
        '<text x="28" y="40" font-weight="bold">Match outcomes</text>',
    ]

    def marker(winner, x, y):
        shape = {
            'Boss': '<path d="M0-12L12 0L0 12L-12 0Z" fill="#ffd180"/>',
            'Hunter': '<circle r="9" fill="#69bbdf"/>',
            'Timeout': '<path d="M-8 0H8" stroke="#dde4ec" stroke-width="4"/>',
        }[winner]
        svg.append(f'<g transform="translate({x} {y})">{shape}</g>')

    for x, winner, label in [(width - 450, 'Boss', 'Boss win'), (width - 300, 'Hunter', 'Hunter win'),
                             (width - 135, 'Timeout', 'Timeout')]:
        marker(winner, x, 33)
        svg.append(f'<text x="{x+20}" y="40">{label}</text>')
    svg.append(f'<path d="M28 61H{width-28}" stroke="#34515b"/>')
    svg.append(f'<text x="{width-27}" y="92" fill="#b6cdd4" text-anchor="end" font-size="17">Boss wins</text>')
    for col, seed in enumerate(seeds):
        x = 210 + 33 * col
        svg.append(f'<rect x="{x-15}" y="106" width="30" height="101" rx="6" fill="#13313e"/>')
        svg.append(f'<text x="{x}" y="92" fill="#b6cdd4" text-anchor="middle" font-size="16">{seed % 100:02}</text>')
    svg.append(f'<text x="28" y="92" font-size="17" fill="#b6cdd4">Seed {start//100}xx</text>')
    for row, (group, label) in enumerate(cases):
        y = 132 + 49 * row
        wins = sum(value == 'Boss' for value in outcomes[group].values())
        svg.append(f'<text x="28" y="{y+7}">{label}</text>')
        for col, seed in enumerate(seeds):
            marker(outcomes[group][seed], 210 + 33 * col, y)
        svg.append(f'<text x="{width-27}" y="{y+7}" font-weight="bold" text-anchor="end">{wins} / {len(seeds)}</text>')
    svg.append('</g></svg>')
    (root / 'paired.svg').write_bytes(('\n'.join(svg) + '\n').encode())


paired_export()
paired_chart()
chart('wins.svg', 'How often did Vorgath win?', '20 matched seeds per row   /   0 to 100%   /   timeouts remain in the denominator',
      output[-5:], 'win_pct', 100, '%')
chart('duration.svg', 'Mean encounter duration', 'Seconds of game time   /   0 to 480 s   /   includes timeouts',
      output[-5:], 'seconds', 480, ' s')
chart('validation.svg', 'Attack accuracy by training checkpoint', 'Frozen validation   /   five seeds per checkpoint   /   pooled hit rate, 0 to 100%',
      output[1:7], 'hit_pct', 100, '%')
print('Validated 180 rows across 12 groups.')
