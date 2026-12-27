from pathlib import Path
import sys
from build_notebooks import *
from reportlab.lib.colors import HexColor
import os
OUT=Path(os.environ.get("EXPERIMENT_OUTPUT", Path(__file__).resolve().parent / ".study-experiments"))
OUT.mkdir(parents=True, exist_ok=True)
P={"paper":"#faf6ec","ink":"#263946","accent":"#315e76","teal":"#217568","warn":"#a0444b","soft":"#6c7d7f","highlight":"#e8e1d3"}
c=canvas.Canvas(str(OUT/"Agent-Retry-Study-Experiment.pdf"),pagesize=A4,invariant=1,pageCompression=1)
def t(x,y,s,size=18,ink=None,b=False,angle=0,align="left"):txt(c,x,y,s,size,ink or P["ink"],b,angle,align)
def l(x1,y1,x2,y2,col=None,width=1,dash=None):line(c,x1,y1,x2,y2,col or P["accent"],width,dash)
def arrow(x1,y1,x2,y2,col=None):curve(c,x1,y1,x2,y2,(x1+(x2-x1)*.3,y1),(x1+(x2-x1)*.7,y2),col or P["teal"],1.6)
def para(x,y,s,w=WIDTH,size=18,lead=21):return paragraph(c,x,y,s,w,size,lead,P)
def poly(points,fill,stroke,sw=.9):
 p=c.beginPath();p.moveTo(points[0][0],H-points[0][1])
 for x,y in points[1:]:p.lineTo(x,H-y)
 p.close();c.setFillColor(color(fill));c.setStrokeColor(color(stroke));c.setLineWidth(sw);c.drawPath(p,stroke=1,fill=1)
def rect(x,y,w,h,fill,stroke,rad=4):
 c.setFillColor(color(fill));c.setStrokeColor(color(stroke));c.setLineWidth(1);c.roundRect(x,H-y-h,w,h,rad,stroke=1,fill=1)
def ticket(x,y,w,h,label,sub,col=P["teal"],rotation=0):
 c.saveState();c.translate(x,H-y);c.rotate(rotation)
 c.setFillColor(color("#fffaf0"));c.setStrokeColor(color(col));c.setLineWidth(1.2)
 path=c.beginPath();path.moveTo(0,0);path.lineTo(w,0);path.lineTo(w,-h+5)
 for i in range(8,-1,-1):path.lineTo(w*i/8,-h+(5 if i%2==0 else 0))
 path.close();c.drawPath(path,fill=1,stroke=1);c.restoreState()
 t(x+11,y+20,label,20,col,True)
 l(x+10,y+30,x+w-10,y+30,col,.6,[3,2]);t(x+11,y+44,sub,14,P["ink"])
def ledger(x,y):
 # open ruled durable journal, not a UI table/card
 rect(x,y,198,139,"#fffaf0","#9a8973",2)
 poly([(x+77,y-11),(x+133,y-9),(x+133,y+6),(x+77,y+5)],"#e8d1ac","#e8d1ac")
 t(x+13,y+23,"COMMITTED EFFECT LOG",17,P["accent"],True)
 for yy in (y+34,y+63,y+92):l(x+11,yy,x+187,yy,"#d9cdbb",.75)
 t(x+13,y+53,"ticket",15,P["soft"]);t(x+103,y+53,"request key",15,P["soft"])
 t(x+13,y+82,"T-41",21,P["teal"],True);t(x+103,y+82,"req-7",20,P["teal"],True)
 t(x+13,y+111,"1 durable write",22,P["teal"],True)
 t(x+13,y+130,"retry reuses T-41",15,P["soft"])
# paper and top
c.setFillColor(color(P["paper"]));c.rect(0,0,W,H,fill=1,stroke=0)
for yy in range(58,827,24):l(35,yy,W-30,yy,"#e9e4d8",.5)
l(34,28,34,816,"#cda99d",.7)
t(X,38,"AGENTS + MCP  /  study experiment 01",17,P["accent"],True,-.5)
title="One request. Two tickets?"
t(X,74,title,37,P["ink"],True,-.5);under(c,X,81,stringwidth(title,37,True),P["teal"])
t(X,110,"Imagine an agent opening one support ticket for a user...",22,P["teal"],True)
# first picture: receipt + actual committed ledger
ticket(57,133,187,85,"CREATE TICKET","request key = req-7",P["accent"])
t(67,241,"A. save effect",18,P["accent"],True)
arrow(245,169,328,169,P["teal"])
t(250,157,"commit",14,P["teal"],True)
ledger(331,133)
curve(c,333,283,249,257,(310,294),(282,253),P["warn"],1.5)
t(268,294,"B. response lost!",18,P["warn"],True,-2)
# second picture: mini comparison paths, visibly side-effects
t(X,334,"What happens on retry?",25,P["ink"],True)
l(53,346,540,346,P["highlight"],1)
t(60,369,"Blind retry",23,P["warn"],True)
ticket(60,385,116,70,"T-41","first write",P["warn"])
ticket(186,385,116,70,"T-42","second write",P["warn"])
t(88,479,"2 writes  /  wrong",22,P["warn"],True)
t(326,369,"Same key + atomic store",21,P["teal"],True)
ticket(357,385,135,70,"T-41","existing result",P["teal"])
t(349,479,"1 write  /  correct",22,P["teal"],True)
# actual causal invariant
y=para(X,503,"The reply can disappear **after the database commit**. A timeout does not mean the write failed. Keep the original key and compare the original payload; changed payload with the same key must be rejected.",WIDTH,18,21)
y+=9;t(X,y,"Interview: how do you make retries safe?",25,P["teal"],True);y+=29
y=para(X,y,"I don't assume a timed-out request did nothing. I store a durable operation key and its result in the same transaction, then return that result on retry. I test a lost reply and verify the **actual side-effect count**, not just the response status.",WIDTH,19,22)
y+=8;t(X,y,"Try it yourself",24,P["warn"],True);y+=28
y=para(X,y,"Same req-7, but a different ticket description? Reject the conflict. If the effect is external, a local transaction alone cannot guarantee exactly-once delivery.",WIDTH,17.6,20)
if y>780:raise ValueError(y)
# clickable references
l(X,779,RIGHT,779,P["highlight"],1.3)
t(X,797,"Deep dive",17,P["teal"],True)
for x,name,why,url in [(137,"SQLite transactions","atomic commit","https://www.sqlite.org/lang_transaction.html"),(335,"Toolkit recovery lab","replay evidence","https://github.com/tashudev/ai-engineering-toolkit")]:
 w=stringwidth(name,15,True);t(x,797,name,15,P["accent"],True);l(x,800,x+w,800,P["accent"],.7);t(x,815,why,14,P["soft"]);c.linkURL(url,(x,H-800,x+w,H-785),relative=0,thickness=0)
t(X,829,"Fictional scenario; reproduce comparable failures with the linked lab.",13,P["soft"])
c.showPage();c.save()
import fitz
d=fitz.open(OUT/"Agent-Retry-Study-Experiment.pdf");p=d[0]
p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(OUT/"Agent-Retry-Study-Experiment.png")
print("end",y,"chars",len(p.get_text()),"links",len(p.get_links()))
