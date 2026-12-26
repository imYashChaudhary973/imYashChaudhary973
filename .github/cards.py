from pathlib import Path
from html import escape

lime, purple, orange, white, gray = "#ccfa7b", "#b89aff", "#ffac79", "#f7f7fa", "#b1b3c1"
out = Path("assets")
def rect(x,y,w,h,color,r=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'

def text(x,y,label,size=17,color=white,weight=500,anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(label))}</text>'

def save(name,height,body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" font-family="Arial,sans-serif">'
    (out/f"{name}.svg").write_text("\n".join([svg,*body,"</svg>"]), encoding="utf8")
