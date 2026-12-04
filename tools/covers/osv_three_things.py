"""Body diagram (overview.svg) for "Three things osv.dev taught me". Numbers from the OSV export and API, 2026-12-04.

Run from the repo root:  python tools/covers/osv_three_things.py content/posts/three-things-osv-dev-taught-me/overview.svg
"""
import math, sys
F="Segoe UI, system-ui, -apple-system, Roboto, Helvetica, Arial, sans-serif"; M="Consolas, Menlo, monospace"
RED,ORG,AMB,GRN,CYN,VIO,INK,SOFT,DIM="#ef4444","#f97316","#d97706","#22c55e","#22d3ee","#a78bfa","#f8fafc","#cbd5e1","#94a3b8"
def t(x,y,s,size=14,fill=INK,w=400,a="start",mono=False,ls=0):
    s=s.replace("&","&amp;").replace("<","&lt;")
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}"'+(f' font-family="{M}"' if mono else '')+(f' letter-spacing="{ls}"' if ls else '')+f'>{s}</text>'
def card(x,y,w,h,stroke="#334155"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="url(#card)" stroke="{stroke}" filter="url(#sh)"/>'
def pill(x,y,s,c,w=None):
    w=w or int(len(s)*7.6+20)
    return f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-opacity=".7"/>'+t(x+w/2,y+17,s,12,c,700,"middle")
o=[f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630" font-family="{F}">
<title>Three cards. One: npm in OSV, 233,654 records, of which 225,390 (96.5%) are MAL- malicious packages and 8,262 GHSA advisories. Two: Log4Shell's fixed version by who ships it: Maven 2.15.0, Debian 11 2.15.0-1~deb11u1, Ubuntu 20.04 2.15.0-0.20.04.1, Ubuntu 18.04 2.10.0-2ubuntu0.1, a backport below the upstream fix. Three: one bug, at least 17 records: CVE-2021-44228 linked to a GHSA alias, Debian and Ubuntu records via upstream, and 12 SUSE and openSUSE notices via related.</title>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#1e1b4b"/></linearGradient>
<radialGradient id="gl" cx=".5" cy=".6" r=".6"><stop offset="0" stop-color="{RED}" stop-opacity=".18"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#fff" fill-opacity=".07"/></pattern>
<linearGradient id="card" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f2937"/><stop offset="1" stop-color="#111827"/></linearGradient>
<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#000" flood-opacity=".45"/></filter>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<rect width="1200" height="630" fill="url(#bg)"/><rect width="1200" height="630" fill="url(#gl)"/><rect width="1200" height="630" fill="url(#dots)"/>''']
o.append(t(60,72,"OSV.DEV · WHAT THE RAW DATA SHOWED",18,"#fca5a5",700,ls=3))
o.append(t(60,124,"Three things osv.dev taught me",50,INK,800))
o.append(t(60,162,"Counted from the public data and API, 4 December 2026.",22,SOFT))
Y,H=200,400
# card 1: donut
x=60; o.append(card(x,Y,340,H)); o.append(t(x+24,Y+36,"1 · MOSTLY MALWARE",14,RED,700,ls=2))
cx,cy,r=x+170,Y+165,78; C=2*math.pi*r; f=225390/233654
o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CYN}" stroke-width="22"/>')
o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RED}" stroke-width="22" stroke-dasharray="{C*f-3:.1f} {C:.1f}" transform="rotate(-90 {cx} {cy})" filter="url(#glow)"/>')
o.append(t(cx,cy+6,"96.5%",34,INK,800,"middle")); o.append(t(cx,cy+30,"MAL-",14,RED,700,"middle",mono=True))
o.append(t(x+24,Y+300,"npm · 233,654 records",15,INK,700))
o.append(f'<rect x="{x+24}" y="{Y+318}" width="12" height="12" rx="3" fill="{RED}"/>'+t(x+44,Y+329,"225,390 malicious packages",14,SOFT))
o.append(f'<rect x="{x+24}" y="{Y+344}" width="12" height="12" rx="3" fill="{CYN}"/>'+t(x+44,Y+355,"8,262 GHSA advisories (bugs)",14,SOFT))
o.append(t(x+24,Y+384,"191,417 of them with 2025 IDs",13,DIM))
# card 2: fixed versions
x=430; o.append(card(x,Y,340,H)); o.append(t(x+24,Y+36,"2 · “FIXED” DEPENDS ON WHO",14,ORG,700,ls=2))
o.append(t(x+24,Y+66,"Log4Shell, CVE-2021-44228",15,INK,700))
rows=[("Maven (Apache)","2.15.0",GRN,False),("Debian 11","2.15.0-1~deb11u1",GRN,False),("Ubuntu 20.04","2.15.0-0.20.04.1",GRN,False),("Ubuntu 18.04","2.10.0-2ubuntu0.1",AMB,True),("Ubuntu 16.04 Pro","2.4-2ubuntu0.1~esm1",AMB,True)]
for i,(who,v,c,hi) in enumerate(rows):
    yy=Y+92+i*52
    o.append(f'<rect x="{x+20}" y="{yy}" width="300" height="42" rx="10" fill="#ffffff" fill-opacity="{.07 if hi else .035}"'+(f' stroke="{AMB}" stroke-opacity=".6"' if hi else '')+'/>')
    o.append(t(x+34,yy+17,who,12,DIM,600)); o.append(t(x+34,yy+35,v,15,c,700,mono=True))
o.append(t(x+24,Y+384,"backported: a lower number can be fixed",13,DIM))
# card 3: one bug, many records
x=800; o.append(card(x,Y,340,H)); o.append(t(x+24,Y+36,"3 · ONE BUG, 17 RECORDS",14,VIO,700,ls=2))
cx,cy=x+170,Y+200
nodes=[(x+170,Y+100,"GHSA-jfh8-…","alias",CYN),(x+70,Y+300,"DEBIAN · DSA","upstream",GRN),(x+270,Y+300,"UBUNTU-CVE","upstream",GRN),(x+290,Y+150,"12 SUSE","related",AMB),(x+50,Y+150,"MAL? no","",DIM)]
nodes=nodes[:4]
for nx,ny,lab,kind,c in nodes:
    o.append(f'<path d="M{cx} {cy} L{nx} {ny}" stroke="{c}" stroke-width="2" stroke-dasharray="5 5" opacity=".8"/>')
for nx,ny,lab,kind,c in nodes:
    w=len(lab)*8+26
    o.append(f'<rect x="{nx-w/2}" y="{ny-16}" width="{w}" height="32" rx="16" fill="#0f172a" stroke="{c}"/>'+t(nx,ny+5,lab,13,INK,700,"middle",mono=True))
    o.append(t(nx,ny-24 if ny<cy else ny+32,kind,12,c,700,"middle"))
o.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="#111827"/>')
o.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="{RED}" fill-opacity=".18" stroke="{RED}" stroke-width="2" filter="url(#glow)"/>')
o.append(t(cx,cy-4,"CVE-2021-",13,INK,700,"middle",mono=True)); o.append(t(cx,cy+14,"44228",15,INK,800,"middle",mono=True))
o.append(t(x+24,Y+384,"count bugs, not records",13,DIM))
o.append('</svg>\n')
open(sys.argv[1],"w",encoding="utf-8").write("".join(o))
