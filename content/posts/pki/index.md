---
title: "PKI"
featureimage: "feature.png"
date: "2022-11-18T12:00:00Z"
slug: "pki"
description: "PKI is the core of security for most organizations, and at its heart is a couple of keys that together allows the encryption/decryption of the traffic exchanged."
categories: ["learn", "technical"]
tags: ["pki", "security"]
aliases: ["/wps/2022/11/18/pki/"]
recovered: "Internet Archive snapshot 2026-03-13"
lastmod: 2026-12-05T11:55:00-05:00
---

{{< alert "circle-info" >}}
**Updated December 2026.** I wrote this in 2022. Steps 4 to 6 under "How SSL works?", where the client encrypts a
session key with the server's public key, no longer happen in TLS 1.3. The original text is unchanged below;
[the update at the end](#update-december-2026-what-the-certificates-key-does-now) says what replaced them.
{{< /alert >}}

PKI is the core of security for most organizations, and at its heart is a couple of keys that together allows the encryption/decryption of the traffic exchanged.

- Public key to encrypt a message.
- Private key to decrypt a message.

{{< lead >}}
Keys can be used by devices, people or applications
{{< /lead >}}

The challenge of any symmetric or asymmetric encryption is the MIM (man in the middle) attack. How does one validate the keys is really from the genuine entity or someone who has hijacked the conduit.

PKI addresses this challenge by assigning digital certificates – X509 certificates; that establishes the identity (verifiable) of the entity that owns the keys.

{{< lead >}}
X.509 is a standard format for public key certificates. Each X.509 certificate includes a public key, digital signature and information about the identity associated with the certificate and its issuing CA.
— https://www.ssl.com/faqs/what-is-an-x-509-certificate/
{{< /lead >}}

### Certificate Type

- Wildcard
- SAN – Subject Alternative Name
- Code-Signing
- Self-Signed
- Root

### CA : Certification Authority

An organization that issues the certificates. A certificate issued by a CA can be used to issue and sign another certificates and this allows hierarchies of intermediate CA’s

### Version of X.509

- X.509v1
- X.509v2
- X.509v3 Supports extension

#### Formats of certificate

- DER (Distinguished encoding rules)/(CER Canonical encoding rules) – Binary format
- PEM (Privacy enhanced Electronic Mail) – ASCII file format, that has the BEGIN CERTIFICATE and END CERTIFICATE tags
- PFX (Personal Information Exchange)/P12 (PKCS#12) – Binary format
- P7B – ASCII file format with tags BEGIN PKCS7 and END PKCS7

### CRL Certificate revocation list

A valid certificate that has been compromised and not to be trusted is maintained in a CRL. The owner might have more than one certificates valid, but the list determines which one is to be trusted.

### How SSL works?

Simples steps elaborating the process

1. The client sends a HTTPS request for a web page to the secure web site.
2. The server returns its public key to the client.
3. The client validates the certificate.
4. The client then creates a random symmetric key (known as a session key) used to encrypt the web page content, and then encrypts the symmetric key with the public key obtained from the web server.
5. The encrypted information is sent to the web server.
6. The web server decrypts and obtains the symmetric key.
7. The web server uses the key to encrypt information between the client and the server.

## Update, December 2026: what the certificate's key does now

Steps 4 to 6 above are **key transport**: the client makes the session key and sends it to the server, locked with
the server's public key. TLS 1.3 removed this. "Static RSA and Diffie-Hellman cipher suites have been removed; all
public-key based key exchange mechanisms now provide forward secrecy"
([RFC 9846, section 1.3](https://www.rfc-editor.org/rfc/rfc9846#section-1.3)).

Now both sides send a fresh key share in their first messages and compute the same secret from them. The key in the
certificate is used only to **sign**: the server's CertificateVerify message is "explicit proof that an endpoint
possesses the private key corresponding to its certificate"
([section 4.5.2](https://www.rfc-editor.org/rfc/rfc9846#section-4.5.2)). So the two bullets at the top of this post
are half the story: a public key can also *verify* what the private key *signed*, and that is the only job the
certificate's key has left in a TLS 1.3 handshake.

Why it matters: with key transport, anyone who later stole the server's private key could unlock every session they
had recorded. With fresh key shares, a stolen signing key doesn't "compromise the security of the session key"
afterwards ([appendix F.1](https://www.rfc-editor.org/rfc/rfc9846#appendix-F.1)). The quantum version of that worry,
recording today to break the key shares themselves later, is the subject of
[Saved today, read tomorrow]({{< relref "/posts/quantum-safe-1-why-i-started-worrying" >}}).

I captured two real TLS 1.3 handshakes to see this on the wire: they are in the
[update to my Handshake post]({{< relref "/posts/handshake" >}}), and the
[update to my SSL/TLS post]({{< relref "/posts/ssl-tls" >}}) explains symmetric and asymmetric keys from the start.

### References

- [RFC 9846, The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846): IETF, July 2026; sections 1.3 (static RSA removed), 4.5.2 (CertificateVerify), appendix F.1 (forward secrecy)
