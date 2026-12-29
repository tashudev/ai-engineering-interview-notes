# Computer architecture and OS

Start here: say the concept in your own words, draw the worked scenario, answer aloud, then try a small independent exercise. These are fictional teaching examples, not actual company interview questions.

## Start from zero: mental vocabulary
- **Bit / byte / encoding:** a bit is 0 or 1; eight bits make a byte. An encoding is the agreed interpretation of those bits. A machine word has a hardware-defined size.
- **CPU (Central Processing Unit):** runs machine instructions. Registers store immediate operands; caches keep selected nearby data; Random Access Memory (RAM) holds active programs, while Solid State Drive (SSD) storage persists.
- **Operating system (OS):** manages hardware resources and exposes abstractions for execution, memory, files and I/O (input/output). A process owns an address space; threads share resources within it. A scheduler selects runnable work.
- **Virtual memory:** virtual addresses map to physical memory with access permissions. A page is a fixed-sized region; a Translation Lookaside Buffer (TLB) caches recent translations. Page faults can be valid or invalid, and do not always involve disk.
- **File system:** maps paths and names to file data and metadata. File handles allow reads/writes; permissions limit access. Buffered data and durable data are different.
**Learn in this order:** representation -> CPU/memory -> scheduling -> paging -> files. Try a toy script; measure actual runtime rather than treat diagrams as hardware measurements.

<!-- study-experiments:start -->

## Illustrated study experiments

### How can 8 switches represent data?

A bit stores one of two values: 0 or 1.

[Read the related chapter in the 2027 expanded notebook](../notebooks/07-computer-architecture-os.pdf#page=4)

**Meaning:** Bits are patterns, and a data format tells us their meaning. An unsigned byte holds 0 through 255. ASCII A is 65; UTF-8 may use several bytes for a character. A KiB is 1,024 bytes.

**Interview question:** what is data representation?

**Practice answer:** I distinguish storage bits from interpretation. An integer, character and pixel may share a bit pattern, but their encoding tells software what it means. I consider range, byte order and format when reading bytes.

**Try it:** Convert binary 00001101: 8 + 4 + 1 = 13. Try bin(13) and len('A'.encode('utf-8')) in Python.

**Deep dive:**
- [Python built-in types](https://docs.python.org/3.11/library/stdtypes.html) — integers and bytes.
- [Unicode FAQ](https://www.unicode.org/faq/utf_bom.html) — character encodings.

### Where does the CPU find instructions?

Imagine cooking: what you need now must be within reach.

[Read the related chapter in the 2027 expanded notebook](../notebooks/07-computer-architecture-os.pdf#page=10)

**Meaning:** A CPU runs machine instructions using registers; caches reduce access to slower RAM. Main memory holds active code/data; storage keeps files across power loss. Actual latency varies by hardware.

**Interview question:** RAM vs cache vs storage?

**Practice answer:** Registers and caches are small and close to the CPU. RAM holds the current working set; an SSD stores files persistently. I care about **locality** because repeated or adjacent data access can reduce memory stalls.

**Try it:** Why is contiguous array iteration often faster than pointer chasing? Cache locality may help; compare a workload and measure rather than assume.

**Deep dive:**
- [OSTEP introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/intro.pdf) — CPU and memory.
- [OSTEP paging](https://pages.cs.wisc.edu/~remzi/OSTEP/) — memory abstraction.

### How do three apps share one CPU?

The OS keeps tasks moving by scheduling runnable work.

[Read the related chapter in the 2027 expanded notebook](../notebooks/07-computer-architecture-os.pdf#page=25)

**Meaning:** A process has an isolated address space and resources. Threads share that process's memory but have their own execution state. The scheduler selects runnable threads; blocked I/O can let another run.

**Interview question:** processes vs threads?

**Practice answer:** Processes provide isolation; threads share memory, so communication can be cheaper but races need care. On one core tasks are **interleaved**; multiple cores can execute in parallel. I choose based on CPU work, I/O and isolation.

**Try it:** If A waits for disk, the scheduler can run B. With two cores, two runnable threads can execute simultaneously (subject to runtime constraints).

**Deep dive:**
- [OSTEP processes](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-intro.pdf) — time sharing.
- [Python threading](https://docs.python.org/3/library/threading.html) — threads and runtime.

### What if a process needs a page?

Virtual memory gives each process its own address space.

[Read the related chapter in the 2027 expanded notebook](../notebooks/07-computer-architecture-os.pdf#page=37)

**Meaning:** Hardware translates virtual addresses via page tables (often cached by the TLB). A valid absent page triggers the OS to allocate or load it, then retry. Invalid or forbidden access may terminate a process.

**Interview question:** what is a page fault?

**Practice answer:** I explain that a virtual page is not currently mapped with the required access. The OS handles the exception; it may bring a page into RAM, perform copy-on-write or reject invalid access. **Not every fault is disk I/O.**

**Try it:** A process reads a swapped-out valid page: the OS may retrieve it from storage. Another reads a forbidden address: that is a protection error, not a normal cache miss.

**Deep dive:**
- [OSTEP virtual memory](https://pages.cs.wisc.edu/~remzi/OSTEP/) — paging and TLB.
- [Linux mmap](https://man7.org/linux/man-pages/man2/mmap.2.html) — memory mappings.

### What happens when you save a file?

Your application asks the OS to store bytes.

[Read the related chapter in the 2027 expanded notebook](../notebooks/07-computer-architecture-os.pdf#page=43)

**Meaning:** A file system maps names to stored objects. Open returns a handle; subsequent reads and writes use it. Data may remain buffered, so a successful write is not proof of durability.

**Interview question:** what is a file descriptor?

**Practice answer:** It's an OS-managed handle that represents an open file or stream. I use context managers to close resources and distinguish a buffered write, flush and durable sync. For crash-sensitive files I use an appropriate atomic update pattern.

**Try it:** Use Python with open('sample.txt','w') on fictional text. A context manager closes even after an exception, but does not promise durable fsync.

**Deep dive:**
- [Python file I/O](https://docs.python.org/3/tutorial/inputoutput.html) — open and close.
- [Linux fsync](https://man7.org/linux/man-pages/man2/fsync.2.html) — persistence guarantees.
