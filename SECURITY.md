# Security Policy — 𝟕𝟕𝟕 RTHON OMEGA

## Supported Versions

| Version | Status |
|---|---|
| `4.0.x` (`rthon` OMEGA) | Active development & security updates |
| `<= 3.1.1` (legacy `zthon` / `ZelZal`) | End of life — contains known RCE/shell/session vulnerabilities |

## Non-Negotiable Security Guarantees

1. **Zero Secrets in Git:** `.env`, `*.session`, `*.session-journal`, private keys, local databases, logs, and backups are strictly gitignored and scanned in CI.
2. **No Runtime Code Mutation:** Legacy `checkplugins()` (which rewrote `.py` source files on disk) is permanently removed.
3. **No Arbitrary Code Execution:** Legacy `eval()`/`exec()` calculators and shell-interpolated subprocesses (`os.system`, `shell=True`) are prohibited.
4. **No Untrusted Plugin Execution:** External plugins cannot be downloaded and executed automatically; explicit owner approval, integrity verification, and audit logging are mandatory.
5. **Privacy & Platform Compliance:**
   - No bypassing Telegram view-once/TTL ephemeral media protections.
   - No silent forced channel joins or hardcoded third-party developer IDs.
   - No automated member scraping, unsolicited mass-spam, or user impersonation.
6. **Authenticated Backup Encryption:** Backups are encrypted using `cryptography` (Fernet/AES-GCM) with a key supplied externally via environment variable — never hardcoded and never Base64 obfuscation.

## Reporting a Vulnerability

Please report security issues privately via GitHub Security Advisories on your repository rather than opening a public issue containing exploit details or credentials.
