from build_other_experiments import *
db={"paper":"#f8f5ed","ink":"#343c46","accent":"#876547","teal":"#31776c","warn":"#a34e53","soft":"#7b7870"}
swe={"paper":"#f3f7f6","ink":"#31434a","accent":"#42758a","teal":"#23766a","warn":"#a44c58","soft":"#637b81"}
math={"paper":"#f8f5fb","ink":"#34364a","accent":"#6d5b8c","teal":"#327f71","warn":"#a44b69","soft":"#77758a"}
# DB index
key="09-01-index"
begin(key,"DATABASES + BACKEND","Why can an index find a row faster?","Imagine 8 records and a search for customer 42.",db)
t(60,144,"Without an index: inspect records",22,P["warn"],True)
for i,num in enumerate([12,55,7,23,18,61,42,3]):
 x=61+i*60;col=P["teal"] if num==42 else P["soft"]
 rect(x,166,49,47,"#d9e9df" if num==42 else "#fffaf4",col);t(x+24,196,str(num),24,col,True,align="center")
t(60,246,"7 records checked before the match",23,P["warn"],True)
t(59,293,"Index: compare ordered keys, then follow a pointer",23,P["accent"],True)
# search tree
for x,y,num,col in [(299,328,23,P["accent"]),(166,386,12,P["soft"]),(432,386,55,P["teal"]),(362,448,42,P["teal"]),(493,448,61,P["soft"])]:
 dot(x,y,23,"#fffaf4",col);t(x,y+7,str(num),22,col,True,align="center")
for x1,y1,x2,y2,col in [(281,345,184,367,P["soft"]),(317,345,415,367,P["teal"]),(416,406,377,429,P["teal"]),(448,406,479,429,P["soft"])]:
 arrow(x1,y1,x2,y2,col)
t(58,472,"42 found via 23 -> 55 -> 42",23,P["teal"],True)
finish(key,511,"An index stores an extra searchable structure. A B-tree-style index narrows ranges and points to matching rows; the actual layout differs from this simplified binary sketch. Indexes cost disk space and write maintenance.","Interview: when should you add an index?","I start with a slow query and its access pattern, then inspect the execution plan. I index selective filters or useful ordering and measure reads and writes. An index is a trade-off, not an automatic speedup.","Query filters customer_id and sorts by created_at. Test a composite index, inspect the plan, and compare write overhead. An index may be skipped for small/low-selectivity data.",[("SQLite query planner","index selection","https://www.sqlite.org/queryplanner.html"),("PostgreSQL indexes","index trade-offs","https://www.postgresql.org/docs/current/indexes.html")])
# DB joins
key="09-02-joins"
begin(key,"DATABASES + BACKEND","Join two tables without losing customers","We want every customer and their optional order.",db)
# two ruled tables
for x,head,vals,col in [(64,"CUSTOMERS",[("1","Asha"),("2","Ravi"),("3","Zoya")],P["accent"]),(330,"ORDERS",[("1","Book"),("1","Pen"),("3","Bag")],P["teal"])]:
 rect(x,148,200,151,"#fffaf4",col,3);t(x+12,172,head,23,col,True)
 for i,(a,b) in enumerate(vals):
  y=202+i*33;l(x+10,y-16,x+188,y-16,"#d9d0bf",.8);t(x+16,y,a,21,col,True);t(x+81,y,b,20,P["ink"])
# arrows to show matches
arrow(264,199,328,199,P["teal"]);arrow(264,199,329,232,P["teal"]);arrow(264,266,329,266,P["teal"])
t(59,337,"LEFT JOIN preserves Ravi who has no order",24,P["teal"],True)
for i,(name,item,col) in enumerate([("Asha","Book",P["teal"]),("Asha","Pen",P["teal"]),("Ravi","NULL",P["warn"]),("Zoya","Bag",P["teal"])]):
 x=61+i*121;rect(x,357,111,74,"#fffaf4",col,2);t(x+55,381,name,21,col,True,align="center");t(x+55,414,item,22,P["ink"],True,align="center")
