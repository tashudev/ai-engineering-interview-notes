from build_other_experiments import *
# Four architecture & OS experiments, and four networks/web/security experiments.
arch={"paper":"#f7f6ed","ink":"#273b48","accent":"#426a85","teal":"#28746c","warn":"#9b4a4d","soft":"#67777c"}
net={"paper":"#f7f4fa","ink":"#313b4b","accent":"#685a85","teal":"#247676","warn":"#a14e69","soft":"#6c7785"}
# bit representation / units
key="07-01-bits"
begin(key,"COMPUTER ARCHITECTURE + OS","How can 8 switches represent data?","A bit stores one of two values: 0 or 1.",arch)
t(58,145,"One byte = eight bits",26,P["accent"],True)
for i,(weight,val) in enumerate(zip([128,64,32,16,8,4,2,1],[0,1,0,0,0,0,0,1])):
 x=61+i*62
 t(x+22,174,str(weight),16,P["soft"],True,align="center")
 rect(x,189,43,56,"#cce5db" if val else "#fffaf0",P["teal"] if val else P["accent"],5)
 t(x+22,227,str(val),32,P["teal"] if val else P["soft"],True,align="center")
 l(x+22,247,x+22,260,P["accent"],.8)
t(76,299,"64 + 1 = 65",35,P["teal"],True);t(328,298,"ASCII letter A",26,P["accent"],True)
t(59,347,"Same bits, different interpretation",25,P["ink"],True)
# memory strip
for i,(label,ex,col) in enumerate([("Integer","65",P["teal"]),("Character","A",P["accent"]),("Color channel","65 / 255",P["warn"])]):
 x=61+i*170
 rect(x,368,147,70,"#fffaf0",col,3);t(x+73,392,label,20,col,True,align="center");t(x+73,424,ex,27,P["ink"],True,align="center")
t(60,475,"8 bits: 2^8 = 256 possible patterns",24,P["accent"],True)
finish(key,510,"Bits are patterns, and a data format tells us their meaning. An unsigned byte holds 0 through 255. ASCII A is 65; UTF-8 may use several bytes for a character. A KiB is 1,024 bytes.","Interview: what is data representation?","I distinguish storage bits from interpretation. An integer, character and pixel may share a bit pattern, but their encoding tells software what it means. I consider range, byte order and format when reading bytes.","Convert binary 00001101: 8 + 4 + 1 = 13. Try bin(13) and len('A'.encode('utf-8')) in Python.",[("Python built-in types","integers and bytes","https://docs.python.org/3.11/library/stdtypes.html"),("Unicode FAQ","character encodings","https://www.unicode.org/faq/utf_bom.html")])
# memory hierarchy visual stairs
key="07-02-memory"
begin(key,"COMPUTER ARCHITECTURE + OS","Where does the CPU find instructions?","Imagine cooking: what you need now must be within reach.",arch)
t(59,146,"Fast, small, close",22,P["teal"],True)
levels=[(222,165,145,48,"Registers","current values","#cae5d9"),(174,218,240,52,"CPU cache","recent data","#d9e7d5"),(126,276,336,52,"RAM","running programs","#e5e8cd"),(67,334,454,56,"SSD / disk","persistent files","#e9e0ca")]
for x,y,w,h,label,sub,fill in levels:
 rect(x,y,w,h,fill,P["accent"],5)
 t(x+w/2,y+20,label,24,P["accent"],True,align="center")
 t(x+w/2,y+40,sub,17,P["ink"],align="center")
arrow(109,174,109,347,P["warn"]);t(54,269,"slower",17,P["warn"],True,-90)
t(63,426,"Read 100 items: cache-friendly order can matter",23,P["ink"],True)
t(65,468,"RAM loses contents without power; disk persists.",21,P["warn"],True)
finish(key,510,"A CPU runs machine instructions using registers; caches reduce access to slower RAM. Main memory holds active code/data; storage keeps files across power loss. Actual latency varies by hardware.","Interview: RAM vs cache vs storage?","Registers and caches are small and close to the CPU. RAM holds the current working set; an SSD stores files persistently. I care about **locality** because repeated or adjacent data access can reduce memory stalls.","Why is contiguous array iteration often faster than pointer chasing? Cache locality may help; compare a workload and measure rather than assume.",[("OSTEP introduction","CPU and memory","https://pages.cs.wisc.edu/~remzi/OSTEP/intro.pdf"),("OSTEP paging","memory abstraction","https://pages.cs.wisc.edu/~remzi/OSTEP/")])
# scheduling
key="07-03-process"
begin(key,"COMPUTER ARCHITECTURE + OS","How do three apps share one CPU?","The OS keeps tasks moving by scheduling runnable work.",arch)
t(58,145,"Process = running program + resources",23,P["accent"],True)
for x,label,col in [(74,"A",P["teal"]),(238,"B",P["accent"]),(402,"C",P["warn"])]:
 rect(x,169,106,109,"#fffaf0",col,5)
 t(x+53,193,"Process "+label,19,col,True,align="center")
 for yy in (217,248):
  l(x+14,yy,x+90,yy,col,.75)
 t(x+53,235,"memory",17,P["ink"],align="center");t(x+53,267,"thread",17,P["ink"],align="center")
