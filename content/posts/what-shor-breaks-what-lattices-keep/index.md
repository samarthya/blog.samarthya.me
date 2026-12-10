---
title: "What Shor breaks, what lattices keep"
date: 2026-12-09T20:05:00-05:00
description: "In my quantum posts I wrote that Shor's algorithm breaks RSA and that the new locks are built on lattices, without saying what either means. Here both are in plain words: the hidden rhythm Shor finds, and the noisy grid that has no rhythm to find."
categories: ["technical"]
tags: ["security", "learning", "pqc", "crypto"]
featureimage: "feature.png"
draft: false
---

{{< lead >}}
In my quantum posts I kept writing two things without explaining them: Shor's algorithm breaks RSA, and the new
locks are built on lattices. Both are worth a page of their own, and they turn out to be two halves of one story.
{{< /lead >}}

![Two panels. Left, what Shor breaks: the remainders of 7, 49, 343 and so on divided by 15 repeat as 7, 4, 13, 1, so the rhythm is 4; 7 squared is 49, and the greatest common divisors of 48 and 50 with 15 give the factors 3 and 5. Right, what lattices keep: a grid of points with one point nudged slightly off the grid; finding the grid point it came from is easy in two dimensions and hard in 768, the size used by ML-KEM-768. Below, the rule: a repeating rhythm can be found by a quantum computer, noise in many dimensions has no rhythm to find.](overview.svg "A rhythm to find, and a grid with no rhythm")

## The lock Shor opens

RSA rests on one asymmetry: multiplying two large primes is quick, and getting them back from the product is slow.
The RSA paper says its strength comes from "the difficulty of factoring" a large number, as I quoted in
[Saved today, read tomorrow]({{< relref "/posts/quantum-safe-1-why-i-started-worrying" >}}). The key exchanges and
signatures on elliptic curves (ECDH, X25519, ECDSA) rest on a cousin of that problem, the **discrete logarithm**.