t(60,475,"3 customers -> 4 result rows (one-to-many)",23,P["accent"],True)
finish(key,510,"An INNER JOIN keeps matching rows. A LEFT JOIN keeps each left row even if no right row matches; missing right columns are NULL. One-to-many matches can multiply rows, so aggregation must use the right grain.","Interview: INNER vs LEFT JOIN?","I use an INNER JOIN when both sides must match; a LEFT JOIN when the left records must remain. I check cardinality and **NULL handling** because one customer can have multiple orders.","COUNT(*) includes Ravi's row. COUNT(order_id) would not count the missing order; group by customer ID, not just the name, to avoid merging different users.",[("PostgreSQL joins","join semantics","https://www.postgresql.org/docs/current/tutorial-join.html"),("PostgreSQL aggregates","NULL and counts","https://www.postgresql.org/docs/current/functions-aggregate.html")])
# DB rollback ledger
key="09-03-transaction"
begin(key,"DATABASES + BACKEND","Money moved halfway is not a transfer","Starting balances: A has 100, B has 50.",db)
t(62,146,"Atomic operation: transfer 30 (fictional units)",23,P["accent"],True)
for x,name,amt,col in [(71,"Account A","100",P["accent"]),(376,"Account B","50",P["teal"])]:
 rect(x,169,145,82,"#fffaf4",col,4);t(x+72,194,name,20,col,True,align="center");t(x+72,231,amt,32,P["ink"],True,align="center")
arrow(217,211,374,211,P["teal"]);t(295,198,"30",25,P["teal"],True,align="center")
t(60,293,"If a crash happens after debit but before credit...",23,P["warn"],True)
rect(67,316,203,106,"#f2dcd3",P["warn"],4);t(168,343,"Partial write",23,P["warn"],True,align="center");t(168,378,"70 + 50 = 120",25,P["warn"],True,align="center");t(168,409,"broken invariant",18,P["warn"],True,align="center")
rect(325,316,203,106,"#dce9df",P["teal"],4);t(426,343,"Rollback",23,P["teal"],True,align="center");t(426,378,"100 + 50 = 150",25,P["teal"],True,align="center");t(426,409,"state restored",18,P["teal"],True,align="center")
t(60,475,"Commit both together: 70 + 80 = 150",25,P["teal"],True)
finish(key,509,"Atomicity means all-or-nothing. Consistency means defined invariants hold; isolation controls interference between concurrent transactions; durability preserves committed state under the database's guarantees.","Interview: explain ACID with an example","I put both changes in one database transaction. If either fails, roll back; if both succeed, commit. I check the balance invariant and concurrent transfer behavior. I choose an **isolation level** for the anomaly risks.","A second transaction reads an uncommitted debit. Prevent dirty reads where supported, and test the actual database isolation guarantees. External transfers need additional coordination.",[("PostgreSQL transactions","atomic operations","https://www.postgresql.org/docs/current/tutorial-transactions.html"),("Transaction isolation","concurrent anomalies","https://www.postgresql.org/docs/current/transaction-iso.html")])
# API cache invalidation
key="09-04-cache"
begin(key,"DATABASES + BACKEND","Why does a price stay old after an update?","A customer sees 100 even though the database says 120.",db)
# price tags
for x,num,label,col in [(67,"100","CACHE",P["warn"]),(371,"120","DATABASE",P["teal"])]:
 poly([(x,160),(x+148,160),(x+171,195),(x+148,230),(x,230)],"#fffaf4",col,1.4);dot(x+151,195,5,"#fffaf4",col)
 t(x+67,187,label,18,col,True,align="center");t(x+67,218,num,31,col,True,align="center")
t(64,273,"GET /price",24,P["accent"],True);arrow(184,266,142,233,P["warn"]);t(233,255,"stale hit",19,P["warn"],True)
t(60,319,"Write DB -> invalidate cache -> next read refills",23,P["teal"],True)
for i,(label,sub) in enumerate([("120","commit"),("X","evict old key"),("120","refill")]):
 x=84+i*180;dot(x,382,43,"#e0e9dc",P["teal"]);t(x,393,label,31,P["teal"],True,align="center");t(x,442,sub,18,P["ink"],align="center")
 if i<2:arrow(x+45,382,x+135,382,P["teal"])
