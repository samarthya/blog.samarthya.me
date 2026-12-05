---
title: "The padlock's new rulebook"
date: 2026-12-05T00:27:00-05:00
lastmod: 2026-12-05T11:15:00-05:00
description: "In July 2026 the standard behind every HTTPS connection was rewritten as RFC 9846, and the version number didn't change. What an RFC is, what the new edition changes in plain words, and why a 'minor update' still matters."
categories: ["technical"]
tags: ["security", "learning", "tls"]
featureimage: "feature.png"
draft: false
---

{{< lead >}}
The padlock in your browser follows a rulebook. In July 2026 that rulebook got a new edition. Almost nobody noticed,
and that was the point.
{{< /lead >}}

![A rulebook labelled TLS 1.3, first edition RFC 8446 from 2018 and second edition RFC 9846 from July 2026, with the version number unchanged. Four changes around it: old versions shut out (TLS 1.0 and 1.1), fresh keys (no reuse, update before they wear out), tidier rules (clearer errors, fixed limits), and room for new locks (wording that fits KEM-based key exchange).](overview.svg "Same version, new edition")

## What's an RFC?

The internet runs on agreements. When my machine talks to a website, both sides follow the same written rules, or the
conversation falls apart. Those rules are published as numbered documents called **RFCs**. You don't edit an old one in
place: a new RFC with a new number is published, and the old page gets a banner saying "This RFC is now obsolete".
That's exactly what happened to TLS 1.3 this year.

The rules for the padlock are **TLS**, Transport Layer Security. I took one TLS connection apart, line by line, in
[an earlier post]({{< relref "/posts/quantum-safe-0-locks-i-use-every-day" >}}). The current version, TLS 1.3, was
first written down in 2018 as RFC 8446.

## A new edition, same version

[RFC 9846](https://www.rfc-editor.org/rfc/rfc9846) was published in July 2026. It opens with the same promise as
before: TLS is "designed to prevent eavesdropping, tampering, and message forgery". Then it describes itself as "a
minor update to TLS 1.3 that retains the same version number and is backward compatible".

Think of a cookbook's second edition. The dishes are the same, and the old copies still work in the kitchen. But the
new edition fixes the typos, removes two recipes that turned out to be unsafe, adds warnings learned the hard way,
and leaves room for a new ingredient. Your browser and the websites you visit keep saying "TLS 1.3" to each other;
nothing breaks.

## What changed, in plain words

RFC 9846 lists its changes. Grouped by what they mean for the rest of us, there are four.

**1. The old versions are shut out.** It forbids negotiating TLS 1.0 and 1.1, versions published in
[January 1999](https://www.rfc-editor.org/rfc/rfc2246) and [April 2006](https://www.rfc-editor.org/rfc/rfc4346) that
were already deprecated. It's like a building finally removing the old locks from the back doors, not just the front.

**2. Keys stay fresh.** Each connection must use a fresh key share, never one reused from another connection. And a
long-running connection must change its keys before they've been used too much: what used to be a recommendation is
now a "MUST", with a limit on how often it can happen.

**3. The rules got tidier.** Several size limits that had been calculated wrong are corrected, a general-purpose
error message is added, the rules for closing a connection politely are clarified, and the privacy guidance is
stronger. Even the vocabulary changed: secrets once called "master" secrets now get the name "main". None of this is
visible to a user, but unclear rules are where bugs come from.

**4. There's room for new locks.** The text now uses "more generic wording for asymmetric key exchange", to fit
"KEM-based key exchange". That small phrase matters to me. The new post-quantum key exchange, ML-KEM, is a KEM (a
key-encapsulation mechanism). The rulebook was rewritten so the new lock fits in the old door.

## Why a "minor update" matters

Nothing here asks you to switch anything on. Most of the work falls on the people who write TLS libraries, browsers
and servers. Still, three things stood out to me:

- **The standard you cite has changed.** If a security policy, an audit or a design document says "TLS 1.3 as defined
  in RFC 8446", the current reference is RFC 9846.
- **It's a checklist for anything you run.** Does that old internal service still accept TLS 1.0 or 1.1? The new
  edition doesn't just discourage it, it forbids it.
- **Standards move quietly.** Big changes, like the move to post-quantum cryptography, don't arrive as a dramatic new
  version. They arrive as careful wording in an edition most people never read.

## Keywords

| Keyword | Meaning here |
|---|---|
| **RFC** | A numbered, published internet document; improved by publishing a new number that obsoletes the old |
| **TLS** | Transport Layer Security, the rules behind HTTPS and the browser padlock |
| **TLS 1.3** | The current version; first RFC 8446 (2018), now RFC 9846 (2026) |
| **Key share** | Each side's contribution to agreeing a secret key at the start of a connection |
| **Key update** | Changing the keys during a long connection, before they are used too much |
| **KEM** | Key-encapsulation mechanism, the style of key exchange used by post-quantum ML-KEM |

## Takeaways

- RFC 9846 (July 2026) is the new edition of TLS 1.3; it replaces RFC 8446 and keeps the version number.
- It forbids TLS 1.0 and 1.1, insists on fresh keys, and tidies up the rules.
- Its wording now fits KEM-based key exchange, the door post-quantum ML-KEM walks through.
- Nothing breaks for users; cite the new number, and check what your own services still accept.

## References

- [RFC 9846, The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846): IETF, July 2026; abstract, Standards Track status, what it obsoletes, and the list of changes in section 1.2, "Relationship to RFC 8446"
- [RFC 8446, The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc8446): IETF, 2018; the first edition, marked obsolete by RFC 9846
- [RFC 2246, The TLS Protocol Version 1.0](https://www.rfc-editor.org/rfc/rfc2246): IETF, January 1999; now historic
- [RFC 4346, The TLS Protocol Version 1.1](https://www.rfc-editor.org/rfc/rfc4346): IETF, April 2006; now historic
