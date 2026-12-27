from pathlib import Path
import sys
from build_notebooks import *
import os
OUT=Path(os.environ.get("EXPERIMENT_OUTPUT", Path(__file__).resolve().parent / ".study-experiments"))
OUT.mkdir(parents=True, exist_ok=True)
P={"paper":"#faf6ec","ink":"#263946","accent":"#315e76","teal":"#217568","warn":"#a0444b","soft":"#6c7d7f","highlight":"#e8e1d3"}
c=None
def t(x,y,s,size=18,ink=None,b=False,angle=0,align="left"):txt(c,x,y,s,size,ink or P["ink"],b,angle,align)
def l(x1,y1,x2,y2,col=None,width=1,dash=None):line(c,x1,y1,x2,y2,col or P["accent"],width,dash)
def arrow(x1,y1,x2,y2,col=None):curve(c,x1,y1,x2,y2,(x1+(x2-x1)*.3,y1),(x1+(x2-x1)*.7,y2),col or P["teal"],1.6)
def para(x,y,s,w=WIDTH,size=18,lead=21):return paragraph(c,x,y,s,w,size,lead,P)
def rect(x,y,w,h,fill,stroke,rad=4):
 c.setFillColor(color(fill));c.setStrokeColor(color(stroke));c.setLineWidth(1);c.roundRect(x,H-y-h,w,h,rad,stroke=1,fill=1)
def dot(x,y,r=7,fill=None,col=None):circle(c,x,y,r,col or P["accent"],fill or P["paper"])
def poly(points,fill,stroke,sw=.9):
 p=c.beginPath();p.moveTo(points[0][0],H-points[0][1])
 for x,y in points[1:]:p.lineTo(x,H-y)
 p.close();c.setFillColor(color(fill));c.setStrokeColor(color(stroke));c.setLineWidth(sw);c.drawPath(p,stroke=1,fill=1)
def begin(key,tag,title,sub,pal):
 global c,P
 P.update(pal)
 c=canvas.Canvas(str(OUT/(key+"-Study-Experiment.pdf")),pagesize=A4,invariant=1,pageCompression=1)
 c.setFillColor(color(P["paper"]));c.rect(0,0,W,H,fill=1,stroke=0)
 for yy in range(58,827,24):l(35,yy,W-30,yy,"#e7e4dc",.5)
 l(34,28,34,816,"#cda99d",.7)
 t(X,38,tag+"  /  study experiment",17,P["accent"],True,-.5)
 sz=35
 while stringwidth(title,sz,True)>WIDTH:sz-=1
 t(X,75,title,sz,P["ink"],True,-.5);under(c,X,82,stringwidth(title,sz,True),P["teal"])
 t(X,111,sub,21,P["teal"],True)
def finish(key,start,explain,q,answer,exercise,refs):
 y=para(X,start,explain,WIDTH,18,21)+9
 t(X,y,q,24,P["teal"],True);y+=28
 y=para(X,y,answer,WIDTH,18.7,22)+9
 t(X,y,"Try it yourself",24,P["warn"],True);y+=27
 y=para(X,y,exercise,WIDTH,17.8,20)
 if y>775:raise ValueError((key,y))
 l(X,779,RIGHT,779,P["highlight"],1.3)
 t(X,797,"Deep dive",17,P["teal"],True)
 for x,(name,why,url) in zip((137,335),refs):
  w=stringwidth(name,15,True);t(x,797,name,15,P["accent"],True);l(x,800,x+w,800,P["accent"],.7);t(x,815,why,14,P["soft"]);c.linkURL(url,(x,H-800,x+w,H-785),relative=0,thickness=0)
 t(X,829,"Illustrative study scenario / not a claim about a deployed system.",13,P["soft"])
 c.showPage();c.save()
 import fitz
 d=fitz.open(OUT/(key+"-Study-Experiment.pdf"));p=d[0]
 assert len(p.get_links())==2
 for b in p.get_text("blocks"):
  assert b[0]>=0 and b[1]>=0 and b[2]<W+1 and b[3]<H+1,(key,b)
 p.get_pixmap(matrix=fitz.Matrix(1.15,1.15),alpha=False).save(OUT/(key+"-Study-Experiment.png"))
 print(key,"content end",y,"text chars",len(p.get_text()),"links",len(p.get_links()))
