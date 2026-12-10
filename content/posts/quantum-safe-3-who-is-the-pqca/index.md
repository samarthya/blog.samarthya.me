---
title: "Who's already working on it?"
date: 2026-12-05T13:40:00-05:00
lastmod: 2026-12-09T20:05:00-05:00
description: "The Post-Quantum Cryptography Alliance is a Linux Foundation group that ships open-source PQC code: Open Quantum Safe, PQ Code Package and CBOMkit. Its advice in December 2026 fits in four steps: inventory, abstract, go hybrid, test the alternatives."
categories: ["technical"]
tags: ["security", "learning", "ssdlc", "pqc"]
series: ["Getting ready for quantum computers"]
series_order: 3
featureimage: "feature.png"
draft: false
---

{{< lead >}}
The new locks I ran in the last post didn't appear by themselves. Somebody wrote that code, tested it, proved parts of
it correct, and built the tools that tell you where the old locks are hiding. When I went looking for who, a lot of
roads led to one place: the PQCA.
{{< /lead >}}

![The PQCA under the Linux Foundation, founded 6 February 2024, with four projects: Open Quantum Safe (liboqs, try every candidate algorithm), PQ Code Package (formally verified ML-KEM and ML-DSA), CBOMkit (find the crypto you use, donated by IBM) and Longfellow (zero-knowledge proofs for identity). Below, the PQCA's four recommendations as steps: 1 inventory, 2 abstract behind interfaces, 3 use hybrids, 4 test alternatives now.](overview.svg "Four projects, four recommendations")

[Part 1]({{< relref "/posts/quantum-safe-1-why-i-started-worrying" >}}) covered what breaks and what replaces
it, and [part 2]({{< relref "/posts/quantum-safe-2-holding-the-new-locks" >}}) ran the replacements. Standards bodies
decide which algorithms to use; this part is about who builds them in the open, and what they tell the rest of us to
do.

## What the PQCA is

The Linux Foundation
[announced the alliance](https://www.linuxfoundation.org/press/announcing-the-post-quantum-cryptography-alliance-pqca)
on 6 February 2024. The founding members were AWS, Cisco, Google, IBM, IntellectEU, Keyfactor, Kudelski IoT, NVIDIA,
QuSecure, SandboxAQ and the University of Waterloo.

Its stated aim is to produce "high-assurance software implementations of standardized algorithms" and to support the
development of new ones with "software for evaluation and prototyping"
([pqca.org](https://pqca.org/)). In plain terms: it doesn't write the standards (that's NIST, the IETF and ISO), it
writes and maintains the code.

Projects are on a "production track" or an "experimental track", overseen by a Technical Advisory Council
([projects page](https://pqca.org/projects/)).

## The four projects

| Project | What it is | When I would use it |
|---|---|---|
| [Open Quantum Safe](https://pqca.org/projects/open-quantum-safe/) | `liboqs`, a C library of quantum-resistant algorithms, plus prototype integrations such as OpenSSL. Started at the University of Waterloo in 2014 | To try an algorithm on my own protocol or device and measure the cost |
| [PQ Code Package](https://pqca.org/projects/pq-code-package/) | High-assurance implementations of standards-track algorithms; the PQCA calls its ML-KEM and ML-DSA "the most widely used formally verified implementations" | When I need the standard algorithms in production code |
| [CBOMkit](https://pqca.org/projects/cbomkit/) | Tools that create and analyse CBOMs: find the crypto, list it, check it against a policy | To find out what I have before changing anything |
| [Longfellow](https://pqca.org/projects/longfellow/) | A zero-knowledge proof library for identity standards (ISO mDOC, JWT, W3C Verifiable Credentials) | Not part of my migration; listed for completeness |

CBOMkit came from IBM Research. IBM open-sourced it in 2024 and
[donated it to the PQCA](https://research.ibm.com/blog/cryptographic-cbom-linux-foundation) in 2025. It now lives
under its own GitHub organisation, [github.com/cbomkit](https://github.com/cbomkit). The next posts in this series
put it to work.

## What the PQCA recommends

The clearest statement I found is the PQCA's
[2 December 2026 post](https://pqca.org/blog/2026/ring-lwe-is-solvable-in-quantum-quasipolynomial-time-and-more-the-pqca-perspective/),
written in response to new lattice research (what a lattice is:
[What Shor breaks, what lattices keep]({{< relref "/posts/what-shor-breaks-what-lattices-keep" >}})). It asks one question: "if the math under your cryptography changes, can
your systems change with it?" Its answer is "Most can't, because the algorithms are hard-coded into business logic and
nobody knows exactly where." Then it lists what to do. I have kept their order.

### 1. Start with an inventory

"Start with an inventory of what you run: algorithms, key sizes, libraries, protocols." The post points to CBOMkit
for this. Every other step depends on it: you can't swap what you can't find.

### 2. Put cryptography behind interfaces

"Put cryptography behind abstracted interfaces so a swap is configuration, not a rewrite." In code that means one
`signer` or `kem` module the rest of the program calls, with the algorithm chosen by name from configuration, instead
of `rsa.generate_private_key(...)` scattered through business logic.

### 3. Use hybrids where you can

"Use hybrids where you can if you are worried about a primitive failing." A hybrid key exchange combines, for example,
X25519 with ML-KEM-768: an attacker has to break both. That's the X25519MLKEM768 from part 2, already switched on in
Go and OpenSSL. NIST's
[IR 8547](https://doi.org/10.6028/NIST.IR.8547) agrees these are a useful hedge but warns they "add complexity" and are
"typically expected to be temporary measures".

### 4. Test the alternatives before you need them

The post lists algorithms in Open Quantum Safe that do *not* rely on structured lattices, so a weakness there wouldn't
take them down too:

| Family | Examples in OQS | Note from the PQCA |
|---|---|---|
| Unstructured lattice | FrodoKEM | Larger and slower; "a conservative choice for lattices" |
| Code-based KEMs | HQC, Classic McEliece, BIKE | HQC was selected by NIST |
| Hash-based signatures | SLH-DSA, LMS, XMSS | LMS and XMSS are stateful |
| Other signature candidates | UOV, MAYO, SNOVA, CROSS | From NIST's additional-signature process |

Two warnings in the same post I want to remember. Falcon (FN-DSA) is also a structured lattice, "so it doesn't count
as diversification". And "some of these algorithm implementations in OQS have been reviewed much more closely than
others", so test with them, don't ship them blindly. Keys, ciphertexts and signatures get bigger; the point is to
"find out now, on your own protocols and devices, what switching would cost".

## How it lines up with official guidance

The PQCA's list matches what governments ask for, which reassured me that it isn't a vendor pitch:

| PQCA step | Same idea in official guidance |
|---|---|
| Inventory | [OMB M-26-15](https://www.whitehouse.gov/wp-content/uploads/2026/06/M-26-15-Execution-of-the-Migration-to-Post-Quantum-Cryptography.pdf): a "dynamic, continuously updated inventory" feeding "a central Cryptographic Bill of Materials (CBOM)" |
| Abstraction | IR 8547 calls for "long-term cryptographic agility"; M-26-15 has a whole section on it ("Ensure all systems are cryptographically agile") and uses OpenSSL 3's provider architecture as an example |
| Hybrids | IR 8547 section 3.2: hybrid key establishment and dual signatures, with their trade-offs |
| Test alternatives | NIST picked SLH-DSA and HQC as backups based on different maths |

## What I take from it

The PQCA's advice is not "switch to ML-KEM tomorrow". It is "be able to switch, more than once". For me that turns
into a short order of work, which the rest of this series follows:
find the crypto (CBOM), understand what the finding means, then fix the code so the next change is cheap.

## Keywords

| Keyword | Meaning here |
|---|---|
| **PQCA** | Post-Quantum Cryptography Alliance, a Linux Foundation project for open-source PQC software |
| **OQS / liboqs** | Open Quantum Safe, and its C library of quantum-resistant algorithms for testing and prototyping |
| **PQ Code Package (PQCP)** | High-assurance, formally verified implementations of the standard algorithms |
| **CBOM** | Cryptography Bill of Materials: a machine-readable list of the cryptography a piece of software uses |
| **CBOMkit** | PQCA's toolset that generates, views and checks CBOMs |
| **Formal verification** | Mathematical proof that code does what its specification says, beyond what tests can show |
| **Crypto agility** | Being able to swap an algorithm by configuration instead of a rewrite |
| **Hybrid** | A classical and a post-quantum algorithm used together; safe if either holds |
| **Structured / unstructured lattice** | The maths under ML-KEM and ML-DSA (structured, "module" lattices) versus plain LWE (unstructured), used by FrodoKEM |

<!-- series-next -->
**Next in this series:** [Where is my crypto?]({{< relref "/posts/quantum-safe-4-where-is-my-crypto" >}})
<!-- /series-next -->

## Takeaways

- The PQCA is a Linux Foundation alliance (since February 2024) that writes open-source PQC code; it doesn't write the
  standards.
- Its projects map to the migration: CBOMkit to find crypto, PQ Code Package to ship the standards, Open Quantum Safe
  to try alternatives.
- Its recommendation, in order: inventory, abstract behind interfaces, use hybrids, test alternatives now.
- Diversify across different maths: Falcon is lattice-based too, so it doesn't count.
- The same advice appears in NIST IR 8547 and OMB M-26-15, so it is safe to plan around.

## References

- [Ring-LWE is solvable in quantum quasipolynomial time, and more: the PQCA perspective](https://pqca.org/blog/2026/ring-lwe-is-solvable-in-quantum-quasipolynomial-time-and-more-the-pqca-perspective/): PQCA, 2 December 2026; the four recommendations, the list of alternatives and the warnings
- [Post-Quantum Cryptography Alliance launches](https://www.linuxfoundation.org/press/announcing-the-post-quantum-cryptography-alliance-pqca): Linux Foundation, 6 February 2024; launch date, founding members, launch projects
- [PQCA home page](https://pqca.org/) and [projects](https://pqca.org/projects/): PQCA; mission, project tracks and the four projects
- [Open Quantum Safe](https://pqca.org/projects/open-quantum-safe/), [PQ Code Package](https://pqca.org/projects/pq-code-package/), [CBOMkit](https://pqca.org/projects/cbomkit/), [Longfellow](https://pqca.org/projects/longfellow/): PQCA project pages
- [IBM is donating its CBOM toolset to the Linux Foundation](https://research.ibm.com/blog/cryptographic-cbom-linux-foundation): IBM Research, 23 June 2025; CBOMkit's origin
- [NIST IR 8547](https://doi.org/10.6028/NIST.IR.8547): NIST, October 2026; hybrid techniques and their trade-offs
- [OMB M-26-15](https://www.whitehouse.gov/wp-content/uploads/2026/06/M-26-15-Execution-of-the-Migration-to-Post-Quantum-Cryptography.pdf): US Office of Management and Budget, June 2026; automated inventory and the central CBOM
