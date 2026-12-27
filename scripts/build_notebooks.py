"""Generate editable, extractable handwritten-style supplementary notes.

Source: field_notes.json. Existing three original notebooks are not read or
rewritten. Embedded Caveat typefaces are provided under SIL OFL.
Build: python -m pip install reportlab
       python scripts/build_notebooks.py
"""
from pathlib import Path
from math import hypot
import json
import re
import random
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"scripts/field_notes.json"
OUTPUT=ROOT/"notebooks"
FONTS=ROOT/"assets/fonts"
for name,file in (("Hand","Caveat_400Regular.ttf"),("HandBold","Caveat_700Bold.ttf")):
    pdfmetrics.registerFont(TTFont(name,str(FONTS/file)))
W,H=A4
X=49
RIGHT=W-42
WIDTH=RIGHT-X
FONT="Hand"
BOLD="HandBold"
PAPER="#f8fbfa"
MISSING={"→":" -> ","λ":"lambda","√":"sqrt","ᵀ":" transpose","⇒":" -> ","↑":"up","↓":"down",
         "✓":"[ok]","→":" -> ","₂":"2","ᵏ":"k","×":"×"}
def safe(s):
    return "".join(MISSING.get(ch,ch) for ch in str(s))
def color(h):
    return HexColor(h)
def stringwidth(s,size,weight=False):
    return pdfmetrics.stringWidth(safe(s),BOLD if weight else FONT,size)
def txt(c,x,y,s,size=16,ink="#213c54",weight=False,angle=0,align="left",draw=True):
    if not draw:return
    c.saveState();c.translate(x,H-y);c.rotate(angle)
    c.setFont(BOLD if weight else FONT,size);c.setFillColor(color(ink))
    s=safe(s)
    if align=="center":c.drawCentredString(0,0,s)
    elif align=="right":c.drawRightString(0,0,s)
    else:c.drawString(0,0,s)
    c.restoreState()
def line(c,x1,y1,x2,y2,col,width=.85,dash=None,draw=True):
    if not draw:return
    c.setStrokeColor(color(col));c.setLineWidth(width);c.setDash(dash or [])
    c.line(x1,H-y1,x2,H-y2);c.setDash([])
def curve(c,x1,y1,x2,y2,c1,c2,col,width=1.3,arrow=True,draw=True):
    if not draw:return
    c.setStrokeColor(color(col));c.setLineWidth(width)
    p=c.beginPath();p.moveTo(x1,H-y1);p.curveTo(c1[0],H-c1[1],c2[0],H-c2[1],x2,H-y2);c.drawPath(p)
    if arrow:
        vx=x2-c2[0];vy=y2-c2[1];l=hypot(vx,vy)
        if l:
            vx/=l;vy/=l
            for sg in (-1,1):line(c,x2,y2,x2-vx*7+sg*vy*4,y2-vy*7-sg*vx*4,col,width)
def circle(c,x,y,r,col,fill=None,draw=True):
    if not draw:return
    c.setStrokeColor(color(col));c.setLineWidth(1.0)
    if fill:c.setFillColor(color(fill))
    c.circle(x,H-y,r,stroke=1,fill=int(bool(fill)))
def under(c,x,y,w,col,draw=True):
    if draw:curve(c,x,y,x+w,y-1,(x+w*.28,y-2),(x+w*.72,y+1.5),col,1.6,arrow=False)
def star(c,x,y,col,draw=True):
    if not draw:return
    # An open, hand-drawn asterisk, not an icon panel.
    for dx,dy in [(6,0),(3,5),(-3,5)]:
        line(c,x-dx,y-dy,x+dx,y+dy,col,1)
def high(c,x,y,s,size,p,draw=True):
    if draw:
        c.setFillColor(color(p["highlight"]))
        c.roundRect(x-2,H-y-3,stringwidth(s,size,True)+7,size*.72,2,fill=1,stroke=0)
    txt(c,x,y,s,size,p["ink"],True,draw=draw)
def styled_words(text):
    # Bold markup is a second ink color for important terms, not a link or a box.
    chunks=re.split(r"(\*\*.*?\*\*)",safe(text))
    words=[]
    for chunk in chunks:
        if not chunk:continue
        bold=chunk.startswith("**") and chunk.endswith("**")
        value=chunk[2:-2] if bold else chunk
        for w in re.findall(r"\S+",value): words.append((w,bold))
    return words
