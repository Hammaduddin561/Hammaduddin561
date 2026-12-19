"""Render the current UTC calendar year from the public GitHub contribution grid."""
import math
import random
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

today = datetime.now(timezone.utc).date()
url = 'https://github.com/users/Hammaduddin561/contributions'
data = urllib.request.urlopen(url, timeout=30).read().decode()
dates = dict(re.findall(r'data-date="([0-9-]+)"[^>]*? id="(contribution-day-component-[0-9-]+)"', data))
nums = dict(re.findall(r'for="(contribution-day-component-[0-9-]+)"[^>]*>(No|[0-9,]+) contribution', data))
counts = [0] * 12
days = []
for day in range(1, today.timetuple().tm_yday + 1):
    date = datetime.strptime(f'{today.year}-{day}', '%Y-%j').date()
    raw = nums[dates[date.isoformat()]]
    value = 0 if raw == 'No' else int(raw.replace(',', ''))
    if value:
        counts[date.month - 1] += value
        days.append((date.isoformat(), value))
print(today.year, counts, sum(counts), len(days))
# Anchor points along the cord, in desktop coordinates.
anchors = [(390,210),(162,184),(48,289),(174,352),
           (314,251),(406,271),(437,365),(600,329),
           (729,184),(841,206),(714,282),(559,173)]

def sky(width):
    out = [f'<g font-family="Arial,sans-serif" fill="#fff4da"><text x="5%" y="95" font-size="18">{today.year}  ·  {sum(counts):,} contributions  ·  {len(days)} active days</text>']
    for date, value in days:
        rng = random.Random(date)
        x, y = rng.uniform(12,width-12), rng.uniform(123,403)
        radius = min(3, .7 + math.sqrt(value)*.37)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.2f}" fill="#e2f8ff"><title>{date} · {value}</title><animate attributeName="opacity" values=".72;1;.12;.9;.72" keyTimes="0;.2;.42;.64;1" begin="-{rng.uniform(0,5):.2f}s" dur="{rng.uniform(2.5,5):.2f}s" repeatCount="indefinite"/></circle>')
    for month, (x,y) in enumerate(anchors,1):
        value = counts[month-1]
        strength = math.sqrt(value/max(1,max(counts)))
        x = x*width/900
        out.append(f'<g transform="translate({x:.1f} {y})"><animate attributeName="opacity" values="1;.48;1;.88;1" begin="-{month*.83:.2f}s" dur="{3+month%5*.47:.2f}s" repeatCount="indefinite"/>')
        out.append(f'<g opacity="{.48+.52*strength:.3f}" transform="scale({.54+strength:.3f})"><circle r="18" fill="url(#shine)"/><path d="M0 -11L2 -2 9 0 2 2 0 11 -2 2 -9 0 -2 -2Z" fill="#fffad7"/></g>')
        out.append('</g>')
    return ''.join(out) + '</g>'

for suffix,width in [('',900),('-mobile',520)]:
    file = Path(f'assets/stardust{suffix}.svg')
    before, rest = file.read_text().split('<!--months-->')
    _, after = rest.split('<!--end-months-->')
    result = before + '<!--months-->' + sky(width) + '<!--end-months-->' + after
    ElementTree.fromstring(result)
    file.write_text(result)