# 1 concurrency: two carts, one stock unit with timestamp races
key="01-CS"
begin(key,"CS FOUNDATIONS","One item. Two buyers?","Two customers buy the last item at the same time.",{"paper":"#f7f7f0","ink":"#283e50","accent":"#36688a","teal":"#326f68","warn":"#9c484a","soft":"#637779"})
# shelf with last item and two simultaneous requests
rect(225,137,145,109,"#f4e5c8","#a58a63",3);l(235,225,360,225,"#a58a63",2)
poly([(277,176),(296,158),(330,158),(330,209),(277,209)],"#e2c692","#9d7f4d")
l(296,158,296,209,"#9d7f4d",1);t(255,239,"Stock: 1",22,P["teal"],True)
for x,label in [(75,"Buyer A"),(442,"Buyer B")]:
 dot(x+24,154,13,"#dce8ec",P["accent"]);curve(c,x,188,x+48,188,(x,161),(x+48,161),P["accent"],2,False)
 t(x-2,215,label,18,P["accent"],True)
arrow(128,189,220,189,P["warn"]);arrow(439,189,374,189,P["warn"])
t(140,177,"read 1",17,P["warn"],True);t(376,177,"read 1",17,P["warn"],True)
t(57,279,"Unsafe schedule",25,P["warn"],True)
t(310,279,"Guarded update",25,P["teal"],True)
# trace two lanes with state values
for x,col,steps in [(60,P["warn"],[("A checks","1 available"),("B checks","1 available"),("A sells","stock = 0"),("B sells","stock = -1")]),(315,P["teal"],[("A updates","WHERE stock > 0"),("A committed","1 row affected"),("B updates","0 rows affected"),("B stops","stock = 0")])]:
 l(x+5,296,x+5,438,col,1.4)
 for i,(action,out) in enumerate(steps):
  yy=307+i*40;dot(x+5,yy-5,3.7,col,col);t(x+18,yy,action,18,col,True);t(x+118,yy,out,16,P["ink"])
t(62,477,"Sold 2 from 1",22,P["warn"],True);t(317,477,"Only 1 sale",22,P["teal"],True)
finish(key,512,"A check followed by a separate write is not atomic: another request can change the value between them. An atomic conditional update plus transaction checks the condition and modifies the row together.","Interview: how do you stop overselling?","I make the **database enforce the invariant**: stock cannot go below zero. I update only when stock is positive, confirm the affected row count, and test two concurrent requests for the last item.","Stock = 2 and three requests arrive. Exactly two successful updates; the third gets no affected row. A multi-item order needs an all-or-nothing transaction.",[("SQLite transactions","atomic commit","https://www.sqlite.org/lang_transaction.html"),("SQLite UPDATE","conditional write","https://www.sqlite.org/lang_update.html")])
# 2 Retrieval ranked search results with optical magnifier and score
key="02-LLMs"
begin(key,"LLMs + RETRIEVAL","Can an answer show its evidence?","Question: when does a fictional refund window close?",{"paper":"#f6f5fa","ink":"#333749","accent":"#665b8c","teal":"#286e75","warn":"#a04d65","soft":"#697687"})
t(57,142,"Search the knowledge base",21,P["accent"],True)
docs=[("A","Refund policy: 14 days",True),("B","Office hours: 9-5",False),("C","Refund exceptions: 30 days",True)]
for i,(label,text,yes) in enumerate(docs):
 y=165+i*68;col=P["teal"] if yes else P["soft"]
 poly([(68,y),(257,y),(270,y+13),(270,y+50),(68,y+50)],"#fffdf7",col)
 t(80,y+22,label,23,col,True);t(111,y+30,text,17,P["ink"])
 if yes:dot(58,y+25,5,"#c1ded8",P["teal"])
t(320,143,"Ranked result",21,P["accent"],True)
for i,(label,col,text) in enumerate([("1",P["warn"],"B  office hours"),("2",P["teal"],"A  refund policy"),("3",P["warn"],"A  duplicate")]):
 y=176+i*53;dot(329,y+13,13,"#fffdf7",col);t(329,y+18,label,17,col,True,align="center");t(352,y+18,text,20,col,True)