def styled_lines(text,w,size):
    lines=[];ln=[];used=0
    for word,bold in styled_words(text):
        space=stringwidth(" ",size,bold) if ln else 0
        ww=stringwidth(word,size,bold)
        if ww>w: # break an exceptionally long identifier, never clip.
            raise ValueError(f"Word too wide: {word!r} / {w}")
        if ln and used+space+ww>w:
            lines.append(ln);ln=[];used=0;space=0
        ln.append((word,bold));used+=space+ww
    if ln:lines.append(ln)
    return lines
def paragraph(c,x,y,text,w,size,leading,p,base=None,em=None,draw=True,align="left"):
    base=base or p["ink"];em=em or p["teal"]
    for ln in styled_lines(text,w,size):
        total=sum(stringwidth(word,size,bold)+(stringwidth(" ",size,bold) if i else 0)
                  for i,(word,bold) in enumerate(ln))
        xx=x+(w-total)/2 if align=="center" else x
        for i,(word,bold) in enumerate(ln):
            if i:xx+=stringwidth(" ",size,bold)
            txt(c,xx,y,word,size,em if bold else base,bold,draw=draw)
            xx+=stringwidth(word,size,bold)
        y+=leading
    return y
def heading(c,x,y,s,p,size=19,draw=True,max_width=None):
    if max_width:
        while stringwidth(s,size,True)>max_width and size>14.5:size-=.4
        if stringwidth(s,size,True)>max_width:raise ValueError("Heading too wide: "+s)
    txt(c,x,y,s,size,p["accent"],True,draw=draw)
    under(c,x,y+4,min(stringwidth(s,size,True),170),p["accent"],draw)
    return y+21
def short_label(c,x,y,label,w,p,size=17,draw=True):
    return paragraph(c,x-w/2,y,label,w,size,16,p,base=p["accent"],em=p["teal"],draw=draw,align="center")
def scribble_brace(c,x,y1,y2,p,draw=True):
    if draw:
        mid=(y1+y2)/2
        c.setStrokeColor(color(p["soft"]));c.setLineWidth(.9)
        path=c.beginPath();path.moveTo(x,H-y1);path.curveTo(x+8,H-y1-2,x+3,H-mid+6,x+10,H-mid);path.curveTo(x+3,H-mid-6,x+8,H-y2+2,x,H-y2);c.drawPath(path)
