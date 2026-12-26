"""Build the model cards using public BuilderHelm download counts."""
from datetime import date
import json
import sys
from cards import gray, lime, orange, purple, rect, save, text, white

models = sorted(json.load(sys.stdin), key=lambda m: m["downloads"], reverse=True)
if not models or len(models) >= 1000:
    raise ValueError("Check the model catalog and pagination")
body = [rect(0,0,310,277,"#0b0c10",16),rect(322,0,638,277,"#0b0c10",16),
        text(23,36,"HUGGING FACE",16,lime,700),
        text(23,90,f'{sum(m["downloads"] for m in models):,}',43,white,700),
        text(23,118,"Downloads in 30 days",18,gray),
        text(23,179,len(models),37,orange,700),text(23,205,"Public model repos",18,gray),
        text(23,250,f"BuilderHelm   /   {date.today():%d %b %Y}",15,gray),
        text(346,36,"MOST DOWNLOADED   /   30 DAYS",16,purple,700)]
for i,m in enumerate(models[:5]):
    label = m["id"].split("/")[-1]
    if len(label)>45:
        label = label[:42]+"…"
    y = 74+i*43
    width = round(576*m["downloads"]/max(1,models[0]["downloads"]))
    body.extend([text(346,y,label,17),text(928,y,f'{m["downloads"]:,}',17,white,700,"end"),
                 rect(346,y+10,576,5,"#262730",2),rect(346,y+10,width,5,purple,2)])
save("models",277,body)
