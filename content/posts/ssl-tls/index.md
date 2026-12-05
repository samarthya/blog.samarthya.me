---
title: "SSL/TLS"
date: "2023-02-22T12:00:00Z"
slug: "ssl-tls"
description: "Secure Socket Layer and its successor TLS (Transport Layer Security) are cryptographic protocols that provide encryption, integrity, and authentication for network communication."
categories: ["technical"]
tags: ["handshake", "security", "ssl", "tls"]
aliases: ["/wps/2023/02/22/ssl-tls/"]
recovered: "Internet Archive snapshot 2026-06-10"
lastmod: 2026-12-05T11:55:00-05:00
---

{{< alert "circle-info" >}}
**Updated December 2026.** I wrote this in 2023. Step 3, where the client encrypts a random number with the server's
public key, describes how many TLS 1.2 connections worked; TLS 1.3 removed it. The original text is unchanged below;
[the update at the end](#update-december-2026-what-the-words-mean) explains the words this post leans on: symmetric,
asymmetric, cipher and mode.
{{< /alert >}}

![Five stages of SSL/TLS: handshake, authentication, key exchange, encryption and integrity](ssl-tls.png "Recreated in October 2026 from the post; the original image was lost")

Secure Socket Layer and its successor TLS (Transport Layer Security) are cryptographic protocols that provide encryption, integrity, and authentication for network communication. They are commonly used to secure online transactions, such as those made in online banking, e-commerce, and other sensitive online transactions.

When SSL/TLS encryption is used, the data being transmitted is encrypted using a **combination of a symmetric encryption algorithm and a public-key cryptography algorithm**. The symmetric encryption algorithm is used to encrypt the data, while the public-key cryptography algorithm is used to securely exchange a key that is used for the symmetric encryption.

Here are the steps involved in SSL/TLS encryption:

1. [Handshake`Handshake`]({{< relref "/posts/handshake" >}}): The SSL/TLS handshake is the initial communication between the client and server. During this phase, the server and client exchange information to establish a secure connection. This includes agreeing on the cryptographic protocol, exchanging public keys, and verifying digital certificates.
2. `Authentication`: Once the client and server have exchanged information, they authenticate each other. The server authenticates the client by requesting a digital certificate, which the client presents. The server verifies the digital certificate to ensure the client is who it claims to be. The client also verifies the server’s digital certificate to ensure that it is communicating with the correct server.
3. `Key exchange`: After authentication, the client and server exchange keys that will be used for symmetric encryption. The server sends a public key to the client, which the client uses to encrypt a random number that is used to generate a symmetric key. The symmetric key is then used to encrypt the data being transmitted between the client and server.
4. `Encryption`: Once the symmetric key has been established, the data being transmitted is encrypted using the symmetric encryption algorithm. This ensures that the data is protected from eavesdropping and data tampering.
5. `Integrity`: To ensure that the data has not been tampered with during transmission, SSL/TLS uses a message authentication code (MAC) to verify the integrity of the data. This ensures that the data has not been altered or corrupted in transit.

By using SSL/TLS encryption, organizations can ensure the confidentiality, integrity, and authenticity of their data, and safeguard against potential security breaches.

## Update, December 2026: what the words mean

In 2023 I wrote that TLS uses "a combination of a symmetric encryption algorithm and a public-key cryptography
algorithm". That's true, and I couldn't have explained either half. This is the refresher I needed then.

### Symmetric: one shared secret

NIST defines a symmetric key as "a cryptographic key that is used to perform both the cryptographic operation and its
inverse" ([NIST glossary](https://csrc.nist.gov/glossary/term/symmetric_key)). The same key locks and unlocks, and AES is
the best-known example. Symmetric encryption is fast, but it has one problem: both sides must already have the same
key, and they can't just send it to each other over a network anyone can watch.

### Asymmetric: a key pair

Asymmetric, or public-key, cryptography "uses two separate keys to exchange data – one to encrypt or digitally sign
the data and one to decrypt the data or verify the digital signature"
([NIST glossary](https://csrc.nist.gov/glossary/term/asymmetric_cryptography)). The public key can go to anyone; the
private key never leaves its owner. That solves the sharing problem, but it is the wrong tool for bulk data:
"public-key cryptosystems can encrypt messages of limited length only and are slower than symmetric ciphers"
([Practical Cryptography for Developers](https://cryptobook.nakov.com/encryption-symmetric-and-asymmetric)).

### Why TLS uses both

So TLS does the expensive, clever part once and the fast part for everything else:

| | Symmetric | Asymmetric |
|---|---|---|
| **Keys** | one, shared by both sides | a pair: public and private |
| **TLS 1.3 uses it to** | encrypt every record after the hellos | agree on the shared key, and prove who the server is |
| **Examples** | AES-128-GCM, AES-256-GCM, ChaCha20-Poly1305 | X25519 and ML-KEM key shares; ECDSA and RSA signatures |

In TLS 1.3 the asymmetric part no longer encrypts a key at all. Both sides send key shares and compute the same secret,
and the server's certificate key is used only to sign: its CertificateVerify message is "explicit proof that an
endpoint possesses the private key corresponding to its certificate"
([RFC 9846, section 4.5.2](https://www.rfc-editor.org/rfc/rfc9846#section-4.5.2)). I captured two real handshakes to
see this on the wire; they are in the [update to my Handshake post]({{< relref "/posts/handshake" >}}).

### Cipher: the algorithm, not the key

A **cipher** is the algorithm that does the locking; the **key** is the secret you give it. AES is a **block cipher**:
it locks exactly one block of 128 bits (16 bytes) at a time, with a key of 128, 192 or 256 bits
([FIPS 197](https://csrc.nist.gov/pubs/fips/197/final)). A **cipher suite** is the bundle TLS agrees on. In
`TLS_AES_128_GCM_SHA256`, AES-128 is the cipher, GCM is the mode, and SHA-256 is the hash used to derive the keys.
[My cryptography cheat sheet]({{< relref "/posts/crypto-words-cheat-sheet" >}}) reads more of these names.

### Mode: how a 16-byte lock handles a whole message

If AES only locks 16 bytes, how does it lock a web page? The **mode** decides how the blocks are chained. The naive
mode, ECB, locks each block on its own, so "any given plaintext block always gets encrypted to the same ciphertext
block" ([NIST SP 800-38A](https://doi.org/10.6028/NIST.SP.800-38A)). This is easy to see. The script below needs
the `cryptography` package (`pip install cryptography`); I ran it with version 51.0.1:

```python
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = os.urandom(16)                      # one AES-128 key, shared by both sides
message = b"PAY 100 TO BOB!!" * 3         # three identical 16-byte blocks

def blocks(data):
    return [data[i:i + 16].hex()[:16] + "..." for i in range(0, len(data), 16)]

ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
print("ECB:", blocks(ecb.update(message) + ecb.finalize()))

nonce = os.urandom(12)                    # GCM: a fresh 96-bit nonce for every message
sealed = AESGCM(key).encrypt(nonce, message, None)
print("GCM:", blocks(sealed[:-16]), "+ 16-byte tag")
```

```text
ECB: ['bd1011cbd9df6ff7...', 'bd1011cbd9df6ff7...', 'bd1011cbd9df6ff7...']
GCM: ['99fc142eac9d5709...', '52703fdb1f89366d...', 'be339dd26e3b4e12...'] + 16-byte tag
```

Your hex will differ; the pattern won't. ECB gives three identical blocks, so an eavesdropper learns that my message
repeats without reading a byte of it. GCM gives three different ones, and adds a 16-byte tag that fails if anything
was changed. Its one rule is never to reuse a nonce with the same key: NIST calls that "almost as important as the
secrecy of the key" ([SP 800-38D](https://doi.org/10.6028/NIST.SP.800-38D)). TLS 1.3 allows only modes like GCM
that lock and seal together ([RFC 9846, section 5.2](https://www.rfc-editor.org/rfc/rfc9846#section-5.2)).

### Where to go deeper

Good material already exists, and these are the ones I'd read in order:

- [The Illustrated TLS 1.3 Connection](https://tls13.xargs.org/): one connection, every byte explained and reproduced.
  Read it next to a capture of your own.
- [Crypto 101](https://www.crypto101.io/): a free introductory course for programmers that covers block and stream
  ciphers, hashes, MACs, public-key encryption, key agreement and signatures, and teaches by breaking things.
- [Practical Cryptography for Developers](https://cryptobook.nakov.com/): a free, MIT-licensed book by Svetlin Nakov
  with Python examples. It covers modes, AEAD and quantum-safe cryptography too; the author notes it isn't finished.
- [NIST CSRC glossary](https://csrc.nist.gov/glossary): the official one-line definitions, with their sources.
- [My cryptography cheat sheet]({{< relref "/posts/crypto-words-cheat-sheet" >}}): my one-page lookup for every name
  in my TLS and quantum posts.

### Keywords

| Keyword | Meaning here |
|---|---|
| **Symmetric key** | One secret key that both locks and unlocks |
| **Asymmetric (public-key) cryptography** | A key pair: the public key for anyone, the private key for its owner only |
| **Cipher** | The algorithm that encrypts, such as AES |
| **Block cipher** | A cipher that locks a fixed-size block; AES uses 16 bytes |
| **Mode** | How a block cipher chains blocks to lock a whole message: ECB, CBC, CTR, GCM |
| **Cipher suite** | The bundle TLS negotiates: cipher, mode and hash, e.g. `TLS_AES_128_GCM_SHA256` |
| **Nonce** | A number used once; GCM needs a fresh one for every message under a key |

### References

- [symmetric key](https://csrc.nist.gov/glossary/term/symmetric_key) and [asymmetric cryptography](https://csrc.nist.gov/glossary/term/asymmetric_cryptography): NIST CSRC glossary; the definitions quoted above
- [Encryption: Symmetric and Asymmetric](https://cryptobook.nakov.com/encryption-symmetric-and-asymmetric): Practical Cryptography for Developers, Svetlin Nakov; why public-key encryption is limited and slower
- [RFC 9846, The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846): IETF, July 2026; sections 1.3 (static RSA removed), 4.5.2 (CertificateVerify), 5.2 (AEAD only)
- [FIPS 197, Advanced Encryption Standard](https://csrc.nist.gov/pubs/fips/197/final): NIST; AES block and key sizes
- [SP 800-38A, Recommendation for Block Cipher Modes of Operation](https://doi.org/10.6028/NIST.SP.800-38A): NIST, December 2001; ECB
- [SP 800-38D, Galois/Counter Mode (GCM) and GMAC](https://doi.org/10.6028/NIST.SP.800-38D): NIST, November 2007; the nonce rule
- [The Illustrated TLS 1.3 Connection](https://tls13.xargs.org/), [Crypto 101](https://www.crypto101.io/), [Practical Cryptography for Developers](https://cryptobook.nakov.com/): further reading, described above