def diagram(c,visual,y,p,draw=True):
    """Open annotated diagram. Each kind has distinct structural geometry."""
    k=visual["kind"];labs=visual["labels"];a=p["accent"];t=p["teal"];warn=p["warn"]
    x0=68;x1=W-69
    if k=="route":
        n=len(labs);coords=[x0+i*(x1-x0)/(n-1) for i in range(n)]
        w=max(66,min(126,(x1-x0)/(n-1)-4))
        for i,(x,l) in enumerate(zip(coords,labs)):
            circle(c,x,y+20,6,a,p["highlight"],draw)
            short_label(c,x,y+45,l,w,p,16.7,draw)
            if i<n-1:curve(c,x+8,y+20,coords[i+1]-9,y+20,(x+23,y+4),(coords[i+1]-24,y+34),a,1.15,draw=draw)
    elif k=="loop":
        n=len(labs);coords=[x0+12+i*(x1-x0-24)/(n-1) for i in range(n)]
        w=max(70,min(132,(x1-x0)/(n-1)))
        for i,(x,l) in enumerate(zip(coords,labs)):
            short_label(c,x,y+16,l,w,p,17,draw)
            circle(c,x,y+41,5,t,None,draw)
            if i<n-1:curve(c,x+8,y+41,coords[i+1]-8,y+41,(x+24,y+27),(coords[i+1]-24,y+54),a,1.1,draw=draw)
        curve(c,coords[-1],y+47,coords[0],y+47,(coords[-1]+30,y+75),(coords[0]-30,y+75),p["teal"],1.2,draw=draw)
    elif k=="compare":
        # Three open paired arrows, each with different semantic label.
        pairs=list(zip(labs[::2],labs[1::2]))
        for i,(top,bottom) in enumerate(pairs):
            x=120+i*178
            short_label(c,x,y+12,top,153,p,17,draw)
            curve(c,x-2,y+25,x+4,y+45,(x+14,y+28),(x-14,y+38),a,1.2,draw=draw)
            short_label(c,x,y+62,bottom,150,p,19,draw)
            under(c,x-35,y+67,70,t,draw)
    elif k=="layers":
        for i,l in enumerate(labs):
            yy=y+8+i*24
            span=300+i*60
            short_label(c,W/2,yy+8,l,span-10,p,17,draw)
            line(c,W/2-span/2,yy+13,W/2+span/2,yy+14,a,.9,draw=draw)
            line(c,W/2-span/2,yy+10,W/2-span/2,yy+14,a,.9,draw=draw)
            line(c,W/2+span/2,yy+10,W/2+span/2,yy+14,a,.9,draw=draw)
    elif k=="graph":
        xy=[(105,y+41),(232,y+15),(232,y+66),(407,y+15),(407,y+66)]
        edges=[(0,1),(0,2),(1,3),(2,3),(2,4)]
        for i,j in edges:
            xa,ya=xy[i];xb,yb=xy[j];dx=xb-xa;dy=yb-ya;ll=hypot(dx,dy);ux=dx/ll;uy=dy/ll
            curve(c,xa+ux*15,ya+uy*15,xb-ux*15,yb-uy*15,
                  (xa+dx*.35,ya+dy*.35-3),(xa+dx*.7,ya+dy*.7+2),a,1.1,draw=draw)
        for i,(xx,yy) in enumerate(xy):
            circle(c,xx,yy,14,t if i>0 else a,p["highlight"] if i==0 else None,draw)
            txt(c,xx,yy+5,labs[i],17,p["ink"],True,align="center",draw=draw)
        txt(c,500,y+35,"layers",15,p["soft"],True,angle=-5,draw=draw)
    elif k=="timeline":
        n=len(labs);coords=[x0+i*(x1-x0)/(n-1) for i in range(n)]
        line(c,x0-5,y+38,x1+4,y+38,a,1.4,draw=draw)
        for i,(x,l) in enumerate(zip(coords,labs)):
            line(c,x,y+31,x,y+45,a,.9,draw=draw)
            circle(c,x,y+38,4,a,p["highlight"],draw)
            yy=y+15 if i%2==0 else y+62
            short_label(c,x,yy,l,max(88,min(145,(x1-x0)/(n-1)+8)),p,15.8,draw)
    elif k=="split":
        n=len(labs);left=70;span=W-140;ww=span/n
        for i,l in enumerate(labs):
            x=left+i*ww;xx=x+ww/2
            if draw:
                c.setFillColor(color(p["highlight"] if i%2==0 else "#e7ecec"))
                c.rect(x,H-(y+52),ww-3,22,fill=1,stroke=0)
            line(c,x,y+29,x+ww-3,y+29,a,.9,draw=draw)
            line(c,x,y+26,x,y+55,t,.9,draw=draw)
            short_label(c,xx,y+15,l,ww-10,p,17,draw)
        txt(c,left,y+70,"keep boundary fixed",14.5,p["soft"],True,draw=draw)
    elif k=="queue":
        txt(c,62,y+12,labs[0],16,a,True,draw=draw)
        curve(c,83,y+37,137,y+37,(100,y+24),(115,y+47),a,1.1,draw=draw)
        for cx in (155,179,203,227):circle(c,cx,y+37,10,t,p["highlight"],draw)
        txt(c,192,y+61,labs[1],14.9,p["soft"],True,align="center",draw=draw)
        for yy in (y+20,y+37,y+54):
            curve(c,241,y+37,310,yy,(266,y+28),(283,yy+3),a,1.0,draw=draw)
            line(c,312,yy,411,yy,t,1.0,draw=draw)
        txt(c,362,y+9,labs[2],16,a,True,align="center",draw=draw)
        curve(c,415,y+37,474,y+37,(438,y+19),(455,y+49),a,1.1,draw=draw)
        txt(c,499,y+62,labs[3],15,p["soft"],True,align="center",draw=draw)
    elif k=="matrix":
        xx,yy=W/2-8,y+27
        cellw=92;cellh=23
        for i in range(3):line(c,xx+cellw*i,yy,xx+cellw*i,yy+cellh*2,a,.9,draw=draw)
        for i in range(3):line(c,xx,yy+cellh*i,xx+cellw*2,yy+cellh*i,a,.9,draw=draw)
        for i,(l,val) in enumerate(zip(("TP","FN","FP","TN"),visual["values"])):
            rr,cc=divmod(i,2);txt(c,xx+cellw*(cc+.5),yy+cellh*(rr+.72),f"{l} {val}",17,t if i in (0,3) else warn,True,align="center",draw=draw)
        txt(c,xx+cellw*.5,yy-5,labs[0],15,a,True,align="center",draw=draw)
        txt(c,xx+cellw*1.5,yy-5,labs[1],15,a,True,align="center",draw=draw)
        txt(c,xx-14,yy+cellh*.75,labs[2],15,a,True,align="right",draw=draw)
        txt(c,xx-14,yy+cellh*1.75,labs[3],15,a,True,align="right",draw=draw)
    else:
        raise ValueError("unknown diagram: "+k)
    return paragraph(c,X,y+87,visual["caption"],WIDTH,14.6,16,p,base=p["soft"],draw=draw)
