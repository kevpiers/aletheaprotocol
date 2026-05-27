# Spec Changelog

Versioned history of the Alethea Protocol specification.

## v0.1 — draft (2026-05-27)

**Status:** Current draft.

Initial public draft. Stable enough for review and RFC discussion; not stable enough to build production verifiers against.

- Core data model: `AletheaSignature` JSON-LD canonical encoding.
- Identity bound via eIDAS substantial/high, NIST 800-63 IAL2/IAL3, ISO/IEC 29115 level 3+.
- Five signing roles: `author`, `actor`, `witness`, `broadcaster`, `reclaim`.
- Content fingerprints: SHA-256, pHash, Chromaprint.
- `contextHash` off-chain document binding.
- Chain-agnostic registry, four supported profiles: Polygon, Base, Ethereum, Solana.
- Verifier conformity statement at `/.well-known/alethea-verifier.json`.
- Robustness matrix and detection thresholds.
- Security considerations: explicit threat model, what is and is not protected, verifier recommendations.
- Naming convention: lowercase in payloads, capitalized in documentation.

## v0.2 — planned (Q3 2026)

- Post-quantum migration path: ML-DSA (Dilithium), Falcon as additional signature algorithms.
- `segmentsIndexHash` field for very large content (>1h video, multi-part documents).
- Refined verifier conformity profiles: `basic`, `advanced`, `full`.
- Multi-role single-content signing in one transaction (author + witness atomic).
- Tighter language around revocation propagation timing.

## v1.0 — no fixed date

Conditions for v1.0 stabilization:

- At least three independent reference implementations.
- One production verifier deployed by a regulated industry (media, banking, government).
- One peer-reviewed security analysis published.
- One external audit by a standards body (W3C / IETF / ISO).
- Breaking changes frozen; only additive evolutions afterwards.

---

## RFC process

All changes to the specification go through the public RFC process described at https://aletheaprotocol.com/process. RFCs are tracked as issues in this repository with the `rfc` label, accepted after a minimum 4-week public comment period and consensus review.
