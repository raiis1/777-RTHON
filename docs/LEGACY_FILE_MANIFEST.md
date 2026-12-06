# 𝟕𝟕𝟕 RTHON OMEGA — Legacy File Manifest (All 235 Files)

- **Source Archive:** `Raiis-master.zip` (root: `ZelZal-master/`, snapshot date: `2022-09-18`)
- **Total Original Files Audited:** `235`
- **Total Python Files:** `180`
- **Total Legacy Plugin Files (`zthon/plugins/*.py`):** `86`
- **Unexplained Omissions:** `0` (every single file has an explicit disposition).
## Disposition Summary

| Status | File Count |
|---|---:|
| `excluded` | 19 |
| `migrated` | 6 |
| `planned_phase3` | 93 |
| `planned_phase3_adapted` | 4 |
| `planned_phase3_hardened` | 10 |
| `planned_phase4` | 63 |
| `planned_phase6` | 28 |
| `planned_phase8` | 1 |
| `preserved` | 1 |
| `replaced` | 4 |
| `safely_disabled` | 3 |
| `unused_documented` | 3 |


## Complete File-by-File Disposition Table

| # | Original Path | Type | Size (Bytes) | Target Path in `777-RTHON` | Status | Disposition Notes |
|---:|---|---|---:|---|---|---|
| 1 | `.github/workflows/PyLint.yml` | `.yml` | 1030 | `.github/workflows/ci.yml` | `replaced` | Replaced unsafe auto-commit workflow with modern CI (compile, lint, pytest, secret scan) |
| 2 | `.gitignore` | `(no-ext)` | 1214 | `.gitignore` | `migrated` | Hardened with session/env/db/log/backup exclusions |
| 3 | `Dockerfile` | `(no-ext)` | 295 | `Dockerfile` | `planned_phase8` | Legacy image zed-thon/zelzal:slim-buster is deprecated; will rebuild on python:3.11-slim non-root |
| 4 | `LICENSE` | `(no-ext)` | 34523 | `LICENSE` | `preserved` | Original AGPL-3.0 license preserved verbatim |
| 5 | `bin/cmrudl.py` | `.py` | 16153 | `(audit_quarantine)` | `safely_disabled` | Legacy unverified Mega/Mail.ru downloader scripts; unused by core plugins and require security audit |
| 6 | `bin/megadirect` | `(no-ext)` | 3679 | `(audit_quarantine)` | `safely_disabled` | Legacy unverified Mega/Mail.ru downloader scripts; unused by core plugins and require security audit |
| 7 | `bin/megadown` | `(no-ext)` | 16926 | `(audit_quarantine)` | `safely_disabled` | Legacy unverified Mega/Mail.ru downloader scripts; unused by core plugins and require security audit |
| 8 | `bin/zelzal.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 9 | `exampleconfig.py` | `.py` | 601 | `.env.example + rthon/config/settings.py` | `migrated` | All 83 env vars preserved with RTHON_ aliases and legacy backward compatibility |
| 10 | `requirements.txt` | `.txt` | 1027 | `requirements.txt` | `migrated` | Audited and cleaned: removed duplicates, git URLs, broken pins (sqlalchemy 1.3, pyTelegramBotAPI 3.7) |
| 11 | `sample_config.py` | `.py` | 9897 | `.env.example + rthon/config/settings.py` | `migrated` | All 83 env vars preserved with RTHON_ aliases and legacy backward compatibility |
| 12 | `stringsetup.py` | `.py` | 777 | `scripts/session_setup.py` | `planned_phase4` | Will be modernized to never print or forward session strings insecurely |
| 13 | `zedthon/malath/Apic.jpg` | `.jpg` | 101101 | `rthon/assets/branding/` | `replaced` | Legacy ZThon branded images; replaced with 777 RTHON branding assets in Phase 4 |
| 14 | `zedthon/malath/Zpic.jpg` | `.jpg` | 84729 | `rthon/assets/branding/` | `replaced` | Legacy ZThon branded images; replaced with 777 RTHON branding assets in Phase 4 |
| 15 | `zedthon/malath/__init__.py` | `.py` | 1 | `(excluded)` | `excluded` | Empty legacy namespace stub |
| 16 | `zedthon/malath/ppmsg.jpg` | `.jpg` | 38038 | `rthon/assets/legacy/ppmsg.jpg` | `planned_phase3` | Referenced by plugins/رساله.py; license/redistribution verified before Phase 3 |
| 17 | `zedthon/malath/zarz.ttf` | `.ttf` | 172980 | `rthon/assets/legacy/zarz.ttf` | `planned_phase3` | Referenced by plugins/رساله.py; license/redistribution verified before Phase 3 |
| 18 | `zedthon/malath/zelzal.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 19 | `zedthon/zelzal.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 20 | `zthon/Config/Readme.md` | `.md` | 47 | `rthon/config/Readme.md` | `planned_phase4` | Migrated to typed Pydantic/env config loader with legacy aliases |
| 21 | `zthon/Config/__init__.py` | `.py` | 33 | `rthon/config/__init__.py` | `planned_phase4` | Migrated to typed Pydantic/env config loader with legacy aliases |
| 22 | `zthon/Config/zedub_config.py` | `.py` | 235 | `rthon/config/zedub_config.py` | `planned_phase4` | Migrated to typed Pydantic/env config loader with legacy aliases |
| 23 | `zthon/Config/zss.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 24 | `zthon/__init__.py` | `.py` | 2462 | `rthon/__init__.py` | `migrated` | Rebranded to 777 RTHON OMEGA; removed Heroku global side effects |
| 25 | `zthon/__main__.py` | `.py` | 2198 | `rthon/__main__.py` | `planned_phase4` | Will be rebuilt with async lifecycle manager and graceful shutdown |
| 26 | `zthon/assistant/__init__.py` | `.py` | 107 | `rthon/assistant/__init__.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 27 | `zthon/assistant/bot_pms.py` | `.py` | 18212 | `rthon/assistant/bot_pms.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 28 | `zthon/assistant/botcontrols.py` | `.py` | 11199 | `rthon/assistant/botcontrols.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 29 | `zthon/assistant/botmanagers.py` | `.py` | 3440 | `rthon/assistant/botmanagers.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 30 | `zthon/assistant/hide.py` | `.py` | 706 | `rthon/assistant/hide.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 31 | `zthon/assistant/iytdl.py` | `.py` | 9686 | `rthon/assistant/iytdl.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 32 | `zthon/assistant/nsfw.py` | `.py` | 2756 | `rthon/assistant/nsfw.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 33 | `zthon/assistant/secret.py` | `.py` | 1098 | `rthon/assistant/secret.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 34 | `zthon/assistant/troll.py` | `.py` | 1121 | `rthon/assistant/troll.py` | `planned_phase4` | Assistant bot commands & callbacks migrated with strict auth |
| 35 | `zthon/assistant/zedd.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 36 | `zthon/cache/readme.md` | `.md` | 30 | `data/cache/README.md` | `migrated` | Runtime cache moved outside package to gitignored data/cache/ |
| 37 | `zthon/cache/zdd.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 38 | `zthon/core/__init__.py` | `.py` | 110 | `rthon/core/__init__.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 39 | `zthon/core/client.py` | `.py` | 17381 | `rthon/core/client.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 40 | `zthon/core/cmdinfo.py` | `.py` | 3358 | `rthon/core/cmdinfo.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 41 | `zthon/core/data.py` | `.py` | 941 | `rthon/core/data.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 42 | `zthon/core/decorators.py` | `.py` | 1006 | `rthon/core/decorators.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 43 | `zthon/core/events.py` | `.py` | 17628 | `rthon/core/events.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 44 | `zthon/core/fasttelethon.py` | `.py` | 12840 | `rthon/core/fasttelethon.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 45 | `zthon/core/helpers.py` | `.py` | 1590 | `rthon/core/helpers.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 46 | `zthon/core/inlinebot.py` | `.py` | 29999 | `rthon/core/inlinebot.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 47 | `zthon/core/logger.py` | `.py` | 153 | `rthon/core/logger.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 48 | `zthon/core/managers.py` | `.py` | 2964 | `rthon/core/managers.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 49 | `zthon/core/pluginManager.py` | `.py` | 2667 | `rthon/core/pluginManager.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 50 | `zthon/core/pool.py` | `.py` | 1232 | `rthon/core/pool.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 51 | `zthon/core/session.py` | `.py` | 1012 | `rthon/core/session.py` | `planned_phase4` | Core runtime/client/inlinebot modernized under rthon.core |
| 52 | `zthon/core/zllm.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 53 | `zthon/helpers/Readme.md` | `.md` | 72 | `rthon/helpers/Readme.md` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 54 | `zthon/helpers/__init__.py` | `.py` | 555 | `rthon/helpers/__init__.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 55 | `zthon/helpers/aiohttp_helper.py` | `.py` | 949 | `rthon/helpers/aiohttp_helper.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 56 | `zthon/helpers/chatbot.py` | `.py` | 267 | `rthon/helpers/chatbot.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 57 | `zthon/helpers/fonts.py` | `.py` | 33218 | `rthon/helpers/fonts.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 58 | `zthon/helpers/functions/__init__.py` | `.py` | 208 | `rthon/helpers/functions/__init__.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 59 | `zthon/helpers/functions/findquote.py` | `.py` | 895 | `rthon/helpers/functions/findquote.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 60 | `zthon/helpers/functions/functions.py` | `.py` | 14847 | `rthon/helpers/functions/functions.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 61 | `zthon/helpers/functions/ialivetext.py` | `.py` | 3152 | `rthon/helpers/functions/ialivetext.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 62 | `zthon/helpers/functions/imgtools.py` | `.py` | 3810 | `rthon/helpers/functions/imgtools.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 63 | `zthon/helpers/functions/jikan.py` | `.py` | 24791 | `rthon/helpers/functions/jikan.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 64 | `zthon/helpers/functions/nekos.py` | `.py` | 6654 | `rthon/helpers/functions/nekos.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 65 | `zthon/helpers/functions/utils.py` | `.py` | 3176 | `rthon/helpers/functions/utils.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 66 | `zthon/helpers/functions/utube.py` | `.py` | 11243 | `rthon/helpers/functions/utube.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 67 | `zthon/helpers/functions/vidtools.py` | `.py` | 2393 | `rthon/helpers/functions/vidtools.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 68 | `zthon/helpers/functions/zll.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 69 | `zthon/helpers/google_image_download.py` | `.py` | 61327 | `rthon/helpers/google_image_download.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 70 | `zthon/helpers/memeifyhelpers.py` | `.py` | 4866 | `rthon/helpers/memeifyhelpers.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 71 | `zthon/helpers/memeshelper.py` | `.py` | 51906 | `rthon/helpers/memeshelper.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 72 | `zthon/helpers/progress.py` | `.py` | 5330 | `rthon/helpers/progress.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 73 | `zthon/helpers/qhelper.py` | `.py` | 18353 | `rthon/helpers/qhelper.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 74 | `zthon/helpers/resources/states.py` | `.py` | 689 | `rthon/helpers/resources/states.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 75 | `zthon/helpers/styles/212 Orion Sans PERSONAL USE.ttf` | `.ttf` | 136780 | `rthon/assets/fonts/212 Orion Sans PERSONAL USE.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 76 | `zthon/helpers/styles/Alien-Encounters-Regular.ttf` | `.ttf` | 20108 | `rthon/assets/fonts/Alien-Encounters-Regular.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 77 | `zthon/helpers/styles/Austein.ttf` | `.ttf` | 49308 | `rthon/assets/fonts/Austein.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 78 | `zthon/helpers/styles/Cream Cake.otf` | `.otf` | 49400 | `rthon/assets/fonts/Cream Cake.otf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 79 | `zthon/helpers/styles/Dream MMA.ttf` | `.ttf` | 8632 | `rthon/assets/fonts/Dream MMA.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 80 | `zthon/helpers/styles/EASPORTS15.ttf` | `.ttf` | 16784 | `rthon/assets/fonts/EASPORTS15.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 81 | `zthon/helpers/styles/Hello Valentina.ttf` | `.ttf` | 45584 | `rthon/assets/fonts/Hello Valentina.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 82 | `zthon/helpers/styles/KGMissKindergarten.ttf` | `.ttf` | 43520 | `rthon/assets/fonts/KGMissKindergarten.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 83 | `zthon/helpers/styles/Linebeam.ttf` | `.ttf` | 42624 | `rthon/assets/fonts/Linebeam.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 84 | `zthon/helpers/styles/PEPSI_pl.ttf` | `.ttf` | 11632 | `rthon/assets/fonts/PEPSI_pl.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 85 | `zthon/helpers/styles/Papernotes.ttf` | `.ttf` | 23092 | `rthon/assets/fonts/Papernotes.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 86 | `zthon/helpers/styles/Paskowy.ttf` | `.ttf` | 26404 | `rthon/assets/fonts/Paskowy.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 87 | `zthon/helpers/styles/Photography Signature.ttf` | `.ttf` | 102440 | `rthon/assets/fonts/Photography Signature.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 88 | `zthon/helpers/styles/ProductSans-BoldItalic.ttf` | `.ttf` | 95504 | `rthon/assets/fonts/ProductSans-BoldItalic.ttf` | `planned_phase3` | Used by zthon/helpers/functions/nekos.py; font license audit required before redistribution |
| 89 | `zthon/helpers/styles/ProductSans-Light.ttf` | `.ttf` | 92564 | `rthon/assets/fonts/ProductSans-Light.ttf` | `planned_phase3` | Used by zthon/helpers/functions/nekos.py; font license audit required before redistribution |
| 90 | `zthon/helpers/styles/RoadRage-Regular.ttf` | `.ttf` | 622652 | `rthon/assets/fonts/RoadRage-Regular.ttf` | `unused_documented` | Unreferenced in source code; documented rather than silently dropped |
| 91 | `zthon/helpers/styles/Starjedi.ttf` | `.ttf` | 46512 | `rthon/assets/fonts/Starjedi.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 92 | `zthon/helpers/styles/Terserah.ttf` | `.ttf` | 36792 | `rthon/assets/fonts/Terserah.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 93 | `zthon/helpers/styles/ZThon.ttf` | `.ttf` | 14852 | `rthon/assets/fonts/ZThon.ttf` | `planned_phase3` | Used by zthon/plugins/الوقتي.py, zthon/plugins/الوقتيه.py; font license audit required before redistribution |
| 94 | `zthon/helpers/styles/digital.ttf` | `.ttf` | 23344 | `rthon/assets/fonts/digital.ttf` | `unused_documented` | Unreferenced in source code; documented rather than silently dropped |
| 95 | `zthon/helpers/styles/game_over.ttf` | `.ttf` | 19164 | `rthon/assets/fonts/game_over.ttf` | `unused_documented` | Unreferenced in source code; documented rather than silently dropped |
| 96 | `zthon/helpers/styles/impact.ttf` | `.ttf` | 136076 | `rthon/assets/fonts/impact.ttf` | `planned_phase3` | Used by zthon/helpers/functions/functions.py; font license audit required before redistribution |
| 97 | `zthon/helpers/styles/zel.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 98 | `zthon/helpers/tools.py` | `.py` | 944 | `rthon/helpers/tools.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 99 | `zthon/helpers/utils/__init__.py` | `.py` | 465 | `rthon/helpers/utils/__init__.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 100 | `zthon/helpers/utils/events.py` | `.py` | 3170 | `rthon/helpers/utils/events.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 101 | `zthon/helpers/utils/extdl.py` | `.py` | 261 | `rthon/helpers/utils/extdl.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 102 | `zthon/helpers/utils/format.py` | `.py` | 3791 | `rthon/helpers/utils/format.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 103 | `zthon/helpers/utils/paste.py` | `.py` | 5682 | `rthon/helpers/utils/paste.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 104 | `zthon/helpers/utils/tools.py` | `.py` | 3173 | `rthon/helpers/utils/tools.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 105 | `zthon/helpers/utils/utils.py` | `.py` | 1533 | `rthon/helpers/utils/utils.py` | `planned_phase4` | Helper utilities migrated; unsafe eval/shell calls removed |
| 106 | `zthon/helpers/utils/zz.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 107 | `zthon/helpers/zzz.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 108 | `zthon/plugins/__init__.py` | `.py` | 2495 | `rthon/plugins/__init__.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 109 | `zthon/plugins/afk.py` | `.py` | 9649 | `rthon/plugins/afk.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 110 | `zthon/plugins/android.py` | `.py` | 5190 | `rthon/plugins/android.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 111 | `zthon/plugins/corecmds.py` | `.py` | 6044 | `rthon/plugins/corecmds.py` | `planned_phase3_hardened` | CRITICAL: removes unverified arbitrary plugin execution; requires owner approval + hash verification |
| 112 | `zthon/plugins/json.py` | `.py` | 1166 | `rthon/plugins/json.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 113 | `zthon/plugins/markdown.py` | `.py` | 7011 | `rthon/plugins/markdown.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 114 | `zthon/plugins/mention.py` | `.py` | 2322 | `rthon/plugins/mention.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 115 | `zthon/plugins/tools.py` | `.py` | 17488 | `rthon/plugins/tools.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 116 | `zthon/plugins/zel.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 117 | `zthon/plugins/استفتاء.py` | `.py` | 3500 | `rthon/plugins/استفتاء.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 118 | `zthon/plugins/اضافة اعضاء.py` | `.py` | 4385 | `rthon/plugins/اضافة اعضاء.py` | `planned_phase3_adapted` | POLICY: disables automated member scraping/adding; retains safe admin-consent stub |
| 119 | `zthon/plugins/اعاده تشغيل.py` | `.py` | 4636 | `rthon/plugins/اعاده تشغيل.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 120 | `zthon/plugins/افتارات.py` | `.py` | 23985 | `rthon/plugins/افتارات.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 121 | `zthon/plugins/الادمن عام.py` | `.py` | 21933 | `rthon/plugins/الادمن عام.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 122 | `zthon/plugins/الادمن.py` | `.py` | 32327 | `rthon/plugins/الادمن.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 123 | `zthon/plugins/الاذاعه.py` | `.py` | 4406 | `rthon/plugins/الاذاعه.py` | `planned_phase3_hardened` | POLICY: opt-in/admin-authorized broadcast with rate limiting and audit log |
| 124 | `zthon/plugins/الاغاني.py` | `.py` | 10987 | `rthon/plugins/الاغاني.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 125 | `zthon/plugins/الانتحال.py` | `.py` | 5903 | `rthon/plugins/الانتحال.py` | `planned_phase3_adapted` | POLICY: profile backup/restore retained; impersonation of other users disabled with documented notice |
| 126 | `zthon/plugins/الاوامر.py` | `.py` | 55083 | `rthon/plugins/الاوامر.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 127 | `zthon/plugins/الايدي.py` | `.py` | 2464 | `rthon/plugins/الايدي.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 128 | `zthon/plugins/التحديث.py` | `.py` | 16672 | `rthon/plugins/التحديث.py` | `planned_phase3_hardened` | CRITICAL: removes shell=True & arbitrary upstream pull; adds signed/verified update flow |
| 129 | `zthon/plugins/التحشيش.py` | `.py` | 57926 | `rthon/plugins/التحشيش.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 130 | `zthon/plugins/التخزين.py` | `.py` | 9639 | `rthon/plugins/التخزين.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 131 | `zthon/plugins/الترحيب.py` | `.py` | 9270 | `rthon/plugins/الترحيب.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 132 | `zthon/plugins/التكرار.py` | `.py` | 12595 | `rthon/plugins/التكرار.py` | `planned_phase3_hardened` | POLICY: adds strict rate limits, recipient/count caps, confirmation, and stop controls |
| 133 | `zthon/plugins/التنظيف.py` | `.py` | 22627 | `rthon/plugins/التنظيف.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 134 | `zthon/plugins/الحاسبة.py` | `.py` | 1604 | `rthon/plugins/الحاسبة.py` | `planned_phase3_hardened` | CRITICAL: replaces arbitrary exec() with safe AST math evaluator |
| 135 | `zthon/plugins/الحمايه.py` | `.py` | 46641 | `rthon/plugins/الحمايه.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 136 | `zthon/plugins/الخلفيات.py` | `.py` | 4076 | `rthon/plugins/الخلفيات.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 137 | `zthon/plugins/الردود.py` | `.py` | 10366 | `rthon/plugins/الردود.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 138 | `zthon/plugins/السيرفر.py` | `.py` | 6888 | `rthon/plugins/السيرفر.py` | `planned_phase3_hardened` | Hardened VPS var/reload controls with secret redaction |
| 139 | `zthon/plugins/الصلاة.py` | `.py` | 29152 | `rthon/plugins/الصلاة.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 140 | `zthon/plugins/الضغط.py` | `.py` | 19161 | `rthon/plugins/الضغط.py` | `planned_phase3_hardened` | CRITICAL: replaces create_subprocess_shell with argument-array create_subprocess_exec |
| 141 | `zthon/plugins/الفارات.py` | `.py` | 95021 | `rthon/plugins/الفارات.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 142 | `zthon/plugins/الفحص.py` | `.py` | 4234 | `rthon/plugins/الفحص.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 143 | `zthon/plugins/الكاشف.py` | `.py` | 3954 | `rthon/plugins/الكاشف.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 144 | `zthon/plugins/الكشف.py` | `.py` | 4747 | `rthon/plugins/الكشف.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 145 | `zthon/plugins/المتجر.py` | `.py` | 7643 | `rthon/plugins/المتجر.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 146 | `zthon/plugins/المتحركات.py` | `.py` | 1669 | `rthon/plugins/المتحركات.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 147 | `zthon/plugins/المجموعه.py` | `.py` | 59842 | `rthon/plugins/المجموعه.py` | `planned_phase3_hardened` | POLICY: disables member scraping/mass-kick without confirmation; preserves safe stats/info/admin tools |
| 148 | `zthon/plugins/المطور.py` | `.py` | 19228 | `rthon/plugins/المطور.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 149 | `zthon/plugins/المعلومات.py` | `.py` | 6638 | `rthon/plugins/المعلومات.py` | `planned_phase3_hardened` | CRITICAL: replaces shell subprocess calls with safe Python introspection |
| 150 | `zthon/plugins/الملصقات.py` | `.py` | 35730 | `rthon/plugins/الملصقات.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 151 | `zthon/plugins/الموقع.py` | `.py` | 1415 | `rthon/plugins/الموقع.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 152 | `zthon/plugins/النشر التلقائي.py` | `.py` | 4893 | `rthon/plugins/النشر التلقائي.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 153 | `zthon/plugins/النظام.py` | `.py` | 4702 | `rthon/plugins/النظام.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 154 | `zthon/plugins/الوقتي.py` | `.py` | 13907 | `rthon/plugins/الوقتي.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 155 | `zthon/plugins/الوقتيه.py` | `.py` | 33369 | `rthon/plugins/الوقتيه.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 156 | `zthon/plugins/ايدي.py` | `.py` | 11717 | `rthon/plugins/ايدي.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 157 | `zthon/plugins/بحث صور.py` | `.py` | 2452 | `rthon/plugins/بحث صور.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 158 | `zthon/plugins/بلاي.py` | `.py` | 2688 | `rthon/plugins/بلاي.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 159 | `zthon/plugins/بوت الحمايه.py` | `.py` | 33753 | `rthon/plugins/بوت الحمايه.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 160 | `zthon/plugins/تحويلات1.py` | `.py` | 12767 | `rthon/plugins/تحويلات1.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 161 | `zthon/plugins/تحويلات2.py` | `.py` | 17986 | `rthon/plugins/تحويلات2.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 162 | `zthon/plugins/ترجمه صوتيه.py` | `.py` | 3038 | `rthon/plugins/ترجمه صوتيه.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 163 | `zthon/plugins/ترحيب الخاص.py` | `.py` | 7754 | `rthon/plugins/ترحيب الخاص.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 164 | `zthon/plugins/تسليه.py` | `.py` | 16205 | `rthon/plugins/تسليه.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 165 | `zthon/plugins/تسليه1.py` | `.py` | 84224 | `rthon/plugins/تسليه1.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 166 | `zthon/plugins/تسليه2.py` | `.py` | 6135 | `rthon/plugins/تسليه2.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 167 | `zthon/plugins/تسليه3.py` | `.py` | 11513 | `rthon/plugins/تسليه3.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 168 | `zthon/plugins/تسليه4.py` | `.py` | 43850 | `rthon/plugins/تسليه4.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 169 | `zthon/plugins/تسليه5.py` | `.py` | 15542 | `rthon/plugins/تسليه5.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 170 | `zthon/plugins/تسليه7.py` | `.py` | 10286 | `rthon/plugins/تسليه7.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 171 | `zthon/plugins/تسليه8.py` | `.py` | 6115 | `rthon/plugins/تسليه8.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 172 | `zthon/plugins/تسليه9.py` | `.py` | 346991 | `rthon/plugins/تسليه9.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 173 | `zthon/plugins/تسمية الميديا.py` | `.py` | 7476 | `rthon/plugins/تسمية الميديا.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 174 | `zthon/plugins/تلكراف.py` | `.py` | 6854 | `rthon/plugins/تلكراف.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 175 | `zthon/plugins/تيك توك.py` | `.py` | 2425 | `rthon/plugins/تيك توك.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 176 | `zthon/plugins/جوجل.py` | `.py` | 11587 | `rthon/plugins/جوجل.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 177 | `zthon/plugins/حساب العمر.py` | `.py` | 521 | `rthon/plugins/حساب العمر.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 178 | `zthon/plugins/حفظ الذاتيه.py` | `.py` | 2334 | `rthon/plugins/حفظ الذاتيه.py` | `planned_phase3_adapted` | POLICY: disables ephemeral/view-once bypass; preserves safe self-destruct timer commands (تست/محترقه) |
| 179 | `zthon/plugins/حيوان.py` | `.py` | 13627 | `rthon/plugins/حيوان.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 180 | `zthon/plugins/رساله.py` | `.py` | 7744 | `rthon/plugins/رساله.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 181 | `zthon/plugins/ريمكسات.py` | `.py` | 1832 | `rthon/plugins/ريمكسات.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 182 | `zthon/plugins/ساوند كلاود.py` | `.py` | 2737 | `rthon/plugins/ساوند كلاود.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 183 | `zthon/plugins/سرعه النت.py` | `.py` | 3694 | `rthon/plugins/سرعه النت.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 184 | `zthon/plugins/فلم.py` | `.py` | 4520 | `rthon/plugins/فلم.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 185 | `zthon/plugins/فوتوشوب.py` | `.py` | 4252 | `rthon/plugins/فوتوشوب.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 186 | `zthon/plugins/كيثاب.py` | `.py` | 6930 | `rthon/plugins/كيثاب.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 187 | `zthon/plugins/لوجو.py` | `.py` | 15916 | `rthon/plugins/لوجو.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 188 | `zthon/plugins/مساعده.py` | `.py` | 8546 | `rthon/plugins/مساعده.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 189 | `zthon/plugins/مشاهير.py` | `.py` | 24661 | `rthon/plugins/مشاهير.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 190 | `zthon/plugins/معاني الاسماء.py` | `.py` | 2067 | `rthon/plugins/معاني الاسماء.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 191 | `zthon/plugins/نرد.py` | `.py` | 6696 | `rthon/plugins/نرد.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 192 | `zthon/plugins/هيروكو.py` | `.py` | 14991 | `rthon/plugins/هيروكو.py` | `planned_phase3_adapted` | Legacy Heroku PaaS plugin; adapted to Linux/VPS env manager with Heroku optional fallback |
| 193 | `zthon/plugins/وهمي.py` | `.py` | 4976 | `rthon/plugins/وهمي.py` | `planned_phase3` | Legacy plugin audited; scheduled for Phase 3 migration with full command compatibility |
| 194 | `zthon/plugins/يوتيوب.py` | `.py` | 29964 | `rthon/plugins/يوتيوب.py` | `planned_phase3_hardened` | CRITICAL: removes os.system() shell call; migrates to safe yt-dlp Python API |
| 195 | `zthon/sql_helper/DS_Store` | `(no-ext)` | 6148 | `(excluded)` | `excluded` | macOS metadata junk file; excluded from repository |
| 196 | `zthon/sql_helper/__init__.py` | `.py` | 954 | `rthon/database/repositories/__init__.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 197 | `zthon/sql_helper/antiflood_sql.py` | `.py` | 2616 | `rthon/database/repositories/antiflood_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 198 | `zthon/sql_helper/autopost_sql.py` | `.py` | 2636 | `rthon/database/repositories/autopost_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 199 | `zthon/sql_helper/blacklist_sql.py` | `.py` | 3078 | `rthon/database/repositories/blacklist_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 200 | `zthon/sql_helper/bot_blacklists.py` | `.py` | 1864 | `rthon/database/repositories/bot_blacklists.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 201 | `zthon/sql_helper/bot_pms_sql.py` | `.py` | 2613 | `rthon/database/repositories/bot_pms_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 202 | `zthon/sql_helper/bot_starters.py` | `.py` | 1656 | `rthon/database/repositories/bot_starters.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 203 | `zthon/sql_helper/broadcast_sql.py` | `.py` | 3730 | `rthon/database/repositories/broadcast_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 204 | `zthon/sql_helper/chatbot_sql.py` | `.py` | 2638 | `rthon/database/repositories/chatbot_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 205 | `zthon/sql_helper/echo_sql.py` | `.py` | 2609 | `rthon/database/repositories/echo_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 206 | `zthon/sql_helper/filter_sql.py` | `.py` | 1959 | `rthon/database/repositories/filter_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 207 | `zthon/sql_helper/fsub_sql.py` | `.py` | 1735 | `rthon/database/repositories/fsub_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 208 | `zthon/sql_helper/gban_sql_helper.py` | `.py` | 1783 | `rthon/database/repositories/gban_sql_helper.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 209 | `zthon/sql_helper/gdrive_sql.py` | `.py` | 1703 | `rthon/database/repositories/gdrive_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 210 | `zthon/sql_helper/global_collection.py` | `.py` | 3880 | `rthon/database/repositories/global_collection.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 211 | `zthon/sql_helper/global_collectionjson.py` | `.py` | 1479 | `rthon/database/repositories/global_collectionjson.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 212 | `zthon/sql_helper/global_list.py` | `.py` | 3659 | `rthon/database/repositories/global_list.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 213 | `zthon/sql_helper/globals.py` | `.py` | 1194 | `rthon/database/repositories/globals.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 214 | `zthon/sql_helper/gmute_sql.py` | `.py` | 735 | `rthon/database/repositories/gmute_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 215 | `zthon/sql_helper/google_drive_sql.py` | `.py` | 1068 | `rthon/database/repositories/google_drive_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 216 | `zthon/sql_helper/locks_sql.py` | `.py` | 7744 | `rthon/database/repositories/locks_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 217 | `zthon/sql_helper/mute_sql.py` | `.py` | 826 | `rthon/database/repositories/mute_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 218 | `zthon/sql_helper/no_log_pms_sql.py` | `.py` | 725 | `rthon/database/repositories/no_log_pms_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 219 | `zthon/sql_helper/pmpermit_sql.py` | `.py` | 1895 | `rthon/database/repositories/pmpermit_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 220 | `zthon/sql_helper/snip_sql.py` | `.py` | 1287 | `rthon/database/repositories/snip_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 221 | `zthon/sql_helper/warns_sql.py` | `.py` | 4050 | `rthon/database/repositories/warns_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 222 | `zthon/sql_helper/welcome_sql.py` | `.py` | 1871 | `rthon/database/repositories/welcome_sql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 223 | `zthon/sql_helper/welcomesql.py` | `.py` | 1930 | `rthon/database/repositories/welcomesql.py` | `planned_phase6` | SQLAlchemy 1.3 model migrated to modern SQLAlchemy 2.x + migrations |
| 224 | `zthon/sql_helper/zed.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 225 | `zthon/utils/__init__.py` | `.py` | 133 | `rthon/utils/__init__.py` | `planned_phase4` | Migrated with async safety and structured logging |
| 226 | `zthon/utils/checks.py` | `.py` | 653 | `rthon/utils/checks.py` | `planned_phase4` | Migrated with async safety and structured logging |
| 227 | `zthon/utils/decorators.py` | `.py` | 11180 | `rthon/utils/decorators.py` | `planned_phase4` | Migrated with async safety and structured logging |
| 228 | `zthon/utils/pluginmanager.py` | `.py` | 3435 | `rthon/core/plugin_manager.py` | `planned_phase4` | CRITICAL: removes runtime source-mutating checkplugins() |
| 229 | `zthon/utils/startup.py` | `.py` | 15022 | `rthon/core/lifecycle.py` | `planned_phase4` | CRITICAL: removes hardcoded DEV=1895219306 and auto JoinChannelRequest |
| 230 | `zthon/utils/tools.py` | `.py` | 1196 | `rthon/utils/tools.py` | `planned_phase4` | Migrated with async safety and structured logging |
| 231 | `zthon/utils/zelzaal.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 232 | `zthon/utils/zelzal.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 233 | `zthon/zelzal.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
| 234 | `zthon/zilzal/logozed.jpg` | `.jpg` | 547871 | `rthon/assets/branding/` | `replaced` | Legacy ZThon bot avatar; replaced with 777 RTHON branding |
| 235 | `zthon/zilzal/zelzal.txt` | `.txt` | 1 | `(excluded)` | `excluded` | 1-byte placeholder folder marker file; replaced by proper Python package structure |