def chapter_content(c,ch,p,y,scale,draw=True,layout=None):
    layout=layout or ch["layout"]
    size=16.2*scale;lead=18.2*scale
    details=ch["concepts"]
    # Open split notes versus main + marginal annotation. No card backgrounds.
    if layout=="split":
        gap=21;colw=(WIDTH-gap)/2
        ys=[]
        for i,(head,body) in enumerate(details[:2]):
            xx=X+i*(colw+gap)
            yy=heading(c,xx,y,head,p,18.7*scale,draw,colw)
            yy=paragraph(c,xx,yy,body,colw,size,lead,p,draw=draw)
            ys.append(yy)
        y=max(ys)+10*scale
        line(c,X,y-6,RIGHT,y-8,p["highlight"],.65,draw=draw)
        for head,body in details[2:]:
            y=heading(c,X,y+8,head,p,18.7*scale,draw)
            y=paragraph(c,X,y,body,WIDTH,size,lead,p,draw=draw)
    elif layout=="wide":
        for head,body in details:
            y=heading(c,X,y,head,p,18.7*scale,draw,WIDTH)
            y=paragraph(c,X,y,body,WIDTH,size,lead,p,draw=draw)+5*scale
    else:
        mw=WIDTH-151;rx=X+mw+17
        note=ch.get("margin","Explain the invariant, show an example, test a failure, state what you did not measure.")
        yy=y+4
        if draw:
            star(c,rx+2,yy-4,p["warn"])
        txt(c,rx+12,yy,"Remember!",18.4*scale,p["warn"],True,angle=-2,draw=draw)
        m=paragraph(c,rx,yy+25,note,134,15.7*scale,17.5*scale,p,base=p["soft"],em=p["warn"],draw=draw)
        scribble_brace(c,rx-12,y+4,m-5,p,draw)
        head,body=details[0]
        y=heading(c,X,y,head,p,18.7*scale,draw,mw)
        y=paragraph(c,X,y,body,mw,size,lead,p,draw=draw)+9*scale
        y=max(y,m)+5*scale
        for head,body in details[1:]:
            y=heading(c,X,y,head,p,18.7*scale,draw,WIDTH)
            y=paragraph(c,X,y,body,WIDTH,size,lead,p,draw=draw)+6*scale
    if layout!="margin" and ch.get("margin"):
        y=paragraph(c,X,y+3,"**Memory hook:** "+ch["margin"],WIDTH,15.5*scale,17.3*scale,p,base=p["soft"],em=p["warn"],draw=draw)
    # Work through a specific example using a second ink, no solid box.
    y+=12*scale
    star(c,X+3,y-6,p["teal"],draw)
    txt(c,X+15,y,"Worked example",20*scale,p["teal"],True,draw=draw)
    y+=22*scale
    for work in ch["worked"]:
        y=paragraph(c,X,y,work,WIDTH,size,lead,p,base=p["ink"],em=p["teal"],draw=draw)
    y+=8*scale
    if draw:
        under(c,X,y-3,WIDTH*.42,p["highlight"])
    txt(c,X,y+12,"Speak it  /  30-second interview answer",20*scale,p["warn"],True,draw=draw)
    y+=35*scale
    y=paragraph(c,X,y,ch["q"],WIDTH,17.5*scale,18.5*scale,p,base=p["accent"],em=p["accent"],draw=draw)
    y=paragraph(c,X,y+2,ch["answer"],WIDTH,16.8*scale,19*scale,p,base=p["ink"],em=p["teal"],draw=draw)
    y+=5*scale
    y=paragraph(c,X,y,"**Optional advanced follow-up:** "+ch["follow"],WIDTH,15.9*scale,17.7*scale,p,base=p["soft"],em=p["warn"],draw=draw)
    y+=6*scale
    y=paragraph(c,X,y,"**Try it:** "+ch["practice"],WIDTH,15.9*scale,17.7*scale,p,base=p["ink"],em=p["accent"],draw=draw)
    return y