t(59,316,"Round-robin schedule, 2ms per slice",23,P["ink"],True)
x0=61
for i,(label,col) in enumerate([("A",P["teal"]),("B",P["accent"]),("C",P["warn"]),("A",P["teal"]),("B",P["accent"])]):
 x=x0+i*97;rect(x,345,91,60,"#fffaf0",col,3);t(x+45,384,label,31,col,True,align="center");t(x,427,str(i*2)+"ms",15,P["soft"])
t(546,427,"10ms",15,P["soft"],align="right")
t(59,468,"One core: time sharing, not simultaneous execution",22,P["teal"],True)
finish(key,508,"A process has an isolated address space and resources. Threads share that process's memory but have their own execution state. The scheduler selects runnable threads; blocked I/O can let another run.","Interview: processes vs threads?","Processes provide isolation; threads share memory, so communication can be cheaper but races need care. On one core tasks are **interleaved**; multiple cores can execute in parallel. I choose based on CPU work, I/O and isolation.","If A waits for disk, the scheduler can run B. With two cores, two runnable threads can execute simultaneously (subject to runtime constraints).",[("OSTEP processes","time sharing","https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-intro.pdf"),("Python threading","threads and runtime","https://docs.python.org/3/library/threading.html")])
# Virtual memory + file recovery page.
key="07-04-virtual"
begin(key,"COMPUTER ARCHITECTURE + OS","What if a process needs a page?","Virtual memory gives each process its own address space.",arch)
t(58,144,"Virtual pages",22,P["accent"],True);t(369,144,"Physical RAM frames",22,P["accent"],True)
for i,(label,col) in enumerate([("Page 0",P["teal"]),("Page 1",P["warn"]),("Page 2",P["accent"])]):
 y=162+i*60;rect(65,y,155,46,"#fffaf0",col);t(142,y+29,label,23,col,True,align="center")
for i in range(3):
 y=162+i*60;rect(381,y,150,46,"#e0eadf",P["teal"]);t(456,y+29,"Frame "+str(i),21,P["teal"],True,align="center")
arrow(221,185,379,305,P["teal"]);arrow(221,305,379,185,P["accent"])
rect(258,228,94,49,"#f0dbd5",P["warn"],4);t(305,248,"not in",17,P["warn"],True,align="center");t(305,269,"RAM",17,P["warn"],True,align="center");arrow(221,245,257,245,P["warn"])
arrow(306,278,305,350,P["warn"])
rect(216,350,178,54,"#e8e1cd",P["accent"],5);t(305,383,"OS page-fault handler",19,P["accent"],True,align="center")
t(63,445,"Map a page to RAM, or reject invalid access.",23,P["ink"],True)
t(64,479,"File storage is a separate OS abstraction.",21,P["teal"],True)
finish(key,509,"Hardware translates virtual addresses via page tables (often cached by the TLB). A valid absent page triggers the OS to allocate or load it, then retry. Invalid or forbidden access may terminate a process.","Interview: what is a page fault?","I explain that a virtual page is not currently mapped with the required access. The OS handles the exception; it may bring a page into RAM, perform copy-on-write or reject invalid access. **Not every fault is disk I/O.**","A process reads a swapped-out valid page: the OS may retrieve it from storage. Another reads a forbidden address: that is a protection error, not a normal cache miss.",[("OSTEP virtual memory","paging and TLB","https://pages.cs.wisc.edu/~remzi/OSTEP/"),("Linux mmap","memory mappings","https://man7.org/linux/man-pages/man2/mmap.2.html")])
# network lifecycle
key="08-01-journey"
begin(key,"NETWORKS + WEB + SECURITY","What happens when you open a URL?","Browser wants https://store.example/orders",net)
# browser and server, DNS cloud
rect(63,158,144,177,"#fffaf5",P["accent"],7);l(63,183,207,183,P["accent"],.8);t(78,177,"Browser",17,P["accent"],True);t(74,214,"store.example",17,P["ink"]);t(74,242,"/orders",20,P["teal"],True)
rect(402,158,132,177,"#fffaf5",P["accent"],7);t(468,184,"Server",22,P["accent"],True,align="center")
for y in (215,250,285):
 rect(422,y,93,23,"#e3e5f0",P["accent"],3);dot(500,y+11,3,P["teal"],P["teal"])
