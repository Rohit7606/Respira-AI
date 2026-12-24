"""Render self-contained editable SVG figures. Run from the repository root."""
import json
from pathlib import Path

OUT = Path("docs/assets")
ink = "#064e49"
mint = "#c7eee4"


def text(x, y, value, size=23, fill=ink, weight=500, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{value}</text>'


def write(name, width, height, parts):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" font-family="Inter,Arial,sans-serif">')
    (OUT / (name + ".svg")).write_text(chr(10).join([svg, *parts, "</svg>"]), encoding="utf8")


def flow(name, title, cards):
    parts = ['<rect width="1120" height="520" fill="#f0faf8" rx="24"/>',
             text(42, 65, title, 34, weight=700),
             '<path d="M354 183H401 M718 183H765 M930 267V322 M766 406H719 M402 406H355" stroke="#127e6d" stroke-width="4"/>',
             '<path fill="#127e6d" d="M401 183l-13 -9v18z M768 183l-13 -9v18z M930 323l-9 -13h18z M718 406l13 -9v18z M352 406l13 -9v18z"/>']
    for i,(title,a,b) in enumerate(cards):
        x=[38,402,766,766,402,38][i]
        y=103 if i<3 else 322
        parts.extend([f'<rect x="{x}" y="{y}" width="316" height="164" rx="18" fill="{ink if i==0 else mint}"/>',
                      text(x+22,y+46,f"0{i+1}   {title}",24,"white" if i==0 else ink,700),
                      text(x+22,y+91,a,21,"white" if i==0 else ink),
                      text(x+22,y+123,b,21,"white" if i==0 else ink)])
    write(name,1120,520,parts)


flow("architecture","An assessment round trip",[
    ("Next.js","Intake form","Supabase session"),("FastAPI","Verify bearer token","Validate request"),
    ("Local models","XGBoost score","Isolation Forest flag"),("Optional weather","Postal code lookup","Separate from score"),
    ("Supabase","Insert under owner ID","Row-level policies"),("Dashboard","Display saved result","Refresh recent history")])
flow("pipeline","From simulation to a model score",[
    ("Simulation","Generate inputs","Assign rule-based labels"),("Training","Historical split","SMOTE before split"),
    ("Frozen artifact","XGBoost trees","Saved cutoff 0.42"),("New assessment","Build eleven features","Fixed pollution index"),
    ("Inference","Read positive score","Compare with cutoff"),("Interpretation","Synthetic target","No calibrated risk")])
for name,label,width,icon in [
    ("next","Next.js",88,"M9 22V8L21 22V8"),("ts","TypeScript",117,"M8 9H22M15 9V22"),
    ("api","FastAPI",98,"M18 6L9 16H16L12 24L22 12H15Z"),
    ("xgb","XGBoost",103,"M15 7V14M9 22V14H21V22"),
    ("db","Supabase",111,"M9 9H21V21H9ZM9 15H21")]:
    write(name,width,30,[f'<rect width="{width}" height="30" rx="7" fill="{ink}"/>',
                         f'<path d="{icon}" stroke="#86f5ca" stroke-width="2" fill="none"/>',
                         text(31,20,label,13.5,"white",600)])
write("goal",96,96,['<rect width="96" height="96" rx="16" fill="#4C9F38"/>',
    '<path d="M48 77L19 47C2 22 35 10 48 30C63 10 93 23 77 47Z" fill="white"/>',
    '<path d="M13 47H33L39 37L47 58L55 42L60 47H83" fill="none" stroke="#4C9F38" stroke-width="4"/>'])
data=json.loads(Path("docs/evaluation.json").read_text())
items=['<rect width="1120" height="510" rx="24" fill="#f0faf8"/>',
       text(44,60,"Fixed cutoff 0.42",31,weight=700),text(575,60,"Score calibration",31,weight=700),
       text(44,100,"Rows = label   /   Columns = prediction",20),
       text(575,100,"Observed fraction vs mean score by bin",20),
       text(226,158,"Negative",21,anchor="middle"),text(404,158,"Positive",21,anchor="middle"),
       text(44,244,"Negative",20),text(44,356,"Positive",20),
       '<path d="M672 140V401H1000" stroke="#608783" fill="none" stroke-width="2"/>',
       '<path d="M672 400L1000 140" stroke="#608783" stroke-width="2" stroke-dasharray="7 6"/>']
for i,row in enumerate(data["matrix"]):
    for j,count in enumerate(row):
        x,y=145+j*178,180+i*112
        items += [f'<rect x="{x}" y="{y}" width="166" height="103" rx="14" fill="{ink if i==j else mint}"/>',
                  text(x+83,y+64,f"{count:,}",34,"white" if i==j else ink,700,"middle")]
for x,y in data["calibration"]:
    items.append(f'<circle cx="{672+328*x}" cy="{400-260*y}" r="7" fill="#008877"/>')
for i in (0,.5,1):
    items += [text(652,406-260*i,str(i),18,anchor="end"),text(672+328*i,431,str(i),18,anchor="middle")]
items += [text(44,475,"10,000 new simulations   /   seed 20261224",21),text(575,475,"Dashed line = perfect agreement",21)]
write("evaluation",1120,510,items)
