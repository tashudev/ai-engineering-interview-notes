# Networks, web and security

Start here: say the concept in your own words, draw the worked scenario, answer aloud, then try a small independent exercise. These are fictional teaching examples, not actual company interview questions.

## Start from zero: mental vocabulary
- **DNS (Domain Name System):** resolves names to records such as IP addresses. An IP (Internet Protocol) address identifies a network interface/addressable endpoint; a port distinguishes services on a host.
- **TCP (Transmission Control Protocol):** a reliable ordered byte stream. UDP (User Datagram Protocol) supplies datagrams without TCP's reliability guarantees. QUIC provides secure transport over UDP and underpins HTTP/3.
- **TLS (Transport Layer Security):** authenticates endpoints (normally the server), encrypts and protects integrity. HTTP (Hypertext Transfer Protocol) is the application request-response language; HTTPS is HTTP protected by TLS.
- **Request / response:** method, path, headers and optional body go to a server; status, headers and body return. Distinguish latency (delay) from throughput (work/time).
- **Authentication vs authorization:** verify identity, then verify permission. A session is state associated with an authenticated client; cookies may carry identifiers. CSRF (Cross-Site Request Forgery) abuses automatic credentials, and XSS (Cross-Site Scripting) injects script into a trusted page. Treat untrusted values carefully and enforce server-side checks.
**Learn in this order:** network journey -> delay -> sessions/permissions -> observe an HTTP failure. Use a local or authorized practice service only.

<!-- study-experiments:start -->

## Illustrated study experiments

### What happens when you open a URL?

Browser wants https://store.example/orders

[Read the related chapter in the 2027 expanded notebook](../notebooks/08-networks-web-security.pdf#page=2)

**Meaning:** DNS resolves names, TCP provides a reliable byte stream, TLS authenticates the server and protects traffic, and HTTP exchanges application messages. This is a simplified HTTPS-over-TCP path; HTTP/3 uses QUIC.

**Interview question:** walk me through opening a website

**Practice answer:** I parse the URL, resolve the host if needed, establish or reuse a connection, authenticate and encrypt it, then send the HTTP request. I inspect **which layer failed**, because DNS and server errors need different fixes.

**Try it:** A trusted certificate can't resolve a missing DNS record. A 500 proves an HTTP response arrived; it is not a DNS error. Reused/cached connections skip some initial steps.

**Deep dive:**
- [MDN HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview) — protocol layers.
- [HTTP session](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Session) — request and response.

### Why can a big download still feel slow?

Link capacity and response delay are different.

[Read the related chapter in the 2027 expanded notebook](../notebooks/08-networks-web-security.pdf#page=9)

**Meaning:** Bandwidth measures data per unit time. Latency measures delay before or during an operation. Packets can be lost; TCP retransmits to deliver ordered bytes, whereas UDP itself does not guarantee delivery.

**Interview question:** latency vs throughput?

**Practice answer:** Latency is how long one operation takes; throughput is how much work or data completes per second. I measure both and separate setup, server and transfer time. I avoid assuming higher throughput fixes every slow request.

**Try it:** If bandwidth doubles to 10 MB/s, transfer estimate is 1 s. With the same 0.5 s setup/server, the simplified total is 1.5 s.

**Deep dive:**
- [TCP RFC 9293](https://www.rfc-editor.org/rfc/rfc9293) — reliable byte stream.
- [UDP RFC 768](https://www.rfc-editor.org/rfc/rfc768) — datagram transport.

### Does login mean access to every file?

A user can sign in and still lack permission.

[Read the related chapter in the 2027 expanded notebook](../notebooks/08-networks-web-security.pdf#page=37)

**Meaning:** Authentication establishes identity. Authorization checks whether that identity may access this resource. Cookies can carry a session identifier; the server must validate it and enforce permissions each time.

**Interview question:** how do you secure a user-specific API?

**Practice answer:** I authenticate the request, then authorize the specific resource on the server. I protect session cookies with suitable **Secure, HttpOnly and SameSite** settings, manage expiry and rotation, and test cross-user access.

**Try it:** A asks for B's invoice with a valid session. Deny on the server (typically 403 or deliberately 404). Never trust a client-provided user ID alone.

**Deep dive:**
- [MDN HTTP cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies) — session handling.
- [OWASP authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) — identity checks.

### A website fails. Where do you look?

Use the evidence, not random changes.

[Read the related chapter in the 2027 expanded notebook](../notebooks/08-networks-web-security.pdf#page=52)

**Meaning:** Use browser DevTools Network to inspect method, status, timing and response. A 503 means the request reached an HTTP-speaking component; 401 indicates authentication is needed, 403 denial, 404 not found.

**Interview question:** what do you do when an API fails?

**Practice answer:** I reproduce the failure, inspect the actual request and response, find the responsible layer, and correlate server logs by request ID. I use bounded retries only when safe, particularly after a write or uncertain outcome.

**Try it:** A POST times out after a payment: don't blindly retry. Check the outcome or reuse a supported operation key. A 400 usually requires fixing the request, not retrying unchanged.

**Deep dive:**
- [MDN HTTP status](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status) — response semantics.
- [MDN HTTP guides](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides) — debug request layers.
