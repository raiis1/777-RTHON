# 777 RTHON — @Source_R777 | Dev: @QQCQQC

import asyncio
from collections import deque
import os
import random
from urllib.parse import quote_plus
from collections import deque
from rthon.core.logger import logging
from rthon import rthon_bot
from ..Config import Config
from ..core.managers import edit_delete, edit_or_reply
from . import ALIVE_NAME, deEmojify, mention


plugin_category = "الترفيه"


@rthon_bot.rthon_cmd(pattern="افكر$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, ".🧐")
    deq = deque(list("🤔🧐🤔🧐🤔🧐"))
    for _ in range(48):
        await asyncio.sleep(0.1)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern=r"متت$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, ".🤣")
    deq = deque(list("😂🤣😂🤣😂🤣"))
    for _ in range(48):
        await asyncio.sleep(0.1)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern=r"ضايج$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "🙂.")
    deq = deque(list("😁☹️😁☹️😁☹️😁"))
    for _ in range(48):
        await asyncio.sleep(0.4)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern="ساعه$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "🕙.")
    deq = deque(list("🕙🕘🕗🕖🕕🕔🕓🕒🕑🕐🕛"))
    for _ in range(48):
        await asyncio.sleep(0.1)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern=r"مح$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "😗.")
    deq = deque(list("😗😙😚😚😘"))
    for _ in range(48):
        await asyncio.sleep(0.1)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern="قلب$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "🧡.")
    deq = deque(list("❤️🧡💛💚💙💜🖤"))
    for _ in range(48):
        await asyncio.sleep(0.1)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern="جيم$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "جيم")
    deq = deque(list("🏃‍🏋‍🤸‍🏃‍🏋‍🤸‍🏃‍🏋‍🤸‍"))
    for _ in range(48):
        await asyncio.sleep(0.1)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern=f"الارض$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "🌏.")
    deq = deque(list("🌏🌍🌎🌎🌍🌏🌍🌎"))
    for _ in range(48):
        await asyncio.sleep(0.1)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern="قمر$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "🌗.")
    deq = deque(list("🌗🌘🌑🌒🌓🌔🌕🌖"))
    for _ in range(48):
        await asyncio.sleep(0.1)
        await event.edit("".join(deq))
        deq.rotate(1)


@rthon_bot.rthon_cmd(pattern=f"اقمار$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "🌗.")
    animation_interval = 0.1
    animation_ttl = range(101)
    await event.edit("⇆")
    animation_chars = [
        "🌗🌗🌗🌗🌗\n🌓🌓🌓🌓🌓\n🌗🌗🌗🌗🌗\n🌓🌓🌓🌓🌓\n🌗🌗🌗🌗🌗",
        "🌘🌘🌘🌘🌘\n🌔🌔🌔🌔🌔\n🌘🌘🌘🌘🌘\n🌔🌔🌔🌔🌔\n🌘🌘🌘🌘🌘",
        "🌑🌑🌑🌑🌑\n🌕🌕🌕🌕🌕\n🌑🌑🌑🌑🌑\n🌕🌕🌕🌕🌕\n🌑🌑🌑🌑🌑",
        "🌒🌒🌒🌒🌒\n🌖🌖🌖🌖🌖\n🌒🌒🌒🌒🌒\n🌖🌖🌖🌖🌖\n🌒🌒🌒🌒🌒",
        "🌓🌓🌓🌓🌓\n🌗🌗🌗🌗🌗\n🌓🌓🌓🌓🌓\n🌗🌗🌗🌗🌗\n🌓🌓🌓🌓🌓",
        "🌔🌔🌔🌔🌔\n🌘🌘🌘🌘🌘\n🌔🌔🌔🌔🌔\n🌘🌘🌘🌘🌘\n🌔🌔🌔🌔🌔",
        "🌕🌕🌕🌕🌕\n🌑🌑🌑🌑🌑\n🌕🌕🌕🌕🌕\n🌑🌑🌑🌑🌑\n🌕🌕🌕🌕🌕",
        "🌖🌖🌖🌖🌖\n🌒🌒🌒🌒🌒\n🌖🌖🌖🌖🌖\n🌒🌒🌒🌒🌒\n🌖🌖🌖🌖🌖",
    ]
    for i in animation_ttl:
        await asyncio.sleep(animation_interval)
        await event.edit(animation_chars[i % 8])


@rthon_bot.rthon_cmd(pattern=f"قمور$")
async def _(event):
    if event.fwd_from:
        return
    event = await edit_or_reply(event, "قمور..")
    animation_interval = 0.1
    animation_ttl = range(96)
    await event.edit("tmoon..")
    animation_chars = [
        "🌗",
        "🌘",
        "🌑",
        "🌒",
        "🌓",
        "🌔",
        "🌕",
        "🌖",
        "🌗",
        "🌘",
        "🌑",
        "🌒",
        "🌓",
        "🌔",
        "🌕",
        "🌖",
        "🌗",
        "🌘",
        "🌑",
        "🌒",
        "🌓",
        "🌔",
        "🌕",
        "🌖",
        "🌗",
        "🌘",
        "🌑",
        "🌒",
        "🌓",
        "🌔",
        "🌕",
        "🌖",
    ]
    for i in animation_ttl:
        await asyncio.sleep(animation_interval)
        await event.edit(animation_chars[i % 32])



MENU_HTML = '<b>777 RTHON  COMMAND CENTER</b>\n🟢 ONLINE     PREMIUM COMMANDS\n<b>〔.تسليه2〕 أوامر التسلية والمشاعر (2)</b>\n<i>اضغط على الأمر لنسخه · الشرح لا يُنسخ</i>\n<blockquote expandable><code>.افكر</code> — أنيميشن تفكير عميق\n<code>.متت</code> — أنيميشن متت من الضحك\n<code>.ضايج</code> — أنيميشن ضوجة وملل\n<code>.ساعه</code> — ساعة إيموجي تدور\n<code>.مح</code> — أنيميشن بوسة مح\n<code>.قلب</code> — قلب ينبض بألوان متحركة\n<code>.جيم</code> — أنيميشن تمرين رياضي\n<code>.الارض</code> — كرة أرضية تدور\n<code>.قمر</code> — أطوار القمر المتحركة\n<code>.اقمار</code> — مجموعة أقمار متحركة\n<code>.قمور</code> — دوران القمر السريع</blockquote>\n<blockquote>👨\u200d💻 @QQCQQC | 📢 @Source_R777</blockquote>'


@rthon_bot.rthon_cmd(pattern=r"تسليه2$")
async def _taslia_menu_cmd(rthon_ev):
    await edit_or_reply(rthon_ev, MENU_HTML, parse_mode="html")
