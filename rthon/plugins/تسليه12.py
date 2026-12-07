# 777 RTHON — @Source_R777 | Dev: @QQCQQC
"""
777 RTHON — Interactive Group Games, Challenges & Live Races (تسليه12)
"""

from __future__ import annotations

import asyncio
import html
import random
import re

from telethon.errors import FloodWaitError, MessageNotModifiedError

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "الترفيه"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

_FAST_SENTENCES = [
    "سورس 777 أسرع وأقوى سورس عراقي",
    "بغداد دار السلام وعاصمة الحضارة",
    "استكان چاي مهيل يعدل المزاج",
    "الصبر مفتاح الفرج والنجاح",
    "دجلة والفرات نبض العراق الخالد",
]

_SPLIT_WORDS = ["مستشفى", "تكنولوجيا", "استقلال", "إمبراطورية", "الجمهورية", "الدبلوماسية", "بغداديات"]

_CAPITALS = [
    ("العراق", "بغداد"), ("تركيا", "أنقرة"), ("اليابان", "طوكيو"),
    ("إسبانيا", "مدريد"), ("المغرب", "الرباط"), ("كندا", "أوتاوا"),
    ("البرازيل", "برازيليا"), ("أستراليا", "كانبرا"), ("سويسرا", "برن"),
]

_TRIVIA = [
    ("ما هو أكبر كوكب في المجموعة الشمسية؟", "المشتري"),
    ("ما هو أسرع حيوان بري في العالم؟", "الفهد"),
    ("كم عدد قلوب الأخطبوط؟", "3 قلوب"),
    ("ما هي أكبر قارة في العالم من حيث المساحة؟", "آسيا"),
    ("ما هو العنصر الكيميائي الذي رمزه Au؟", "الذهب"),
    ("في أي دولة تقع مدينة البتراء الأثرية؟", "الأردن"),
]

_EMOJI_MOVIES = [
    ("🚢❄️💑🎻", "تايتانيك (Titanic)"),
    ("🦁👑🌍🐾", "الأسد الملك (The Lion King)"),
    ("🕷️🧑🏙️🕸️", "سبايدرمان (Spider-Man)"),
    ("🏴‍☠️⚓🗡️🌊", "قراصنة الكاريبي"),
    ("🧙‍♂️💍🌋⚔️", "سيد الخواتم (Lord of the Rings)"),
    ("⚔️🕌🐎🇹🇷", "قيامة أرطغرل / المؤسس عثمان"),
]

_MAGIC_ANSWERS = [
    "نعم بالتأكيد 100% ✅✨",
    "الاحتمال قوي جداً، توكل على الله 🚀",
    "حالياً الجواب غير واضح، جرب لاحقاً 🔮",
    "لا أنصحك بهذا القرار الآن ⚠️",
    "المستقبل يبشّر بخير ومفاجأة حلوة 🌟",
    "فكّر بهدوء وراح تلقى الجواب الصحيح 💡",
]

_DIWAN_RULINGS = [
    "يعزم أول 3 أشخاص يردون عليه على استكان چاي ☕",
    "يكتب نكتة عراقية جديدة هسه بالكروب 😂",
    "يمدح آخر شخص حچى بالكروب بـ 3 كلمات حلوة 🤍",
    "يغيّر صورته أو اسمه لـ 5 دقائق (إذا يقبل التحدي) 🎭",
    "يُعفى من الحكم لطيبة قلبه وحضوره الحلو 👑✅",
]


@rthon_bot.rthon_cmd(pattern=r"روليت_كروب(?:\s+([\s\S]+))?$", command=("روليت_كروب", plugin_category))
async def group_roulette_cmd(event):
    raw = (event.pattern_match.group(1) or "").strip()
    players = [p.strip() for p in re.split(r"[|،,\n]+", raw) if p.strip()]
    if len(players) < 2:
        return await edit_delete(
            event,
            "🎯 اكتب أسماء المشاركين مفصولة بـ `|`:\n`.روليت_كروب علي | أحمد | سارة | عمر`",
            time=7,
        )
    msg = await edit_or_reply(event, "🔫 **جاري تدوير عجلة الروليت...**")
    for _ in range(4):
        await asyncio.sleep(0.45)
        try:
            await msg.edit(f"🔄 العجلة تدور... <b>{html.escape(random.choice(players))}</b>", parse_mode="html")
        except Exception:
            pass
    chosen = random.choice(players)
    await msg.edit(
        f"<b>🔫💥 توقفت عجلة الروليت!</b>\n<blockquote>• السهم وقف على: <b>{html.escape(chosen)}</b> 🎯\n• الحكم: {random.choice(_DIWAN_RULINGS)}</blockquote>\n"
        + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"اسرع_كتابة$", command=("اسرع_كتابة", plugin_category))
