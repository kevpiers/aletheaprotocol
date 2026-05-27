# Alethea Protocol

> An open standard for digital trust. Binds a verified human identity to digital content via a cryptographic signature, recorded on a tamper-proof public registry.

[![Spec](https://img.shields.io/badge/spec-v0.1%20draft-blue)](./spec/v0.1.md)
[![Spec license](https://img.shields.io/badge/spec-CC--BY%204.0-green)](./LICENSE)
[![POC license](https://img.shields.io/badge/POC-AGPLv3-orange)](./LICENSE)

**Live site:** https://aletheaprotocol.com — manifesto, full prose specification, use cases, governance, live POC.

## What this is

A protocol that answers a single question: **who, with a verified identity, takes responsibility for this digital content?**

It does not detect AI. It does not watermark. It does not replace existing provenance standards like C2PA. It adds the missing layer: a binding between a real human identity, verified to an international standard, and a digital content, recorded on a public registry that nobody can rewrite.

Five core concepts:

1. **Verified identity** — eIDAS substantial/high, NIST 800-63 IAL2/IAL3, ISO/IEC 29115 level 3+. Anonymous signing is rejected by design.
2. **Content fingerprints** — SHA-256, perceptual hashes (pHash, Chromaprint). Multiple algorithms, sliding-window matching, robust to recompression.
3. **Cryptographic signature** — Ed25519 or ECDSA P-256, JSON-LD canonical encoding (`AletheaSignature`).
4. **Signing roles** — `author`, `actor`, `witness`, `broadcaster`, `reclaim`. Each carries a different responsibility.
5. **Chain-agnostic registry** — Polygon, Base, Ethereum, Solana, or any registry meeting the eligibility criteria.

## Repository layout

```
spec/                   The protocol specification (versioned, CC-BY 4.0)
  v0.1.md               Current draft
  examples/             JSON-LD example signatures

schemas/                Standalone SVG diagrams of the protocol (CC-BY 4.0)
  tryptique.svg         The protocol in one image
  sign-flow.svg         The 8 steps of an Alethea signature
  reclaim-flow.svg      How a Reclaim propagates to derivative versions
  architecture-layers.svg  L0-L4 stack model
  role-graduated.svg    The 5 signing roles
  seal.svg              Alethea seal

poc/                    Reference POC for the content-fingerprint piece
  api/                  FastAPI service: pHash + Chromaprint + sliding-window matching
  README.md             How to run

.github/ISSUE_TEMPLATE/  Issue templates (bug, RFC for protocol changes)

LICENSE                 Dual: AGPLv3 for code (POC), CC-BY 4.0 for the spec
CODE_OF_CONDUCT.md
SECURITY.md             Responsible disclosure
docs/CONTRIBUTING.md    How to contribute (RFC process, PRs, translations)
```

## Spec status

- **v0.1** — draft, current. Stable enough to be discussed and reviewed; not stable enough to build production verifiers against. Breaking changes possible before v1.0.
- **v0.2** — planned (Q3 2026). Adds post-quantum migration path, `segmentsIndexHash` field for large content, refined verifier conformity profiles.
- **v1.0** — no date. Conditions: three independent reference implementations, one production verifier from a regulated industry, one peer-reviewed security analysis, one external standards body audit.

Full changelog: see [`spec/CHANGELOG.md`](./spec/CHANGELOG.md). Process: see [https://aletheaprotocol.com/process](https://aletheaprotocol.com/process).

## Quick reference — canonical signature

A complete Alethea signature is a JSON-LD object with this shape (see [`spec/examples/`](./spec/examples/) for full examples):

```json
{
  "@context": "https://aletheaprotocol.com/contexts/v0.1",
  "@type": "AletheaSignature",
  "signer": {
    "identity": "did:eidas-fr:abc123…",
    "identityLevel": "substantial",
    "identityProvider": "FranceConnect"
  },
  "content": {
    "fingerprints": {
      "sha256": "…",
      "phash": ["…"],
      "chromaprint": "…"
    }
  },
  "role": "author",
  "contextHash": "…",
  "timestamp": "2026-05-27T15:00:00Z",
  "signature": {
    "algorithm": "Ed25519",
    "value": "…"
  },
  "registry": {
    "chain": "polygon",
    "txHash": "0x…",
    "blockNumber": 71234567
  }
}
```

## Reference POC

The hardest technical part of the protocol — perceptual fingerprint matching robust to recompression and video trims — lives in [`poc/`](./poc/). It is a small FastAPI service that exposes `/sign` and `/verify` endpoints, computes SHA-256 + pHash + Chromaprint, and matches via sliding window.

Run locally:

```bash
cd poc
pip install -r requirements.txt
uvicorn api.main:app --reload
```

Live demo on the public site at https://aletheaprotocol.com/try.

The POC explicitly does **not** include: KYC integration, cryptographic signature ceremony, on-chain writes. Those are product-level integrations that depend on the deploying builder. The POC isolates the algorithmically hard piece.

## Licenses

- **Specification, schemas, manifesto, examples** — Creative Commons Attribution 4.0 (CC-BY 4.0). Reuse and modify freely with attribution.
- **POC and other code** — GNU AGPLv3.

See [`LICENSE`](./LICENSE).

## Contributing

Substantial changes to the protocol go through a public RFC process. See [`docs/CONTRIBUTING.md`](./docs/CONTRIBUTING.md) and https://aletheaprotocol.com/process.

For security disclosures, do not open a public issue. See [`SECURITY.md`](./SECURITY.md).

## Contact

- General: hello@aletheaprotocol.com
- Security: security@aletheaprotocol.com
- Site: https://aletheaprotocol.com
