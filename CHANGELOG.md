## 6.0.1 — Telegram utilities expansion

- Added `.تفاصيل الرسالة` to inspect replied-message metadata.
- Added `.تفاعلات الرسالة` to summarize visible reactions.
- Added `.المثبتة [عدد]` to list pinned messages.
- Added `.احصاء الوسائط [عدد]` to count media types in recent messages.
- Added `.تصدير المحادثة [عدد]` to export recent chat messages to TXT.
- Extended the existing commands menu with section 35 without reordering previous sections.

# Changelog — 𝟕𝟕𝟕 RTHON (@Source_R777 Edition)

## [4.0.0] — Complete Rebrand, Security Hardening & GitHub Release Package
- Migrated full package from legacy `zthon` to `rthon` and assets namespace to `TRalls/media/`.
- Consolidated all developer ownership, credits, and permissions exclusively to `@QQCQQC` and channel `@Source_R777` (`777`).
- Replaced all legacy branded images and videos with custom `777 RTHON | @Source_R777` branding assets.
- Removed all hidden Base64 forced channel-join backdoors (`ImportChatInviteRequest`) and silent startup `JoinChannelRequest`.
- Replaced unsafe `exec()` calculator with safe AST math evaluator and removed runtime `.py` file mutation (`checkplugins`).
- Fixed bugs in `حساب العمر.py`, `بوت الحمايه.py`, and `inlinebot.py`.
- Added modern `Dockerfile`, `.github/workflows/ci.yml`, hardened `.gitignore`, `.env.example`, and automated test suite.