async def fast_typing_cmd(event):
    s = random.choice(_FAST_SENTENCES)
    await edit_or_reply(
        event,
        f"<b>⌨️⚡ تحدي أسرع كتابة بالكروب</b>\n<blockquote>• أول واحد يكتب الجملة التالية بالضبط يفوز:\n\n<b>{s}</b></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"فكك_الكلمة$", command=("فكك_الكلمة", plugin_category))
async def split_word_cmd(event):
    w = random.choice(_SPLIT_WORDS)
    sol = " ".join(list(w))
    msg = await edit_or_reply(
        event,
        f"<b>🔤 تحدي تفكيك الكلمة</b>\n<blockquote>• فكّك الكلمة التالية بحروف متباعدة بأسرع وقت:\n\n<b>{w}</b>\n\n⏳ <i>الإجابة بعد 7 ثوانٍ...</i></blockquote>",
        parse_mode="html",
    )
    await asyncio.sleep(7)
    try:
        await msg.edit(
            f"<b>🔤 تحدي تفكيك الكلمة</b>\n<blockquote>• الكلمة: <b>{w}</b>\n• ✅ الحل الصحيح: <code>{sol}</code></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"ركب_الكلمة$", command=("ركب_الكلمة", plugin_category))
async def assemble_word_cmd(event):
    w = random.choice(_SPLIT_WORDS)
    chars = list(w)
    random.shuffle(chars)
    scrambled = " - ".join(chars)
    msg = await edit_or_reply(
        event,
        f"<b>🧩 تحدي تركيب الحروف المبعثرة</b>\n<blockquote>• رتّب الحروف التالية لتكوين كلمة صحيحة:\n\n<code>{scrambled}</code>\n\n⏳ <i>الإجابة بعد 7 ثوانٍ...</i></blockquote>",
        parse_mode="html",
    )
    await asyncio.sleep(7)
    try:
        await msg.edit(
            f"<b>🧩 تحدي تركيب الحروف</b>\n<blockquote>• الحروف: <code>{scrambled}</code>\n• ✅ الكلمة الصحيحة: <b>{w}</b></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"عواصم$", command=("عواصم", plugin_category))
async def capitals_cmd(event):
    country, cap = random.choice(_CAPITALS)
    msg = await edit_or_reply(
        event,
        f"<b>🌍 اختبار عواصم الدول</b>\n<blockquote>• ما هي عاصمة دولة <b>{country}</b>؟\n• ⏳ <i>الإجابة بعد 6 ثوانٍ...</i></blockquote>",
        parse_mode="html",
    )
    await asyncio.sleep(6)
    try:
        await msg.edit(
            f"<b>🌍 اختبار عواصم الدول</b>\n<blockquote>• الدولة: <b>{country}</b>\n• ✅ العاصمة: <code>{cap}</code></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"معلومات_عامة$", command=("معلومات_عامة", plugin_category))
async def trivia_cmd(event):
    q, a = random.choice(_TRIVIA)
    msg = await edit_or_reply(
        event,
        f"<b>🧠 سؤال ثقافي سريع</b>\n<blockquote>• {q}\n• ⏳ <i>الإجابة بعد 6 ثوانٍ...</i></blockquote>",
        parse_mode="html",
    )
    await asyncio.sleep(6)
    try:
        await msg.edit(
            f"<b>🧠 سؤال ثقافي سريع</b>\n<blockquote>• {q}\n• ✅ الإجابة: <b>{a}</b></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"اموجي_فيلم$", command=("اموجي_فيلم", plugin_category))
async def emoji_movie_cmd(event):
    emo, title = random.choice(_EMOJI_MOVIES)
    msg = await edit_or_reply(
        event,
        f"<b>🎬 خمن الفيلم أو المسلسل من الإيموجي</b>\n<blockquote>• {emo}\n• ⏳ <i>الإجابة بعد 7 ثوانٍ...</i></blockquote>",
        parse_mode="html",
    )
    await asyncio.sleep(7)
    try:
        await msg.edit(
            f"<b>🎬 خمن الفيلم أو المسلسل</b>\n<blockquote>• {emo}\n• ✅ الإجابة: <b>{title}</b></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception:
        pass


@rthon_bot.rthon_cmd(pattern=r"تحدي_صمت(?:\s|$)([\s\S]*)", command=("تحدي_صمت", plugin_category))
async def silence_challenge_cmd(event):
    target_txt = "الجميع"
    if event.is_reply:
        rep = await event.get_reply_message()
        snd = await rep.get_sender() if rep else None
        if snd:
            target_txt = f'<a href="tg://user?id={snd.id}"><b>{html.escape(snd.first_name or "اللاعب")}</b></a>'
    elif event.pattern_match.group(1).strip():
        target_txt = f"<b>{html.escape(event.pattern_match.group(1).strip()[:30])}</b>"
    await edit_or_reply(
        event,
        f"<b>🤫⏱️ تحدي الصمت!</b>\n<blockquote>• المطلوب من {target_txt}: ممنوع ترسل ولا كلمة لمدة دقيقتين، وإذا حجيت تخسر التحدي 😂🔒</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"تحدي_ضحك$", command=("تحدي_ضحك", plugin_category))
async def no_laugh_cmd(event):
    await edit_or_reply(
        event,
        "<b>😐🔥 تحدي ممنوع الضحك!</b>\n<blockquote>• اللي يرسل إيموجي 😂 أو يكتب (ههه) خلال 3 دقائق يخسر التحدي فوراً!</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"عملة_حظ$", command=("عملة_حظ", plugin_category))
async def coin_flip_cmd(event):
    msg = await edit_or_reply(event, "🪙 جاري رمي العملة بالهواء...")
    for fr in ("🪙 ⬆️", "✨🪙✨", "🪙 ⬇️"):
        await asyncio.sleep(0.28)
        try:
            await msg.edit(fr)
        except Exception:
            pass
    res = random.choice(["👑 ملك (صورة)", "📜 كتابة"])
    await msg.edit(f"<b>🪙 نتيجة رمي العملة</b>\n<blockquote>• النتيجة: <b>{res}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"كرة_سحرية(?:\s+([\s\S]+))?$", command=("كرة_سحرية", plugin_category))
async def magic_8ball_cmd(event):
    q = (event.pattern_match.group(1) or "").strip()
    if not q:
        return await edit_delete(event, "🔮 اكتب سؤالك بعد الأمر: `.كرة_سحرية هل راح أربح اليوم؟`")
    await edit_or_reply(
        event,
        f"<b>🔮 الكرة السحرية 777</b>\n<blockquote>• سؤالك: <i>{html.escape(q[:120])}</i>\n• الإجابة: <b>{random.choice(_MAGIC_ANSWERS)}</b></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


async def _run_race(event, title: str, racers: list[tuple[str, str]]) -> None:
    track_len = 14
    pos = [0, 0, 0]
    msg = await edit_or_reply(event, f"<b>{title} — استعدوا للانطلاق! 🚦</b>", parse_mode="html")
    winner = None
    for _ in range(10):
        await asyncio.sleep(0.42)
        for i in range(3):
            pos[i] = min(track_len, pos[i] + random.randint(1, 3))
        lines = []
        for i, (nm, ico) in enumerate(racers):
            rem = track_len - pos[i]
            lines.append(f"🏁 {'·' * rem}{ico}{'─' * pos[i]} <b>{nm}</b>")
        try:
            await msg.edit(f"<b>{title}</b>\n<blockquote>" + "\n".join(lines) + "</blockquote>", parse_mode="html")
        except FloodWaitError as fwe:
            await asyncio.sleep(fwe.seconds)
        except (MessageNotModifiedError, Exception):
            pass
        if max(pos) >= track_len:
            winner = racers[pos.index(max(pos))]
            break
    if winner is None:
        winner = racers[pos.index(max(pos))]
    lines = [f"🏁 {'·' * (track_len - pos[i])}{ico}{'─' * pos[i]} <b>{nm}</b>" for i, (nm, ico) in enumerate(racers)]
    await msg.edit(
        f"<b>{title}</b>\n<blockquote>" + "\n".join(lines) + f"\n\n🏆 <b>الفائز بالسباق:</b> {winner[1]} <b>{winner[0]}</b>! 🎉</blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(pattern=r"سباق_سيارات$", command=("سباق_سيارات", plugin_category))
async def car_race_cmd(event):
    await _run_race(event, "🏎️🏁 سباق السيارات السريع", [("تشارجر", "🏎️"), ("فيراري", "🚗"), ("جكسارا", "🚙")])


@rthon_bot.rthon_cmd(pattern=r"سباق_خيول$", command=("سباق_خيول", plugin_category))
async def horse_race_cmd(event):
    await _run_race(event, "🐎🏁 سباق الخيول العربية الأصيلة", [("الأصايل", "🐎"), ("البرق", "🏇"), ("الشمال", "🦄")])


@rthon_bot.rthon_cmd(pattern=r"حكم_الديوان(?:\s|$)([\s\S]*)", command=("حكم_الديوان", plugin_category))
async def diwan_ruling_cmd(event):
    target_txt = "العضو"
    if event.is_reply:
        rep = await event.get_reply_message()
        snd = await rep.get_sender() if rep else None
        if snd:
            target_txt = f'<a href="tg://user?id={snd.id}"><b>{html.escape(snd.first_name or "العضو")}</b></a>'
    elif event.pattern_match.group(1).strip():
        target_txt = f"<b>{html.escape(event.pattern_match.group(1).strip()[:30])}</b>"
    await edit_or_reply(
        event,
        f"<b>⚖️🏛️ حكم ديوان 777 على {target_txt}</b>\n<blockquote>• القرار: <b>{random.choice(_DIWAN_RULINGS)}</b></blockquote>\n" + RIGHTS_BOX,
        parse_mode="html",
    )


MENU_HTML = '<b>777 RTHON  COMMAND CENTER</b>\n🟢 ONLINE     PREMIUM COMMANDS\n<b>〔.تسليه12〕 ألعاب الكروبات والسباقات (12) 🏎️🎲</b>\n<i>اضغط على الأمر لنسخه · الشرح لا يُنسخ</i>\n<blockquote expandable><code>.روليت_كروب</code> + أسماء بـ | — لعبة الروليت والإقصاء السريع\n<code>.اسرع_كتابة</code> — تحدي أسرع كتابة جملة بالكروب\n<code>.فكك_الكلمة</code> — تحدي تفكيك كلمة عربية بسرعة\n<code>.ركب_الكلمة</code> — تحدي تركيب حروف مبعثرة\n<code>.عواصم</code> — اختبار عواصم الدول مع الإجابة\n<code>.معلومات_عامة</code> — سؤال ثقافي سريع مع الإجابة\n<code>.اموجي_فيلم</code> — خمن اسم الفيلم أو المسلسل من الإيموجي\n<code>.تحدي_صمت</code> + بالرد/نص — تحدي الصمت لمدة دقيقتين\n<code>.تحدي_ضحك</code> — تحدي ممنوع الضحك في الكروب\n<code>.عملة_حظ</code> — رمي قطعة نقدية (ملك أم كتابة)\n<code>.كرة_سحرية</code> + سؤال — اسأل الكرة السحرية وتجيبك\n<code>.سباق_سيارات</code> — سباق 3 سيارات متحرك بالكروب\n<code>.سباق_خيول</code> — سباق خيول عربي أصيل متحرك\n<code>.حكم_الديوان</code> + بالرد/نص — حكم فوري طريف من ديوان الكروب</blockquote>\n<blockquote>👨\u200d💻 @QQCQQC | 📢 @Source_R777</blockquote>'


@rthon_bot.rthon_cmd(pattern=r"تسليه12$")
async def _taslia12_menu_cmd(rthon_ev):
    await edit_or_reply(rthon_ev, MENU_HTML, parse_mode="html")
