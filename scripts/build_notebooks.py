"""Build the supplemental study notebooks from the versioned Markdown guides.
Optional build dependency: reportlab. No network use.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import re
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "notebooks"
OUTPUT.mkdir(exist_ok=True)
INK, MUTED, ACCENT, PALE = map(HexColor, ["#142B34", "#516A72", "#18756D", "#EEF5F3"])
W, H = A4
M = 44

EXTRA = {
    "01": ("Clarify constraints", "Pick a structure", "Test invariants",
           "For 1,000 requests at once, a bounded queue prevents unbounded memory. The service still needs a reject or retry policy. A cache is not a database.",
           "Write BFS, then explain O(V+E). Implement a SQLite unique index and transaction test. Explain HTTP 429 versus 503 and how a client should react."),
    "02": ("Pin model + data", "Measure baseline", "Analyze error slices",
           "A decoder-only model uses preceding tokens to predict the next. A tokenizer ID is not an embedding vector. During serving, prefill processes context while decode generates incrementally. Measure throughput and latency separately.",
           "Run retrieval metrics. Compare lexical vs semantic retrieval on labeled examples. Design a base/adapter comparison with fixed splits and repeated runs."),
    "03": ("Observe intent", "Authorize action", "Verify effect",
           "An LLM selects a tool but the harness owns execution. Local memory is not durable authorization. A retry after unknown outcome must preserve request identity and verify state; a lost response is not proof of failure.",
           "Run the retry fixture; inject a timeout after commit and a changed payload for the same ID. Draw MCP host/client/server and identify which layer can reject a tool call."),
    "04": ("Estimate load", "Design + stress", "Measure, recover",
           "If peak throughput is 12 RPS and mean in-flight time is 2 seconds in a stable system, expected concurrency is about 24. Tail latency, burstiness and provider quotas still need explicit testing.",
           "Run admission control. Sketch a gateway with deadline, reservation and fallback. Design a monitoring alert using error rate, latency and queue age. Explain rollback."),
    "05": ("Define input", "Write invariant", "Test and explain",
           "A hash map stores state by key; a heap supports retrieving an extremal item efficiently; a stack models nested structure. Choose a structure from access patterns, not from a memorized solution.",
           "Implement two-sum and BFS independently. Test empty, duplicate, cycle and unreachable cases. For an LRU cache, test access order, updates and eviction."),
    "06": ("Validate data", "Train + evaluate", "Release + monitor",
           "A model can appear accurate if train and test share records or features reveal outcomes. Audit the prediction time, split by time/entity, compare a simple baseline and inspect error slices.",
           "Design a time-based split and a baseline. Calculate precision/recall from example counts. List model revision, seed, input fixtures, costs and failure categories for a reproducible report."),
}

def clean(s):
    return re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", s).replace("**","").replace("`","").strip()

def paragraph(c, s, y, size=11, color=INK, width=W-2*M, leading=17):
    style=ParagraphStyle("body",fontName="Helvetica",fontSize=size,leading=leading,textColor=color)
    body=Paragraph(escape(s),style)
    _, h=body.wrap(width, H)
    if y-h < 50:
        raise ValueError("Page overflow: "+s[:80])
    body.drawOn(c,M,y-h)
    return y-h

def section(c,title,y):
    c.setFillColor(ACCENT);c.setFont("Helvetica-Bold",11)
    c.drawString(M,y,title.upper());return y-19

def box(c, title, text, y):
    style=ParagraphStyle("box",fontName="Helvetica",fontSize=11,leading=16,textColor=INK)
    p=Paragraph(escape(text),style); _,h=p.wrap(W-2*M-26,H)
    ht=h+43
    if y-ht < 55: raise ValueError("Box overflow")
    c.setFillColor(PALE);c.roundRect(M,y-ht,W-2*M,ht,9,fill=1,stroke=0)
    c.setFillColor(ACCENT);c.setFont("Helvetica-Bold",10);c.drawString(M+13,y-17,title.upper())
    p.drawOn(c,M+13,y-30-h)
    return y-ht-13

def page(c,title,track,n,heading):
    c.setFillColor(HexColor("#F7FAF9"));c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(ACCENT);c.rect(0,H-12,W,12,fill=1,stroke=0)
    c.setFont("Helvetica-Bold",10);c.drawString(M,H-42,"2027 INTERVIEW FIELD NOTES   /   "+track)
    c.setFont("Helvetica-Bold",23);c.setFillColor(INK)
    y=paragraph(c,heading,H-66,23,INK,leading=28)-18
    c.setStrokeColor(HexColor("#C9DAD7"));c.line(M,42,W-M,42)
    c.setFillColor(MUTED);c.setFont("Helvetica",9);c.drawString(M,25,"Independent study notebook  |  December 2026")
    c.drawRightString(W-M,25,f"{n:02d} / 05")
    return y

def diagram(c, stages,y):
    gap=10; w=(W-2*M-2*gap)/3
    for i,s in enumerate(stages):
        x=M+i*(w+gap);c.setFillColor(PALE);c.roundRect(x,y-45,w,45,6,fill=1,stroke=0)
        c.setFont("Helvetica-Bold",10);c.setFillColor(ACCENT);c.drawCentredString(x+w/2,y-26,s)
        if i<2:
            c.line(x+w,y-23,x+w+gap,y-23)
    return y-65

for path in sorted((ROOT/"bundles").glob("*.md")):
    raw=path.read_text(); track=path.stem[:2]; title=raw.splitlines()[0][2:]; lines=raw.splitlines()
    goal=next((clean(x) for x in lines if x.startswith("**Goal:")),"")
    rows=[]
    for line in lines:
        if line.startswith("|") and not re.fullmatch(r"[|\s:-]+",line):
            parts=[clean(x) for x in line.strip("|").split("|")]
            rows.append(parts)
    rows=rows[1:]
    # All content is retained by dividing the subject table across three pages.
    groups=[rows[:(len(rows)+2)//3], rows[(len(rows)+2)//3:2*((len(rows)+2)//3)], rows[2*((len(rows)+2)//3):]]
    stages=EXTRA[track][:3]; worked,task=EXTRA[track][3:]
    dest=OUTPUT/(path.stem+".pdf")
    c=canvas.Canvas(str(dest),pagesize=A4,pageCompression=1)
    c.setTitle(title+" | 2027 Interview Field Notes")
    for i,group in enumerate(groups,1):
        y=page(c,title,track,i,title if i==1 else "Concepts & practice / "+str(i))
        if i==1:
            y=paragraph(c,goal,y,12,MUTED)-18
            y=diagram(c,stages,y)
        for row in group:
            y=section(c,row[0],y)
            if len(row)>2:
                y=paragraph(c,"Understand: "+row[1],y)-6
                y=box(c,"Practice",row[2],y)
            elif len(row)>1:
                y=box(c,"Practice",row[1],y)
            y-=12
        if i==3:
            y=box(c,"Worked intuition",worked,y)
        c.showPage()
    y=page(c,title,track,4,"Design or debugging interview")
    y=diagram(c,stages,y)
    # Take the first relevant mock/case section, using prose rather than raw Markdown/digram source.
    post=raw.split("## ",1)[1:]
    body=post[0] if post else ""
    in_code=False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_code=not in_code;continue
        if in_code or not line.strip(): continue
        s=clean(line.lstrip("- "))
        if y<145: break
        y=paragraph(c,s,y,11,INK)-10
    y=box(c,"Interview answer checkpoint","Explain the invariant, one counterexample, the test that detects it, and the limits of your solution. Make assumptions explicit.",y)
    c.showPage()
    y=page(c,title,track,5,"Hands-on review & references")
    y=box(c,"Build this",task,y)
    y=section(c,"Self-check",y)
    for s in ["1. Can I explain the term without memorized wording?",
              "2. Can I implement a minimal example and test a failure?",
              "3. Can I defend trade-offs, constraints and what I did not measure?"]:
        y=paragraph(c,s,y)-7
    y=section(c,"Official reading & evidence",y-4)
    links=[]
    for name,url in re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)",raw):
        if url not in [x[1] for x in links]:links.append((name,url))
    if track=="05":links+=[("Python tutorial","https://docs.python.org/3/tutorial/"),("System Design Primer","https://github.com/donnemartin/system-design-primer")]
    for name,url in links:
        c.setFont("Helvetica",10);c.setFillColor(ACCENT);c.drawString(M,y,name)
        c.linkURL(url,(M,y-3,W-M,y+10),relative=0,thickness=0);y-=18
    y-=12
    y=paragraph(c,"Use the repository's full Markdown guide for extended exercises and diagrams. Python fixtures are educational and use synthetic data; they are not production benchmarks.",y,10,MUTED)-8
    c.showPage();c.save();print(dest.name)