rect(242,134,128,40,"#e7e3ef",P["accent"],9);t(306,151,"DNS resolver",17,P["accent"],True,align="center");t(306,165,"returns address",13,P["soft"],align="center")
arrow(207,192,242,157,P["accent"])
for i,(label,col) in enumerate([("TCP connect",P["teal"]),("TLS handshake",P["teal"]),("HTTP GET",P["accent"]),("200 + JSON",P["teal"])]):
 yy=213+i*34
 if i==3:arrow(400,yy,210,yy,col)
 else:arrow(209,yy,399,yy,col)
 t(304,yy-7,label,15,col,True,align="center")
t(65,380,"Name -> address -> secure channel -> message",24,P["teal"],True)
t(59,423,"Failure location changes the fix.",25,P["ink"],True)
t(59,466,"DNS failure ≠ TLS failure ≠ HTTP 500",23,P["warn"],True)
finish(key,510,"DNS resolves names, TCP provides a reliable byte stream, TLS authenticates the server and protects traffic, and HTTP exchanges application messages. This is a simplified HTTPS-over-TCP path; HTTP/3 uses QUIC.","Interview: walk me through opening a website","I parse the URL, resolve the host if needed, establish or reuse a connection, authenticate and encrypt it, then send the HTTP request. I inspect **which layer failed**, because DNS and server errors need different fixes.","A trusted certificate can't resolve a missing DNS record. A 500 proves an HTTP response arrived; it is not a DNS error. Reused/cached connections skip some initial steps.",[("MDN HTTP overview","protocol layers","https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview"),("HTTP session","request and response","https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Session")])
# packets data, latency bandwidth
key="08-02-transport"
begin(key,"NETWORKS + WEB + SECURITY","Why can a big download still feel slow?","Link capacity and response delay are different.",net)
t(57,145,"Illustrative 10 MB file, 5 MB/s link",22,P["accent"],True)
# Pipe shows data blocks
rect(59,188,472,76,"#e8e7f0",P["accent"],9)
for i in range(10):
 x=72+i*45
 rect(x,205,35,41,"#cbdedc",P["teal"],3);t(x+17,232,str(i+1),19,P["teal"],True,align="center")
t(59,290,"10 MB / 5 MB per second = 2 s",26,P["teal"],True)
t(57,337,"Then include initial wait and server time",24,P["ink"],True)
# timeline
for x,w,label,col,fill in [(60,100,"Setup",P["warn"],"#f2dbe0"),(164,107,"Server",P["accent"],"#e5dff0"),(275,253,"Transfer",P["teal"],"#d8e8e2")]:
 rect(x,367,w,56,fill,col,4);t(x+w/2,400,label,22,col,True,align="center")
t(61,448,"0.2 s + 0.3 s + 2 s = 2.5 s",26,P["teal"],True)
t(60,479,"Simplified sequential estimate (no overlap).",19,P["soft"])
finish(key,510,"Bandwidth measures data per unit time. Latency measures delay before or during an operation. Packets can be lost; TCP retransmits to deliver ordered bytes, whereas UDP itself does not guarantee delivery.","Interview: latency vs throughput?","Latency is how long one operation takes; throughput is how much work or data completes per second. I measure both and separate setup, server and transfer time. I avoid assuming higher throughput fixes every slow request.","If bandwidth doubles to 10 MB/s, transfer estimate is 1 s. With the same 0.5 s setup/server, the simplified total is 1.5 s.",[("TCP RFC 9293","reliable byte stream","https://www.rfc-editor.org/rfc/rfc9293"),("UDP RFC 768","datagram transport","https://www.rfc-editor.org/rfc/rfc768")])
# Session auth illustration
key="08-03-session"
begin(key,"NETWORKS + WEB + SECURITY","Does login mean access to every file?","A user can sign in and still lack permission.",net)
t(59,146,"Identity check",23,P["accent"],True)
dot(103,188,24,"#dce6ee",P["accent"]);t(103,195,"A",24,P["accent"],True,align="center")
arrow(130,188,224,188,P["teal"])
rect(229,161,161,61,"#dbe9e3",P["teal"],5);t(309,186,"Session sid-7",22,P["teal"],True,align="center");t(309,210,"user A signed in",17,P["ink"],align="center")
arrow(392,188,529,188,P["accent"])
t(474,174,"cookie",16,P["accent"],True)
t(59,279,"Authorization check: on each resource",24,P["accent"],True)
# visual two file folders
for x,label,col,fill,result in [(79,"A's invoice",P["teal"],"#dce9df","ALLOW"),(340,"B's invoice",P["warn"],"#f1dde3","DENY")]:
 poly([(x,310),(x+66,310),(x+81,325),(x+172,325),(x+172,399),(x,399)],fill,col,1.1)
 t(x+86,350,label,21,col,True,align="center");t(x+86,381,result,25,col,True,align="center")