In 1994 Peter Shor showed that a quantum computer could solve both: his paper is
["Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer"](https://arxiv.org/abs/quant-ph/9508027).
The interesting part is *how*, because it isn't "a quantum computer tries every key at once".

## Shor's trick: find the rhythm

Factoring can be turned into a different problem. Scott Aaronson, in his explainer
["Shor, I'll do it"](https://scottaaronson.blog/?p=208), calls it "the reducibility of factoring to another problem,
called period-finding". Here it is with a number small enough to do by hand.

Take the number to factor, 15, and any number that shares no factor with it, say 7. Now keep multiplying by 7 and
write down only the remainder after dividing by 15:

| Power | 7¹ | 7² | 7³ | 7⁴ | 7⁵ | 7⁶ | 7⁷ | 7⁸ |
|---|---|---|---|---|---|---|---|---|
| Remainder after ÷ 15 | 7 | 4 | 13 | **1** | 7 | 4 | 13 | **1** |

The remainders repeat every 4 steps. That length, the **period**, is the whole secret. Half of it is 2, so look at
7² = 49 and its two neighbours, 48 and 50. The largest number that divides both 48 and 15 is 3; for 50 and 15 it's 5.
And 3 × 5 = 15. The rhythm gave away the factors.

For 15 the rhythm is four steps long. For a 2,048-bit RSA number it is so long that walking through it one step at a
time is hopeless. That is one way to see why RSA is safe on ordinary computers.

A quantum computer doesn't walk. Aaronson's picture is a row of clocks, each turning at a different speed, with a
thumbtack under each one that moves an inch in whichever direction its hand points. Feed in a repeating pattern, and
for every clock but one the thumbtack wanders in circles. The clock whose speed matches the pattern's rhythm keeps
pushing its thumbtack the same way, so you can find the rhythm "just by seeing which thumbtack travelled the farthest
from its starting point".

In the quantum version, the possible answers carry amplitudes that can be positive or negative, and ways of reaching a
wrong answer "interfere destructively" and cancel out. "Only for the 'true' period do the contributions ... all point in
the same direction", so a measurement at the end finds the true period "with high probability". That step is the
quantum Fourier transform. The speed-up comes from that cancelling, not from reading out every answer at once.

### How big a computer?

Nobody has one that can do this to a real key yet. The estimates keep falling, though. In 2019 Craig Gidney and
Ekerå estimated that a 2,048-bit RSA key "could be factored in eight hours by a quantum computer with 20
million noisy qubits". In May 2025 Gidney revised it to
["less than a week" with "less than a million noisy qubits"](https://arxiv.org/abs/2505.15917). Twenty times fewer
qubits in six years is why "some day" started to feel like a date.

Shor's algorithm is about factoring and discrete logarithms. AES and SHA-256 rest on neither, and NIST
"does not expect to need to transition away" from them, in its
[transition report, IR 8547](https://doi.org/10.6028/NIST.IR.8547). The quantum threat is to the public-key half.

## The lock Shor can't open: lattices

Cloudflare's beginner's guide puts it in one line:
["A lattice is an infinite grid of points in high-dimensional space."](https://blog.cloudflare.com/lattice-crypto-primer/)
Picture the dots on graph paper, then allow the grid to be slanted and to have hundreds of directions instead of two.
Formally the grid is every whole-number combination of a few starting arrows, its **basis**, and
["the basis for a lattice is not unique"](https://en.wikipedia.org/wiki/Lattice-based_cryptography): the same grid
can be described by short, tidy arrows or by long, skewed ones. With the tidy ones, finding your way around is easy;
with the skewed ones, it isn't.

The problem under ML-KEM is called **Learning With Errors** (LWE). Wikipedia describes it as
["representing secret information as a set of equations with errors"](https://en.wikipedia.org/wiki/Learning_with_errors).
The errors are the whole point. Here is a secret pair, x = 2 and y = 3, hidden in equations:

| Equation | Exact | With a small error |
|---|---|---|
| 3x + 5y | 21 | 22 |
| 4x + y | 11 | 10 |
| 2x + 7y | 25 | 24 |

With the exact column, school algebra gives x and y in two lines. With the error column, no pair fits all three
equations, and the job becomes "which whole-number answer lies closest?". That is a point nudged slightly off the
grid, and the question is which grid point it came from. Cloudflare's guide says the LWE problem "boils down to
distinguishing a set of points that are 'close to' the lattice from a set of points that are 'far away from' the
lattice", and that while this "is easy in two dimensions, it gets harder in higher dimensions".

How high? In ML-KEM-768 the "768" is that size: 256 × 3, "hence the name" in Cloudflare's words.

Oded Regev introduced LWE in 2005, and
["showed that the LWE problem is as hard to solve as several worst-case lattice problems"](https://en.wikipedia.org/wiki/Learning_with_errors);
he received the 2018 Gödel Prize for it. The best-known of those problems, finding the shortest arrow in the grid,
is ["thought to be hard to solve efficiently ... even with a quantum computer"](https://en.wikipedia.org/wiki/Lattice-based_cryptography).
NIST's own summary of [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) says the security of ML-KEM "is related to
the computational difficulty of the Module Learning with Errors problem", and that "at present, ML-KEM is believed to
be secure, even against adversaries who possess a quantum computer."

Note the words: *thought to be*, *believed*. Nobody has found a way to do for a noisy grid what Shor did for a
rhythm. That is a statement about years of trying, not a proof.

### Structured lattices, and the 2026 warning

A plain LWE key would be a huge table of numbers. ML-KEM saves space by using a *structured* lattice: its matrix is
built from polynomials, and ML-KEM-768 "uses a 3-by-3 matrix A, so just 9 polynomials in total", per the Cloudflare
guide. Even so, the new keys are larger than today's; my measured sizes are in
[Holding the new locks in my hand]({{< relref "/posts/quantum-safe-2-holding-the-new-locks" >}}).

That structure is also where researchers push. The PQCA's
[2 December 2026 post](https://pqca.org/blog/2026/ring-lwe-is-solvable-in-quantum-quasipolynomial-time-and-more-the-pqca-perspective/)
covers new results on structured lattices that are "not practical at ML-KEM or ML-DSA parameters", and adds that
"impractical today is not the same as irrelevant". It's why the backup signature, SLH-DSA, rests only on hashes, and
why [the PQCA's advice]({{< relref "/posts/quantum-safe-3-who-is-the-pqca" >}}) is to be able to change algorithms again.

## The two side by side

| | RSA and elliptic curves | ML-KEM and ML-DSA |
|---|---|---|
| The hard problem | Factoring, discrete logarithms | Learning With Errors on a lattice |
| Where the secret hides | In a rhythm that repeats | In small errors on a grid of hundreds of dimensions |
| Ordinary computer | Too slow to walk the rhythm | Too slow to find the nearest grid point |
| Quantum computer | Shor finds the rhythm by interference | No rhythm known to find |
| Status | Deprecated after 2030, disallowed after 2035 (IR 8547) | Standardised in 2024 (FIPS 203, FIPS 204) |

## Keywords

| Keyword | Meaning here |
|---|---|
| **Period** | The length of a repeating pattern; in Shor's method, how many steps before the remainders start again |
| **Period-finding** | Finding that length; factoring can be reduced to it |
| **Interference** | Quantum amplitudes adding up or cancelling, so wrong answers fade and the right one stands out |
| **Quantum Fourier transform** | The step in Shor's algorithm that turns a repeating pattern into its period |
| **Discrete logarithm** | The problem under Diffie-Hellman and elliptic curves; Shor's algorithm solves it too |
| **Lattice** | A grid of points: every whole-number combination of a few basis arrows |
| **Basis** | The starting arrows that describe a lattice; the same lattice has short tidy ones and long skewed ones |
| **LWE** | Learning With Errors: a secret hidden in equations that each carry a small error |
| **Structured lattice** | A lattice built from polynomials (as in ML-KEM), for smaller keys; *module* LWE is this kind |

## Takeaways

- Shor's algorithm turns factoring into finding the length of a repeating pattern, and a quantum computer finds that
  length by letting wrong answers cancel out.
- The 2025 estimate for breaking RSA-2048 is under a million noisy qubits and under a week, down from 20 million in
  2019.
- Lattice locks hide the secret in small errors on a grid of hundreds of dimensions; no rhythm has been found there.
- "Believed secure" is the honest status, which is why being able to switch algorithms matters.

## References

- [Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer](https://arxiv.org/abs/quant-ph/9508027): P. Shor; expanded version of the November 1994 FOCS paper
- [Shor, I'll do it](https://scottaaronson.blog/?p=208): S. Aaronson, Shtetl-Optimized, 24 February 2007; period-finding, the clocks and thumbtacks, interference
- [How to factor 2048 bit RSA integers with less than a million noisy qubits](https://arxiv.org/abs/2505.15917): C. Gidney, 21 May 2025; the 2025 and 2019 estimates
- [NIST IR 8547, Transition to Post-Quantum Cryptography Standards](https://doi.org/10.6028/NIST.IR.8547): NIST, October 2026; symmetric algorithms stay, 2030/2035 dates
- [NIST releases first 3 finalized post-quantum encryption standards](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards): NIST, 13 August 2024; FIPS 203 and 204
- [FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://csrc.nist.gov/pubs/fips/203/final): NIST, 13 August 2024; Module-LWE, believed secure against quantum adversaries
- [Prepping for post-quantum: a beginner's guide to lattice cryptography](https://blog.cloudflare.com/lattice-crypto-primer/): Cloudflare Blog, 21 March 2025; lattice as a grid, LWE as close vs far points, 256 × 3 = 768
- [Learning with errors](https://en.wikipedia.org/wiki/Learning_with_errors): Wikipedia; equations with errors, Regev 2005, worst-case hardness, 2018 Gödel Prize
- [Lattice-based cryptography](https://en.wikipedia.org/wiki/Lattice-based_cryptography): Wikipedia; lattice and basis, shortest vector problem, quantum hardness
- [Ring-LWE is solvable in quantum quasipolynomial time, and more: the PQCA perspective](https://pqca.org/blog/2026/ring-lwe-is-solvable-in-quantum-quasipolynomial-time-and-more-the-pqca-perspective/): PQCA, 2 December 2026

Related on this site: [My cryptography cheat sheet]({{< relref "/posts/crypto-words-cheat-sheet" >}}).
