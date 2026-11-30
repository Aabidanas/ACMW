"""Build the submission PDF. Run from any directory with reportlab installed."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parent
W, H = 1280, 720
BG, INK, GREEN, MUTED, GOLD = map(HexColor, ['#f8f0e3', '#252d21', '#4f6131', '#687065', '#bc741e'])
C = canvas.Canvas(str(ROOT / 'ShadeShift-LaunchPad-Pitch.pdf'), pagesize=(W, H))
C.setTitle('ShadeShift | LaunchPad | Hack After Hours 2026')
C.setAuthor('Aabid Anas and Jay Rana')

def para(text, x, y, width, size=22, color=INK, font='Helvetica', leading=None):
    # Standard PDF fonts cannot reliably render mathematical Unicode symbols.
    text = text.replace('→', ' to ').replace('≈', '~').replace('≥', '&gt;=').replace('−', '-')
    p = Paragraph(text, ParagraphStyle('text', fontName=font, fontSize=size,
                  leading=leading or size*1.35, textColor=color))
    _, h = p.wrap(width, H)
    p.drawOn(C, x, y-h)
    return y-h

def page(n, tag):
    C.setFillColor(BG); C.rect(0, 0, W, H, fill=1, stroke=0)
    para('shadeshift.', 56, 684, 270, 25, GREEN, 'Helvetica-Bold')
    para(tag.upper(), 700, 677, 524, 12, MUTED)
    C.setStrokeColor(HexColor('#ddd4c2')); C.line(56, 56, 1224, 56)
    para('LAUNCHPAD  /  HACK AFTER HOURS 2026  /  SMART CITIES', 56, 40, 900, 10, MUTED)
    para(f'{n:02d} / 07', 1160, 40, 100, 10, MUTED)

def title(text, subtitle=None):
    para(text, 56, 610, 1168, 43, INK, 'Times-Roman', 49)
    if subtitle: para(subtitle, 58, 545, 1140, 20, MUTED)

def box(x,y,w,h,fill='#ede7d7'):
    C.setFillColor(HexColor(fill)); C.roundRect(x,y,w,h,18,fill=1,stroke=0)

def image_fit(path,x,y,w,h):
    img=ImageReader(str(path)); iw,ih=img.getSize(); s=min(w/iw,h/ih)
    C.drawImage(img,x+(w-iw*s)/2,y+(h-ih*s)/2,width=iw*s,height=ih*s,mask='auto')

page(1,'Sunlight-aware walking')
para('The city changes.<br/>So should your route.',56,568,760,64,INK,'Times-Roman',71)
para('Real buildings. Moving shadows.<br/>A clearer choice of where - and when - to walk.',60,365,770,27,MUTED)
box(60,141,720,113,'#e5e7d1')
para('BUSINESS BAY, DUBAI',84,225,650,13,GREEN,'Helvetica-Bold')
para('6.57 km² mapped pilot',84,195,650,31,GREEN,'Times-Roman')
para('Aabid Anas  ·  Jay Rana',60,105,700,19)
for x,y,w,h in [(920,190,90,215),(1035,235,115,260),(840,370,65,125)]:
    C.setFillColor(HexColor('#ded5bf')); C.rect(x+20,y-18,w,h,fill=1,stroke=0)
    C.setFillColor(HexColor('#c9cfaf')); C.rect(x,y,w,h,fill=1,stroke=0)
C.setStrokeColor(GOLD); C.setLineWidth(7); C.lines([(835,132,980,166),(980,166,1137,128)])
C.setStrokeColor(GREEN); C.lines([(835,132,855,285),(855,285,1137,305),(1137,305,1137,128)])
C.showPage()

page(2,'The problem')
title('A shorter walk is not always a better walk.')
para('For commuters, residents and visitors in hot cities, distance alone leaves out an important part of the journey: time spent in direct sunlight.',58,528,1100,27)
items=[('01','Shade moves','The same street changes as the sun moves across buildings.'),('02','Detours cost time','A shaded alternative needs to fit the time someone can spare.'),('03','Departure matters','A route and its departure time should be considered together.')]
for x,(num,heading,body) in zip([58,458,858],items):
    box(x,165,365,245)
    para(num,x+24,380,320,17,GOLD,'Helvetica-Bold')
    para(heading,x+24,330,320,28,INK,'Times-Roman')
    para(body,x+24,272,310,20,MUTED)
para('Our question: what is the sunlight trade-off for the time you have?',58,119,1150,25,GREEN,'Helvetica-Bold')
C.showPage()

page(3,'The working prototype')
title('Choose the walk. See the trade-off.')
image_fit(ROOT/'assets/explorer.png',56,112,875,460)
para('1  Pick two places',960,525,270,24,GREEN,'Helvetica-Bold')
para('Select named buildings or points on the real district map.',960,480,260,19,MUTED)
para('2  Set time + detour',960,388,270,24,GREEN,'Helvetica-Bold')
para('Compare the shortest walk with an evaluated alternative.',960,343,260,19,MUTED)
para('3  Move through time',960,246,270,24,GREEN,'Helvetica-Bold')
para('Recalculate predicted shadows as the selected time changes.',960,201,260,19,MUTED)
para('Actual prototype capture. Map: © OpenStreetMap contributors; supplemental heights: GlobalBuildingAtlas.',58,88,1150,11,MUTED)
C.showPage()

page(4,'The data analytics')
title('From city geometry to a timed journey.')
steps=[('City data','OSM footprints + walking graph<br/>Heights with source provenance'),('Sun + shadows','Astral solar position<br/>Projected shadow geometry'),('Journey exposure','Sample as the walker progresses<br/>Keep unknown influence separate')]
for x,(head,body) in zip([58,458,858],steps):
    box(x,331,365,167,'#e5e7d1')
    para(head,x+24,466,320,27,GREEN,'Times-Roman')
    para(body,x+24,416,315,18)
box(58,146,1165,143)
para('Constrained search, not an unconstrained promise',82,263,1100,28,INK,'Times-Roman')
para('Compare route candidates within a hard detour budget. Backend departure search also enforces waiting and arrival limits. Return unsupported, no-improvement or uncertain states when appropriate.',82,216,1090,21,MUTED)
para('React / Leaflet → FastAPI → Astral + Shapely + NetworkX   |   No LLM or trained ML model required',58,100,1160,16,GREEN)
C.showPage()

page(5,'A real calculation, with uncertainty')
title('About half a minute more walking.')
para('Worked example: 30 Nov 2026, 12:00 UAE. Same endpoints, 2-minute detour limit.',58,546,1140,20,MUTED)
box(58,300,1165,198,'#e5e7d1')
para('≈51%',85,468,370,74,GREEN,'Times-Roman')
para('lower estimated sunlight',85,372,410,22,GREEN)
para('Walking',560,470,260,17,MUTED)
para('13.46 → 13.92 min',560,432,610,32,INK,'Helvetica-Bold')
para('Estimated sunlight',560,380,300,17,MUTED)
para('8.35 → 4.10 min',560,347,610,27)
para('This is a prediction, not an established improvement.',58,282,1130,29,INK,'Times-Roman')
para('Unknown-height assumptions dominate the estimate. Modelled sunlight from known buildings is 0.64 → 0.67 min; conditional bounds overlap. The backend recommendation remains null.',58,232,1130,22,MUTED)
para('Calculated reduction: (8.35 − 4.10) / 8.35. Full-precision inputs in outputs/reports/judge_audit_light_checks.json.',58,112,1150,13,MUTED)
C.showPage()

page(6,'Evidence and feasibility')
title('A district pilot, with explicit limits.')
for x,num,label in [(58,'89','Python tests passed'),(458,'22','Frontend tests passed'),(858,'6.57 km²','Mapped pilot area')]:
    box(x,348,365,150,'#e5e7d1'); para(num,x+23,478,325,47,GREEN,'Times-Roman'); para(label,x+23,402,325,18)
para('What we checked',58,311,520,27,INK,'Times-Roman')
para('Production build; API behavior; nine real-data candidate invariants; low-sun/night handling. On 80 named-location pairs, the access fix increased graph availability from 43 to 71.',58,262,540,21,MUTED)
para('What remains unverified',675,311,545,27,INK,'Times-Roman')
para('Entrances, sidewalks, bridge elevations and height accuracy. Nine of the 80 pairs remain disconnected. Earlier 27-case replay established no positive reduction through separated bounds.',675,262,545,21,MUTED)
para('2.2 km shadow buffer · daylight elevation ≥25° · no field exposure validation · no medical safety claim',58,100,1160,16,GREEN)
C.showPage()

page(7,'LaunchPad')
title('Navigation should consider where and when.')
para('Today',58,519,510,27,GREEN,'Helvetica-Bold')
para('A working sunlight-only prototype with real district geometry, dynamic shadows, constrained route comparisons and backend departure optimisation.',58,467,520,24)
para('Next',690,519,510,27,GREEN,'Helvetica-Bold')
para('Verify high-impact height and access gaps. Surface the departure plan clearly in the UI. Evaluate more journeys against observations.',690,467,520,24)
box(58,137,1165,166,'#e5e7d1')
para('Aabid Anas',83,278,520,29,GREEN,'Times-Roman'); para('Backend, data, routing and integration',83,231,520,19)
para('Jay Rana',690,278,510,29,GREEN,'Times-Roman'); para('Frontend and map experience',690,231,510,19)
para('github.com/Aabidanas/hah26-LaunchPad',83,182,1090,20,GREEN,'Helvetica-Bold')
para('Credits: © OpenStreetMap contributors (ODbL); GlobalBuildingAtlas LoD1 (CC BY-NC 4.0). Dataset redistribution restrictions remain.',58,101,1160,11,MUTED)
C.showPage(); C.save()
print('Built 7-page ShadeShift-LaunchPad-Pitch.pdf')
