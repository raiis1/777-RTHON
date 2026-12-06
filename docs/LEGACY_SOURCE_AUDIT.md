# 𝟕𝟕𝟕 RTHON OMEGA — Forensic Legacy Source Audit (Phase 1)

- **Audited Archive:** `Raiis-master.zip`
- **Original Root / Package:** `ZelZal-master/` (`zthon/` v`3.1.1`)
- **Snapshot Timestamp:** `2022-09-18`
- **Target Rebuilt Brand:** `𝟕𝟕𝟕 RTHON OMEGA` (Python package: `rthon`, GitHub repo: `777-RTHON`)
- **License Found:** GNU Affero General Public License v3.0 (`AGPL-3.0`) — preserved verbatim.

---

## 1. Executive Architecture Summary

The legacy codebase (`zthon` v3.1.1) is a monolithic Telethon MTProto userbot coupled with an inline/assistant Telegram Bot (`zedub.tgbot`), originally derived from CatUserbot / ZThon and engineered primarily for **Heroku PaaS** deployment (`heroku3`, ephemeral filesystem, `postgres://` URI patching).

### Entry Points & Startup Sequence (`zthon/__init__.py` → `zthon/__main__.py`)
1. `zthon/Config/zedub_config.py` switches between `sample_config.py` (when `ENV=True`) or a local `config.py`.
2. `zthon/core/session.py` instantiates two `ZedUserBotClient` instances immediately at **import time**:
   - `zedub` (userbot via `StringSession` or local `"zelzal"` session)
   - `zedub.tgbot` (assistant bot via `.start(bot_token=...)` synchronously at import time!).
3. `zthon/sql_helper/__init__.py` opens a synchronous SQLAlchemy `1.3.23` scoped session at import time against `Config.DB_URI`.
4. `zthon/__main__.py` runs `setup_bot()`, `mybot()` (configures inline mode via `@BotFather` conversation), `saves()`, `verifyLoggerGroup()`, `load_plugins("plugins")`, `load_plugins("assistant")`, `add_bot_to_logger_group(...)`, and `startupmessage()`.

---

## 2. Critical Security & Compliance Findings

| Severity | Finding | Exact Legacy Location | Technical Impact | Remediation in `777-RTHON` |
|---|---|---|---|---|
| **CRITICAL** | **Arbitrary Code Execution (`exec`)** | `zthon/plugins/الحاسبة.py` | Calculator executes user text via `aexec(f"print({cmd})", event)`. | Replace with strict AST mathematical expression evaluator (no `eval`/`exec`). |
| **CRITICAL** | **Runtime Source-File Mutation** | `zthon/utils/pluginmanager.py` (`checkplugins`) | Opens and rewrites every plugin `.py` file on disk during startup. | Remove `checkplugins()` completely; plugins are read-only at runtime. |
| **CRITICAL** | **Silent Forced Channel Joins & Hardcoded External Dev ID** | `zthon/utils/startup.py` (`DEV = 1895219306`, `JoinChannelRequest("@zedthon")`, `JoinChannelRequest("@zed_thon")`) | Automatically joins third-party channels on startup and embeds an external user ID across 10+ plugins. | Remove forced channel joins and hardcoded external IDs; use owner-configured `OWNER_ID`. |
| **CRITICAL** | **Unverified Arbitrary Plugin Execution** | `zthon/plugins/corecmds.py` (`.نصب`) | Downloads and executes arbitrary `.py` files replied to in Telegram without signature or hash checks. | Require explicit owner approval, allowlist/integrity hash check, static AST check, and audit logging. |
| **CRITICAL** | **Command Injection via Shell Subprocesses** | `zthon/plugins/يوتيوب.py` (`os.system`), `التحديث.py`, `الضغط.py`, `المعلومات.py` (`create_subprocess_shell`) | User/media arguments interpolated into shell strings. | Replace with `asyncio.create_subprocess_exec` argument arrays and native Python APIs (`yt-dlp`). |
| **CRITICAL** | **Unsafe `eval()` Usage** | `zthon/helpers/functions/functions.py` | Evaluates dynamic expressions unsafely. | Replace with `ast.literal_eval` or explicit parser. |
| **HIGH** | **Insecure Session Exposure** | `stringsetup.py` | Prints `StringSession` in plaintext to stdout and forwards it to Saved Messages. | Build secure local-only session setup with strict `0600` permissions and redaction. |
| **HIGH** | **Privacy / Anti-Abuse Policy Violations** | `حفظ الذاتيه.py` (view-once bypass), `اضافة اعضاء.py` & `المجموعه.py` (scraping/forced adding), `الانتحال.py` (impersonation), `التكرار.py` & `الاذاعه.py` (unbounded spam) | Risks immediate Telegram account ban and violates user privacy. | Disable ephemeral bypass, scraping, and impersonation; retain safe commands (timers, profile restore, rate-limited opt-in broadcast/admin tools). |
| **HIGH** | **Unsafe GitHub Actions Auto-Commit** | `.github/workflows/PyLint.yml` | Uses deprecated `@v2` actions and auto-commits with `--no-verify` under a legacy author email. | Replaced in Step 1 with `.github/workflows/ci.yml` (compile, lint, pytest, secret scan). |
| **HIGH** | **Obsolete / Broken Dependencies** | `requirements.txt`, `Dockerfile` | `sqlalchemy==1.3.23`, `pyTelegramBotAPI==3.7.7`, `googletrans==4.0.0-rc1`, duplicate `fontTools`/`fonttools`, duplicate `yt_dlp` + git URL, deprecated `youtube_dl`, `slim-buster` base image. | Audited and replaced with modern Python 3.10+ pinned core deps and optional extras. |

---

## 3. Command Collisions & Code Quality Issues Discovered

AST analysis across all 180 Python files identified **536 total handler registrations** (463 userbot commands, 6 assistant commands, 25 automatic watchers, 40 callback queries, 2 inline queries) expanding to **521 trigger/alias rows** (**506** distinct triggers).

### Verified Duplicate / Colliding Patterns
1. **`ftoi$`** registered twice: `zthon/plugins/تحويلات1.py:124` and `zthon/plugins/تحويلات2.py:301`.
2. **`ساوند`** registered twice: `zthon/plugins/ساوند كلاود.py:29` and `zthon/plugins/يوتيوب.py:535`.
3. **`فلم`** registered twice: `zthon/plugins/المتجر.py:201` and `zthon/plugins/فلم.py:102`.
4. **`طائره$`** registered twice: `zthon/plugins/تسليه.py:353` and `zthon/plugins/تسليه3.py:199`.
5. **`قلب$`** registered twice: `zthon/plugins/تسليه2.py:80` and `zthon/plugins/تسليه5.py:73`.
6. **`متحركه`** collides between `zthon/plugins/المتحركات.py:26` and `zthon/plugins/تحويلات1.py:338`.
7. **`متحرك`** collides between `zthon/plugins/الملصقات.py:673` and `zthon/plugins/تحويلات2.py:455`.
8. **`❤️`** registered **3 times identically** in `zthon/plugins/تسليه9.py` (lines 847, 1054, 1261).
9. **Overly Greedy Catch-All Regexes:** `اضف (.*)` (`الفارات.py:94`), `حذف(?:\s|$)([\s\S]*)` (`الفارات.py:376`), and `الغاء ([\s\S]*)` (`الوقتي.py:178`) intercept more specific commands in other plugins depending on load order.

---

## 4. Database Inventory (`zthon/sql_helper/` — 27 Modules, 29 Tables)

All 27 legacy SQLAlchemy helper modules were inspected:
`antiflood`, `post`, `blacklist`, `bot_blacklist`, `bot_pms_data`, `bot_starters`, `catbroadcast`, `chatbot`, `echos`, `catfilters`, `forceSubscribe`, `gban`, `catgdrive`, `cat_globalcollection`, `cat_globalcollectionjson`, `catglobal_list`, `globals`, `gmute`, `gdrive`, `permissions`, `restrictions`, `mute`, `no_log_pms`, `pmpermit_sql`, `catsnip`, `warns`, `warn_settings`, `catwelcome`, `joinwelcome`.

- **Issue:** Uses legacy SQLAlchemy `1.3.23` (`declarative_base` + synchronous `scoped_session` blocking the asyncio loop), zero Alembic migrations, and stores `GoogleDriveCreds` unencrypted in DB.
- **Migration Plan (Phase 6):** Migrate to SQLAlchemy 2.x async/repository layer supporting both SQLite (`rthon.db`) and PostgreSQL with Alembic migrations and encrypted backup/restore.

---

## 5. Configuration Inventory

- **`sample_config.py`** defines **83 environment variables** and **89 `Config` attributes**.
- All 83 legacy variable names are preserved as backward-compatible aliases in `.env.example`, alongside the new standardized `RTHON_` prefix for new settings.

---

## 6. Assets & Unverified Binaries Audit

- **Placeholder/Junk Files Excluded:** `zthon/sql_helper/DS_Store` (macOS junk) and 13 one-byte `*.txt` folder markers (`zelzal.txt`, `zel.txt`, etc.).
- **Legacy Branded Images:** `zedthon/malath/Apic.jpg`, `Zpic.jpg`, and `zthon/zilzal/logozed.jpg` contain old `ZThon` branding and will be replaced with `𝟕𝟕𝟕 RTHON` branding.
- **Fonts (`zthon/helpers/styles/`):** 19 fonts are referenced (`الوقتيه.py`, `الوقتي.py`, `nekos.py`, `functions.py`), while 3 (`RoadRage-Regular.ttf`, `digital.ttf`, `game_over.ttf`) are unreferenced and documented in the manifest. Font redistribution rights must be verified before bundling into public releases.
- **Binaries (`bin/cmrudl.py`, `bin/megadirect`, `bin/megadown`):** Quarantined/safely disabled pending audit (not referenced by active plugins).

---

## 7. Phased Modernization Roadmap

- **Step 1 (Current — Completed):** Phase 1 Forensic Audit + Phase 2 Exact Command/Event Extraction + GitHub Repository Foundation (`README.md`, `LICENSE`, `.gitignore`, `.env.example`, `pyproject.toml`, `requirements.txt`, `SECURITY.md`, `CHANGELOG.md`, CI workflow, `rthon/__init__.py`, automated Step 1 tests).
- **Step 2 (Next):** Phase 4 + Phase 5 + Phase 6 Core Architecture (`rthon/config/`, `rthon/core/`, deterministic Command Registry, secure Plugin Manager, SQLAlchemy 2.x Database Layer & Migrations).
- **Step 3:** Phase 3 Plugin Migration (Batch-by-batch migration of all 86 plugins + assistant + inlinebot with compatibility tests).
- **Step 4:** Phase 8 + Phase 10 Linux Deployment (`install.sh`, `systemd` unit, CLI, encrypted backup/restore, full mock integration & security test suite).
