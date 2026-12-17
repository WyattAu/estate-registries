---
id: inc-mixed-crypto-providers-shadow-libcrypto
date: 2026-12-14
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-mixed-crypto-providers-shadow-libcrypto

**Detection.** rust-lld undefined symbol PEM_write_bio_ECPrivateKey (also EC_KEY_get0_public_key) while linking an openssl-using crate in a workspace that also carried aws-lc-rs via rustls

**Derived rule.** One crypto provider per workspace: rustls uses ring by default; feature-gate openssl-using deps out of the default graph. aws-lc-sys ships a static libcrypto.a that shadows the system one; nm shows the system lib exports the symbol and aws-lc's does not. Link-order flags are a workaround, not a fix.

**Evidence.**
- `~/dev/src/github.com/WyattAu/engineering-standards/PITFALLS.md`
- `~/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0033-one-crypto-provider-ring-default.md`
