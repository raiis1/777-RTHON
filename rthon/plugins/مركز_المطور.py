"""
777 RTHON — Developer Control Center
Developer: @QQCQQC | Channel: @Source_R777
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
        "<b>👑 مركز تحكم المطور — 777 RTHON</b>\n"
        f"<blockquote>• الإصدار: <code>v{__version__}</code>\n"
        f"• الإضافات المحمّلة: <code>{len(PLG_INFO)}</code> | الأوامر: <code>{len(CMD_INFO)}</code>\n"
        f"• وقت التشغيل: <code>{h:02d}:{m:02d}:{s:02d}</code>\n"
        f"• المعالج: <code>{cpu}%</code> | الذاكرة: <code>{mem.percent}%</code>\n"
        f"• قاعدة البيانات: <code>{db_kb:.1f} KB</code>\n"
        "• أوامر سريعة: <code>.فحص الامان</code> | <code>.حالة_السيرفر</code> | <code>.نسخة_احتياطية</code></blockquote>\n"
        "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )
