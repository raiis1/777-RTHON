"""
777 RTHON — Rare Interactive Games, Iraqi Courtroom, Polygraph, Jail & Arena Battles
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import random

from telethon.errors import FloodWaitError, MessageNotModifiedError
from telethon.tl.functions.users import GetFullUserRequest

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from . import get_user_from_event

plugin_category = "العاب_نادرة"
DEV_ID = 5773122107
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

_RPS_SCORE = {"win": 0, "lose": 0, "draw": 0}


async def _resolve_target(event):
    me = await event.client.get_me()
    target = None
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep:
            target = await rep.get_sender()
    else:
        arg = (event.pattern_match.group(1) if event.pattern_match and event.pattern_match.lastindex else "") or ""
        if arg.strip():
            try:
                target, _ = await get_user_from_event(event)
            except Exception:
                target = None
    if target is None:
        target = me
    name = html.escape((getattr(target, "first_name", None) or getattr(target, "username", None) or "المتهم").strip())
    m_html = f'<a href="tg://user?id={target.id}">{name}</a>'
    is_dev = (target.id == DEV_ID and me.id != DEV_ID)
    return target, m_html, is_dev


async def _anim(event, frames: list[str], final_html: str, delay: float = 0.28) -> None:
    msg = await edit_or_reply(event, frames[0], parse_mode="html")
    for fr in frames[1:]:
        await asyncio.sleep(delay)
        try:
            await msg.edit(fr, parse_mode="html")
        except FloodWaitError as fwe:
            await asyncio.sleep(fwe.seconds)
            try:
                await msg.edit(fr, parse_mode="html")
            except Exception:
                pass
        except (MessageNotModifiedError, Exception):
            pass
    await asyncio.sleep(delay)
    try:
        await msg.edit(final_html, parse_mode="html")
    except Exception:
        pass


CHARGES = [
    "سرقة ضحكة الكروب وتخريب المود 😂",
    "الاختفاء لمدة 3 أيام بدون إشعار مسبق 👻",
    "شرب الچاي بدون ما يعزم بقية الأعضاء ☕",
    "قراءة الرسائل والتطنيش مع سبق الإصرار والترصد 📱",
    "التحشيش الزائد عن الحد القانوني داخل المجموعة 🎭",
]

SENTENCES = [
    "الحكم بعزيمة الكروب كله على نفر كباب وطرشي 🍢⚖️",
    "تغريم المتهم بكتابة نكتة تضحّك الكل خلال دقيقة 😂",
    "السجن المؤقت بالزاوية 5 دقائق مع منع السوالف ⛓️",
    "براءة تامة مع وسام شرف لخفة دمه 👑✅",
    "إلزام المتهم بتوزيع استكانات چاي على كل الحضور ☕✨",
]

FORTUNES = [
    "أرى في الكرة البلورية رسالة حلوة جايتك خلال 24 ساعة ✨📩",
    "فلوس أو رزق غير متوقع بالطريق إليك هذا الأسبوع 💰🌟",
    "شخص يفكر بيك هسه بس مستحي يراسلك 👀💌",
    "ابتعد عن السهر الزايد اليوم حتى لا تنام بنص شغلك باجر 😴⚡",
    "سفرة أو طلعة ممتعة قريبة راح تغيّر نفسيتك 180 درجة ✈️🎉",
    "مفاجأة سعيدة راح تضحكك من كل قلبك قريباً 🎁😄",
]

ROASTS = [
    "يا أخي لو الذكاء ينباع بالكيلو، چان عندك تخفيض 90% 😂🔥",
    "حضورك بالكروب مثل تحديث الويندوز — يجي فجأة ويطوّل وما أحد يدري ليش 😂💻",
    "أنت إنسان نادر... بصراحة نادر ما تطلع منك سالفة مفيدة 😂⚡",
    "شكلك من نوع اللي يفتح الثلاجة 5 مرات باليوم ويتوقع يطلعله أكل جديد 😂🍔",
    "عجبني ثقتك بنفسك، لو عندي نصها چان ترشحت للرئاسة 😂👑",
]

DEEP_QUESTIONS = [
    "لو تقدر تمسح ذكرى وحدة من حياتك للأبد، تمسحها لو تبقيها لأنها علمتك درس؟ 🧠🌙",
    "برأيك، شنو الشي اللي يخلي الإنسان سعيد فعلاً: الفلوس، راحة البال، لو الشخص الصح؟ ⚖️",
    "شنو النصيحة اللي تنطيها لنفسك قبل 5 سنوات لو التقيت بيها اليوم؟ ⏳✨",
    "هل تعتقد إن الناس تتغير فعلاً، لو بس تطلع على حقيقتها بوقت الشدة؟ 🎭",
    "لو باقيلك يوم واحد تتكلم بيه ويا شخص واحد فقط، منو تختار وشراح تكوله؟ 💭🤍",
]


@rthon_bot.rthon_cmd(pattern=r"كشف الكذب(?:\s|$)([\s\S]*)", command=("كشف الكذب", plugin_category))
async def polygraph_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, f"<b>🩺 جهاز كشف الكذب</b>\n<blockquote>{m_html} هو مطور السورس — صادق 100% بدون فحص 👑✅</blockquote>", parse_mode="html")
    bpm = random.randint(68, 145)
    is_lying = bpm >= 102
    frames = [
        f"🩺 جاري توصيل أسلاك كشف الكذب بـ {m_html}...",
        "📈 قياس نبض القلب: <code>〰️〰️〰️</code>",
        f"💓 النبض ارتفع إلى <code>{bpm} BPM</code>!",
        "🚨 جاري إصدار النتيجة النهائية...",
    ]
    verdict = "🚨 <b>كذّاب محترف! الجهاز احترق من الكذب 😂🔥</b>" if is_lying else "✅ <b>صادق 100% — كلامه سليم ومضمون 🤍</b>"
    final_html = (
        f"<b>🩺 نتيجة جهاز كشف الكذب — 777</b>\n"
        "<blockquote>"
        f"• المفحوص: {m_html}\n"
        f"• نبض القلب: <code>{bpm} BPM</code>\n"
        f"• القرار: {verdict}"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.32)


@rthon_bot.rthon_cmd(pattern=r"محكمة الكروب(?:\s|$)([\s\S]*)", command=("محكمة الكروب", plugin_category))
async def courtroom_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ محكمة 777: مطور السورس @QQCQQC هو القاضي الأعلى، براءة مع التحية ⚖️👑 ❏╰**")
    charge = random.choice(CHARGES)
    sentence = random.choice(SENTENCES)
    frames = [
        "⚖️ <b>محكمة سورس 777 العليا — الجلسة مفتوحة!</b>",
        f"👨‍⚖️ القاضي يقرأ ملف المتهم {m_html}...",
        "🔨 طق! طق! هدوء في القاعة...",
    ]
    final_html = (
        "<b>⚖️👨‍⚖️ حكم محكمة الكروب العليا</b>\n"
        "<blockquote>"
        f"• المتهم: {m_html}\n"
        f"• التهمة الموجهة: <b>{charge}</b>\n"
        f"• قرار القاضي النهائي: <b>{sentence}</b>\n"
        "• رُفعت الجلسة 🔨"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.35)


@rthon_bot.rthon_cmd(pattern=r"سجن(?:\s|$)([\s\S]*)", command=("سجن", plugin_category))
async def jail_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . ماكو سجن يكدر يحبس مطور السورس @QQCQQC 👑 ❏╰**")
    frames = [
        f"🚓🚨 الشرطة وصلت حتى تقبض على {m_html}!",
        "⛓️ جاري اقتياد المتهم للزنزانة...",
        "┃ 👤 ┃ جاري إغلاق القضبان...",
        "┃⛓️👤⛓️┃🔒 تم القفل بنجاح!",
    ]
    final_html = (
        "<b>⛓️🔒 سجن سورس 777 المركزي</b>\n"
        "<blockquote>"
        f"• السجين: {m_html}\n"
        "• الزنزانة: <code>┃⛓️👤⛓️┃</code>\n"
        "• للإفراج عنه اكتب: <code>.افراج</code> 😂"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.3)


@rthon_bot.rthon_cmd(pattern=r"افراج(?:\s|$)([\s\S]*)", command=("افراج", plugin_category))
async def unjail_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    await edit_or_reply(
        event,
        f"<b>🔓🎉 أمر إفراج فوري</b>\n<blockquote>تم الإفراج عن {m_html} بكفالة استكان چاي وحسن سيرة وسلوك! 🕊️✨</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"عراف(?:\s|$)([\s\S]*)", command=("عراف", plugin_category))
async def fortune_cmd(event):
    _, m_html, _ = await _resolve_target(event)
    frames = [
        f"🔮 العراف ينظر في الكرة البلورية لـ {m_html}...",
        "✨🌌 تتشكل الرؤية الآن...",
        "🔮⚡ اتضحت النبوءة!",
    ]
    final_html = (
        f"<b>🔮 نبوءة عرّاف 777 لـ {m_html}</b>\n<blockquote>• {random.choice(FORTUNES)}</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.3)


@rthon_bot.rthon_cmd(pattern=r"(حجرة|ورقة|مقص)$", command=("حجرة", plugin_category))
async def rps_game_cmd(event):
    user_ch = event.pattern_match.group(1)
    icons = {"حجرة": "🪨", "ورقة": "📄", "مقص": "✂️"}
    bot_ch = random.choice(["حجرة", "ورقة", "مقص"])
    if user_ch == bot_ch:
        _RPS_SCORE["draw"] += 1
        res = "🤝 تعادل!"
    elif (user_ch == "حجرة" and bot_ch == "مقص") or (user_ch == "ورقة" and bot_ch == "حجرة") or (user_ch == "مقص" and bot_ch == "ورقة"):
        _RPS_SCORE["win"] += 1
        res = "🏆 أنت فزت!"
    else:
        _RPS_SCORE["lose"] += 1
        res = "😎 السورس فاز!"
    await edit_or_reply(
        event,
        "<b>✊✋✌️ لعبة حجرة ورقة مقص</b>\n"
        "<blockquote>"
        f"• اختيارك: {icons[user_ch]} <b>{user_ch}</b>\n"
        f"• اختيار البوت: {icons[bot_ch]} <b>{bot_ch}</b>\n"
        f"• النتيجة: <b>{res}</b>\n"
        f"• رصيدك: فوز <code>{_RPS_SCORE['win']}</code> | خسارة <code>{_RPS_SCORE['lose']}</code> | تعادل <code>{_RPS_SCORE['draw']}</code>"
        "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"مافيا سريع(?:\s+([\s\S]+))?$", command=("مافيا سريع", plugin_category))
async def quick_mafia_cmd(event):
    raw = (event.pattern_match.group(1) or "").strip()
    players = [p.strip() for p in re.split(r"[|،,\n]+", raw) if p.strip()]
    if len(players) < 4:
        return await edit_delete(
            event,
            "🕵️‍♂️ **اكتب 4 أسماء على الأقل مفصولة بفاصلة أو `|`:**\nمثال: `.مافيا سريع علي | أحمد | سارة | زينب | عمر`",
            time=7,
        )
    random.shuffle(players)
    mafia_cnt = 2 if len(players) >= 6 else 1
    roles = ["🔪 مافيا"] * mafia_cnt + ["🕵️‍♂️ المحقق", "🩺 الطبيب"] + ["👤 مواطن"] * max(0, len(players) - mafia_cnt - 2)
    lines = [f"• <b>{html.escape(p)}</b> ➪ <tg-spoiler>{r}</tg-spoiler>" for p, r in zip(players, roles)]
    await edit_or_reply(
        event,
        "<b>🎭 توزيع أدوار لعبة المافيا (مخفية بالسبويلر!)</b>\n<blockquote>"
        + "\n".join(lines)
        + "\n\n<i>كل لاعب يضغط على اسمه فقط ليعرف دوره 🤫</i></blockquote>\n"
        + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"توقع مباراة\s+([^|]+)\|([\s\S]+)$", command=("توقع مباراة", plugin_category))
async def match_sim_cmd(event):
    t1 = html.escape(event.pattern_match.group(1).strip()[:25])
    t2 = html.escape(event.pattern_match.group(2).strip()[:25])
    g1, g2 = random.randint(0, 5), random.randint(0, 5)
    frames = [
        f"⚽ انطلاق المباراة: <b>{t1}</b> 🆚 <b>{t2}</b>",
        f"⏱️ الدقيقة 35' — هجمة خطيرة جداً! 🔥",
        f"⏱️ الدقيقة 78' — إثارة لا تصدق بالملعب! 🏟️",
        f"⏱️ الدقيقة 90' — صافرة النهاية! 📯",
    ]
    winner = f"🏆 فوز <b>{t1}</b>!" if g1 > g2 else (f"🏆 فوز <b>{t2}</b>!" if g2 > g1 else "🤝 تعادل مثير!")
    final_html = (
        "<b>⚽🏟️ نتيجة توقع المباراة</b>\n"
        "<blockquote>"
        f"• <b>{t1}</b>  <code>{g1} - {g2}</code>  <b>{t2}</b>\n"
        f"• النتيجة: {winner}"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.35)


@rthon_bot.rthon_cmd(pattern=r"قصف جبهة(?:\s|$)([\s\S]*)", command=("قصف جبهة", plugin_category))
async def roast_cmd(event):
    _, m_html, is_dev = await _resolve_target(event)
    if is_dev:
        return await edit_or_reply(event, "**╮ ❐ لك دي . . جبهة مطور السورس @QQCQQC مضادة للقصف 👑🛡️ ❏╰**")
    await edit_or_reply(
        event,
        f"<b>🔥🎯 قصف جبهة عراقي</b>\n<blockquote>إلى {m_html}:\n{random.choice(ROASTS)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تقييم بروفايل(?:\s|$)([\s\S]*)", command=("تقييم بروفايل", plugin_category))
async def rate_profile_cmd(event):
    target, m_html, _ = await _resolve_target(event)
    score = 5.0
    notes = []
    if getattr(target, "username", None):
        score += 1.5
        notes.append("✅ عنده يوزر مرتب")
    else:
        notes.append("⚠️ بدون يوزرنيم")
    if getattr(target, "photo", None):
        score += 1.5
        notes.append("✅ صورة بروفايل موجودة")
    else:
        notes.append("⚠️ بدون صورة شخصية")
    bio = ""
    try:
        full = (await event.client(GetFullUserRequest(target.id))).full_user
        bio = (full.about or "").strip()
    except Exception:
        pass
    if bio:
        score += 1.0
        notes.append("✅ بايو مكتوب")
    else:
        notes.append("ℹ️ بدون بايو")
    if getattr(target, "premium", False):
        score += 1.0
        notes.append("⭐ حساب تليغرام بريميوم")
    score = min(10.0, score)
    await edit_or_reply(
        event,
        f"<b>⭐ تقييم البروفايل الذكي لـ {m_html}</b>\n"
        "<blockquote>"
        f"• التقييم النهائي: <code>{score:.1f} / 10</code>\n"
        + "\n".join(f"• {n}" for n in notes)
        + "</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"منو الاقوى(?:\s+([\s\S]+))?$", command=("منو الاقوى", plugin_category))
async def fight_1v1_cmd(event):
    raw = (event.pattern_match.group(1) or "").strip()
    if "|" in raw:
        p1, p2 = [html.escape(x.strip()[:25]) for x in raw.split("|", 1)]
    else:
        me = await event.client.get_me()
        _, m_html, is_dev = await _resolve_target(event)
        p1 = html.escape((me.first_name or "البطل").strip())
        p2 = m_html
        if is_dev:
            return await edit_or_reply(event, f"<b>⚔️ حلبة 777</b>\n<blockquote>{p2} يفوز بالضربة القاضية تلقائياً لأنه مطور السورس 👑🥊</blockquote>", parse_mode="html")
    w = p1 if random.random() < 0.5 else p2
    frames = [
        f"⚔️ نزال الحلبة: <b>{p1}</b> 🆚 <b>{p2}</b>",
        "🥊💥 تبادل لكمات عنيف! (HP: 70% vs 65%)",
        "⚡🔥 حركة قاضية باللحظة الأخيرة!",
    ]
    final_html = (
        "<b>🏆⚔️ نتيجة نزال الحلبة 1v1</b>\n"
        "<blockquote>"
        f"• المتنافسان: {p1} 🆚 {p2}\n"
        f"• 👑 الفائز بالضربة القاضية: <b>{w}</b> 🔥🥊"
        "</blockquote>\n" + RIGHTS_BOX
    )
    await _anim(event, frames, final_html, delay=0.32)


@rthon_bot.rthon_cmd(pattern=r"سؤال عميق$", command=("سؤال عميق", plugin_category))
async def deep_question_cmd(event):
    await edit_or_reply(
        event,
        f"<b>💭🌙 سؤال عميق للنقاش</b>\n<blockquote>• {random.choice(DEEP_QUESTIONS)}</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )
