"""
777 RTHON — Professional Utilities & Server Tools Suite
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import os
import secrets
import shutil
import string
import time
from datetime import datetime

import psutil
import pytz

from rthon import StartTime, rthon_bot
from ..Config import Config
from ..core.managers import edit_or_reply

plugin_category = "الادوات"
IRAQ_TZ = pytz.timezone("Asia/Baghdad")


@rthon_bot.rthon_cmd(
    pattern="(بنك|بنج)$",
    command=("بنك", plugin_category),
    info={"header": "قياس سرعة استجابة السورس والاتصال بتليغرام.", "usage": "{tr}بنك"},
)
async def ping_cmd(event):
    start = time.perf_counter()
    msg = await edit_or_reply(event, "**⚡ جـارِ قيـاس السرعـة...**")
    ms = (time.perf_counter() - start) * 1000
    uptime_sec = int(time.time() - StartTime)
    h, rem = divmod(uptime_sec, 3600)
    m, s = divmod(rem, 60)
    await msg.edit(
        f"╭─── **777 RTHON | @Source_R777** ───╮\n"
        f"⚡ **الاستجـابة:** `{ms:.1f} ms`\n"
        f"⏱️ **وقت التشغيل:** `{h:02d}:{m:02d}:{s:02d}`\n"
        f"👨‍💻 **المطور:** @QQCQQC\n"
        f"╰────────────────────────╯"
    )


@rthon_bot.rthon_cmd(
    pattern="حالة_السيرفر$",
    command=("حالة_السيرفر", plugin_category),
    info={"header": "عرض استهلاك المعالج والذاكرة والقرص.", "usage": "{tr}حالة_السيرفر"},
)
async def server_status(event):
    cpu = psutil.cpu_percent(interval=0.4)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    db_size = os.path.getsize("data/rthon.db") / 1024 if os.path.exists("data/rthon.db") else 0
    await edit_or_reply(
        event,
        f"🖥️ **حـالة السيرفـر — 777 RTHON**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⚙️ **المعالج (CPU):** `{cpu}%`\n"
        f"🧠 **الذاكرة (RAM):** `{mem.used // (1024**2)} MB / {mem.total // (1024**2)} MB ({mem.percent}%)`\n"
        f"💾 **القرص:** `{disk.used // (1024**3)} GB / {disk.total // (1024**3)} GB ({disk.percent}%)`\n"
        f"🗄️ **قاعدة البيانات:** `{db_size:.1f} KB`\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
    )


@rthon_bot.rthon_cmd(
    pattern="زخرفة ([\\s\\S]+)",
    command=("زخرفة", plugin_category),
    info={"header": "زخرفة النصوص بـ 6 أشكال احترافية فورية.", "usage": "{tr}زخرفة 777 RTHON"},
)
async def decorate_text(event):
    text = event.pattern_match.group(1).strip()
    styles = [
        f"✦ {text} ✦",
        f"꧁༒☬ {text} ☬༒꧂",
        f"『 {text} 』",
        f"★彡 {text} 彡★",
        f"【 {text} 】",
        f"༺ {text} ༻",
    ]
    out = "✨ **الزخـارف الجـاهزة (اضغط للنسخ):**\n\n" + "\n".join(f"`{s}`" for s in styles)
    out += "\n\n> 👨‍💻 @QQCQQC | 📢 @Source_R777"
    await edit_or_reply(event, out)


@rthon_bot.rthon_cmd(
    pattern="عكس ([\\s\\S]+)",
    command=("عكس", plugin_category),
    info={"header": "عكس أي نص.", "usage": "{tr}عكس مرحبا"},
)
async def reverse_text(event):
    txt = event.pattern_match.group(1)
    await edit_or_reply(event, f"🔄 **النص المعكوس:**\n`{txt[::-1]}`")


@rthon_bot.rthon_cmd(
    pattern="عدد ([\\s\\S]+)",
    command=("عدد", plugin_category),
    info={"header": "حساب عدد الحروف والكلمات والأسطر.", "usage": "{tr}عدد نص تجريبي"},
)
async def count_text(event):
    txt = event.pattern_match.group(1)
    await edit_or_reply(
        event,
        f"🔢 **إحصـائيـات النص:**\n"
        f"• الحروف: `{len(txt)}`\n"
        f"• الكلمات: `{len(txt.split())}`\n"
        f"• الأسطر: `{len(txt.splitlines())}`",
    )


@rthon_bot.rthon_cmd(
    pattern="كلمة_سر(?: (\\d+))?$",
    command=("كلمة_سر", plugin_category),
    info={"header": "توليد كلمة مرور عشوائية قوية.", "usage": "{tr}كلمة_سر 16"},
)
async def gen_password(event):
    length = int(event.pattern_match.group(1) or 16)
    length = max(8, min(length, 64))
    alphabet = string.ascii_letters + string.digits + "!@#$%&*-_"
    pwd = "".join(secrets.choice(alphabet) for _ in range(length))
    await edit_or_reply(event, f"🔐 **كلمة مرور قوية ({length} حرف):**\n`{pwd}`")


@rthon_bot.rthon_cmd(
    pattern="تذكير (\\d+) ([\\s\\S]+)",
    command=("تذكير", plugin_category),
    info={"header": "ضبط تذكير يرسل لك تنبيهاً للرسائل المحفوظة.", "usage": "{tr}تذكير 60 مراجعة الصفقات"},
)
async def reminder_cmd(event):
    secs = int(event.pattern_match.group(1))
    note = event.pattern_match.group(2).strip()
    if secs < 1 or secs > 86400:
        return await edit_or_reply(event, "❌ المدة يجب أن تكون بين 1 و 86400 ثانية.")
    await edit_or_reply(event, f"⏰ **تم ضبط التذكير بعد `{secs}` ثانية:**\n`{note}`")

    async def _notify():
        await asyncio.sleep(secs)
        await rthon_bot.send_message("me", f"⏰ **تذكير 777 RTHON (@Source_R777):**\n\n{note}")

    asyncio.create_task(_notify())


@rthon_bot.rthon_cmd(
    pattern="وقت_العراق$",
    command=("وقت_العراق", plugin_category),
    info={"header": "عرض الوقت والتاريخ بتوقيت بغداد.", "usage": "{tr}وقت_العراق"},
)
async def iraq_time_cmd(event):
    now = datetime.now(IRAQ_TZ)
    days = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
    await edit_or_reply(
        event,
        f"🇮🇶 **تـوقيت بغـداد:**\n"
        f"📅 `{days[now.weekday()]} — {now.strftime('%Y-%m-%d')}`\n"
        f"🕐 `{now.strftime('%I:%M:%S %p')}`",
    )


@rthon_bot.rthon_cmd(
    pattern="نسخة_احتياطية$",
    command=("نسخة_احتياطية", plugin_category),
    info={"header": "إرسال نسخة احتياطية فورية لقاعدة البيانات إلى الرسائل المحفوظة.", "usage": "{tr}نسخة_احتياطية"},
)
async def backup_db_cmd(event):
    db_path = "data/rthon.db"
    if not os.path.isfile(db_path):
        return await edit_or_reply(event, "❌ لم يتم العثور على قاعدة البيانات `data/rthon.db`.")
    stamp = datetime.now(IRAQ_TZ).strftime("%Y%m%d_%H%M%S")
    out = f"data/temp/rthon_backup_{stamp}.db"
    os.makedirs("data/temp", exist_ok=True)
    shutil.copy2(db_path, out)
    await rthon_bot.send_file("me", out, caption=f"🗄️ **نسخة احتياطية — 777 RTHON**\n📅 `{stamp}`\n> 👨‍💻 @QQCQQC | 📢 @Source_R777")
    os.remove(out)
    await edit_or_reply(event, "✅ **تم إرسال النسخة الاحتياطية إلى الرسائل المحفوظة.**")


@rthon_bot.rthon_cmd(
    pattern="تنظيف_مؤقت$",
    command=("تنظيف_مؤقت", plugin_category),
    info={"header": "تنظيف الملفات المؤقتة لتوفير مساحة القرص.", "usage": "{tr}تنظيف_مؤقت"},
)
async def clean_temp_cmd(event):
    removed = 0
    for folder in (Config.TEMP_DIR, Config.TMP_DOWNLOAD_DIRECTORY):
        if os.path.isdir(folder):
            for fn in os.listdir(folder):
                fp = os.path.join(folder, fn)
                try:
                    if os.path.isfile(fp):
                        os.remove(fp)
                        removed += 1
                except OSError:
                    pass
    await edit_or_reply(event, f"🧹 **تم تنظيف `{removed}` ملف مؤقت بنجاح.**")