t(60,476,"Cache is a copy, not the source of truth.",23,P["warn"],True)
finish(key,510,"A cache speeds repeat reads but stores copies. After a database update, a stale cache can violate expectations. A time-to-live bounds age approximately; invalidation removes copies, but races and failures still matter.","Interview: how would you keep a cache consistent?","I define allowed staleness and the source of truth. For cache-aside, update the database then invalidate the relevant key and refill on miss. I test stale-read races and avoid storing sensitive data indiscriminately.","If invalidation fails after commit, old values may remain until expiry. For critical reads, bypass cache or use a stronger version-aware strategy.",[("Redis client-side caching","invalidation concept","https://redis.io/docs/latest/develop/reference/client-side-caching/"),("HTTP caching","freshness semantics","https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching")])
# SWE Git graph
key="10-01-git"
begin(key,"SOFTWARE ENGINEERING","How can two developers change the same code?","A Git branch is a name pointing to a commit.",swe)
t(57,147,"Start from commit A",22,P["accent"],True)
coords={"A":(85,250),"B":(225,200),"C":(225,317),"D":(401,200),"M":(500,260)}
for a,b,col in [("A","B",P["accent"]),("A","C",P["teal"]),("B","D",P["accent"]),("D","M",P["accent"]),("C","M",P["teal"])]:
 x,y=coords[a];u,v=coords[b];arrow(x+22,y,u-22,v,col)
for j,(x,y) in coords.items():
 col=P["teal"] if j=="C" else P["accent"];dot(x,y,22,"#fffdf7",col);t(x,y+8,j,27,col,True,align="center")
t(225,165,"main",19,P["accent"],True,align="center");t(225,359,"feature",19,P["teal"],True,align="center");t(501,307,"merge",19,P["accent"],True,align="center")
t(60,405,"Review the diff; resolve overlapping changes.",24,P["ink"],True)
t(60,471,"Commit stores a snapshot + parent reference",23,P["teal"],True)
finish(key,510,"A commit records a snapshot and parent(s); branches name commit tips. A merge combines histories and may need conflict resolution. Rebase rewrites feature commits onto a new base; avoid rewriting a shared branch blindly.","Interview: what happens in a merge conflict?","Git cannot automatically reconcile overlapping changes. I inspect both edits, keep the intended behavior, test the combined result and commit the resolution. I avoid force-pushing shared work without agreement.","Create a local practice branch, modify a text line on both branches, then merge and resolve. Use git status, git diff and git log --graph to explain the state.",[("Pro Git branching","commit graphs","https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell"),("Pro Git merging","conflict resolution","https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging")])
# SWE debugging stack test
key="10-02-testing"
begin(key,"SOFTWARE ENGINEERING","A bug fix is not finished at green output","An API calculates 10% discount; rounding is wrong.",swe)
# observed receipt
rect(65,148,225,170,"#fffdf6",P["accent"],5)
t(177,175,"TEST ORDER",24,P["accent"],True,align="center")
for i,(lab,val) in enumerate([("Price","19.95"),("Discount 10%","1.995"),("Expected final","17.96"),("Actual final","17.95")]):
 y=205+i*30;l(76,y+8,279,y+8,"#cfdcda",.75);t(78,y,lab,17,P["ink"]);t(267,y,val,21,P["warn"] if i==3 else P["teal"],True,align="right")
t(326,159,"Define rounding rule:",20,P["accent"],True)
t(321,194,"round final total",23,P["teal"],True);t(321,226,"half-up to cents",23,P["teal"],True);t(321,254,"17.955 -> 17.96",23,P["teal"],True)
t(59,358,"Tests at the right boundaries",24,P["ink"],True)
for i,(name,sub,col) in enumerate([("UNIT","rounding function",P["teal"]),("INTEGRATION","API + database",P["accent"]),("END-TO-END","user order flow",P["warn"])]):
 x=62+i*169;rect(x,379,157,68,"#fffdf6",col,3);t(x+78,402,name,19,col,True,align="center");t(x+78,432,sub,16,P["ink"],align="center")
t(60,480,"Add a regression test before fixing the bug.",22,P["teal"],True)
finish(key,511,"A regression is a previously working behavior that breaks. Reproduce with a minimal input, specify the rule, write a failing test, fix the cause and rerun related tests. Monetary arithmetic needs explicit precision and rounding rules.","Interview: how do you debug reliably?","I reproduce a failing case and narrow the cause using evidence. I write a regression test, change the smallest responsible logic, and check nearby edge cases. A unit test isolates logic, integration tests boundaries, and E2E tests the user flow.","Try 0 discount, 100% discount and fractional cents. Decide whether the business rounds each line or the final total before choosing expected results.",[("Python decimal","exact decimal arithmetic","https://docs.python.org/3/library/decimal.html"),("Python unittest","regression cases","https://docs.python.org/3/library/unittest.html")])
# Docker build / layers
key="10-03-docker"
begin(key,"SOFTWARE ENGINEERING","It works on my machine. Why not yours?","Package runtime and dependencies in a container image.",swe)
t(60,145,"Image: immutable build layers",23,P["accent"],True)
for i,(label,subs,w,col) in enumerate([("App source","your code",160,P["teal"]),("Dependencies","pinned packages",250,P["accent"]),("Base image","runtime and OS libraries",340,P["soft"])]):
 y=169+i*67;x=300-w/2;rect(x,y,w,57,"#e3ece7" if i==0 else "#fffdf6",col,4);t(300,y+23,label,23,col,True,align="center");t(300,y+45,subs,17,P["ink"],align="center")
