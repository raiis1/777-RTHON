# 𝟕𝟕𝟕 RTHON OMEGA — Automatic Event, Inline & Callback Handlers

Total non-command event/inline/callback handlers extracted from source: **67**

| # | Category | Source File | Line | Event / Decorator | Function | Pattern / Data Filter | Target Migration Phase |
|---:|---|---|---:|---|---|---|---|
| 1 | `auto_event_handler` | `zthon/assistant/bot_pms.py` | 154 | `bot_cmd` | `bot_pms` | `(all matching events)` | Phase 4 (Core/Assistant) |
| 2 | `auto_event_handler` | `zthon/assistant/bot_pms.py` | 211 | `bot_cmd` | `bot_pms_edit` | `(all matching events)` | Phase 4 (Core/Assistant) |
| 3 | `auto_event_handler` | `zthon/assistant/bot_pms.py` | 262 | `events.MessageDeleted` | `handler` | `(all matching events)` | Phase 4 (Core/Assistant) |
| 4 | `callback_handler` | `zthon/assistant/bot_pms.py` | 425 | `CallbackQuery` | `bot_pm_ban_cb` | `re.compile(b'bot_pm_ban_([0-9]+)')` | Phase 4 (Core/Assistant) |
| 5 | `callback_handler` | `zthon/assistant/bot_pms.py` | 467 | `CallbackQuery` | `settings_toggle` | `re.compile(b'toggle_bot-antiflood_off$')` | Phase 4 (Core/Assistant) |
| 6 | `auto_event_handler` | `zthon/assistant/bot_pms.py` | 477 | `bot_cmd` | `antif_on_msg` | `(all matching events)` | Phase 4 (Core/Assistant) |
| 7 | `auto_event_handler` | `zthon/assistant/bot_pms.py` | 477 | `bot_cmd` | `antif_on_msg` | `(all matching events)` | Phase 4 (Core/Assistant) |
| 8 | `callback_handler` | `zthon/assistant/hide.py` | 11 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'hide_(.*)')` | Phase 4 (Core/Assistant) |
| 9 | `callback_handler` | `zthon/assistant/iytdl.py` | 96 | `CallbackQuery` | `ytdl_download_callback` | `re.compile(b'^ytdl_download_(.*)_([\\d]+\|mkv\|mp4\|mp3)(?:_(a...` | Phase 4 (Core/Assistant) |
| 10 | `callback_handler` | `zthon/assistant/iytdl.py` | 189 | `CallbackQuery` | `ytdl_callback` | `re.compile(b'^ytdl_(listall\|back\|next\|detail)_([a-z0-9]+)_(...` | Phase 4 (Core/Assistant) |
| 11 | `callback_handler` | `zthon/assistant/nsfw.py` | 16 | `CallbackQuery` | `age_verification_true` | `re.compile('^age_verification_true')` | Phase 4 (Core/Assistant) |
| 12 | `callback_handler` | `zthon/assistant/nsfw.py` | 41 | `CallbackQuery` | `age_verification_false` | `re.compile('^age_verification_false')` | Phase 4 (Core/Assistant) |
| 13 | `callback_handler` | `zthon/assistant/nsfw.py` | 66 | `CallbackQuery` | `chg_of_decision_` | `re.compile('^chg_of_decision_')` | Phase 4 (Core/Assistant) |
| 14 | `callback_handler` | `zthon/assistant/secret.py` | 11 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'secret_(.*)')` | Phase 4 (Core/Assistant) |
| 15 | `callback_handler` | `zthon/assistant/troll.py` | 11 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'troll_(.*)')` | Phase 4 (Core/Assistant) |
| 16 | `inline_handler` | `zthon/core/inlinebot.py` | 239 | `InlineQuery` | `inline_handler` | `(all matching events)` | Phase 4 (Core/Assistant) |
| 17 | `callback_handler` | `zthon/core/inlinebot.py` | 640 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'close')` | Phase 4 (Core/Assistant) |
| 18 | `callback_handler` | `zthon/core/inlinebot.py` | 648 | `CallbackQuery` | `on_plugin_callback_query_handler` | `re.compile(b'check')` | Phase 4 (Core/Assistant) |
| 19 | `callback_handler` | `zthon/core/inlinebot.py` | 660 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'(.*)_menu')` | Phase 4 (Core/Assistant) |
| 20 | `callback_handler` | `zthon/core/inlinebot.py` | 675 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'back_([a-z]+)_([a-z_1-9]+)_([0-9]+)_?([a-z1-9]+)?...` | Phase 4 (Core/Assistant) |
| 21 | `callback_handler` | `zthon/core/inlinebot.py` | 703 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'mainmenu')` | Phase 4 (Core/Assistant) |
| 22 | `callback_handler` | `zthon/core/inlinebot.py` | 712 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'(.*)_prev\\((.+?)\\)_([a-z]+)_?([a-z]+)?_?(.*)?')` | Phase 4 (Core/Assistant) |
| 23 | `callback_handler` | `zthon/core/inlinebot.py` | 743 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'(.*)_next\\((.+?)\\)_([a-z]+)_?([a-z]+)?_?(.*)?')` | Phase 4 (Core/Assistant) |
| 24 | `callback_handler` | `zthon/core/inlinebot.py` | 773 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'(.*)_cmdhelp_([a-z_1-9]+)_([0-9]+)_([a-z]+)_([0-9...` | Phase 4 (Core/Assistant) |
| 25 | `auto_event_handler` | `zthon/plugins/afk.py` | 38 | `zed_cmd` | `set_not_afk` | `(all matching events)` | Phase 3 (Plugins) |
| 26 | `auto_event_handler` | `zthon/plugins/afk.py` | 86 | `zed_cmd` | `on_afk` | `(all matching events)` | Phase 3 (Plugins) |
| 27 | `auto_event_handler` | `zthon/plugins/markdown.py` | 167 | `zed_cmd` | `reparse` | `(all matching events)` | Phase 3 (Plugins) |
| 28 | `auto_event_handler` | `zthon/plugins/markdown.py` | 189 | `zed_cmd` | `mention` | `(all matching events)` | Phase 3 (Plugins) |
| 29 | `auto_event_handler` | `zthon/plugins/الادمن عام.py` | 358 | `zed_cmd` | `watcher` | `(all matching events)` | Phase 3 (Plugins) |
| 30 | `auto_event_handler` | `zthon/plugins/الادمن.py` | 364 | `zed_cmd` | `watcher` | `(all matching events)` | Phase 3 (Plugins) |
| 31 | `auto_event_handler` | `zthon/plugins/الاوامر.py` | 65 | `events.InlineQuery` | `zed_handler` | `(all matching events)` | Phase 3 (Plugins) |
| 32 | `callback_handler` | `zthon/plugins/الاوامر.py` | 142 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'ahmed')` | Phase 3 (Plugins) |
| 33 | `callback_handler` | `zthon/plugins/الاوامر.py` | 147 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'back1')` | Phase 3 (Plugins) |
| 34 | `callback_handler` | `zthon/plugins/الاوامر.py` | 152 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed1')` | Phase 3 (Plugins) |
| 35 | `callback_handler` | `zthon/plugins/الاوامر.py` | 158 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed2')` | Phase 3 (Plugins) |
| 36 | `callback_handler` | `zthon/plugins/الاوامر.py` | 164 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed3')` | Phase 3 (Plugins) |
| 37 | `callback_handler` | `zthon/plugins/الاوامر.py` | 170 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed4')` | Phase 3 (Plugins) |
| 38 | `callback_handler` | `zthon/plugins/الاوامر.py` | 176 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed5')` | Phase 3 (Plugins) |
| 39 | `callback_handler` | `zthon/plugins/الاوامر.py` | 182 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed6')` | Phase 3 (Plugins) |
| 40 | `callback_handler` | `zthon/plugins/الاوامر.py` | 188 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed7')` | Phase 3 (Plugins) |
| 41 | `callback_handler` | `zthon/plugins/الاوامر.py` | 194 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed8')` | Phase 3 (Plugins) |
| 42 | `callback_handler` | `zthon/plugins/الاوامر.py` | 200 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmed9')` | Phase 3 (Plugins) |
| 43 | `callback_handler` | `zthon/plugins/الاوامر.py` | 206 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmad10')` | Phase 3 (Plugins) |
| 44 | `callback_handler` | `zthon/plugins/الاوامر.py` | 212 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmad11')` | Phase 3 (Plugins) |
| 45 | `callback_handler` | `zthon/plugins/الاوامر.py` | 218 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmad12')` | Phase 3 (Plugins) |
| 46 | `callback_handler` | `zthon/plugins/الاوامر.py` | 224 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmad13')` | Phase 3 (Plugins) |
| 47 | `callback_handler` | `zthon/plugins/الاوامر.py` | 230 | `CallbackQuery` | `zed_handler` | `re.compile(b'ahmad14')` | Phase 3 (Plugins) |
| 48 | `auto_event_handler` | `zthon/plugins/الاوامر.py` | 239 | `events.InlineQuery` | `zed_handler` | `(all matching events)` | Phase 3 (Plugins) |
| 49 | `inline_handler` | `zthon/plugins/الاوامر.py` | 267 | `InlineQuery` | `zed_handler` | `(all matching events)` | Phase 3 (Plugins) |
| 50 | `auto_event_handler` | `zthon/plugins/التخزين.py` | 31 | `zed_cmd` | `monito_p_m_s` | `(all matching events)` | Phase 3 (Plugins) |
| 51 | `auto_event_handler` | `zthon/plugins/التخزين.py` | 71 | `zed_cmd` | `log_tagged_messages` | `(all matching events)` | Phase 3 (Plugins) |
| 52 | `auto_event_handler` | `zthon/plugins/الترحيب.py` | 23 | `events.ChatAction` | `_` | `(all matching events)` | Phase 3 (Plugins) |
| 53 | `auto_event_handler` | `zthon/plugins/الحمايه.py` | 407 | `zed_cmd` | `on_new_private_message` | `(all matching events)` | Phase 3 (Plugins) |
| 54 | `auto_event_handler` | `zthon/plugins/الحمايه.py` | 459 | `zed_cmd` | `you_dm_other` | `(all matching events)` | Phase 3 (Plugins) |
| 55 | `callback_handler` | `zthon/plugins/الحمايه.py` | 515 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'show_pmpermit_options')` | Phase 3 (Plugins) |
| 56 | `callback_handler` | `zthon/plugins/الحمايه.py` | 539 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'to_enquire_something')` | Phase 3 (Plugins) |
| 57 | `callback_handler` | `zthon/plugins/الحمايه.py` | 558 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'to_request_something')` | Phase 3 (Plugins) |
| 58 | `callback_handler` | `zthon/plugins/الحمايه.py` | 577 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'to_chat_with_my_master')` | Phase 3 (Plugins) |
| 59 | `callback_handler` | `zthon/plugins/الحمايه.py` | 596 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'to_spam_my_master_inbox')` | Phase 3 (Plugins) |
| 60 | `auto_event_handler` | `zthon/plugins/الردود.py` | 60 | `zed_cmd` | `filter_incoming_handler` | `(all matching events)` | Phase 3 (Plugins) |
| 61 | `callback_handler` | `zthon/plugins/الفحص.py` | 109 | `CallbackQuery` | `on_plug_in_callback_query_handler` | `re.compile(b'stats')` | Phase 3 (Plugins) |
| 62 | `auto_event_handler` | `zthon/plugins/النشر التلقائي.py` | 94 | `zed_cmd` | `_` | `(all matching events)` | Phase 3 (Plugins) |
| 63 | `auto_event_handler` | `zthon/plugins/بوت الحمايه.py` | 301 | `zed_cmd` | `check_incoming_messages` | `(all matching events)` | Phase 3 (Plugins) |
| 64 | `auto_event_handler` | `zthon/plugins/بوت الحمايه.py` | 435 | `events.ChatAction` | `_` | `(all matching events)` | Phase 3 (Plugins) |
| 65 | `auto_event_handler` | `zthon/plugins/بوت الحمايه.py` | 489 | `events.ChatAction` | `_` | `(all matching events)` | Phase 3 (Plugins) |
| 66 | `auto_event_handler` | `zthon/plugins/بوت الحمايه.py` | 538 | `events.ChatAction` | `_` | `(all matching events)` | Phase 3 (Plugins) |
| 67 | `auto_event_handler` | `zthon/plugins/ترحيب الخاص.py` | 21 | `events.ChatAction` | `_` | `(all matching events)` | Phase 3 (Plugins) |
