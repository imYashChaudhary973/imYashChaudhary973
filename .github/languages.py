"""Pipe a JSON array of public /languages responses in. Private repos come from a saved total."""
from collections import Counter
from datetime import date
import json
from math import pi
from pathlib import Path
import sys
from cards import gray, lime, orange, purple, rect, save, text, white

projects = json.load(sys.stdin)
private = json.loads(Path(".github/private-languages.json").read_text())
sizes = Counter(private["bytes"])
for project in projects:
    sizes.update(project)
total = sum(sizes.values())
if not all(projects) or not total:
    raise ValueError("No language bytes returned")
rows = sizes.most_common(10)
if len(sizes) > 10:
    rows.append(("Other",total-sum(n for _,n in rows)))
colors = [orange,purple,lime,"#67c6fe","#e08cb8","#56d6ba","#ffdc7a","#a2a4ff","#fa7d80","#c5d1e1","#7c8396"]
body = [rect(0,0,960,338,"#0b0c10",16),text(24,36,"LANGUAGES   /   CODE BYTES",16,lime,700),
        text(934,36,f"Through {date.today():%d %b %Y}",15,gray,500,"end")]
angle = -90
for i,((name,n),color) in enumerate(zip(rows,colors)):
    share = n/total
    arc = 2*pi*91*share
    body.append(f'<circle cx="155" cy="172" r="91" fill="none" stroke="{color}" stroke-width="25" stroke-dasharray="{arc:.4f} 600" transform="rotate({angle:.5f} 155 172)"/>')
    angle += share*360
    x,y = 315+317*(i//6),83+38*(i%6)
    body.extend([rect(x,y-13,12,12,color,4),text(x+24,y,name,18),
                 text(x+273,y,f"{share:.1%}",18,color,700,"end")])
body.extend([text(155,172,len(projects)+private["projects"],42,white,700,"middle"),
             text(155,197,"projects",17,gray,500,"middle")])
body.append(text(24,320,"Measured by code size. Public projects refresh every two days, private totals are from 26 Dec 2026.",14,gray))
save("languages",338,body)
