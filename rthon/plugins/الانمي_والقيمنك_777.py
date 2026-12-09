"""
777 RTHON — Anime, PUBG Mobile & Football Interactive Fun Pack (16 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import html
import random
import re

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "الانمي_والقيمنك"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


async def _who(e) -> str:
    if e.is_reply:
        rep = await e.get_reply_message()
        if rep:
            s = await rep.get_sender()
            if s:
                return f'<a href="tg://user?id={s.id}">{html.escape(getattr(s,"first_name",None) or "اللاعب")}</a>'
    arg = (e.pattern_match.group(1) if e.pattern_match and e.pattern_match.lastindex else "") or ""
    if arg.strip():
        return f"<b>{html.escape(arg.strip()[:28])}</b>"
    me = await e.client.get_me()
    return f'<a href="tg://user?id={me.id}">{html.escape(me.first_name or "اللاعب")}</a>'


@rthon_bot.rthon_cmd(pattern=r"شخصيتك بالانمي(?:\s+([\s\S]+))?$", command=("شخصيتك بالانمي", plugin_category), info={"header": "اكتشاف شخصيتك الأسطورية في عالم الأنمي"})
async def ag_char(e):
    m = await _who(e)
    c = random.choice(["ناروتو أوزوماكي 🦊", "رورونوا زورو ⚔️", "إيتاتشي أوتشيها 🐦‍⬛", "مونكي دي لوفي 👒", "إيتشيغو كوروساكي 🗡️", "يامي سوكيهيرو 🖤", "مادارا أوتشيها 🔥", "شانكس ذو الشعر الأحمر 🏴‍☠️", "غوجو ساتورو 👁️"])
    await edit_or_reply(e, f"<b>⚔️ شخصية الأنمي لـ {m}</b>\n<blockquote>• شخصيتك هي: <b>{c}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"قوتك القتالية(?:\s+([\s\S]+))?$", command=("قوتك القتالية", plugin_category), info={"header": "قياس مستوى القوة القتالية بنظام الأنمي"})
async def ag_pwr(e):
    m = await _who(e)
    p = random.randint(9000, 999999)
    rank = "مستوى إمبراطور (S+) 👑" if p > 700000 else ("قائد أسطوري (A) ⚔️" if p > 300000 else "مقاتل صاعد (B) 🔥")
    await edit_or_reply(e, f"<b>💥 جهاز كشف القوة — {m}</b>\n<blockquote>• القوة القتالية: <code>{p:,}</code>\n• التصنيف: <b>{rank}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مستوى الهاكي(?:\s+([\s\S]+))?$", command=("مستوى الهاكي", plugin_category), info={"header": "كشف نوع ومستوى الهاكي الخاص بك في ون بيس"})
async def ag_haki(e):
    m = await _who(e)
    h = random.choice(["الهاكي الملكي المتطور 👑⚡", "هاكي التسلح الأسود الفولاذي 🛡️", "هاكي التنبؤ ورؤية المستقبل 👁️", "الثلاثة معاً بمستوى اليونكو 🔥"])
    await edit_or_reply(e, f"<b>🏴‍☠️ فحص الهاكي — {m}</b>\n<blockquote>• نوع الهاكي: <b>{h}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"عشيرتك بناروتو(?:\s+([\s\S]+))?$", command=("عشيرتك بناروتو", plugin_category), info={"header": "معرفة عشيرتك في عالم ناروتو"})
async def ag_clan(e):
    m = await _who(e)
    c = random.choice(["عشيرة الأوتشيها (الشارينغان) 👁️🔥", "عشيرة الأوزوماكي (تشاكرا لا تنتهي) 🌀", "عشيرة السينجو (قوة الخشب) 🌳", "عشيرة الهيوجا (البياكوغان) ⚪", "عشيرة النارا (الذكاء والظل) 🧠"])
    await edit_or_reply(e, f"<b>🍥 عشيرتك في عالم ناروتو — {m}</b>\n<blockquote>• العشيرة: <b>{c}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فاكهة شيطانك(?:\s+([\s\S]+))?$", command=("فاكهة شيطانك", plugin_category), info={"header": "سحب فاكهة شيطان عشوائية من ون بيس"})
async def ag_fruit(e):
    m = await _who(e)
    f = random.choice(["فاكهة الزلزال (غورا غورا) 💥", "فاكهة النار (ميرا ميرا) 🔥", "فاكهة البرق (غورو غورو) ⚡", "فاكهة العمليات (أوبي أوبي) 💙", "فاكهة التنين الأسطوري 🐉", "فاكهة الظلام (يامي يامي) 🌑"])
    await edit_or_reply(e, f"<b>🍇 فاكهة الشيطان لـ {m}</b>\n<blockquote>• الفاكهة: <b>{f}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"رتبتك بببجي(?:\s+([\s\S]+))?$", command=("رتبتك بببجي", plugin_category), info={"header": "تقييم رتبتك الحقيقية في ببجي موبايل"})
async def ag_pubgrank(e):
    m = await _who(e)
    r = random.choice(["كونكر أسطوري 🏆🔥", "آيس دومينيتر 👑", "آيس ماستر 🎯", "كراون جلد 💀", "بلاتينيوم يكمبر بالبيوت 😂", "برونز يموت بالزون الأول 🏃‍♂️"])
    await edit_or_reply(e, f"<b>🎮 تقييم رتبة ببجي — {m}</b>\n<blockquote>• الرتبة: <b>{r}</b>\n• الكي دي (KD): <code>{random.uniform(1.2, 8.9):.2f}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"سلاحك بببجي(?:\s+([\s\S]+))?$", command=("سلاحك بببجي", plugin_category), info={"header": "تحديد سلاحك الفتاك في ببجي موبايل"})
async def ag_pubggun(e):
    m = await _who(e)
    g = random.choice(["M416 ثلجي + سكوب 6 ❄️🎯", "AKM نار + ريد دوت 🔥", "AWM دروب هيدشوت 💀", "MG3 رماية متواصلة 💥", "DBS مواجهات قريبة 🔫", "طاوة حديد فقط 😂🍳"])
    await edit_or_reply(e, f"<b>🔫 سلاحك في ببجي — {m}</b>\n<blockquote>• السلاح المختار: <b>{g}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تقييم لعبك(?:\s+([\s\S]+))?$", command=("تقييم لعبك", plugin_category), info={"header": "تقييم أسلوب لعبك في القيمنك"})
async def ag_skill(e):
    m = await _who(e)
    st = random.choice(["جلاد سكوادات لحالك 🔥", "سنايبر قناص من 300 متر 🎯", "دعم الفريق ومسعف ممتاز 🩹", "لوت 20 دقيقة وبأول فايت ينكسر 😂"])
    await edit_or_reply(e, f"<b>🕹️ تقييم أسلوب اللعب — {m}</b>\n<blockquote>• التقييم: <code>{random.randint(6,10)}/10</code>\n• الأسلوب: <b>{st}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"سحب سلاح$", command=("سحب سلاح", plugin_category), info={"header": "تحدي سحب سلاح عشوائي لتلعب به القيم الجاي"})
async def ag_randgun(e):
    g1, g2 = random.sample(["M416", "AKM", "M762", "UMP45", "Kar98k", "M24", "S12K", "Vector", "DP-28", "SCAR-L", "Groza"], 2)
    await edit_or_reply(e, f"<b>🎲 تحدي أسلحة القيم القادم</b>\n<blockquote>• السلاح الأساسي: <code>{g1}</code>\n• السلاح الثانوي: <code>{g2}</code>\n• ورّينا إبداعك! 🔥</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحدي ببجي$", command=("تحدي ببجي", plugin_category), info={"header": "تحدي مجنون لتجربته في القيم الجاي بببجي"})
async def ag_pchal(e):
    c = random.choice(["انزل حاويات جورجوبول بسلاح شوتغن فقط! 🔥", "فوز بالقيم بدون استخدام أي سكوب (أيرون سايت فقط) 🎯", "لا تلوّت غير من الصناديق والدروبات! 📦", "العب سولو ضد سكواد وانزل بوشنكي مباشرة 💀"])
    await edit_or_reply(e, f"<b>🔥 تحدي ببجي القادم</b>\n<blockquote>{c}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ناديك المفضل(?:\s+([\s\S]+))?$", command=("ناديك المفضل", plugin_category), info={"header": "تخمين النادي الأوروبي المناسب لشخصيتك"})
async def ag_club(e):
    m = await _who(e)
    c = random.choice(["ريال مدريد ⚪👑", "برشلونة 🔵🔴", "مانشستر سيتي 🩵", "ليفربول 🔴", "بايرن ميونخ 🔴⚪", "إنتر ميلان 🔵⚫", "آرسنال 🔴"])
    await edit_or_reply(e, f"<b>⚽ النادي المناسب لـ {m}</b>\n<blockquote>• النادي: <b>{c}</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تشكيلتك$", command=("تشكيلتك", plugin_category), info={"header": "اقتراح تشكيلة كرة قدم نارية عشوائية"})
async def ag_xi(e):
    form = random.choice(["4-3-3 هجومية 🔥", "4-2-3-1 متوازنة ⚖️", "3-5-2 سيطرة وسط 🧠", "4-4-2 كلاسيكية ⚽"])
    cap = random.choice(["كريستيانو رونالدو", "ليونيل ميسي", "كيليان مبابي", "جود بيلينغهام", "إيرلينغ هالاند", "فينيسيوس جونيور"])
    await edit_or_reply(e, f"<b>📋 تشكيلتك الذهبية</b>\n<blockquote>• الخطة: <b>{form}</b>\n• قائد الفريق: <b>{cap}</b> 🏅</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مقارنة لاعبين(?:\s+([\s\S]+))?$", command=("مقارنة لاعبين", plugin_category), info={"header": "مقارنة سريعة بين لاعبين (مثال: .مقارنة لاعبين ميسي | رونالدو)"})
async def ag_cmp(e):
    arg = (e.pattern_match.group(1) or "").strip()
    if "|" not in arg:
        return await edit_delete(e, "❌ الصيغة: `.مقارنة لاعبين رونالدو | ميسي`")
    p1, p2 = [html.escape(x.strip()) for x in arg.split("|", 1)]
    s1, s2 = random.randint(84, 99), random.randint(84, 99)
    win = p1 if s1 >= s2 else p2
    await edit_or_reply(e, f"<b>⚽ مقارنة اللاعبين</b>\n<blockquote>• {p1}: <code>{s1}/100</code>\n• {p2}: <code>{s2}/100</code>\n• الأفضل بهذه الجولة: <b>{win} 🏆</b></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ركلة جزاء$", command=("ركلة جزاء", plugin_category), info={"header": "لعبة تسديد ركلة جزاء متحركة بالأنيميشن"})
async def ag_pen(e):
    msg = await edit_or_reply(e, "⚽ <b>وقفت على نقطة الجزاء والحارس يتوعد...</b>", parse_mode="html")
    await asyncio.sleep(0.9)
    await msg.edit("🏃‍♂️💨 <b>تسديدة صاروخية نحو الزاوية 90...</b>", parse_mode="html")
    await asyncio.sleep(0.9)
    res = random.choice(["🥅🔥 <b>جوووووووول عالمي بالمقص!!</b> 🎉🏆", "🧤😱 <b>تصدّى لها الحارس بأعجوبة!</b>", "💥😂 <b>ضربت بالعارضة وطلعت برة الملعب!</b>"])
    await msg.edit(f"<b>⚽ نتيجة ركلة الجزاء</b>\n<blockquote>{res}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"سحب دوري(?:\s+([\s\S]+))?$", command=("سحب دوري", plugin_category), info={"header": "عمل قرعة مباريات بين أسماء فرق أو لاعبين (أ | ب | ج | د)"})
async def ag_draw(e):
    arg = (e.pattern_match.group(1) or "").strip()
    teams = [x.strip() for x in re.split(r"[|،,\n]+", arg) if x.strip()]
    if len(teams) < 2:
        return await edit_delete(e, "❌ اكتب فريقين على الأقل مفصولين بـ `|`: `.سحب دوري العراق | مصر | قطر | المغرب`")
    random.shuffle(teams)
    pairs = []
    for i in range(0, len(teams) - 1, 2):
        pairs.append(f"⚽ <b>{html.escape(teams[i])}</b>  🆚  <b>{html.escape(teams[i+1])}</b>")
    if len(teams) % 2 == 1:
        pairs.append(f"🎫 المتأهل مباشرة: <b>{html.escape(teams[-1])}</b>")
    await edit_or_reply(e, "<b>🏆 قرعة الدوري الرسمية</b>\n<blockquote>" + "\n".join(pairs) + "</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحدي رياضي$", command=("تحدي رياضي", plugin_category), info={"header": "تحدي رياضي سريع تقدر تنفذه الآن"})
async def ag_spchal(e):
    c = random.choice(["سوّي 15 ضغط الآن واكتب تم! 💪", "امشِ 4000 خطوة اليوم واشرب 3 أكواب ماء 🚶‍♂️💧", "بلانك 45 ثانية متواصلة الآن! ⏱️🔥", "20 سكوات سريع لرفع النشاط! 🏋️"])
    await edit_or_reply(e, f"<b>🏅 التحدي الرياضي السريع</b>\n<blockquote>{c}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")
