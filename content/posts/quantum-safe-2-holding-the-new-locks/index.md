---
title: "Holding the new locks in my hand"
date: 2026-12-05T12:39:00-05:00
lastmod: 2026-12-05T13:40:00-05:00
description: "ML-KEM, ML-DSA and SLH-DSA are no longer names in a NIST table. A 30-line Go program agrees a key with ML-KEM, an OpenSSL loop signs a file with all three, and a short list shows where the new locks already run."
categories: ["technical"]
tags: ["security", "learning", "pqc", "golang"]
series: ["Getting ready for quantum computers"]
series_order: 2
featureimage: "feature.png"
draft: false
---

{{< lead >}}
I can read about a lock all day. I only trust it once I've turned the key myself. So before looking for the old locks
in my code, I ran the new ones on my own machine.
{{< /lead >}}

![Left: a Go program using crypto/mlkem. Alice publishes a 1,184-byte public key, Bob returns a 1,088-byte ciphertext, and both end with the same 32-byte secret. Right: signing one file with OpenSSL 3.5. Ed25519: 44-byte public key, 64-byte signature. ML-DSA-65: 1,974 and 3,309 bytes. SLH-DSA-SHA2-128s: 50 and 7,856 bytes. Bottom: where the new locks already run: Go TLS, OpenSSL 3.5, pyca/cryptography, mlkem-native, liboqs, Cloudflare.](overview.svg "The new locks, measured")

[Part 1]({{< relref "/posts/quantum-safe-1-why-i-started-worrying" >}}) ended with three names: **ML-KEM**
(FIPS 203) to agree a key, **ML-DSA** (FIPS 204) to sign, and **SLH-DSA** (FIPS 205) as the hash-based backup signer.
This post puts each of them to work. You need a recent Go or OpenSSL 3.5 or later; I used Go 1.27.4 and
OpenSSL 3.5.9.

## Agreeing a key with ML-KEM in Go

Go's standard library has [`crypto/mlkem`](https://pkg.go.dev/crypto/mlkem), which "implements the quantum-resistant
key encapsulation method ML-KEM (formerly known as Kyber), as specified in NIST FIPS 203". Its documentation adds that
"Most applications should use the ML-KEM-768 parameter set".

A KEM works a little differently from the Diffie-Hellman exchange it replaces. Alice publishes a key. Bob uses it to
make a fresh secret and a *ciphertext*, a sealed envelope only Alice can open. Alice opens it and now holds the same
secret. Here is the whole exchange:

```go
package main

import (
	"bytes"
	"crypto/mlkem"
	"fmt"
	"log"
)

func main() {
	// Alice makes a key pair and publishes the encapsulation key.
	alice, err := mlkem.GenerateKey768()
	if err != nil {
		log.Fatal(err)
	}
	public := alice.EncapsulationKey().Bytes()

	// Bob uses Alice's public key to make a shared secret and a ciphertext.
	ek, err := mlkem.NewEncapsulationKey768(public)
	if err != nil {
		log.Fatal(err)
	}
	bobSecret, ciphertext := ek.Encapsulate()

	// Alice opens the ciphertext with her private key.
	aliceSecret, err := alice.Decapsulate(ciphertext)
	if err != nil {
		log.Fatal(err)
	}

	fmt.Printf("public key:    %d bytes\n", len(public))
	fmt.Printf("ciphertext:    %d bytes\n", len(ciphertext))
	fmt.Printf("shared secret: %d bytes\n", len(bobSecret))
	fmt.Printf("same secret:   %v\n", bytes.Equal(aliceSecret, bobSecret))
}
```

Save it as `main.go` in a new folder, run `go mod init mlkemdemo`, then `go run .`:

```text
public key:    1184 bytes
ciphertext:    1088 bytes
shared secret: 32 bytes
same secret:   true
```

