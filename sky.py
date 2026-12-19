"""Render the current UTC calendar year from the public GitHub contribution grid."""
import calendar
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
# Anchor points along the cord, in desktop coordinates, and label offsets.
anchors = [(390,210,-35),(162,184,-28),(48,289,39),(174,352,39),
           (314,251,48),(406,271,0),(437,365,38),(600,329,40),
           (729,184,-29),(841,206,-30),(714,282,39),(559,173,-30)]

def sky(width):
    out = [f'<g font-family="Arial,sans-serif" fill="#fff4da"><text x="5%" y="95" font-size="18">{today.year}  ·  {sum(counts):,} contributions  ·  {len(days)} active days</text>']
    for date, value in days:
        rng = random.Random(date)
        x, y = rng.uniform(12,width-12), rng.uniform(123,403)
        radius = min(3, .7 + math.sqrt(value)*.37)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.2f}" fill="#e2f8ff"><title>{date} · {value}</title><animate attributeName="opacity" values=".85;.24;.85" dur="{rng.uniform(3,7):.1f}s" repeatCount="indefinite"/></circle>')
    for month, (x,y,dy) in enumerate(anchors,1):
        value = counts[month-1]
        strength = math.sqrt(value/max(1,max(counts)))
        label = str(value) if month <= today.month else '–'
        x = x*width/900
        offset = 32 if month == 6 else max(37,min(width-37,x))-x
        out.append(f'<g transform="translate({x:.1f} {y})">')
        if value:
            out.append(f'<g opacity="{.48+.52*strength:.3f}" transform="scale({.54+strength:.3f})"><circle r="18" fill="url(#shine)"/><path d="M0 -11L2 -2 9 0 2 2 0 11 -2 2 -9 0 -2 -2Z" fill="#fffad7"/></g>')
        else:
            out.append('<circle r="4" fill="#263d59" stroke="#fdebc7"/>')
        out.append(f'<text x="{offset:.1f}" text-anchor="middle" y="{dy}" font-size="16" stroke="#243e59" stroke-width="3" paint-order="stroke">{calendar.month_abbr[month]} {label}</text></g>')
    return ''.join(out) + '</g>'

for suffix,width in [('',900),('-mobile',520)]:
    file = Path(f'assets/year{suffix}.svg')
    before, rest = file.read_text().split('<!--months-->')
    _, after = rest.split('<!--end-months-->')
    result = before + '<!--months-->' + sky(width) + '<!--end-months-->' + after
    ElementTree.fromstring(result)
    file.write_text(result)