def header(c,tag,ch,n,count,p,draw=True):
    if draw:
        c.setFillColor(color(p["paper"]));c.rect(0,0,W,H,fill=1,stroke=0)
        # Fine notebook rules, not export-template boxes.
        for yy in range(92,810,24):line(c,37,yy,W-31,yy,"#e5eceb",.35)
        line(c,35,25,35,H-33,p["highlight"],.9)
    txt(c,X,31,f"{tag}  •  Field notes / 2027",14.5,p["soft"],True,draw=draw)
    txt(c,RIGHT,31,f"p. {n:02d} / {count:02d}",14.5,p["soft"],align="right",draw=draw)
    title=safe(ch["title"]);ts=30
    while stringwidth(title,ts,True)>WIDTH and ts>25:ts-=.5
    txt(c,X,71,title,ts,p["accent"],True,angle=-.45,draw=draw)
    under(c,X,76,stringwidth(title,ts,True),p["accent"],draw)
    y=paragraph(c,X,98,ch["mental"],WIDTH,16.4,18,p,base=p["ink"],em=p["teal"],draw=draw)
    y=diagram(c,ch["visual"],y+8,p,draw)
    return y+13
def short_reading_reason(name,url):
    small=(
      ("1706.03762","attention architecture"),("2106.09685","adapter math"),
      ("2005.11401","retrieval + evidence"),("2210.03629","reason + act"),
      ("common_pitfalls","leakage traps"),("model_evaluation","metric formulas"),
      ("cache_explanation","memory trade-offs"),("kv_cache","cache strategies"),
      ("quantization","precision trade-offs"),("conceptual_guides/lora","adapter setup"),
      ("llm-course","learn by doing"),("lang_transaction","atomic writes"),
      ("threading","runtime trade-offs"),("asyncio-queue","bounded work"),
      ("asyncio-sync","locks + limits"),("heapq","top-k helpers"),("collections","Python tools"),
      ("datastructures","lists + maps"),("unittest","test failures"),("docs.python.org/3/tutorial","Python practice"),
      ("developer.mozilla.org","HTTP semantics"),("modelcontextprotocol.io","tool contracts"),
      ("langgraph","workflow patterns"),("genai.owasp.org","AI trust boundaries"),
      ("owasp.org","secure access"),("sre.google","reliability signals"),
      ("opentelemetry.io","traces + metrics"),("huggingface.co/docs/datasets","data processing"),
      ("mlflow.org","run tracking"),("ai-engineering-toolkit","recovery lab"),
      ("agent-reliability-arena","model replay"),("system-design-primer","design drills"),
    )
    return next((why for needle,why in small if needle in url),"practice the idea")