t(58,386,"Run image -> isolated process",24,P["teal"],True)
arrow(72,415,226,415,P["teal"])
rect(232,393,278,57,"#dceae2",P["teal"],5);t(371,427,"Container + writable layer",23,P["teal"],True,align="center")
t(60,477,"Persistent data belongs in durable storage.",22,P["warn"],True)
finish(key,510,"An image packages executable code, libraries and metadata. A container runs the image with isolated processes/filesystem views, sharing the host kernel in common setups. Configuration and data often live outside the image.","Interview: image vs container?","An image is a reproducible build artifact; a container is a running instance. I pin dependencies, keep secrets out of images, and use volumes or external storage for persistent data. I test the same artifact across environments.","Change one source file: a Docker build may reuse dependency layers if the Dockerfile and inputs allow. Never assume cache correctness without pinned inputs.",[("Docker overview","images and containers","https://docs.docker.com/get-started/docker-overview/"),("Docker volumes","persistent data","https://docs.docker.com/engine/storage/volumes/")])
# CI deployment
key="10-04-delivery"
begin(key,"SOFTWARE ENGINEERING","A passed test is not a safe deployment","Release a service without forgetting rollback.",swe)
t(59,146,"Code -> verification -> artifact -> release",25,P["accent"],True)
for i,(lab,sub,col) in enumerate([("PR","review",P["accent"]),("CI","run tests",P["teal"]),("BUILD","pin artifact",P["teal"]),("CANARY","limited traffic",P["warn"])]):
 x=60+i*124;dot(x+47,212,39,"#fffdf7",col);t(x+47,212,lab,20,col,True,align="center");t(x+47,234,sub,15,P["ink"],align="center")
 if i<3:arrow(x+86,212,x+132,212,P["teal"])
t(59,291,"After release: error rate goes 1% -> 12%",24,P["warn"],True)
# chart
l(67,416,524,416,P["accent"],1.1);l(67,416,67,320,P["accent"],1.1)
for y,lab in [(412,"0"),(377,"5%"),(342,"10%")]:t(59,y,lab,13,P["soft"],align="right");l(67,y,524,y,"#d3dfde",.6,[2,3])
points=[(72,408),(148,407),(226,408),(302,406),(349,332),(405,319),(464,323),(520,320)]
for (x,y),(u,v) in zip(points,points[1:]):l(x,y,u,v,P["warn"],2)
l(305,320,305,423,P["warn"],1,[4,3]);t(304,439,"release",17,P["warn"],True,align="center")
t(60,479,"Stop, roll back safely, inspect the cause.",23,P["teal"],True)
finish(key,510,"Continuous integration (CI) runs checks on changes. Continuous delivery/deployment automates release steps after gates. A staged rollout and production monitoring can limit blast radius; tests cannot prove every real-world case.","Interview: explain CI/CD in practical terms","I use CI to run lint, unit and integration checks and build a versioned artifact. I promote only after appropriate review, monitor latency and errors during rollout, and keep a rollback/recovery plan.","If a schema migration is irreversible, rolling back app code may not be enough. Design compatible migrations and rehearse recovery before deploying.",[("GitHub Actions","CI workflows","https://docs.github.com/en/actions"),("Google SRE release engineering","safe releases","https://sre.google/sre-book/release-engineering/")])
# MATH dot + vectors
key="11-01-vectors"
begin(key,"AI MATHS + STATISTICS","How does a vector capture similarity?","A vector is an ordered list of numbers.",math)
t(58,145,"Query Q = (2, 1); document A = (1, 2)",23,P["accent"],True)
# axes
l(96,348,503,348,P["accent"],1.3);l(96,348,96,172,P["accent"],1.3)
for i in (1,2,3):
 x=96+i*75;l(x,344,x,352,P["accent"],1);t(x,367,str(i),15,P["soft"],align="center")
for i in (1,2):
 y=348-i*75;l(92,y,100,y,P["accent"],1);t(83,y+4,str(i),15,P["soft"],align="right")
l(96,348,246,273,P["teal"],2);l(246,273,234,272,P["teal"],2);l(246,273,238,283,P["teal"],2);t(256,278,"Q",25,P["teal"],True)
l(96,348,171,198,P["accent"],2);l(171,198,162,205,P["accent"],2);l(171,198,172,210,P["accent"],2);t(180,198,"A",25,P["accent"],True)
t(59,406,"Dot product = 2×1 + 1×2 = 4",28,P["teal"],True)
t(59,466,"Cosine similarity = 4 / (sqrt(5) × sqrt(5)) = 0.8",23,P["accent"],True)
finish(key,510,"The dot product multiplies corresponding coordinates and sums them. Cosine similarity divides by both vector lengths, so it compares direction rather than raw magnitude. A zero vector makes cosine undefined.","Interview: what is a vector embedding?","I represent an item as numbers in a shared vector space. Similarity can be estimated by cosine or dot product, depending on normalization and model choice. I test retrieval on relevant examples rather than assuming similarity means truth.","Query Q and B = (4,2) point in the same direction: cosine is 1, dot product 10. Scaling changes dot product but not direction.",[("NumPy dot","vector products","https://numpy.org/doc/stable/reference/generated/numpy.dot.html"),("scikit-learn cosine","normalization","https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html")])
# matrix dimensions
key="11-02-matrix"
begin(key,"AI MATHS + STATISTICS","A tiny neural layer, by hand","Two input features map into three output scores.",math)
t(58,146,"Input x      multiplied by       weight matrix W",21,P["accent"],True)
# input 1x2 and 2x3 weights
def matrix(x,y,rows,col):
 n=len(rows);w=len(rows[0])*64;h=n*48;l(x,y,x,y+h,col,1.5);l(x,y,x+9,y,col,1.5);l(x,y+h,x+9,y+h,col,1.5)
 l(x+w+10,y,x+w+10,y+h,col,1.5);l(x+w+2,y,x+w+10,y,col,1.5);l(x+w+2,y+h,x+w+10,y+h,col,1.5)
 for i,row in enumerate(rows):
  for j,a in enumerate(row):t(x+35+j*64,y+32+i*48,str(a),27,col,True,align="center")
matrix(66,177,[[2,1]],P["teal"])
t(225,212,"×",31,P["accent"],True);matrix(285,167,[[1,0,2],[0,3,1]],P["accent"])
t(73,248,"1 × 2",18,P["teal"],True);t(350,286,"2 × 3",18,P["accent"],True)
t(60,323,"Score 1: 2×1 + 1×0 = 2",23,P["ink"],True)
t(60,357,"Score 2: 2×0 + 1×3 = 3",23,P["ink"],True)
t(60,391,"Score 3: 2×2 + 1×1 = 5",23,P["ink"],True)
matrix(203,421,[[2,3,5]],P["teal"]);t(61,470,"Output:",25,P["teal"],True)
finish(key,511,"Matrix multiplication combines rows with columns. Inner dimensions must agree: a 1×2 row vector times 2×3 weights gives 1×3 output. A neural layer commonly adds bias and an activation after this linear operation.","Interview: why do tensor shapes matter?","Shapes encode what each axis represents. Before multiplication I check the inner dimensions and the intended data layout; then I verify output shape. For batches, the batch axis carries independent examples.","For inputs 4×2 and weights 2×3, the output is 4×3. A 4×2 input times 3×2 weights is incompatible without a deliberate axes change.",[("NumPy matmul","matrix shape rules","https://numpy.org/doc/stable/reference/generated/numpy.matmul.html"),("PyTorch Linear","layer shape and bias","https://docs.pytorch.org/docs/stable/generated/torch.nn.Linear.html")])
# loss gradient graph
key="11-03-gradient"
begin(key,"AI MATHS + STATISTICS","How does a model learn from a mistake?","Simple prediction y = w × x; x = 1, target = 3.",math)
t(59,145,"Loss = (prediction - target)^2 = (w - 3)^2",21,P["accent"],True)
# graph points normalized
def gw(w):return 97+w*80
def gl(loss):return 384-loss*20
l(97,384,516,384,P["accent"],1.2);l(97,384,97,187,P["accent"],1.2)
for w in range(6):t(gw(w),409,str(w),15,P["soft"],align="center")
for i in range(51):
 w=i/10;u=w+.1
 l(gw(w),gl((w-3)**2),gw(u),gl((u-3)**2),P["accent"],2)
dot(gw(1),gl(4),7,P["warn"],P["warn"]);t(gw(1)+13,gl(4)-5,"start w=1, loss=4",17,P["warn"],True)
dot(gw(1.8),gl(1.44),6,P["teal"],P["teal"]);arrow(gw(1)+9,gl(4)+10,gw(1.8)-6,gl(1.44)-4,P["teal"])
t(gw(1.8)+16,gl(1.44)-8,"new w=1.8",17,P["teal"],True)
t(58,451,"gradient = 2(w-3) = -4",25,P["accent"],True)
t(59,480,"w = 1 - 0.2 × (-4) = 1.8",24,P["teal"],True)
finish(key,511,"Loss measures error. A gradient is the local rate of change of loss with respect to a parameter. Gradient descent moves against the gradient; step size is the learning rate. New loss is (1.8-3)^2 = 1.44.","Interview: gradient descent in plain language?","I measure how wrong the prediction is, estimate how changing a weight affects that error, and step in the direction that reduces loss. I choose a learning rate and monitor held-out performance; decreasing training loss alone is not enough.","At w=3, gradient is zero for this toy convex loss. An overly large learning rate can overshoot. Real neural networks have many parameters and nonconvex losses.",[("PyTorch autograd","gradient computation","https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html"),("PyTorch optimization","training loop","https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html")])
# probability conditional base rate, confusion
key="11-04-bayes"
begin(key,"AI MATHS + STATISTICS","A positive alert is not 90% certainty","Imagine 100 cases: 10 actual faults, 90 normal.",math)
t(59,144,"Detector catches 9 faults and flags 9 normal cases.",22,P["accent"],True)
# counts dots grouped in 10 x10, fault 10 row, mark hits in each.
for i in range(100):
 row=i//10;col=i%10;x=73+col*31;y=177+row*24
 yes=(i<9) or (10<=i<19)
 fill="#6eaf92" if i<10 else "#e9e5ec"
 dot(x,y,8,fill,P["warn"] if yes else "#a9adba")
 if yes:l(x-5,y-5,x+5,y+5,P["warn"],1.3)
t(395,189,"10 faults",22,P["teal"],True);t(395,218,"9 caught",20,P["teal"],True);t(395,263,"90 normal",22,P["accent"],True);t(395,291,"9 flagged",20,P["warn"],True)
t(58,447,"18 positive alerts; only 9 are real faults.",24,P["ink"],True)
t(59,478,"P(fault | alert) = 9 / 18 = 50%",27,P["warn"],True)
finish(key,510,"Conditional probability is the chance of A given B. The base rate matters: sensitivity 90% and false-positive rate 10% do not imply 90% of alerts are correct. Here precision is 50%, recall is 90%.","Interview: why does accuracy miss rare events?","I separate actual prevalence, sensitivity and false alarms. With rare events, even a small false-positive rate can dominate alerts. I calculate **precision and recall** and choose thresholds based on real error costs.","If faults are 1 of 100 with the same detector rates, expected false alerts are about 9.9 versus 0.9 true alerts. Precision falls to about 8.3%.",[("scikit-learn metrics","precision and recall","https://scikit-learn.org/stable/modules/model_evaluation.html"),("Google ML Crash Course","classification metrics","https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall")])
# sampling uncertainty
key="11-05-sampling"
begin(key,"AI MATHS + STATISTICS","Does 8 out of 10 prove the model is better?","A small pilot can be useful without settling the question.",math)
t(59,145,"Same observed 80%, very different evidence",24,P["accent"],True)
for i in range(10):
 x=70+i*48;dot(x,192,15,"#9cc8ae" if i<8 else "#e9d5de",P["teal"] if i<8 else P["warn"])