t(58,455,"Authenticated ≠ authorized",30,P["warn"],True)
finish(key,509,"Authentication establishes identity. Authorization checks whether that identity may access this resource. Cookies can carry a session identifier; the server must validate it and enforce permissions each time.","Interview: how do you secure a user-specific API?","I authenticate the request, then authorize the specific resource on the server. I protect session cookies with suitable **Secure, HttpOnly and SameSite** settings, manage expiry and rotation, and test cross-user access.","A asks for B's invoice with a valid session. Deny on the server (typically 403 or deliberately 404). Never trust a client-provided user ID alone.",[("MDN HTTP cookies","session handling","https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies"),("OWASP authentication","identity checks","https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html")])
# debug browser request trace
key="08-04-debug"
begin(key,"NETWORKS + WEB + SECURITY","A website fails. Where do you look?","Use the evidence, not random changes.",net)
t(57,144,"Browser request trace",22,P["accent"],True)
rect(67,161,460,215,"#fffdf9","#8e83aa",5)
for i,(label,status,col) in enumerate([("DNS","resolved",P["teal"]),("TCP / TLS","connected",P["teal"]),("GET /orders","503 unavailable",P["warn"]),("Retry","depends on request",P["accent"])]):
 y=187+i*48;l(77,y+19,517,y+19,"#ddd7e7",.8)
 t(84,y,label,20,P["accent"],True);t(286,y,status,21,col,True)
t(58,413,"503 = application/service unavailable",25,P["warn"],True)
t(60,451,"Look at server health, logs and dependency errors.",22,P["ink"],True)
finish(key,503,"Use browser DevTools Network to inspect method, status, timing and response. A 503 means the request reached an HTTP-speaking component; 401 indicates authentication is needed, 403 denial, 404 not found.","Interview: what do you do when an API fails?","I reproduce the failure, inspect the actual request and response, find the responsible layer, and correlate server logs by request ID. I use bounded retries only when safe, particularly after a write or uncertain outcome.","A POST times out after a payment: don't blindly retry. Check the outcome or reuse a supported operation key. A 400 usually requires fixing the request, not retrying unchanged.",[("MDN HTTP status","response semantics","https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status"),("MDN HTTP guides","debug request layers","https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides")])
# File descriptors and persistence
key="07-05-files"
begin(key,"COMPUTER ARCHITECTURE + OS","What happens when you save a file?","Your application asks the OS to store bytes.",arch)
t(59,146,"File path identifies a name",24,P["accent"],True)
poly([(65,168),(206,168),(235,195),(235,253),(65,253)],"#fffdf5",P["accent"]);l(206,168,206,195,P["accent"],1);l(206,195,235,195,P["accent"],1)
t(78,197,"report.txt",24,P["accent"],True);t(78,233,'open("report.txt")',17,P["ink"])
arrow(237,218,333,218,P["teal"])
rect(337,165,193,91,"#dce9df",P["teal"]);t(434,192,"OS handle",23,P["teal"],True,align="center");t(434,223,"file descriptor 3",19,P["ink"],align="center")
t(59,302,"write() may first update the page cache",23,P["accent"],True)
rect(69,322,192,73,"#e1e9d7",P["teal"]);t(165,350,"RAM page cache",21,P["teal"],True,align="center");t(165,381,"dirty data",18,P["ink"],align="center")
arrow(263,360,334,360,P["teal"])
rect(339,322,192,73,"#ebe1ca",P["accent"]);t(435,350,"Storage",23,P["accent"],True,align="center");t(435,381,"persistent bytes",18,P["ink"],align="center")
t(59,437,"Close a file ≠ always guarantee power-loss safety.",22,P["warn"],True)
t(59,475,"For durability, use appropriate sync guarantees.",21,P["teal"],True)
finish(key,511,"A file system maps names to stored objects. Open returns a handle; subsequent reads and writes use it. Data may remain buffered, so a successful write is not proof of durability.","Interview: what is a file descriptor?","It's an OS-managed handle that represents an open file or stream. I use context managers to close resources and distinguish a buffered write, flush and durable sync. For crash-sensitive files I use an appropriate atomic update pattern.","Use Python with open('sample.txt','w') on fictional text. A context manager closes even after an exception, but does not promise durable fsync.",[("Python file I/O","open and close","https://docs.python.org/3/tutorial/inputoutput.html"),("Linux fsync","persistence guarantees","https://man7.org/linux/man-pages/man2/fsync.2.html")])