def footer(c,ch,p,refs,draw=True):
    top=H-65
    line(c,X,top,RIGHT,top,p["highlight"],1.2,draw=draw)
    # An open-book mark and handwritten reading trail, not a generic link list.
    xx=X+1; yy=top+6
    for a,b,d,e in [(xx,yy,xx+8,yy+3),(xx+8,yy+3,xx+16,yy),
      (xx,yy,xx,yy+10),(xx+16,yy,xx+16,yy+10),(xx,yy+10,xx+8,yy+13),
      (xx+8,yy+13,xx+16,yy+10),(xx+8,yy+3,xx+8,yy+13)]:
        line(c,a,b,d,e,p["teal"],.9,draw=draw)
    txt(c,X+23,top+15,"Deep dive  /  follow the reading trail",15.7,p["teal"],True,angle=-.5,draw=draw)
    if len(refs)>4:raise ValueError("too many reference links")
    for i,(name,url) in enumerate(refs):
        x=X+(i%2)*(WIDTH/2+6);y=top+32+(i//2)*16
        w=stringwidth(name,13.9,True)
        txt(c,x,y,name,13.9,p["accent"],True,draw=draw)
        line(c,x,y+2,x+w,y+2,p["accent"],.75,draw=draw)
        if draw:c.linkURL(url,(x,H-y-3,x+w,H-y+11),relative=0,thickness=0)
        why=": "+short_reading_reason(name,url)
        avail=(WIDTH/2-10)-w
        size=13.4
        while stringwidth(why,size)>avail and size>11.5:size-=.3
        if stringwidth(why,size)>avail:why=": study next"
        txt(c,x+w+2,y,why,size,p["soft"],False,draw=draw)
def make_bundle(key,metadata):
    output=OUTPUT/(key+".pdf")
    c=canvas.Canvas(str(output),pagesize=A4,pageCompression=1,invariant=1)
    c.setTitle(metadata["tag"]+" | Handwritten AI Engineering Field Notes")
    p=metadata["palette"];chapters=metadata["chapters"]
    for i,ch in enumerate(chapters,1):
        # Measure all content before drawing; fail rather than overlap or truncate.
        y=header(c,metadata["tag"],ch,i,len(chapters),p,False)
        chosen=None
        # Prefer the author's layout; if dense, choose a more open composition
        # rather than shrinking to tiny print.
        for layout in dict.fromkeys((ch["layout"],"split","wide")):
            for scale in (1.0,.975,.95,.925,.9,.875):
                end=chapter_content(c,ch,p,y,scale,False,layout)
                if end<=H-75:
                    score=(scale + (.18 if layout==ch["layout"] else 0))
                    if chosen is None or score>chosen[0]:chosen=(score,layout,scale,end)
                    break
        if chosen is None:raise ValueError(f"Page overflow: {key} p{i}")
        _,layout,scale,end=chosen
        start=header(c,metadata["tag"],ch,i,len(chapters),p)
        end=chapter_content(c,ch,p,start,scale,True,layout)
        if i==len(chapters) and end+17 < H-75:
            txt(c,X,end+5,"Self-check: explain without memorized words; build + test; name your limits.",14.6,p["teal"],True)
        footer(c,ch,p,ch["refs"])
        print(f"{key}: {i} / {len(chapters)}, content ends {end:.1f}, scale {scale:.3f}, layout {layout}")
        c.showPage()
    c.save()
def reading_reason(name,url):
    reasons=(
      ("arxiv.org/abs/1706","Foundational paper: attention and transformer architecture; read the architecture and scaled dot-product attention sections."),
      ("arxiv.org/abs/2106","Original low-rank adaptation work; read method and parameter-count comparison, not just headline benchmarks."),
      ("arxiv.org/abs/2005","Original RAG work; understand retrieval plus generation and the provenance motivation."),
      ("arxiv.org/abs/2210","Original ReAct work; understand alternating observations and actions and compare with bounded runtime engineering."),
      ("common_pitfalls","How leakage and preprocessing can invalidate evaluation."),
      ("model_evaluation","Definitions and conventions for classification and ranking metrics."),
      ("cache_explanation","Concrete explanation of attention key/value cache and token generation."),
      ("kv_cache","Cache strategies and memory/context trade-offs."),
      ("quantization","Lower-precision weight storage and method trade-offs."),
      ("conceptual_guides/lora","LoRA parameters, configuration and practical fine-tuning details."),
      ("llm-course","Beginner-to-practical transformer, tokenizer and model learning exercises."),
      ("lang_transaction","Exact transaction, isolation and rollback behavior in SQLite."),
      ("threading","Python threading concepts, GIL caveats and runtime differences."),
      ("asyncio-queue","Bounded queues and asyncio producer/consumer primitives."),
      ("asyncio-sync","Semaphore, locks and cancellation-aware resource management."),
      ("heapq","Heap invariants and top-k helpers."),
      ("collections","Deque, counters and ordered mappings for coding exercises."),
      ("datastructures","Python list, set and dict examples."),
      ("unittest","Regression cases, test runner and assertions."),
      ("docs.python.org/3/tutorial","Beginner Python language exercises."),
      ("developer.mozilla.org","HTTP requests, methods, statuses and semantics."),
      ("modelcontextprotocol.io/specification","Protocol-level tool discovery and invocation requirements; pin the negotiated version."),
      ("modelcontextprotocol.io","Official MCP architecture and protocol documentation."),
      ("langchain-ai/langgraph","Framework examples and stateful workflow reference; compare concepts, not provider claims."),
      ("genai.owasp.org","GenAI trust boundaries, prompt injection and security risks."),
      ("owasp.org","API security risks, object-level authorization and resource controls."),
      ("sre.google","Four golden monitoring signals, practical alerts and reliability trade-offs."),
      ("opentelemetry.io","Traces, metrics, logs and instrumentation."),
      ("huggingface.co/docs/datasets","Dataset loading, processing, splitting and provenance tools."),
      ("mlflow.org","Experiment tracking, artifacts and model registry workflow."),
      ("github.com/tashudev/ai-engineering-toolkit","Reproduce actual local fixtures and recovery evidence; inspect CI and limitations."),
      ("github.com/tashudev/agent-reliability-arena","Inspect recorded model decisions and policy replay; avoid treating small fixtures as broad rankings."),
      ("system-design-primer","Open educational system-design explanations and practice questions."),
    )
    return next((why for needle,why in reasons if needle in url),"Official documentation for this chapter's concepts and exercises.")
def update_guide(key,bundle):
    path=ROOT/"bundles"/(key+".md")
    original=path.read_text()
    marker="<!-- expanded-field-notes:start -->"
    original=original.split(marker,1)[0].rstrip()
    parts=[original,"",marker,"","## Expanded handwritten study chapters","",
           "Use each chapter as a learning progression: plain-language mental model, concept, example, spoken answer, optional advanced follow-up, and a practical task. Worked examples are illustrative unless a reproducible project is explicitly linked.",""]
    for i,ch in enumerate(bundle["chapters"],1):
        parts.extend([f"### Chapter {i}: {ch['title']}","",f"**Mental model:** {ch['mental']}","",
                      "**Sketch:** "+" → ".join(ch["visual"]["labels"])+". "+ch["visual"]["caption"],""])
        if ch.get("margin"):parts.extend(["**Memory hook:** "+ch["margin"],""])
        for h,body in ch["concepts"]:parts.extend([f"#### {h}","",body,""])
        parts.extend(["**Worked example:**",*["- "+x for x in ch["worked"]],"",
                      "**Mock interview question:** "+ch["q"],"",
                      "**30-second answer:** "+ch["answer"],"",
                      "**Optional advanced follow-up:** "+ch["follow"],"",
                      "**Try this:** "+ch["practice"],"",
                      "**Read next:**",*["- ["+name+"]("+url+") — "+reading_reason(name,url) for name,url in ch["refs"]],""])
    parts.extend(["### Chapter checklist","",
                  "- Explain each concept in your own words before memorizing technical language.",
                  "- Speak the sample answer naturally; change it to match what you actually know and did.",
                  "- Complete the practical task and test a failure or edge case.",
                  "- Explain which assumptions, environment, data and limits your results have.",
                  "- Return to the original notebooks for deeper study; these are supplemental pages, not a replacement.","",
                  "<!-- expanded-field-notes:end -->",""])
    path.write_text("\n".join(parts),encoding="utf-8")
def main():
    OUTPUT.mkdir(exist_ok=True)
    data=json.loads(SOURCE.read_text())
    for key,bundle in data.items():
        update_guide(key,bundle)
        make_bundle(key,bundle)
if __name__=="__main__":main()
