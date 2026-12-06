---
title: "Handshake"
date: "2023-02-22T12:00:00Z"
slug: "handshake"
description: "The SSL/TLS handshake is the initial communication between the client and server in a SSL/TLS connection."
categories: ["technical"]
tags: ["handshake", "security", "ssl"]
aliases: ["/wps/2023/02/22/handshake/"]
recovered: "Internet Archive snapshot 2026-05-17"
lastmod: 2026-12-05T19:45:00-05:00
---

{{< alert "circle-info" >}}
**Updated December 2026.** I wrote this in 2023 about the TLS 1.2 handshake. TLS 1.3 changed several of these steps:
the Client Key Exchange and the premaster secret in step 4 no longer exist. The original text is unchanged below;
[the update at the end](#update-december-2026-the-handshake-on-the-wire) shows two real TLS 1.3 handshakes, captured
and read field by field.
{{< /alert >}}

![SSL/TLS handshake between client and server: Client Hello, Server Hello, Certificate, optional Server Key Exchange and Certificate Request, Client Key Exchange, Certificate Verify, and Finished from both sides](ssl-handshake.png "Recreated in October 2026 from the post; the original image was lost")

The SSL/TLS handshake is the initial communication between the client and server in a SSL/TLS connection. The purpose of the handshake is to establish a secure connection between the client and server and to negotiate the cryptographic parameters for the session.

The SSL/TLS handshake follows a set of steps:

1. Client Hello: The client initiates the SSL/TLS handshake by sending a Client Hello message to the server. The Client Hello message contains the client’s SSL/TLS version, a list of supported cryptographic algorithms, and a random number called the Client Random.
2. Server Hello: The server responds to the client’s message by sending a Server Hello message. The Server Hello message contains the server’s SSL/TLS version, the cryptographic algorithm that will be used for the session, and a random number called the Server Random.
3. Certificate: The server sends its SSL/TLS certificate to the client. The certificate contains the server’s public key and other information such as the certificate issuer, expiration date, and the signature of the certificate authority.
4. Client Key Exchange: The client and server exchange a set of encryption keys that will be used to encrypt and decrypt the data being transmitted. The client sends its public key to the server, which is used to encrypt the session key. The client also sends a premaster secret, which is a random value encrypted with the server’s public key.
5. Server Key Exchange: In some cases, the server may also send a Server Key Exchange message to the client. This message is used to send additional information required for the session, such as Diffie-Hellman parameters.
6. Certificate Request: The server may also send a Certificate Request message to the client, requesting that the client send its SSL/TLS certificate for authentication purposes.
7. Certificate Verify: If the server requested the client’s SSL/TLS certificate, the client sends a Certificate message containing the certificate. The client may also send a Certificate Verify message to prove that it has the private key that corresponds to the public key in the certificate.
8. Finished: The client and server exchange Finished messages to confirm that the SSL/TLS handshake was successful. The Finished message contains a hash of all the messages that were exchanged during the handshake, which ensures that the handshake was not tampered with.

Once the SSL/TLS handshake is complete, the client and server can begin to exchange encrypted data using the negotiated cryptographic parameters. The SSL/TLS handshake is a critical part of establishing a secure connection and ensuring the confidentiality, integrity, and authenticity of the data being transmitted.

## Update, December 2026: the handshake on the wire

In 2023 I described the handshake from a diagram. This time I recorded two real ones and read them field by field.
It is the clearest way I have found to see where the asymmetric part of TLS ends and the symmetric part takes over.
(If those two words are fuzzy, the [update to my SSL/TLS post]({{< relref "/posts/ssl-tls" >}}) explains them.)
To see the whole request around the handshake, from the DNS lookup to the goodbye, read
[Every packet for my HTTPS request]({{< relref "/posts/every-packet-of-one-https-request" >}}); the tshark flags
are explained in [Reading the wire with tshark]({{< relref "/posts/reading-the-wire-with-tshark" >}}).

### How I captured them

I captured from Linux under WSL, not from Windows, because on Windows
[the antivirus on my machine answers every HTTPS connection itself]({{< relref "/posts/my-antivirus-answered-for-github" >}}):
I would have recorded the antivirus, not the website. Two terminals:

```bash
# terminal 1: record port 443 for 15 seconds
sudo tshark -i eth0 -f "tcp port 443" -w hs.pcap -a duration:15

# terminal 2: offer the hybrid post-quantum group first, X25519 as the fallback
echo | openssl s_client -groups X25519MLKEM768:X25519 -connect www.google.com:443 -servername www.google.com
echo | openssl s_client -groups X25519MLKEM768:X25519 -connect github.com:443 -servername github.com
```

Then I read back only the hello messages, not the addresses:

```bash
tshark -r hs.pcap -Y "tls.handshake.type==1 || tls.handshake.type==2" -T fields \
  -e tls.handshake.type -e tls.handshake.extensions_server_name \
  -e tls.handshake.extensions_key_share_group -e tls.handshake.extensions_key_share_key_exchange_length \
  -e tls.handshake.ciphersuite
```

This was OpenSSL 3.5.9 and tshark 3.4.10 on 5 December 2026. tshark 3.4 is older than the hybrid group, so it prints
its number, 4588, instead of a name; [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024) registers 4588 as
X25519MLKEM768.

### Google: one round trip

| # | Direction | Record | What's inside | Can an eavesdropper read it? |
|---|---|---|---|---|
| 1 | me → Google | ClientHello, 1,491 bytes | the name `www.google.com`, the cipher suites I accept, and my **key share** for X25519MLKEM768: 1,216 bytes | yes |
| 2 | Google → me | ServerHello, 1,210 bytes | the chosen suite, `TLS_AES_256_GCM_SHA384`, and Google's key share: 1,120 bytes | yes |
| 3 | Google → me | one 2,639-byte record | the rest of Google's handshake, including its certificate | **no** |
| 4 | both | a few small records | my Finished message and the rest of the session (`openssl s_client` sends no request) | **no** |

Rows 1 and 2 are the **asymmetric** part. Each side sends the public half of a fresh key pair, its key share. From
the two shares both sides compute the same secret, and someone who records both shares still can't. From row 3 on,
everything is **symmetric**: AES-256 in GCM mode, with keys derived from that secret.

What surprised me is row 3. In my 2023 list the certificate (step 3) travelled in the open. Now it doesn't:
"All handshake messages after the ServerHello are now encrypted"
([RFC 9846, section 1.3](https://www.rfc-editor.org/rfc/rfc9846#section-1.3)). tshark can't even say which record is
the certificate, because every encrypted record carries the same outer type, application data (23)
([section 5.2](https://www.rfc-editor.org/rfc/rfc9846#section-5.2)). I know it's in there only because the RFC says
what comes after the ServerHello.

### The Google capture, field by field

The table is the summary. This is what tshark actually printed for Google's first three records, with
`tshark -r hs.pcap -Y "tcp.stream==1 && tls.handshake.type==1" -O tls -V` (and `type==2` for the ServerHello).
`-O tls` prints only the TLS layer, so my machine's addresses aren't in it. I have removed lines that don't matter here
and cut long lists and hex values; `[…]` marks each cut. The highlighted lines are the ones explained below.

None of this is secret. Anyone on the network path sees these two messages exactly as I do. The random values and the
key shares are used once and are worthless after the connection; the one revealing field is the server name.

#### 1. My ClientHello

```text {hl_lines=[5,7,9,10,11,12,15,18,20,21,23,27,30]}
Transport Layer Security
    TLSv1 Record Layer: Handshake Protocol: Client Hello
        Length: 1491
        Handshake Protocol: Client Hello
            Version: TLS 1.2 (0x0303)
            Random: e733084f9a6d08f6e8231ac3d442042026ae58367624d18fdb29a8322129ff24
            Session ID: 7022f8ca512997c56be3b49f347648fc0fcbb0150fc31bcc66a4cddccb4eaeb3
            Cipher Suites (35 suites)
                Cipher Suite: TLS_AES_256_GCM_SHA384 (0x1302)
                Cipher Suite: TLS_CHACHA20_POLY1305_SHA256 (0x1303)
                Cipher Suite: TLS_AES_128_GCM_SHA256 (0x1301)
                Cipher Suite: TLS_AES_128_CCM_SHA256 (0x1304)
                Cipher Suite: TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384 (0xc02c)
                [… 13 more TLS_ECDHE_… suites …]
                Cipher Suite: TLS_RSA_WITH_AES_256_GCM_SHA384 (0x009d)
                [… 7 more TLS_RSA_WITH_… and 9 TLS_DHE_RSA_… suites …]
            Extension: server_name (len=19)
                    Server Name: www.google.com
            Extension: supported_groups (len=6)
                    Supported Group: Unknown (0x11ec)
                    Supported Group: x25519 (0x001d)
            Extension: signature_algorithms (len=34)
                    Signature Algorithm: ecdsa_secp256r1_sha256 (0x0403)
                    Signature Algorithm: ecdsa_secp384r1_sha384 (0x0503)
                    [… 14 more, including ed25519, RSA-PSS and RSA PKCS#1 …]
            Extension: supported_versions (len=5)
                Supported Version: TLS 1.3 (0x0304)
                Supported Version: TLS 1.2 (0x0303)
            Extension: key_share (len=1222)
                    Key Share Entry: Group: Unknown (4588), Key Exchange length: 1216
                        Key Exchange: fc05d02733c0a84c6740d5c9176baaa0178e85a4c7a4c34d…
            [… 7 more extensions, from renegotiation_info to compress_certificate …]
```

- **`Version: TLS 1.2` and `supported_versions: TLS 1.3`.** The old version field is frozen: in TLS 1.3 it "MUST be
  set to 0x0303, which is the version number for TLS 1.2", and the real offer moves to the supported_versions
  extension ([RFC 9846, section 4.2.2](https://www.rfc-editor.org/rfc/rfc9846#section-4.2.2)). Servers that choked on
  a higher number are the reason.
- **`Session ID`.** TLS 1.3 doesn't use it, but in compatibility mode a client "MUST generate a new 32-byte value"
  (same section). Watch for it again in the ServerHello.
- **The first four cipher suites are TLS 1.3.** Their names hold only the symmetric part, cipher, mode and hash,
  because the key exchange is negotiated separately. The other 31 are TLS 1.2 suites that OpenSSL also offers in case
  the server is older. `TLS_RSA_WITH_AES_256_GCM_SHA384` is exactly the method my 2023 list described: the client
  encrypts a secret with the server's RSA key. It is still offered for TLS 1.2, and TLS 1.3 can't use it.
- **`Server Name: www.google.com`.** The name of the site travels in the clear, so anyone on the path can see where I
  am connecting, even though they can't see what I send.
- **`supported_groups`.** The key exchanges I accept, in order. `0x11ec` is X25519MLKEM768; tshark 3.4 is older than
  the name. `x25519` is the classic fallback.
- **`signature_algorithms`.** The signatures I will accept from the server. This is the second asymmetric job:
  proving who's talking.
- **`key_share`, 1,216 bytes.** The public half of my one-time key pair, for X25519MLKEM768 only.

#### 2. Google's ServerHello

```text {hl_lines=[7,8,10,13,14]}
Transport Layer Security
    TLSv1.2 Record Layer: Handshake Protocol: Server Hello
        Length: 1210
        Handshake Protocol: Server Hello
            Version: TLS 1.2 (0x0303)
            Random: 881ab74d930645023a61f646481ea964ed2d6e3fd6694d98eef5e175ec377df3
            Session ID: 7022f8ca512997c56be3b49f347648fc0fcbb0150fc31bcc66a4cddccb4eaeb3
            Cipher Suite: TLS_AES_256_GCM_SHA384 (0x1302)
            Extension: key_share (len=1124)
                    Key Share Entry: Group: Unknown (4588), Key Exchange length: 1120
                        Key Exchange: 83bbdd7cb4c90ead3b6a8aba2e2fbe4b81591417706fed8c…
            Extension: supported_versions (len=2)
                Supported Version: TLS 1.3 (0x0304)
    TLSv1.3 Record Layer: Change Cipher Spec Protocol: Change Cipher Spec
        Length: 1
```

- **`Session ID` is mine, echoed back.** The server returns "the contents of the client's legacy_session_id field"
  ([RFC 9846, section 4.2.3](https://www.rfc-editor.org/rfc/rfc9846#section-4.2.3)).
- **`Cipher Suite: TLS_AES_256_GCM_SHA384`.** Google picked the first of my four TLS 1.3 suites. From now on the
  session is AES-256 in GCM mode.
- **`key_share`, 1,120 bytes.** Google's half for the same group. With both halves each side can now compute the same
  secret; someone who copied both halves can't.
- **`supported_versions: TLS 1.3`.** This, not the frozen version field, is where the server says which version it
  chose.
- **`Change Cipher Spec`, 1 byte.** The costume for old middleboxes, described below.

#### 3. The first encrypted record

```text {hl_lines=[3,5]}
Transport Layer Security
    TLSv1.3 Record Layer: Application Data Protocol: http-over-tls
        Opaque Type: Application Data (23)
        Length: 2639
        Encrypted Application Data: 40d2c4758bbe6f60fa7b0e56e4e1698bd1e0d04cfcb814b6…
```

That is all an eavesdropper gets from here on: an outer type that always says application data, a length, and bytes.
Google's certificate, its signature and its Finished message are inside, and tshark can't tell them apart.

### GitHub: asked to try again

| # | Direction | Record | What's inside |
|---|---|---|---|
| 1 | me → GitHub | ClientHello | the same offer: a key share for X25519MLKEM768, 1,216 bytes |
| 2 | GitHub → me | **HelloRetryRequest**, 88 bytes | "selected group: x25519 (29)", suite `TLS_AES_128_GCM_SHA256` |
| 3 | me → GitHub | a second ClientHello | a key share for X25519 only: 32 bytes |
| 4 | GitHub → me | ServerHello | GitHub's X25519 key share, 32 bytes |
| 5 | both | encrypted records | the certificate, Finished and the rest of the session |

My ClientHello listed both groups as supported but, to save space, carried a key share only for the first. GitHub
didn't accept that one, so it answered with a HelloRetryRequest. RFC 9846 describes exactly this: the server "corrects
the mismatch with a HelloRetryRequest and the client needs to restart the handshake with an appropriate key_share
extension" ([section 2.1](https://www.rfc-editor.org/rfc/rfc9846#section-2.1)). It looks like a ServerHello, but its
random value is fixed to "the SHA-256 of HelloRetryRequest", `CF 21 AD 74 ...`
([section 4.2.3](https://www.rfc-editor.org/rfc/rfc9846#section-4.2.3)), and that is how tshark recognised it. The
cost is one extra round trip, and a connection that is not post-quantum.

### What the bytes taught me

- **You can see the asymmetric part, but it doesn't help you.** The key shares sit in plain view in the two hellos.
  Everything after them is symmetric and unreadable, including the certificate.
- **Post-quantum has a size.** The hybrid shares were 1,216 bytes from me and 1,120 from Google, against 32 and 32 for
  X25519 alone. RFC 10024 gives the split: 1,184 + 32 for the client and 1,088 + 32 for the server, ML-KEM part plus
  X25519 part ([sections 4.1 and 4.2](https://www.rfc-editor.org/rfc/rfc10024#section-4.1)).
- **Steps from 2023 are gone.** There is no Client Key Exchange and no premaster secret encrypted with the server's
  key. TLS 1.3 removed "static RSA and Diffie-Hellman cipher suites"
  ([section 1.3](https://www.rfc-editor.org/rfc/rfc9846#section-1.3)); the key shares ride inside the hellos.
- **The one-byte ChangeCipherSpec records are a costume.** Both captures have them. TLS 1.3 doesn't need them; they
  are sent so that old network boxes see something that looks like TLS 1.2
  ([appendix E.4](https://www.rfc-editor.org/rfc/rfc9846#appendix-E.4)).

### Keywords

| Keyword | Meaning here |
|---|---|
| **ClientHello / ServerHello** | The two opening messages; the only ones an eavesdropper can read |
| **Key share** | The public half of a fresh key pair, sent in a hello so both sides can compute the same secret |
| **HelloRetryRequest** | The server saying "send me a key share for this group instead" |
| **Cipher suite** | The symmetric algorithms for the session, e.g. `TLS_AES_128_GCM_SHA256` |
| **Application data record** | The outer type of every encrypted record, so handshake and data look alike |
| **tshark** | Wireshark's command-line version: captures packets and prints chosen fields |

### References

- [RFC 9846, The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846): IETF, July 2026; sections 1.3 (what changed from TLS 1.2), 2.1 (HelloRetryRequest), 4.2.2 (the frozen version field and session ID), 4.2.3 (the ServerHello, the echoed session ID and HelloRetryRequest's special random value), 5.2 (the outer record type), appendix E.4 (the dummy ChangeCipherSpec)
- [RFC 10024, Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3](https://www.rfc-editor.org/rfc/rfc10024): IETF, August 2026; the X25519MLKEM768 code point (4588) and the key-share sizes
- [TLS, Wireshark Wiki](https://wiki.wireshark.org/TLS): Wireshark; TLS dissection, display filters and decryption
- [The Illustrated TLS 1.3 Connection](https://tls13.xargs.org/): every byte of a TLS 1.3 connection explained and reproduced, the best companion to a capture like this
