"""Append study experiment pages while preserving the first six chapters.
Run after build_notebooks.py. Offline dependencies: ReportLab and PyMuPDF.
All scenario inputs are fictional; source is in the four study renderers.
"""
import ast, json, os, re, subprocess, sys, tempfile
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/"scripts"
TRACKS=[
 ("01-cs-fundamentals","CS fundamentals",["01-CS"]),
 ("02-llms-and-ml","LLMs and retrieval",["02-LLMs"]),
 ("03-agents-and-computer-use","Agents and computer use",["Agent-Retry"]),
 ("04-system-design-and-production","System design and production",["04-Production"]),
 ("05-coding-and-debugging","Coding and debugging",["05-Coding"]),
 ("06-data-and-mlops","Data and MLOps",["06-Data"]),
 ("07-computer-architecture-os","Computer architecture and OS",["07-01-bits","07-02-memory","07-03-process","07-04-virtual","07-05-files"]),
 ("08-networks-web-security","Networks, web and security",["08-01-journey","08-02-transport","08-03-session","08-04-debug"]),
 ("09-databases-backend","Databases and backend",["09-01-index","09-02-joins","09-03-transaction","09-04-cache","09-05-api"]),
 ("10-software-engineering","Software engineering",["10-01-git","10-02-testing","10-03-docker","10-04-delivery","10-05-cli"]),
 ("11-ai-maths-statistics","AI maths and statistics",["11-01-vectors","11-02-matrix","11-03-gradient","11-04-bayes","11-05-sampling"]),
]
FOUNDATION_GUIDES={
"07-computer-architecture-os":"""## Start from zero: mental vocabulary
- **Bit / byte / encoding:** a bit is 0 or 1; eight bits make a byte. An encoding is the agreed interpretation of those bits. A machine word has a hardware-defined size.
- **CPU (Central Processing Unit):** runs machine instructions. Registers store immediate operands; caches keep selected nearby data; Random Access Memory (RAM) holds active programs, while Solid State Drive (SSD) storage persists.
- **Operating system (OS):** manages hardware resources and exposes abstractions for execution, memory, files and I/O (input/output). A process owns an address space; threads share resources within it. A scheduler selects runnable work.
- **Virtual memory:** virtual addresses map to physical memory with access permissions. A page is a fixed-sized region; a Translation Lookaside Buffer (TLB) caches recent translations. Page faults can be valid or invalid, and do not always involve disk.
- **File system:** maps paths and names to file data and metadata. File handles allow reads/writes; permissions limit access. Buffered data and durable data are different.
**Learn in this order:** representation -> CPU/memory -> scheduling -> paging -> files. Try a toy script; measure actual runtime rather than treat diagrams as hardware measurements.
""",
"08-networks-web-security":"""## Start from zero: mental vocabulary
- **DNS (Domain Name System):** resolves names to records such as IP addresses. An IP (Internet Protocol) address identifies a network interface/addressable endpoint; a port distinguishes services on a host.
- **TCP (Transmission Control Protocol):** a reliable ordered byte stream. UDP (User Datagram Protocol) supplies datagrams without TCP's reliability guarantees. QUIC provides secure transport over UDP and underpins HTTP/3.
- **TLS (Transport Layer Security):** authenticates endpoints (normally the server), encrypts and protects integrity. HTTP (Hypertext Transfer Protocol) is the application request-response language; HTTPS is HTTP protected by TLS.
- **Request / response:** method, path, headers and optional body go to a server; status, headers and body return. Distinguish latency (delay) from throughput (work/time).
- **Authentication vs authorization:** verify identity, then verify permission. A session is state associated with an authenticated client; cookies may carry identifiers. CSRF (Cross-Site Request Forgery) abuses automatic credentials, and XSS (Cross-Site Scripting) injects script into a trusted page. Treat untrusted values carefully and enforce server-side checks.
**Learn in this order:** network journey -> delay -> sessions/permissions -> observe an HTTP failure. Use a local or authorized practice service only.
""",
"09-databases-backend":"""## Start from zero: mental vocabulary
- **Database / table / row / column:** organized durable data; a schema defines permitted shape. SQL (Structured Query Language) expresses queries and changes; a primary key identifies a row, a foreign key relates records.
- **Index:** extra lookup structure; improves certain reads but adds storage and write work. A query plan describes how a database executes a query.
- **Join:** combines matching rows; a NULL means missing/unknown value, not zero. Cardinality is how many rows may match.
- **ACID:** Atomicity, Consistency, Isolation, Durability. Distinguish transaction guarantees from the consistency of distributed copies; choose isolation appropriate to concurrent anomalies.
- **Cache:** a faster copy of data. TTL (time to live) limits lifetime; invalidation removes stale copies. Critical reads may need stronger guarantees.
- **API (Application Programming Interface):** a contract for input/output, auth and errors. HTTP API semantics, validation and database constraints complement each other.
**Learn in this order:** schema/index -> joins -> transaction -> cache -> API boundary. Build small SQL queries using fictional local data.
""",
"10-software-engineering":"""## Start from zero: mental vocabulary
- **Git:** version control system. A commit is a snapshot and parent link. Branches are references to commits. A pull request proposes a reviewable merge; not the same thing as a git pull.
- **Test types:** a unit tests small logic, integration checks interacting components, and end-to-end (E2E) tests a full workflow. Regression tests guard against known bugs; neither counts nor coverage alone prove quality.
- **Container:** an isolated running instance of an image, commonly sharing the host kernel. Image layers package code and dependencies; persistent data must outlive the instance.
- **CI/CD:** Continuous Integration runs checks on changes. Continuous Delivery makes releases deployable; Continuous Deployment automatically releases eligible changes. Staged rollouts and observation reduce risk.
- **Shell:** interprets command syntax, starts programs with arguments, working directory and environment. PATH identifies executable search locations; exit status indicates success/failure.
**Learn in this order:** terminal -> Git -> debug/test -> containers -> safe release. Use a throwaway local repository and never commit secrets.
""",
"11-ai-maths-statistics":"""## Start from zero: mental vocabulary
- **Scalar, vector, matrix, tensor:** a scalar is one number, vector an ordered list, matrix a rectangular array, tensor a multidimensional numeric array. Shapes encode dimensions; a dot product sums elementwise products.
- **Linear transformation:** matrix multiplication maps input coordinates to output coordinates; neural layers often add bias and nonlinear activation.
- **Loss / gradient / learning rate:** loss measures objective error; gradient is the local sensitivity to parameters; learning rate controls update step size. Stochastic Gradient Descent (SGD) uses gradient estimates from sampled training examples/batches.
- **Probability:** a number from 0 to 1 for an event. Conditional probability updates given evidence. Bayes' rule: P(A|B) = P(B|A)P(A)/P(B), for P(B)>0. Precision = true positives / predicted positives; recall = true positives / actual positives.
- **Sample / uncertainty:** a sample estimates a population quantity; variance and standard error quantify different forms of variation. Confidence intervals describe a procedure, not certainty about one fitted model. Independence and representativeness matter.
**Learn in this order:** vector geometry -> matrix shapes -> loss/gradient -> conditional probability -> uncertainty. Compute every worked calculation by hand before using code.
""",
}
FILES=["build_sample.py","build_other_experiments.py","build_foundations.py","build_more_foundations.py"]
def extract():
 records={}
 for file in FILES[1:]:
  tree=ast.parse((SCRIPTS/file).read_text()); key=title=context=None
  for x in tree.body:
   if isinstance(x,ast.Assign) and any(isinstance(a,ast.Name) and a.id=="key" for a in x.targets):key=ast.literal_eval(x.value)
   if not isinstance(x,ast.Expr) or not isinstance(x.value,ast.Call) or not isinstance(x.value.func,ast.Name):continue
   f=x.value
   if f.func.id=="begin":title=ast.literal_eval(f.args[2]);context=ast.literal_eval(f.args[3])
   elif f.func.id=="finish":
    _,_,meaning,prompt,answer,practice,refs=f.args
    records[key]={"id":"experiment-"+key,"title":title,"context":context,"mental":ast.literal_eval(meaning),"prompt":ast.literal_eval(prompt).removeprefix("Interview: "),"answer":ast.literal_eval(answer),"practice":ast.literal_eval(practice),"refs":ast.literal_eval(refs)}
 records["Agent-Retry"]={"id":"experiment-Agent-Retry","title":"One request. Two tickets?","context":"Imagine an agent opening one support ticket for a user.","mental":"The reply can disappear after the database commit. A timeout does not mean the write failed. Keep the original key and compare the original payload; changed payload with the same key must be rejected.","prompt":"How do you make retries safe?","answer":"I don't assume a timed-out request did nothing. I store a durable operation key and its result in the same transaction, then return that result on retry. I test a lost reply and verify the actual side-effect count, not just the response status.","practice":"Same req-7, but a different ticket description? Reject the conflict. If the effect is external, a local transaction alone cannot guarantee exactly-once delivery.","refs":[["SQLite transactions","atomic commit","https://www.sqlite.org/lang_transaction.html"],["Toolkit recovery lab","replay evidence","https://github.com/tashudev/ai-engineering-toolkit"]]}
 # Important explanations accompany the illustrated pages in readable plain text.
 return records
