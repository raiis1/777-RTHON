"""
777 RTHON — Developer Control Center
Developer: @QQCQQC (5773122107) | Channel: @TRalls
"""

from __future__ import annotations

import os
import time

import psutil

from rthon import StartTime, __version__, rthon_bot
from ..core import CMD_INFO, PLG_INFO
from ..core.managers import edit_or_reply

plugin_category = "الادوات"


@rthon_bot.rthon_cmd(
    pattern="لوحة_المطور$",
    command=("لوحة_المطور", plugin_category),
    info={"header": "عرض لوحة تحكم المطور والإحصائيات الحية للسورس.", "usage": "{tr}لوحة_المطور"},
)
async def dev_dashboard(event):
    uptime_sec = int(time.time() - StartTime)
    h, rem = divmod(uptime_sec, 3600)
    m, s = divmod(rem, 60)
    mem = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=0.3)
    db_kb = os.path.getsize("data/rthon.db") / 1024 if os.path.exists("data/rthon.db") else 0
    await edit_or_reply(
        event,
        f"👑 **مـركز تحـكم المطـور — 777 RTHON**\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👨‍💻 **المطور:** @QQCQQC (`5773122107`)\n"
        f"📢 **القناة الرسمية:** @TRalls\n"
        f"📦 **الإصدار:** `v{__version__}`\n"
        f"🔌 **الإضافات المحمّلة:** `{len(PLG_INFO)}`\n"
        f"📜 **الأوامر المسجّلة:** `{len(CMD_INFO)}`\n"
        f"⏱️ **وقت التشغيل:** `{h:02d}:{m:02d}:{s:02d}`\n"
        f"⚙️ **المعالج:** `{cpu}%` | 🧠 **الذاكرة:** `{mem.percent}%`\n"
        f"🗄️ **قاعدة البيانات:** `{db_kb:.1f} KB`\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔹 `.حالة_السيرفر`  |  `.نسخة_احتياطية`  |  `.تنظيف_مؤقت`",
    )