# optical lens around relevant result
c.setStrokeColor(color(P["teal"]));c.setLineWidth(2.3);c.ellipse(312,H-255,532,H-210,stroke=1,fill=0);l(508,249,535,271,P["teal"],3)
arrow(271,190,313,235,P["teal"])
t(57,384,"Only one unique relevant hit",25,P["teal"],True)
t(57,422,"Precision@3 = 1/3",26,P["accent"],True)
t(312,422,"Recall@3 = 1/2",26,P["accent"],True)
t(57,461,"First correct result at rank 2: reciprocal rank = 1/2",22,P["ink"],True)
finish(key,507,"Retrieval quality depends on what the search returns, not how fluent the final text is. A duplicate doesn't cover a second relevant document. Here A is found but C is missing.","Interview: what would you evaluate in RAG?","I check **retrieval separately from generation**. I measure whether relevant sources are found, then verify the answer against those sources. I report rank, duplicate handling and citation correctness, and test missing or conflicting documents.","If order is [C, A, B], precision is 2/3, recall is 2/2, reciprocal rank is 1. What if C contradicts A? Inspect applicability, not just rank.",[("Ranking metrics","metric definitions","https://scikit-learn.org/stable/modules/model_evaluation.html"),("RAG paper","retrieval + generation","https://arxiv.org/abs/2005.11401")])
# 4 latency: congested pipeline and token/time.
key="04-Production"
begin(key,"SYSTEM DESIGN + PRODUCTION","Why does a fast model feel slow?","Three requests share a service that can handle two at once.",{"paper":"#f8f4ed","ink":"#353b44","accent":"#895a3f","teal":"#287671","warn":"#a44757","soft":"#6e7475"})
# queue lane, worker slots, request timeline
t(58,145,"Incoming requests",22,P["accent"],True)
for i,label in enumerate(["A","B","C"]):
 x=65+i*54;dot(x,178,19,"#fffaf0",P["accent"]);t(x,184,label,22,P["accent"],True,align="center")
arrow(200,178,254,178,P["teal"])
t(268,145,"Two active slots",22,P["accent"],True)
for i,label in enumerate(["A","B"]):
 x=283+i*91;rect(x,158,72,50,"#e1ece4",P["teal"],9);t(x+36,189,label,26,P["teal"],True,align="center")
arrow(456,183,522,183,P["teal"])
t(501,218,"done",17,P["soft"])
t(61,231,"C waits",19,P["warn"],True)
t(58,275,"Measure the whole request lifetime",24,P["ink"],True)
# Gantt-like strips
x0=124;scale=98
for i in range(5):
 yy=318+i*32
 if i<3:l(x0+scale*i,300,x0+scale*i,442,"#d2c9ba",.9,[2,3]);t(x0+scale*i,294,str(i)+"s",14,P["soft"],False,align="center")
for label,y,start,end,col in [("A",319,0,2,P["teal"]),("B",367,0,2,P["teal"]),("C",415,2,4,P["teal"])]:
 t(64,y+8,label,23,P["accent"],True)
 if label=="C":rect(x0,y-8,scale*2,20,"#f0d8d4",P["warn"],2);t(x0+14,y+7,"queue 2s",17,P["warn"],True)
 rect(x0+scale*start,y-8,scale*(end-start),20,"#cfe7de",col,3);t(x0+scale*start+12,y+7,"service 2s",17,col,True)
t(x0+scale*4,294,"4s",14,P["soft"],False,align="center")
t(61,475,"C: 2s wait + 2s processing = 4s latency",24,P["warn"],True)
finish(key,510,"Here all three requests take the same service time. C feels twice as slow because queue time counts too. More retries can make that queue worse; measure queue age and latency distribution.","Interview: how would you handle overload?","I distinguish waiting time from processing time. I bound concurrency and queue length, use deadlines and **backpressure** when demand exceeds capacity, and test with a slow dependency before adding more hardware.","If service is 1s but arrivals keep exceeding two requests per second, the queue can still grow. Introduce admission control and measure rejected work as well.",[("Google SRE signals","queue + latency","https://sre.google/sre-book/monitoring-distributed-systems/"),("Python asyncio queues","bounded queues","https://docs.python.org/3/library/asyncio-queue.html")])
# 5 debug: actual line-by-line variable trace, expressive magnified timeline stack
key="05-Coding"
begin(key,"CODING + DEBUGGING","The bracket check that lies","Input: ([)]  /  same counts, wrong nesting.",{"paper":"#fcf6ef","ink":"#363b46","accent":"#a16144","teal":"#36796d","warn":"#a44757","soft":"#7e756e"})
t(62,146,"Counts look fine...",24,P["accent"],True)
for i,(s,col) in enumerate([("(",P["teal"]),("[",P["accent"]),(")",P["teal"]),("]",P["accent"])]):
 x=67+i*68;dot(x,184,27,"#fffaf4",col);t(x,196,s,40,col,True,align="center")
