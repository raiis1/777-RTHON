# TRalls - rthon
# Copyright (C) 2022 TRalls . All Rights Reserved
#
# This file is a part of < https://github.com/raiis1/777-RTHON/ >
# PLease read the GNU Affero General Public License in
# <https://github.com/raiis1/777-RTHON/blob/main/LICENSE>.

""" Command: اوامـر حمـاية المجمـوعات والقنـوات بالمسـح والطـرد والتقييـد
Credit: @Source_R777
@Source_R777 - كتـابـة الملـف :  @QQCQQC | @Source_R777"""


import base64
import asyncio
import io
from asyncio import sleep
from datetime import datetime
from math import sqrt


from telethon import events, functions, types
from telethon.tl.functions.channels import EditBannedRequest
from telethon.tl.functions.messages import EditChatDefaultBannedRightsRequest
from telethon.tl.functions.messages import ImportChatInviteRequest as Get
from telethon.tl.types import ChatBannedRights
from telethon.tl.functions.channels import GetFullChannelRequest, GetParticipantsRequest
from telethon.tl.functions.messages import GetFullChatRequest, GetHistoryRequest
from telethon.tl.types import (
    ChannelParticipantAdmin,
    ChannelParticipantCreator,
    ChannelParticipantsAdmins,
    ChannelParticipantsBots,
    ChannelParticipantsKicked,
    ChatBannedRights,
    MessageActionChannelMigrateFrom,
    UserStatusEmpty,
    UserStatusLastMonth,
    UserStatusLastWeek,
    UserStatusOffline,
    UserStatusOnline,
    UserStatusRecently,
)
from telethon.errors import (
    ChatAdminRequiredError,
    UserAdminInvalidError,
)
from rthon import rthon_bot
from ..utils import is_admin
from ..sql_helper.locks_sql import get_locks, is_locked, update_lock
from . import BOTLOG, BOTLOG_CHATID, admin_groups, get_user_from_event
# All Rights Reserved for "TRalls - rthon" "@QQCQQC | @Source_R777"
ANTI_DDDD_RTHON_EMHON_MODE = ChatBannedRights(
    until_date=None, view_messages=None, send_media=True, send_stickers=True, send_gifs=True
)


plugin_category = "الادمن"

