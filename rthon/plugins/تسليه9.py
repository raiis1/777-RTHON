# 777 RTHON — @Source_R777 | Dev: @QQCQQC
"""
777 RTHON — Animated Hearts & Spheres Suite (تسليه9)
"""

from __future__ import annotations

import asyncio
from telethon.errors import FloodWaitError, MessageNotModifiedError

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from . import ALIVE_NAME

plugin_category = "الترفيه"
DEFAULTUSER = str(ALIVE_NAME) if ALIVE_NAME else "777"


async def _resolve_label(event) -> str:
    txt = (event.pattern_match.group(1) or "").strip() if event.pattern_match and event.pattern_match.lastindex else ""
    if txt:
        return txt[:24]
    if event.is_reply:
        rep = await event.get_reply_message()
        snd = await rep.get_sender() if rep else None
        if snd and getattr(snd, "first_name", None):
            return snd.first_name.strip()[:24]
    return DEFAULTUSER[:24]


async def _play_heart_grid(event, c1: str, c2: str, cycles: int = 12) -> None:
    if event.fwd_from:
        return
    label = await _resolve_label(event)
    msg = await edit_or_reply(event, "**777 RTHON...**")
    f1 = (
        f"{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}\n"
        f"{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}\n"
        f"{c1}{c2}{c1} **{label}** {c1}{c2}{c1}\n"
        f"{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}\n"
        f"{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}"
    )
    f2 = (
        f"{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}\n"
        f"{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}\n"
        f"{c2}{c1}{c2} **{label}** {c2}{c1}{c2}\n"
        f"{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}\n"
        f"{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}{c1}{c2}"
    )
    frames = [f1, f2]
    for i in range(cycles):
        await asyncio.sleep(0.45)
        try:
            await msg.edit(frames[i % 2])
        except FloodWaitError as fwe:
            await asyncio.sleep(fwe.seconds)
        except (MessageNotModifiedError, Exception):
            break


@rthon_bot.rthon_cmd(pattern=r"كرات(?:\s+([\s\S]+))?$")
async def _spheres_anim(event):
    await _play_heart_grid(event, "🔴", "⚪", cycles=12)


@rthon_bot.rthon_cmd(pattern=r"❤️(?:\s+([\s\S]+))?$")
async def _red_heart_anim(event):
    await _play_heart_grid(event, "♥️", "🤍", cycles=12)


@rthon_bot.rthon_cmd(pattern=r"🖤(?:\s+([\s\S]+))?$")
async def _black_heart_anim(event):
    await _play_heart_grid(event, "🖤", "🤍", cycles=12)


@rthon_bot.rthon_cmd(pattern=r"💙(?:\s+([\s\S]+))?$")
async def _blue_heart_anim(event):
    await _play_heart_grid(event, "💙", "🤍", cycles=12)


@rthon_bot.rthon_cmd(pattern=r"🤎(?:\s+([\s\S]+))?$")
async def _brown_heart_anim(event):
    await _play_heart_grid(event, "🤎", "🤍", cycles=12)


@rthon_bot.rthon_cmd(pattern=r"💜(?:\s+([\s\S]+))?$")
async def _purple_heart_anim(event):
    await _play_heart_grid(event, "💜", "🤍", cycles=12)


@rthon_bot.rthon_cmd(pattern=r"💛(?:\s+([\s\S]+))?$")
async def _yellow_heart_anim(event):
    await _play_heart_grid(event, "💛", "🤍", cycles=12)


@rthon_bot.rthon_cmd(pattern=r"💖(?:\s+([\s\S]+))?$")
async def _pink_heart_anim(event):
    await _play_heart_grid(event, "💖", "🤍", cycles=12)


MENU_HTML = '<b>777 RTHON  COMMAND CENTER</b>\n🟢 ONLINE     PREMIUM COMMANDS\n<b>〔.تسليه9〕 أوامر القلوب الملونة والكرات (9)</b>\n<i>اضغط على الأمر لنسخه · الشرح لا يُنسخ</i>\n<blockquote expandable><code>.❤️</code> + نص/بالرد — لوحة قلوب حمراء متحركة بالاسم\n<code>.🖤</code> + نص/بالرد — لوحة قلوب سوداء متحركة بالاسم\n<code>.💙</code> + نص/بالرد — لوحة قلوب زرقاء متحركة بالاسم\n<code>.🤎</code> + نص/بالرد — لوحة قلوب بنية متحركة بالاسم\n<code>.💜</code> + نص/بالرد — لوحة قلوب بنفسجية متحركة بالاسم\n<code>.💛</code> + نص/بالرد — لوحة قلوب صفراء متحركة بالاسم\n<code>.💖</code> + نص/بالرد — لوحة قلوب وردية متحركة بالاسم\n<code>.كرات</code> + نص/بالرد — لوحة كرات ملونة متحركة بالاسم</blockquote>\n<blockquote>👨\u200d💻 @QQCQQC | 📢 @Source_R777</blockquote>'


@rthon_bot.rthon_cmd(pattern=r"تسليه9$")
async def _taslia9_menu_cmd(rthon_ev):
    await edit_or_reply(rthon_ev, MENU_HTML, parse_mode="html")
