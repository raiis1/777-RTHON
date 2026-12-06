#!/usr/bin/env python3
"""777 RTHON — Local Session Setup Utility (@Source_R777 Edition | Dev: @QQCQQC)."""

import os
from telethon.sessions import StringSession
from telethon.sync import TelegramClient

print(
    """=== 777 RTHON | @Source_R777 — Session Setup ===
1. اذهب إلى https://my.telegram.org
2. سجّل الدخول بحسابك ثم افتح API Development Tools
3. احصل على APP_ID و API_HASH
تنبيه أمني: لا تشارك كود الجلسة (STRING_SESSION) مع أي شخص ولا ترفعه إلى GitHub!"""
)
APP_ID = int(input("Enter APP ID: "))
API_HASH = input("Enter API HASH: ").strip()

with TelegramClient(StringSession(), APP_ID, API_HASH) as client:
    session_str = client.session.save()
    print("\n✅ تم توليد الجلسة بنجاح! احفظها داخل ملف .env فقط (STRING_SESSION).")
    save_local = input("هل تريد حفظها محلياً في .session_local (صلاحية 600)؟ [y/N]: ").strip().lower()
    if save_local == "y":
        with open(".session_local", "w", encoding="utf-8") as f:
            f.write(session_str + "\n")
        os.chmod(".session_local", 0o600)
        print("✅ تم الحفظ محلياً في .session_local (مستثنى من Git).")