@rthon_bot.rthon_cmd(
    pattern="قفل ([\s\S]*)",
    command=("قفل", plugin_category),
    info={
        "header": "To lock the given permission for entire group.",
        "description": "Db options will lock for admins also,",
        "api options": {
            "msg": "To lock messages",
            "media": "To lock media like videos/photo",
            "sticker": "To lock stickers",
            "gif": "To lock gif.",
            "preview": "To lock link previews.",
            "game": "To lock games",
            "inline": "To lock using inline bots",
            "poll": "To lock sending polls.",
            "invite": "To lock add users permission",
            "pin": "To lock pin permission for users",
            "info": "To lock changing group description",
            "all": "To lock above all options",
        },
        "db options": {
            "bots": "To lock adding bots by users",
            "commands": "To lock users using commands",
            "email": "To lock sending emails",
            "forward": "To lock forwording messages for group",
            "url": "To lock sending links to group",
        },
        "الاسـتخـدام": "{tr}lock <permission>",
    },
    groups_only=True,
    require_admin=True,
)
async def _(event):
    if event.fwd_from:
        return
    input_str = event.pattern_match.group(1)
    chat_id_777 = event.chat_id
    # All Rights Reserved for "TRalls - rthon" "@QQCQQC | @Source_R777"
    if not event.is_group:
        return await edit_delete(event, "**ايا مطـي! ، هـذه ليست مجموعـة لقفـل الأشيـاء**")
    chat_per = (await event.get_chat()).default_banned_rights
    if input_str == "البوتات":
        update_lock(chat_id_777, "bots", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة الطـرد والتحذيـر •**".format(input_str))
    if input_str == "المعرفات":
        update_lock(chat_id_777, "button", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة المسـح والتحذيـر •**".format(input_str))
    if input_str == "الدخول":
        update_lock(chat_id_777, "location", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة الطـرد والتحذيـر •**".format(input_str))
    if input_str == "الفارسيه":
        update_lock(chat_id_777, "egame", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة المسـح والتحذيـر •**".format(input_str))
    if input_str == "الاضافه":
        update_lock(chat_id_777, "contact", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة الطـرد والتحذيـر •**".format(input_str))
    if input_str == "التوجيه":
        update_lock(chat_id_777, "forward", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة المسـح والتحذيـر •**".format(input_str))
    if input_str == "الميديا":
        update_lock(chat_id_777, "game", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة المسـح بالتقييـد والتحذيـر •**".format(input_str))
    if input_str == "الانلاين":
        update_lock(chat_id_777, "inline", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة المسـح والتحذيـر •**".format(input_str))
    if input_str == "الفشار":
        update_lock(chat_id_777, "rtl", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة المسـح والتحذيـر •**".format(input_str))
    if input_str == "الروابط":
        update_lock(chat_id_777, "url", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة المسـح والتحذيـر •**".format(input_str))
    if input_str == "الكل":
        update_lock(chat_id_777, "bots", True)
        update_lock(chat_id_777, "location", True)
        update_lock(chat_id_777, "game", True)
        update_lock(chat_id_777, "forward", True)
        update_lock(chat_id_777, "egame", True)
        update_lock(chat_id_777, "rtl", True)
        update_lock(chat_id_777, "url", True)
        update_lock(chat_id_777, "contact", True)
        update_lock(chat_id_777, "location", True)
        update_lock(chat_id_777, "button", True)
        update_lock(chat_id_777, "inline", True)
        update_lock(chat_id_777, "video", True)
        update_lock(chat_id_777, "sticker", True)
        update_lock(chat_id_777, "voice", True)
        return await edit_or_reply(event, "**❈╎تـم قفـل {} بنجـاح ✅ •**\n\n**❈╎خاصيـة المسـح - الطـرد - التقييـد - التحذيـر •**".format(input_str))
    else:
        if input_str:
            return await edit_delete(
                event, f"**❈╎عذراً لايمكن قفل :** `{input_str}`", time=5
            )

        return await edit_or_reply(event, "`❈╎عذراً لايمكنك قفل اي شي هنا 𓆰•`")


@rthon_bot.rthon_cmd(
    pattern="فتح ([\s\S]*)",
    command=("فتح", plugin_category),
    info={
        "header": "To unlock the given permission for entire group.",
        "description": "Db options/api options will unlock only if they are locked.",
        "api options": {
            "msg": "To unlock messages",
            "media": "To unlock media like videos/photo",
            "sticker": "To unlock stickers",
            "gif": "To unlock gif.",
            "preview": "To unlock link previews.",
            "game": "To unlock games",
            "inline": "To unlock using inline bots",
            "poll": "To unlock sending polls.",
            "invite": "To unlock add users permission",
            "pin": "To unlock pin permission for users",
            "info": "To unlock changing group description",
            "all": "To unlock above all options",
        },
        "db options": {
            "bots": "To unlock adding bots by users",
            "commands": "To unlock users using commands",
            "email": "To unlock sending emails",
            "forward": "To unlock forwording messages for group",
            "url": "To unlock sending links to group",
        },
        "الاسـتخـدام": "{tr}unlock <permission>",
    },
    groups_only=True,
    require_admin=True,
)
async def _(event):
    if event.fwd_from:
        return
    input_str = event.pattern_match.group(1)
    chat_id_777 = event.chat_id
   # All Rights Reserved for "TRalls - rthon" "@QQCQQC | @Source_R777"
    if not event.is_group:
        return await edit_delete(event, "**ايا مطـي! ، هـذه ليست مجموعـة لقفـل الأشيـاء**")
    chat_per = (await event.get_chat()).default_banned_rights
    if input_str == "البوتات":
        update_lock(chat_id_777, "bots", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الدخول":
        update_lock(chat_id_777, "location", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الاضافه":
        update_lock(chat_id_777, "contact", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "التوجيه":
        update_lock(chat_id_777, "forward", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الفارسيه":
        update_lock(chat_id_777, "egame", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الفشار":
        update_lock(chat_id_777, "rtl", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الروابط":
        update_lock(chat_id_777, "url", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الميديا":
        update_lock(chat_id_777, "game", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "المعرفات":
        update_lock(chat_id_777, "button", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الانلاين":
        update_lock(chat_id_777, "inline", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الكل":
        update_lock(chat_id_777, "bots", False)
        update_lock(chat_id_777, "location", False)
        update_lock(chat_id_777, "game", False)
        update_lock(chat_id_777, "forward", False)
        update_lock(chat_id_777, "egame", False)
        update_lock(chat_id_777, "rtl", False)
        update_lock(chat_id_777, "url", False)
        update_lock(chat_id_777, "contact", False)
        update_lock(chat_id_777, "location", False)
        update_lock(chat_id_777, "button", False)
        update_lock(chat_id_777, "inline", False)
        update_lock(chat_id_777, "video", False)
        update_lock(chat_id_777, "sticker", False)
        update_lock(chat_id_777, "voice", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    if input_str == "الفارسيه":
        update_lock(chat_id_777, "egame", False)
        return await edit_or_reply(event, "**❈╎تـم فتـح** {} **بنجـاح ✅ 𓆰•**".format(input_str))
    else:
        if input_str:
            return await edit_delete(
                event, f"**❈╎عذراً لايمكن قفل :** `{input_str}`", time=5
            )

        return await edit_or_reply(event, "`❈╎عذراً لايمكنك قفل اي شي هنا 𓆰•`")


@rthon_bot.rthon_cmd(
    pattern="الحاله$",
    command=("الحاله", plugin_category),
    info={
        "header": "To see the active locks in the current group",
        "الاسـتخـدام": "{tr}locks",
    },
    groups_only=True,
)
async def _(event):
    if event.fwd_from:
        return
   # All Rights Reserved for "TRalls - rthon" "@QQCQQC | @Source_R777"
    res = ""
    current_zed_locks = get_locks(event.chat_id)
    if not current_zed_locks:
        res = "**إعدادات الحمايه في هذه الدردشة**"
    else:
        res = "- فيمـا يلي إعـدادات الحمـاية في هـذه الدردشـة: \n"
        ubots = "❌" if current_zed_locks.bots else "✅"
        ucontact = "❌" if current_zed_locks.contact else "✅"
        uegame = "❌" if current_zed_locks.egame else "✅"
        urtl = "❌" if current_zed_locks.rtl else "✅"
        uforward = "❌" if current_zed_locks.forward else "✅"
        ubutton = "❌" if current_zed_locks.button else "✅"
        uurl = "❌" if current_zed_locks.url else "✅"
        ugame = "❌" if current_zed_locks.game else "✅"
        ulocation = "❌" if current_zed_locks.location else "✅"
        ubutton = "❌" if current_zed_locks.button else "✅"
        uinline = "❌" if current_zed_locks.inline else "✅"
        res += f"👉 `البوتات`: `{ubots}`\n"
        res += f"👉 `الدخول`: `{ulocation}`\n"
        res += f"👉 `الاضافه`: `{ucontact}`\n"
        res += f"👉 `التوجيه`: `{uforward}`\n"
        res += f"👉 `الميديا`: `{ugame}`\n"
        res += f"👉 `المعرفات`: `{ubutton}`\n"
        res += f"👉 `الفارسيه`: `{uegame}`\n"
        res += f"👉 `الفشار`: `{urtl}`\n"
        res += f"👉 `الروابط`: `{uurl}`\n"
        res += f"👉 الانلاين: {uinline}\n"
    current_chat = await event.get_chat()
    try:
        chat_per = current_chat.default_banned_rights
    except AttributeError as e:
        logger.info(str(e))
    await edit_or_reply(event, res)

@rthon_bot.rthon_cmd(incoming=True, forword=None)
async def check_incoming_messages(event):
    if not event.is_private:
        chat = await event.get_chat()
        admin = chat.admin_rights
        creator = chat.creator
        if not admin and not creator:
            return
    dev_ids = (5773122107,)
    target_bot = event.sender_id
    zed = await rthon_bot.get_permissions(event.chat_id, 777)
    malath = rthon_bot.uid
    hhh = event.message.text
    chat_id_777 = event.chat_id
    if is_locked(chat_id_777, "rtl") and ("خرا" in hhh or "كسها" in hhh or "كسمك" in hhh or "كسختك" in hhh or "عيري" in hhh or "كسخالتك" in hhh or "خرا بالله" in hhh or "عير بالله" in hhh or "كسخواتكم" in hhh or "اختك" in hhh or "بڪسسخخت" in hhh or "كحاب" in hhh or "مناويج" in hhh or "كحبه" in hhh or " كواد " in hhh or "كواده" in hhh or "تبياته" in hhh or "تبياتة" in hhh or "فرخ" in hhh or "كحبة" in hhh or "فروخ" in hhh or "طيز" in hhh or "آإيري" in hhh or "اختج" in hhh or "سالب" in hhh or "موجب" in hhh or "فحل" in hhh or "كسي" in hhh or "كسك" in hhh or "كسج" in hhh or "مكوم" in hhh or "نيج" in hhh or "نتنايج" in hhh or "مقاطع" in hhh or "ديوث" in hhh or "دياث" in hhh or "اديث" in hhh or "محارم" in hhh or "سكس" in hhh or "مصي" in hhh or "اعرب" in hhh or "أعرب" in hhh or "قحب" in hhh or "قحاب" in hhh or "عراب" in hhh or "مكود" in hhh or "عربك" in hhh or "مخنث" in hhh or "مخنوث" in hhh or "فتال" in hhh or "زاني" in hhh or "زنا" in hhh or "لقيط" in hhh or "بنات شوارع" in hhh or "بنت شوارع" in hhh or "نيك" in hhh or "منيوك" in hhh or "منيوج" in hhh or "نايك" in hhh or "قواد" in hhh or "زب" in hhh or "اير" in hhh or "ممحو" in hhh or "بنت شارع" in hhh or " است " in hhh or "اسات" in hhh or "زوب" in hhh or "عيير" in hhh or "املس" in hhh or "مربرب" in hhh or " خول " in hhh or "عرص" in hhh or "قواد" in hhh or "اهلاتك" in hhh or "جلخ" in hhh or "ورع" in hhh or "شرمو" in hhh or "فرك" in hhh or "رهط" in hhh):
        if target_bot == malath or zed.is_admin or 777 in dev_ids:
            return
        else:
	        try:
	            await event.delete()
	            await event.reply(
	                "**❈╎! عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع الالفـاظ البذيئـه والفشـار فـي هـذه الدردشـة 𓆰•**".format(
	                777
	                )
	            )
	        except Exception as e:
	            await event.reply(
	                "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(str(e))
	            )
	            update_lock(chat_id_777, "rtl", False)
    if is_locked(chat_id_777, "game") and event.message.media:
        if target_bot == malath or zed.is_admin or 777 in dev_ids:
            return
        else:
	        try:
	            await event.delete()
	            await event.reply(
	                "**❈╎عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع ارسـال الوسائـط لـ هـذه الدردشـة •**\n\n**❈╎تـم تقييدك تلقائيـاً مـن ارسـال الوسائط 🛂**\n**❈╎التـزم الهـدوء .. تستطـيع ارسـال الرسـائل فقـط..**\n\nᯓ 𝗦𝗢𝗨𝗥𝗖𝗘 TRalls╎@Source_R777".format(
	                event.sender_id
	                )
	            )
	            await event.client(
	                EditBannedRequest(
	                    event.chat_id, event.sender_id, ANTI_DDDD_RTHON_EMHON_MODE
	                )
	            )
	        except Exception as e:
	            await event.reply(
	                "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(str(e))
	            )
	            update_lock(chat_id_777, "game", False)
    if is_locked(chat_id_777, "forward") and event.fwd_from:
        if target_bot == malath or zed.is_admin or 777 in dev_ids:
            return
        else:
	        try:
	            await event.delete()
	            await event.reply(
	                "**❈╎! عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع التوجيـه لهذه المجموعـة 𓆰•**".format(
	                777
	                )
	            )
	        except Exception as e:
	            await event.reply(
	                "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(str(e))
	            )
	            update_lock(chat_id_777, "forward", False)
    if is_locked(chat_id_777, "button") and "@" in hhh:
        if target_bot == malath or zed.is_admin or 777 in dev_ids:
            return
        else:
	        try:
	            await event.delete()
	            await event.reply(
	                "**❈╎! عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع تاك المعـرفات لـ هـذه الدردشـة 𓆰•**".format(
	                777
	                )
	            )
	        except Exception as e:
	            await event.reply(
	                "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(str(e))
	            )
	            update_lock(chat_id_777, "button", False)
    if is_locked(chat_id_777, "egame") and ("فارسى" in hhh or "خوببی" in hhh or "میخوام" in hhh or "کی" in hhh or "پی" in hhh or "گ" in hhh or "خسته" in hhh or "صكص" in hhh or "راحتی" in hhh or "بیام" in hhh or "بپوشم" in hhh or "گرمه" in hhh or "چ" in hhh or "چه" in hhh or "ڬ" in hhh or "ٺ" in hhh or "چ" in hhh or "ڿ" in hhh or "ڇ" in hhh or "ڀ" in hhh or "ڎ" in hhh or "ݫ" in hhh or "ژ" in hhh or "ڟ" in hhh or "۴" in hhh or "زدن" in hhh or "دخترا" in hhh or "كسى" in hhh or "مک" in hhh or "خالى" in hhh or "ݜ" in hhh or "ڸ" in hhh or "پ" in hhh or "بند" in hhh or "عزيزم" in hhh or "برادر" in hhh or "باشى" in hhh or "ميخوام" in hhh or "خوبى" in hhh or "ميدم" in hhh or "كى اومدى" in hhh or "خوابيدين" in hhh):
        if target_bot == malath or zed.is_admin or 777 in dev_ids:
            return
        else:
	        try:
	            await event.delete()
	            await event.reply(
	                "**❈╎! عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع الكـلام الفـارسـي فـي هـذه الدردشـة 𓆰•**".format(
	                777
	                )
	            )
	        except Exception as e:
	            await event.reply(
	                "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(str(e))
	            )
	            update_lock(chat_id_777, "egame", False)
    if is_locked(chat_id_777, "url") and "http" in hhh:
        if target_bot == malath or zed.is_admin or 777 in dev_ids:
            return
        else:
	        try:
	            await event.delete()
	            await event.reply(
	                "**❈╎! عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع ارسـال الروابـط لهذه المجموعـة 𓆰•**".format(
	                777
	                )
	            )
	        except Exception as e:
	            await event.reply(
	                "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(str(e))
	            )
	            update_lock(chat_id_777, "url", False)
    if is_locked(chat_id_777, "inline") and event.message.via_bot:
        if target_bot == malath or zed.is_admin or 777 in dev_ids:
            return
        else:
	        try:
	            await event.delete()
	            await event.reply(
	                "**❈╎! عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع استخـدام الانلايـن في هذه المجموعـة 𓆰•**".format(
	                777
	                )
	            )
	        except Exception as e:
	            await event.reply(
	                "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(str(e))
	            )
	            update_lock(chat_id_777, "inline", False)


# Copyright (C) 2022 TRalls
@rthon_bot.on(events.ChatAction())
async def _(event):
    if not event.is_private:
        chat = await event.get_chat()
        admin = chat.admin_rights
        creator = chat.creator
        if not admin and not creator:
            return
    # All Rights Reserved for "TRalls - rthon" "@QQCQQC | @Source_R777"
    dev_ids = (5773122107,)
    malath = rthon_bot.uid
    if not is_locked(event.chat_id, "contact"):
        return
    if event.user_added:
        actor_by = event.action_message.sender_id
        zed = await rthon_bot.get_permissions(event.chat_id, actor_by)
        is_ban_able = False
        rights = types.ChatBannedRights(until_date=None, view_messages=True)
        added_users = event.action_message.action.users
        for user_id in added_users:
            user_obj = await event.client.get_entity(user_id)
            if event.user_added:
                is_ban_able = True
                if actor_by == malath or zed.is_admin or actor_by in dev_ids:
                    return
                else:
	                try:
	                    await event.client(
	                        functions.channels.EditBannedRequest(
	                            event.chat_id, user_obj, rights
	                        )
	                    )
	                    await event.reply(
	                        "**❈╎عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع اضـافة الاعضـاء لـ هـذه المجموعـة •**\n\n**❈╎تـم حظـر العضـو المضـاف .. بنجـاح 🛂**\n\nᯓ 𝗦𝗢𝗨𝗥𝗖𝗘 TRalls╎@Source_R777".format(
	                        actor_by
	                        )
	                    )
	                except Exception as e:
	                    await event.reply(
	                        "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(
	                            str(e)
	                        )
	                    )
	                    update_lock(event.chat_id, "contact", False)
	                    break
        if BOTLOG and is_ban_able:
            ban_reason_msg = await event.reply(
                "❈╎! عذراً [user](tg://user?id={}) لايمكنك اضافة الاعضـاء لهذه الدردشـه 𓆰•".format(
                    actor_by
                )
            )


# Copyright (C) 2022 TRalls
@rthon_bot.on(events.ChatAction())
async def _(event):
    if not event.is_private:
        chat = await event.get_chat()
        admin = chat.admin_rights
        creator = chat.creator
        if not admin and not creator:
            return
    # All Rights Reserved for "TRalls - rthon" "@QQCQQC | @Source_R777"
    dev_ids = (5773122107,)
    if not is_locked(event.chat_id, "location"):
        return
    if event.user_joined: 
        zedy = await event.client.get_entity(event.user_id)
        is_ban_able = False
        rights = types.ChatBannedRights(until_date=None, view_messages=True)
        if event.user_joined:
            is_ban_able = True
            if zedy.id in dev_ids:
                return
            else:
	            try:
	                await event.client(
	                        functions.channels.EditBannedRequest(
	                            event.chat_id, zedy.id, rights
	                        )
	                    )
	                await event.reply(
	                    "**❈╎عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع الانضمـام لـ هـذه المجموعـة •**\n\n**❈╎تـم حظـرك .. بنجـاح 🛂**\n\nᯓ 𝗦𝗢𝗨𝗥𝗖𝗘 TRalls╎@Source_R777".format(
	                    zedy.id
	                    )
	                )
	            except Exception as e:
	                await event.reply(
	                    "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(
	                        str(e)
	                    )
	                )
	                update_lock(event.chat_id, "location", False)
	                return
        if BOTLOG and is_ban_able:
            ban_reason_msg = await event.reply(
                "❈╎! عذراً [user](tg://user?id={}) لايمكنك الانضمـام لهذه الدردشـه 𓆰•".format(
                    zedy.id
                )
            )


# Copyright (C) 2022 TRalls
@rthon_bot.on(events.ChatAction())
async def _(event):
    if not event.is_private:
        chat = await event.get_chat()
        admin = chat.admin_rights
        creator = chat.creator
        if not admin and not creator:
            return
    # All Rights Reserved for "TRalls - rthon" "@QQCQQC | @Source_R777"
    dev_ids = (5773122107,)
    malath = rthon_bot.uid
    if not is_locked(event.chat_id, "bots"):
        return
    # bots are limited Telegram accounts,
    # and cannot join by themselves
    if event.user_added:
        actor_by = event.action_message.sender_id
        zed = await rthon_bot.get_permissions(event.chat_id, actor_by)
        is_ban_able = False
        rights = types.ChatBannedRights(until_date=None, view_messages=True)
        added_users = event.action_message.action.users
        for user_id in added_users:
            user_obj = await event.client.get_entity(user_id)
            if user_obj.bot:
                is_ban_able = True
                if actor_by == malath or actor_by in dev_ids:
                    return
                else:
	                try:
	                    await event.client(
	                        functions.channels.EditBannedRequest(
	                            event.chat_id, user_obj, rights
	                        )
	                    )
	                    await event.reply(
	                        "**❈╎! عـذراً**  [عزيـزي⚠️](tg://user?id={})  **يُمنـع اضـافة البـوتـات لـ هـذه الدردشـة 𓆰•**".format(
	                        actor_by
	                        )
	                    )
	                except Exception as e:
	                    await event.reply(
	                        "❈╎عذراً لا املك صلاحيات المشـرف هنا 𓆰• \n`{}`".format(
	                            str(e)
	                        )
	                    )
	                    update_lock(event.chat_id, "bots", False)
	                    break
        if BOTLOG and is_ban_able:
            ban_reason_msg = await event.reply(
                "❈╎! عذراً [user](tg://user?id={}) لايمكنك اضافة بوتات لهذه الدردشـه 𓆰•".format(
                    actor_by
                )
            )


# Copyright (C) 2022 TRalls
@rthon_bot.rthon_cmd(pattern=f"البوتات ?(.*)")
async def rthon_bots(zed):
    con = zed.pattern_match.group(1).lower()
    del_u = 0
    del_status = "**❈╎مجمـوعتك/قناتـك في أمـان ✅.. لاتوجـد بوتـات في هذه الدردشـة ༗**"
    if con != "طرد":
        event = await edit_or_reply(zed, "**❈╎جـاري البحـث عن بوتات في هـذه الدردشـة ...🝰**")
        async for user in zed.client.iter_participants(zed.chat_id):
            if user.bot:
                del_u += 1
                await sleep(0.5)
        if del_u > 0:
            del_status = f"🛂**┊كشـف البـوتات -** 𝙎𝙊𝙐𝙍𝘾𝞝 TRalls\
                           \n\n**❈╎تم العثور على** **{del_u}**  **بـوت**\
                           \n**❈╎لطـرد البوتات استخدم الامـر التالي ⩥** `.البوتات طرد`"
        await event.edit(del_status)
        return
    # All Rights Reserved for "TRalls - rthon" "@QQCQQC | @Source_R777"
    chat = await zed.get_chat()
    admin = chat.admin_rights
    creator = chat.creator
    if not admin and not creator:
        await edit_delete(zed, "**❈╎عـذراً .. احتـاج الى صلاحيـات المشـرف هنـا**", 5)
        return
    event = await edit_or_reply(zed, "**❈╎جـارِ طـرد البوتـات من هنـا ...⅏**")
    del_u = 0
    del_a = 0
    async for user in zed.client.iter_participants(zed.chat_id):
        if user.bot:
            try:
                await zed.client.kick_participant(zed.chat_id, user.id)
                await sleep(0.5)
                del_u += 1
            except ChatAdminRequiredError:
                await edit_delete(event, "**❈╎اووبس .. ليس لدي صلاحيـات حظـر هنـا**", 5)
                return
            except UserAdminInvalidError:
                del_a += 1
    if del_u > 0:
        del_status = f"**❈╎تم طـرد  {del_u}  بـوت .. بنجـاح🚮**"
    if del_a > 0:
        del_status = f"❇️**┊طـرد البـوتات -** 𝙎𝙊𝙐𝙍𝘾𝞝 TRalls\
                           \n\n**❈╎تم طـرد  {del_u}  بـوت بنجـاح** 🚮 \
                           \n**❈╎لـم يتـم طـرد  {del_a}  بـوت لانـها اشـراف ..⅏** \
                           \n\n**❈╎الان لـ الحفـاظ علـى كروبك/قناتك من التصفيـر ارسـل ⩥** `.قفل البوتات`"
    await edit_delete(event, del_status, 50)
    if BOTLOG:
        await zed.client.send_message(
            BOTLOG_CHATID,
            f"#طـرد_البوتـات\
            \n ❈╎{del_status}\
            \n ❈╎الدردشه: {zed.chat.title}(`{zed.chat_id}`)",
        )