t(58,236,"Pilot: 8 / 10",26,P["accent"],True)
# 100 small dots
for i in range(100):
 x=67+(i%20)*24;y=269+(i//20)*24;dot(x,y,6,"#9cc8ae" if i<80 else "#e9d5de",P["teal"] if i<80 else P["warn"])
t(58,399,"Larger sample: 80 / 100",26,P["teal"],True)
t(58,446,"Approx. standard error: sqrt(p(1-p)/n)",23,P["ink"],True)
t(58,478,"n=10: 0.126   /   n=100: 0.040",25,P["accent"],True)
finish(key,510,"For independent Bernoulli outcomes, this plug-in standard error estimates sampling variability, not dataset bias. A small sample has wider uncertainty. Repeated or correlated tasks violate independence assumptions.","Interview: how do you compare model evaluations?","I use held-out, representative tasks, keep conditions consistent, and report counts and uncertainty rather than a single score. I compare paired results when models see the same tasks and investigate changed failures.","80% from 100 tasks is more precise than 80% from 10 if assumptions hold. For small samples prefer an appropriate binomial interval (e.g. Wilson), not a naive normal interval.",[("SciPy binomial","exact interval options","https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html"),("NIST confidence bounds","binomial uncertainty","https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm")])
# API contract
key="09-05-api"
begin(key,"DATABASES + BACKEND","A bad request shouldn't create a bad row","Design POST /orders with a clear contract.",db)
rect(61,149,230,175,"#fffaf4",P["accent"],5);t(74,178,"REQUEST",23,P["accent"],True);t(74,208,"POST /orders",21,P["ink"],True);t(75,245,'item_id: 42',21,P["teal"],True);t(75,277,'quantity: -1',21,P["warn"],True);t(75,309,"invalid quantity",17,P["warn"])
arrow(294,225,339,225,P["warn"])
rect(343,149,188,175,"#f1dfd6",P["warn"],5);t(437,183,"422",37,P["warn"],True,align="center");t(437,220,"validation error",20,P["warn"],True,align="center");t(437,255,"0 rows written",22,P["ink"],True,align="center");t(437,294,"safe rejection",19,P["teal"],True,align="center")
t(59,365,"Valid request: quantity 2",24,P["teal"],True)
arrow(64,407,325,407,P["teal"]);t(168,395,"validate + commit",20,P["teal"],True)
rect(335,381,193,63,"#dce9df",P["teal"]);t(431,405,"201 Created",23,P["teal"],True,align="center");t(431,433,"order_id: 8",19,P["ink"],align="center")
t(60,478,"Contract = input, output, errors, permissions",23,P["accent"],True)
finish(key,511,"An API contract specifies accepted inputs, output shape and errors. Validate untrusted input at the boundary, authorize the operation, and keep database invariants. A 400 or 422 may represent validation depending on the contract.","Interview: what makes a good API?","I define a clear schema, HTTP semantics and error responses; validate and authorize on the server; protect side effects with appropriate transactions and retry rules. I test valid inputs, invalid inputs and unauthorized access.","What if quantity is 2 but stock is 1? The contract should return a defined conflict or business error and create no incomplete order.",[("OpenAPI spec","machine-readable contracts","https://spec.openapis.org/oas/latest.html"),("MDN HTTP statuses","response semantics","https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status")])
# command line / environment
key="10-05-cli"
begin(key,"SOFTWARE ENGINEERING","Why does a command fail in one folder?","The shell passes commands to programs with a context.",swe)
rect(61,145,473,236,"#f8fbf8",P["accent"],6)
t(77,173,"terminal / fictional practice project",18,P["accent"],True)
for i,(cmd,out,col) in enumerate([("pwd","/home/student",P["teal"]),("cd notes","(working directory changed)",P["teal"]),("ls","practice/  README.md",P["teal"]),("python missing.py","file not found",P["warn"])]):
 y=204+i*42;t(81,y,"$ "+cmd,20,col,True);t(284,y,out,17,P["soft"])
t(80,365,"Check path, executable, arguments, exit status.",18,P["accent"],True)
t(59,427,"Relative paths depend on current directory.",24,P["ink"],True)
t(59,475,"Read error messages before reinstalling tools.",23,P["teal"],True)
finish(key,510,"A shell starts commands with arguments, a working directory and environment variables. Relative paths start at the working directory. PATH helps locate executables. Exit status typically reports success (0) or failure.","Interview: how do you diagnose a failed command?","I check the actual error and exit code, current directory, path to the executable, environment and arguments. I reproduce the smallest command and avoid changing dependencies until I know what failed.","In a practice directory, run pwd and ls (or Windows equivalents); inspect Python's version and run a known script. Never paste tokens into shell history or logs.",[("GNU Bash manual","shell and environment","https://www.gnu.org/software/bash/manual/bash.html"),("Python argparse","command arguments","https://docs.python.org/3/library/argparse.html")])
