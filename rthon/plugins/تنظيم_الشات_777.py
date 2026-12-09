"""
777 RTHON — Advanced Telegram Chat, Channel & Message Organization Tools (14 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import html
import re

from telethon.tl.functions.channels import GetFullChannelRequest

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "تنظيم_الشات"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


@rthon_bot.rthon_cmd(pattern=r"مسح البوتات(?:\s+(\d{1,3}))?$", command=("مسح البوتات", plugin_category), info={"header": "حذف رسائل البوتات الأخيرة من المحادثة"})
async def ch_cleanbots(e):
    lim = max(5, min(200, int(e.pattern_match.group(1) or 50)))
    st = await edit_or_reply(e, f"🧹 **جاري البحث عن رسائل البوتات في آخر {lim} رسالة...**")
    ids = []
    async for msg in e.client.iter_messages(e.chat_id, limit=lim):
        s = await msg.get_sender()
        if s and getattr(s, "bot", False):
            ids.append(msg.id)
    if not ids:
        return await edit_delete(st, "✅ لا توجد رسائل بوتات في النطاق المحدد.")
    try:
        await e.client.delete_messages(e.chat_id, ids)
        await edit_delete(st, f"✅ **تم تنظيف وحذف `{len(ids)}` رسالة للبوتات بنجاح.**")
    except Exception as exc:
        await edit_delete(st, f"❌ تعذر الحذف (تأكد من صلاحية الحذف): `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"قائمة مرقمة(?:\s+([\s\S]+))?$", command=("قائمة مرقمة", plugin_category), info={"header": "تحويل أسطر نص إلى قائمة مرقمة أنيقة"})
async def ch_numlist(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t and e.is_reply:
        rep = await e.get_reply_message(); t = (rep.raw_text or "").strip() if rep else ""
    if not t: return await edit_delete(e, "❌ اكتب أسطراً أو ردّ على رسالة.")
    lines = [x.strip() for x in t.splitlines() if x.strip()]
    out = "\n".join(f"<b>{i}.</b> {html.escape(x)}" for i, x in enumerate(lines, 1))
    await edit_or_reply(e, f"<blockquote>{out}</blockquote>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"اضافة فاصل(?:\s+([\s\S]+))?$", command=("اضافة فاصل", plugin_category), info={"header": "تزيين النص بفواصل فخمة جاهزة للنشر بالقناة"})
async def ch_div(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t and e.is_reply:
        rep = await e.get_reply_message(); t = (rep.raw_text or "").strip() if rep else ""
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على منشور.")
    out = f"━━━━━━━━━━━━━━━━━━\n✨ <b>{html.escape(t)}</b>\n━━━━━━━━━━━━━━━━━━"
    await edit_or_reply(e, out, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تقسيم نص(?:\s+(\d+))?$", command=("تقسيم نص", plugin_category), info={"header": "تقسيم رسالة طويلة إلى أجزاء متساوية بالرد عليها"})
async def ch_split(e):
    if not e.is_reply:
        return await edit_delete(e, "❌ ردّ على رسالة طويلة لتقسيمها.")
    rep = await e.get_reply_message()
    txt = (rep.raw_text or "").strip() if rep else ""
    if not txt: return await edit_delete(e, "❌ الرسالة فارغة.")
    chunk = max(100, min(3000, int(e.pattern_match.group(1) or 800)))
    parts = [txt[i : i + chunk] for i in range(0, len(txt), chunk)][:8]
    await e.delete()
    for idx, p in enumerate(parts, 1):
        await e.client.send_message(e.chat_id, f"**[جزء {idx}/{len(parts)}]**\n{p}")


@rthon_bot.rthon_cmd(pattern=r"نص صافي$", command=("نص صافي", plugin_category), info={"header": "استخراج النص الخام بدون أي روابط أو تنسيق بالرد"})
async def ch_plain(e):
    if not e.is_reply: return await edit_delete(e, "❌ ردّ على رسالة.")
    rep = await e.get_reply_message()
    txt = (rep.raw_text or "").strip() if rep else ""
    if not txt: return await edit_delete(e, "❌ لا يوجد نص.")
    await edit_or_reply(e, f"<pre>{html.escape(txt[:3800])}</pre>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"افتار الشات$", command=("افتار الشات", plugin_category), info={"header": "سحب صورة بروفايل الكروب أو القناة الحالية"})
async def ch_avatar(e):
    st = await edit_or_reply(e, "🖼️ **جاري سحب صورة المحادثة...**")
    try:
        raw = await e.client.download_profile_photo(e.chat_id, file=bytes)
        if not raw:
            return await edit_delete(st, "❌ لا توجد صورة بروفايل لهذه المحادثة.")
        import io
        bio = io.BytesIO(raw); bio.name = "chat_avatar_777.jpg"
        await e.client.send_file(e.chat_id, bio, caption="🖼️ **صورة المحادثة الحالية — 777 RTHON**")
        await st.delete()
    except Exception as exc:
        await edit_delete(st, f"❌ تعذر جلب الصورة: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"تفاصيل القناة(?:\s+(\S+))?$", command=("تفاصيل القناة", plugin_category), info={"header": "عرض إحصائيات ومعلومات القناة أو الكروب بالتفصيل"})
async def ch_info(e):
    target = (e.pattern_match.group(1) or "").strip() or e.chat_id
    try:
        ent = await e.client.get_entity(target)
        full = await e.client(GetFullChannelRequest(ent))
        fc = full.full_chat
        title = html.escape(getattr(ent, "title", str(target)))
        uname = f"@{ent.username}" if getattr(ent, "username", None) else "خاص"
        about = html.escape((fc.about or "لا يوجد")[:200])
        await edit_or_reply(
            e,
            f"<b>📢 تفاصيل القناة / الكروب</b>\n"
            f"<blockquote>• الاسم: <b>{title}</b>\n"
            f"• المعرف: <code>{uname}</code> | الآيدي: <code>{ent.id}</code>\n"
            f"• الأعضاء: <code>{getattr(fc, 'participants_count', 0):,}</code> | المتصلون: <code>{getattr(fc, 'online_count', 0)}</code>\n"
            f"• الوصف: {about}</blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(e, f"❌ تعذر جلب تفاصيل القناة: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"فحص يوزر(?:\s+@?([A-Za-z0-9_]{4,32}))?$", command=("فحص يوزر", plugin_category), info={"header": "فحص هل معرّف تليغرام مستخدم أم متاح"})
async def ch_chkuser(e):
    u = (e.pattern_match.group(1) or "").strip()
    if not u: return await edit_delete(e, "❌ الصيغة: `.فحص يوزر username`")
    try:
        ent = await e.client.get_entity(u)
        kind = type(ent).__name__
        await edit_or_reply(e, f"🔴 المعرّف `@{u}` **محجوز ومستخدم** (`{kind}` — ID: `{ent.id}`).")
    except ValueError:
        await edit_or_reply(e, f"🟢 المعرّف `@{u}` **يبدو متاحاً أو غير مرتبط بحساب ظاهر** ✓")
    except Exception as exc:
        await edit_or_reply(e, f"⚠️ نتيجة الفحص لـ `@{u}`: `{exc}`")


async def _scan_chat(e, kind: str, lim: int):
    st = await edit_or_reply(e, f"🔎 **جاري فحص آخر {lim} رسالة بالمحادثة...**")
    found = []
    async for m in e.client.iter_messages(e.chat_id, limit=lim):
        if kind == "links" and m.raw_text:
            for u in re.findall(r"https?://\S+", m.raw_text):
                if u not in found:
                    found.append(u)
        elif kind == "photos" and m.photo:
            found.append(f"• رسالة #{m.id} ({m.date.strftime('%m-%d %H:%M')})")
        elif kind == "files" and m.document and not m.photo:
            fn = getattr(m.file, "name", None) or f"ملف #{m.id}"
            found.append(f"• {html.escape(fn)} ({(getattr(m.file, 'size', 0) or 0)/1024:.0f} KB)")
        if len(found) >= 25:
            break
    if not found:
        return await edit_delete(st, "❌ لم يتم العثور على نتائج في النطاق المحدد.")
    body = "\n".join(found[:25])
    await edit_or_reply(st, f"<b>📂 نتائج الفحص ({len(found)})</b>\n<blockquote expandable>{body}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فهرس الروابط(?:\s+(\d{1,3}))?$", command=("فهرس الروابط", plugin_category), info={"header": "جمع الروابط من آخر رسائل الشات"})
async def ch_links(e): await _scan_chat(e, "links", max(10, min(300, int(e.pattern_match.group(1) or 100))))

@rthon_bot.rthon_cmd(pattern=r"فهرس الصور(?:\s+(\d{1,3}))?$", command=("فهرس الصور", plugin_category), info={"header": "إحصاء وفهرسة آخر الصور بالمحادثة"})
async def ch_photos(e): await _scan_chat(e, "photos", max(10, min(300, int(e.pattern_match.group(1) or 100))))

@rthon_bot.rthon_cmd(pattern=r"فهرس الملفات(?:\s+(\d{1,3}))?$", command=("فهرس الملفات", plugin_category), info={"header": "عرض قائمة آخر الملفات المرسلة بالمحادثة"})
async def ch_files(e): await _scan_chat(e, "files", max(10, min(300, int(e.pattern_match.group(1) or 100))))


@rthon_bot.rthon_cmd(pattern=r"اقتباس فخم(?:\s+([\s\S]+))?$", command=("اقتباس فخم", plugin_category), info={"header": "تنسيق نص داخل اقتباس قابل للطي مع عنوان"})
async def ch_fquote(e):
    arg = (e.pattern_match.group(1) or "").strip()
    if "|" in arg:
        ttl, body = [x.strip() for x in arg.split("|", 1)]
    else:
        ttl, body = "✨ اقتباس مختار", arg
    if not body and e.is_reply:
        rep = await e.get_reply_message(); body = (rep.raw_text or "").strip() if rep else ""
    if not body: return await edit_delete(e, "❌ الصيغة: `.اقتباس فخم العنوان | النص` أو بالرد على رسالة.")
    await edit_or_reply(e, f"<b>{html.escape(ttl)}</b>\n<blockquote expandable>{html.escape(body)}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"حفظ مفضلة(?:\s+([\s\S]+))?$", command=("حفظ مفضلة", plugin_category), info={"header": "نسخ الرسالة المردود عليها إلى الرسائل المحفوظة مع عنوان"})
async def ch_fav(e):
    if not e.is_reply: return await edit_delete(e, "❌ ردّ على رسالة لحفظها في الرسائل المحفوظة.")
    rep = await e.get_reply_message()
    title = (e.pattern_match.group(1) or "مفضلة 777").strip()
    try:
        await e.client.send_message("me", f"⭐ <b>{html.escape(title)}</b>", parse_mode="html")
        await rep.forward_to("me")
        await edit_delete(e, f"✅ **تم حفظ الرسالة في (الرسائل المحفوظة) بعنوان:** `{title}`")
    except Exception as exc:
        await edit_delete(e, f"❌ تعذر الحفظ: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"اطول رسالة(?:\s+(\d{1,3}))?$", command=("اطول رسالة", plugin_category), info={"header": "العثور على أطول رسالة مكتوبة في آخر رسائل المحادثة"})
async def ch_longest(e):
    lim = max(20, min(300, int(e.pattern_match.group(1) or 100)))
    best = None
    async for m in e.client.iter_messages(e.chat_id, limit=lim):
        if m.raw_text and (best is None or len(m.raw_text) > len(best.raw_text)):
            best = m
    if not best:
        return await edit_delete(e, "❌ لا توجد رسائل نصية.")
    s = await best.get_sender()
    nm = html.escape(getattr(s, "first_name", "عضو") if s else "عضو")
    await edit_or_reply(
        e,
        f"<b>📏 أطول رسالة في آخر {lim} رسالة</b>\n<blockquote>• الكاتب: <b>{nm}</b>\n• الطول: <code>{len(best.raw_text)}</code> حرف ({len(best.raw_text.split())} كلمة)\n• مقتطف: {html.escape(best.raw_text[:220])}...</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )
