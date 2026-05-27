# Security policy

Alethea Protocol is a trust protocol. Trust in the protocol depends on trust in the implementations, and trust in the implementations depends on the maintainers' responsiveness when security issues are reported. This document explains how to report.

## Reporting a vulnerability

If you have found a security issue in the Alethea Protocol specification, in the reference implementation (`poc/`), in the website code, or in any infrastructure under `aletheaprotocol.com`, please **do not** open a public GitHub issue.

Instead, email:

**`security@aletheaprotocol.com`** (preferred when active)
or
**`hello@aletheaprotocol.com`** (fallback)

We commit to:

- Acknowledge receipt within **48 hours**
- Provide a first triage and severity assessment within **7 days**
- Coordinate a disclosure timeline with you (default: 90 days, shorter for actively exploited issues)
- Credit you in the public disclosure unless you ask to remain anonymous

## What counts as a security issue

In scope:

- Cryptographic flaws in the specification (signature, hash construction, identity binding)
- Implementation flaws in the reference POC (`poc/api/`) or the verifier patterns described in `/protocol/specifications`
- Privacy issues (identity leak, metadata exposure beyond what the spec says)
- Trust bypass: ways to impersonate a signed identity, mass-forge signatures, or break the link between identity and content
- Web application vulnerabilities on the site (XSS, CSRF, auth bypass, server-side issues)
- Infrastructure issues affecting `aletheaprotocol.com` or its services

Out of scope:

- Best-practice suggestions without an actual exploit path
- Vulnerabilities in third-party services we use (report them to the vendor)
- Social engineering against project maintainers
- DDoS or denial of service that doesn't reveal a structural flaw
- Issues that require physical access to a user's device

## Responsible disclosure principles

We commit to acting in good faith. Reporters who follow this policy and act in good faith:

- Will not be subject to legal action by Alethea Protocol or its maintainers for their research
- Will be credited publicly when the issue is disclosed
- Will be informed of fixes and given time to verify before public disclosure

We ask you in return:

- Don't access, modify, or destroy data beyond what's needed to demonstrate the issue
- Don't use the issue to gain ongoing access
- Don't publicize the issue before we've had a reasonable opportunity to fix it
- Don't sell the issue to a third party before reporting it to us

## Severity classification

We use a simple four-tier scale, inspired by CVSS without the bureaucratic overhead.

| Tier | Meaning | Target response |
|---|---|---|
| **Critical** | Allows mass impersonation, signature forging, or full bypass of the identity-content binding | Patch within 7 days, then disclosure |
| **High** | Allows individual impersonation, targeted forgery, or significant privacy leak | Patch within 30 days |
| **Medium** | Reduces guarantees without breaking them, requires specific conditions | Patch within 90 days |
| **Low** | Hardening, best-practice misalignment, edge cases | Addressed in next planned release |

## Public disclosure log

Once mature, this section will list past advisories with CVE references where applicable.

(Currently empty — the project is in v0.1 draft and no advisories have been issued.)

---

Thank you for caring about the integrity of Alethea Protocol.
