# Contributing to Alethea Protocol

Alethea is an open standard. The specification, the reference POC, and the JSON-LD examples in this repository accept external contributions.

## What this repo contains

- **`spec/`** — The protocol specification, versioned, published under CC-BY 4.0.
- **`spec/examples/`** — JSON-LD payloads illustrating common scenarios.
- **`schemas/`** — SVG diagrams of the protocol, also CC-BY 4.0.
- **`poc/`** — Reference POC for the content-fingerprint piece (FastAPI, AGPLv3).

The website source code (`aletheaprotocol.com`) lives in a separate repository and is not part of the protocol itself.

## How to contribute

### Issues

Three templates are available when opening an issue:

- **Bug** — something is broken in the POC, the examples, or the spec text.
- **RFC** — proposal to change the specification (new field, role, chain profile, identity standard, etc.). Goes through the public process at https://aletheaprotocol.com/process.
- **Free-form** — questions, clarifications, anything else.

For **security issues**, do not open a public issue. See [`SECURITY.md`](../SECURITY.md) and write to `security@aletheaprotocol.com`.

### Pull requests

- Fork, branch from `main`, push, open a PR against `main`.
- PR description should explain the **why** more than the **what**.
- For the POC: manual tests listed in `poc/README.md` must pass.
- For the spec: edits to `spec/v0.1.md` should be paired with corresponding entries in `spec/CHANGELOG.md` and updated examples if relevant.

### Non-code contributions

- **Parallel implementations.** Port the POC to another language (Rust, Go, JS) or implement an Alethea profile on a different chain. Open an issue first to coordinate.
- **Cryptographic review, security audit, peer review.** Highly welcome. Reach out to security@aletheaprotocol.com.
- **Field pilots.** Organizations that want to integrate Alethea in production. Contact via https://aletheaprotocol.com/contact.
- **Translations.** The spec is canonical in English. Translations into other languages are welcome as PRs adding `spec/v0.1.<lang>.md`.

## RFC process

Substantial changes to the specification go through the RFC process described at https://aletheaprotocol.com/process. Summary:

1. Open an issue using the **RFC** template — describe motivation, detailed design, security implications, alternatives.
2. Public comment period of at least **4 weeks**.
3. Technical review by core contributors. Decision criteria: alignment with the protocol vision, backwards compatibility, security, simplicity. Consensus, not vote.
4. Outcome: **Accepted**, **Rejected** (with written rationale), or **Deferred**. All decisions public.
5. If accepted, the RFC is merged at the next minor version. Examples updated. `spec/CHANGELOG.md` updated.

## Code of conduct

Respectful, professional. Technical criticism encouraged, personal attacks not. Report abuse to `hello@aletheaprotocol.com` or `security@aletheaprotocol.com`. See [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md).

## Licensing

By contributing, you agree that your contribution is licensed under:

- **AGPLv3** for code contributions (POC, future SDKs).
- **CC-BY 4.0** for specification contributions (spec, examples, schemas).

You retain copyright. A Contributor License Agreement (CLA) will be introduced once the project moves to a neutral foundation, to enable rights transfer.

## Contact

- GitHub Issues — preferred for spec and POC.
- `hello@aletheaprotocol.com` — general contact.
- `security@aletheaprotocol.com` — security and sensitive matters.
