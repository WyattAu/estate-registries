---
id: inc-openssl4-breaks-openssl-sys
date: 2026-12-14
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-openssl4-breaks-openssl-sys

**Detection.** openssl-sys build script aborts: only compatible with OpenSSL 1.0.2..1.1.1 or 3, but version 4_1_1 was found; /usr/lib/libcrypto.so -> libcrypto.so.4

**Derived rule.** Workstation-only mismatch (runners have OpenSSL 3). Keep openssl out of default graphs; for unavoidable deps use the pinned OpenSSL 3 devshell (nix develop ~/.local/share/chezmoi#openssl3) or an ossl400-aware openssl-sys. Never downgrade the system OpenSSL.

**Evidence.**
- `~/dev/src/github.com/WyattAu/engineering-standards/PITFALLS.md`
- `/usr/lib/pkgconfig/openssl.pc`