Two things to notice. The shared secret is 32 bytes, the same size you'd feed to AES, which is why the symmetric half
of cryptography doesn't change. And the price is size: the public key is 1,184 bytes, where an X25519 key is
[32](https://www.rfc-editor.org/rfc/rfc7748).

## Signing with all three in OpenSSL

[OpenSSL 3.5.0](https://github.com/openssl/openssl/blob/openssl-3.5/NEWS.md) (8 April 2025) added "Support for PQC
algorithms (ML-KEM, ML-DSA and SLH-DSA)". If `openssl version` says 3.5 or later, this loop signs one file with
today's Ed25519 and with both new signature standards, then checks each signature:

```bash
echo "hello, 2035" > msg.txt
for alg in ED25519 ML-DSA-65 SLH-DSA-SHA2-128s; do
  openssl genpkey -algorithm "$alg" -out "$alg.key"
  openssl pkey -in "$alg.key" -pubout -out "$alg.pub.pem"
  openssl pkey -in "$alg.key" -pubout -outform DER -out "$alg.pub.der"
  openssl pkeyutl -sign -rawin -inkey "$alg.key" -in msg.txt -out "$alg.sig"
  printf "%s: " "$alg"
  openssl pkeyutl -verify -rawin -pubin -inkey "$alg.pub.pem" -in msg.txt -sigfile "$alg.sig"
  echo "  public key (DER): $(wc -c < "$alg.pub.der") bytes, signature: $(wc -c < "$alg.sig") bytes"
done
```

All three printed "Signature Verified Successfully". The sizes were:

| Algorithm | Standard | Public key (DER file) | Signature |
|---|---|---|---|
| Ed25519 | Today's; breaks under Shor | 44 bytes | 64 bytes |
| ML-DSA-65 | FIPS 204 | 1,974 bytes | 3,309 bytes |
| SLH-DSA-SHA2-128s | FIPS 205 | 50 bytes | 7,856 bytes |

This table explained the design to me better than the papers did. ML-DSA is the everyday signer: bigger than
Ed25519, but balanced. SLH-DSA has a tiny key and a huge signature, the cost of resting on nothing but hash functions,
and that's exactly why it's the backup.

On the same build, `openssl list -kem-algorithms` also lists `X25519MLKEM768` and `SecP256r1MLKEM768`. These are
*hybrids*: they run a classic curve and ML-KEM together, so the connection stays safe if either one holds.

## Where the new locks already run

| Where | What it gives you |
|---|---|
| [Go `crypto/tls`](https://pkg.go.dev/crypto/tls) | Since Go 1.24 the default TLS key exchange includes the hybrid X25519MLKEM768, unless you set `CurvePreferences` yourself |
| [OpenSSL 3.5](https://github.com/openssl/openssl/blob/openssl-3.5/NEWS.md) | "The default TLS keyshares have been changed to offer X25519MLKEM768". Distributions can change that: the OpenSSL 3.5.8 in my Ubuntu (under WSL) offered plain X25519 unless I asked |
| [pyca/cryptography](https://cryptography.io/en/latest/changelog/) | 48.0.0 (May 2026) "Added support for ML-KEM key encapsulation and ML-DSA signing when using OpenSSL 3.5.0 or later" |
| [mlkem-native](https://github.com/pq-code-package/mlkem-native) | ML-KEM in C whose C code "is proved memory-safe"; used inside liboqs and AWS-LC |
| [liboqs](https://github.com/open-quantum-safe/liboqs) | The standards plus many candidates, for experiments; its README doesn't recommend it for production yet |
| [Cloudflare](https://blog.cloudflare.com/pq-2025/) | By late 2025 the "majority of human-initiated traffic with Cloudflare is using post-quantum encryption" |

One check you can do right now: open [pq.cloudflareresearch.com](https://pq.cloudflareresearch.com/) in your browser.
It checks whether your connection to it used post-quantum key agreement. For a lot of web traffic the first lock is
already being changed, quietly, by browser and library updates. Not everywhere, though: on 4 December 2026 GitHub
still refused the hybrid when I offered nothing else, a story I tell
[in another post]({{< relref "/posts/my-antivirus-answered-for-github" >}}). The harder question is everything else I
run, and who is helping with that.

## Keywords

| Keyword | Meaning here |
|---|---|
| **KEM** | Key-encapsulation mechanism: one side publishes a key, the other returns a sealed secret |
| **Encapsulation key / ciphertext** | ML-KEM's public key, and the sealed envelope that carries the shared secret |
| **ML-KEM-768** | The parameter set Go recommends for most applications |
| **Hybrid key exchange** | A classic curve and ML-KEM together (X25519MLKEM768), safe if either holds |
| **DER** | The binary encoding OpenSSL uses for keys; it adds a few bytes of labels around the raw key |

<!-- series-next -->
**Next in this series:** [Who's already working on it?]({{< relref "/posts/quantum-safe-3-who-is-the-pqca" >}})
<!-- /series-next -->

## Takeaways

- ML-KEM, ML-DSA and SLH-DSA run today in Go's standard library and in OpenSSL 3.5, with no extra installs.
- ML-KEM still ends in a 32-byte secret for AES; what grows is the key and the ciphertext.
- ML-DSA is the everyday signer; SLH-DSA trades huge signatures for resting only on hashes.
- Hybrid ML-KEM is already the default in Go and OpenSSL TLS, so web traffic is changing without anyone asking.

## References

- [Package crypto/mlkem](https://pkg.go.dev/crypto/mlkem): Go standard library documentation (go1.27.4); FIPS 203 quote, ML-KEM-768 advice, API and sizes used in the example
- [Package crypto/tls](https://pkg.go.dev/crypto/tls): Go standard library documentation; X25519MLKEM768 in the default key exchange since Go 1.24
- [OpenSSL 3.5 NEWS](https://github.com/openssl/openssl/blob/openssl-3.5/NEWS.md): OpenSSL project; 3.5.0 of 8 April 2025 adds ML-KEM, ML-DSA, SLH-DSA and the hybrid default keyshare
- [pyca/cryptography changelog](https://cryptography.io/en/latest/changelog/): ML-KEM and ML-DSA with OpenSSL 3.5 from 48.0.0
- [mlkem-native](https://github.com/pq-code-package/mlkem-native): PQ Code Package; formally verified ML-KEM in C and its users
- [RFC 7748, Elliptic Curves for Security](https://www.rfc-editor.org/rfc/rfc7748): IRTF; X25519's 32-byte keys
- [liboqs](https://github.com/open-quantum-safe/liboqs): Open Quantum Safe; algorithm list and the production warning
- [State of the post-quantum Internet in 2025](https://blog.cloudflare.com/pq-2025/): Cloudflare, October 2025; share of human-initiated traffic using post-quantum key agreement
- [Post-Quantum Key Agreement at Cloudflare](https://pq.cloudflareresearch.com/): Cloudflare Research; live connection check