def main():
 records=extract();assert len(records)==30,len(records)
 with tempfile.TemporaryDirectory(prefix="study-experiments-") as tmp:
  env={**os.environ,"EXPERIMENT_OUTPUT":tmp}
  for file in FILES:
   subprocess.run([sys.executable,str(SCRIPTS/file)],check=True,env=env)
  for i,(slug,title,keys) in enumerate(TRACKS):
   pdf=ROOT/"notebooks"/(slug+".pdf");target=fitz.open()
   if i<6:
    with fitz.open(pdf) as original:
     assert len(original) in (6,7), (slug,len(original))
     target.insert_pdf(original,from_page=0,to_page=5,links=True)
   for p,key in enumerate(keys,1):
    with fitz.open(Path(tmp)/(key+"-Study-Experiment.pdf")) as appendix:
     assert len(appendix)==1;target.insert_pdf(appendix,links=True)
    rec=records[key];rec.update(track=title,kind="experiment",pdf=f"notebooks/{slug}.pdf#page={6+p if i<6 else p}",guide=f"bundles/{slug}.md",example=rec["context"],follow="Open the illustrated study page and explain what the diagram proves, then name a limitation.")
   target.set_metadata({"title":title+" | Illustrated field notes", "subject":"Independent educational scenarios","creator":"AI Engineering Interview Notes"})
   temp=pdf.with_suffix(".new.pdf");target.save(temp,garbage=4,deflate=True,no_new_id=True);target.close();temp.replace(pdf)
   marker="<!-- study-experiments:start -->"
   guide=ROOT/"bundles"/(slug+".md")
   previous=guide.read_text().split(marker,1)[0].rstrip() if guide.exists() else "# "+title+"\n\nStart here: say the concept in your own words, draw the worked scenario, answer aloud, then try a small independent exercise. These are fictional teaching examples, not actual company interview questions."
   if slug in FOUNDATION_GUIDES and "## Start from zero: mental vocabulary" not in previous:previous += "\n\n"+FOUNDATION_GUIDES[slug].strip()
   sections=[previous,"",marker,"","## Illustrated study experiments",""]
   for key in keys:
    rec=records[key];sections += ["### "+rec["title"],"",rec["context"],"",f"[Open the handwritten diagram and worked example](../{rec['pdf']})","", "**Meaning:** "+rec["mental"],"", "**Interview question:** "+rec["prompt"],"", "**Practice answer:** "+rec["answer"],"", "**Try it:** "+rec["practice"],"", "**Deep dive:**"]
    sections += [f"- [{name}]({url}) — {why}." for name,why,url in rec["refs"]]+[""]
   guide.write_text("\n".join(sections).rstrip()+"\n")
 # Preserve the earlier 48 prompts; replace only generated experiments on rebuild.
 work=ROOT/"interview-workbench.html";html=work.read_text()
 match=re.search(r"const questions=(\[.*?\]);\nconst \$",html,re.S)
 assert match
 old=[q for q in json.loads(match.group(1)) if q.get("kind")!="experiment"];assert len(old)==48
 new=old+[records[key] for _,_,keys in TRACKS for key in keys]
 data=json.dumps(new,ensure_ascii=False).replace("<","\\u003c")
 html=html[:match.start(1)]+data+html[match.end(1):]
 html=html.replace("36 chapter rehearsals + 12 short drills.","36 chapter rehearsals + 12 short drills + 30 illustrated study experiments.")
 html=html.replace("All six tracks","All 11 tracks").replace("All 48 prompts","All 78 prompts").replace('max="48"','max="78"')
 if '<option value="experiment">' not in html:html=html.replace('<option value="drill">Quick drills</option>','<option value="drill">Quick drills</option><option value="experiment">Illustrated experiments</option>')
 html=html.replace('q.kind==="chapter"?"Chapter rehearsal":"Quick drill"','q.kind==="chapter"?"Chapter rehearsal":q.kind==="experiment"?"Illustrated experiment":"Quick drill"')
 html=html.replace('q.kind==="chapter"?"A natural interview answer":"Answer rubric"','q.kind!=="drill"?"A natural interview answer":"Answer rubric"')
 html=html.replace('q.kind!=="chapter"','q.kind==="drill"')
 if '(q.mental||"")' not in html:html=html.replace('q.title+" "+q.prompt+" "+q.track+" "+q.answer','q.title+" "+q.prompt+" "+q.track+" "+q.answer+" "+(q.mental||"")+" "+(q.example||"")+" "+(q.practice||"")')
 work.write_text(html)
 print("Appended 6 pages, added 24 new foundation pages; 30 experiments, 11 tracks, 78 prompts.")
if __name__=="__main__":main()