t(365,175,"2 opens",23,P["ink"],True);t(365,204,"2 closes",23,P["ink"],True)
t(60,246,"But the last opened bracket must close first.",23,P["warn"],True)
# stack drawings depth and mismatch
for i,(x,title,stack) in enumerate([(77,"Read (",["("]),(236,"Read [",["(","["]),(395,"Read )",["(","["])]):
 t(x,290,title,21,P["accent"],True)
 l(x-6,309,x-6,405,P["accent"],1.7);l(x+108,309,x+108,405,P["accent"],1.7);l(x-6,405,x+108,405,P["accent"],1.7)
 for j,st in enumerate(stack):
  y=370-j*31;col=P["warn"] if i==2 and j==1 else P["teal"]
  rect(x+5,y,88,30,"#f3dfd4" if col==P["warn"] else "#dbe9df",col,2);t(x+48,y+23,st,26,col,True,align="center")
 if i==2:
  t(x+6,322,"top is [",17,P["warn"],True);l(x+60,328,x+43,339,P["warn"],1.6)
 if i<2:arrow(x+111,360,x+153,360,P["teal"])
t(75,459,"Top is [  but ')' needs (  -> reject!",26,P["warn"],True)
finish(key,511,"A stack is last-in, first-out. Read left to right: push opening symbols; for a closing symbol, compare it to the top and pop only if it matches. The final stack must be empty.","Interview: why not just count brackets?","Counts do not capture order. A **stack preserves nesting**. I process each character once, reject mismatches or an empty-stack pop, and require an empty stack at the end. Time O(n), extra space O(n).","Trace ([]). Each close matches the top, and the stack becomes empty. Now test an early closing bracket, an unmatched opening bracket and empty input.",[("Python data structures","list as stack","https://docs.python.org/3/tutorial/datastructures.html"),("Python unittest","edge-case tests","https://docs.python.org/3/library/unittest.html")])
# 6 data: time axis with dispatch and outcome, blackout future feature
key="06-Data"
begin(key,"DATA + MLOPS","A model that cheats by seeing tomorrow","We predict whether tomorrow's delivery will be late.",{"paper":"#f5f7ee","ink":"#34463f","accent":"#667b45","teal":"#2d7768","warn":"#a14c53","soft":"#69786c"})
t(59,145,"What did we actually know at dispatch?",23,P["accent"],True)
y=230;arrow(65,y,529,y,P["accent"])
for x,label,sub,col in [(86,"Mon 09:00","order placed",P["teal"]),(263,"Mon 12:00","prediction",P["teal"]),(470,"Tue 22:00","delivery status",P["warn"])]:
 dot(x,y,8,"#fffdf4",col);t(x,184,label,18,col,True,align="center");t(x,209,sub,17,col,False,align="center")
l(263,154,263,413,P["teal"],1.4,[3,3]);t(272,257,"cutoff",16,P["teal"],True)
# visual file folder on past side, crossed calendar future side
poly([(63,284),(139,284),(153,302),(236,302),(236,382),(63,382)],"#e0e9ce",P["accent"])
t(78,321,"Known before dispatch",18,P["teal"],True)
t(78,349,"distance = 30 km",18,P["ink"]);t(78,374,"shipping mode",18,P["ink"])
rect(324,282,199,100,"#f2dedb",P["warn"],4)
t(339,305,"Actual arrival: 22:00",18,P["warn"],True)
t(339,337,"Late = yes",24,P["warn"],True);l(334,290,510,371,P["warn"],2.6);l(510,290,334,371,P["warn"],2.6)
t(68,428,"Allowed features",22,P["teal"],True);t(334,428,"Outcome leakage!",23,P["warn"],True)
t(60,472,"Train on past -> validate on later -> test newest",23,P["accent"],True)
finish(key,510,"Leakage occurs when training uses information that would not exist at prediction time. An impressive evaluation can be meaningless. Reconstruct the information cutoff, split by time and compare a simple baseline.","Interview: how do you trust a 99% model?","I ask **what was known when the prediction was made**. I remove future-derived variables, split by event time, audit preprocessing, and compare against a baseline. I report relevant metrics on an untouched test set.","A feature says delivery duration. If actual duration is recorded after arrival, remove it. A promised delivery window available at dispatch may be valid.",[("scikit-learn pitfalls","avoid leakage","https://scikit-learn.org/stable/common_pitfalls.html"),("TimeSeriesSplit","time-order validation","https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html")])
