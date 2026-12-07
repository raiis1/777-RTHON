# 777 RTHON — @Source_R777 | Dev: @QQCQQC
"""
777 RTHON — Iraqi Hospitality, Food & Diwan Entertainment Pack (تسليه6)
"""

from __future__ import annotations

import asyncio
import html

from telethon.errors import FloodWaitError, MessageNotModifiedError

from rthon import rthon_bot
from ..core.managers import edit_or_reply

plugin_category = "الترفيه"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


async def _anim(event, frames: list[str], final_html: str, delay: float = 0.28) -> None:
    msg = await edit_or_reply(event, frames[0], parse_mode="html")
    for fr in frames[1:]:
        await asyncio.sleep(delay)
        try:
            await msg.edit(fr, parse_mode="html")
        except FloodWaitError as fwe:
            await asyncio.sleep(fwe.seconds)
        except (MessageNotModifiedError, Exception):
            pass
    await asyncio.sleep(delay)
    try:
        await msg.edit(final_html, parse_mode="html")
    except Exception:
        pass


_IRAQI_FOODS = {
    "چاي_مهيل": (
        ["🫖 جاري إشعال الفحم وتخدير القوري...", "🫖💨🔥 ريحة الهيل ترست الكروب...", "☕✨ استكان چاي أبو الهيل جاهز!"],
        "☕🇮🇶 ضيافة چاي مهيل",
        "تفضل يا {t} أحلى استكان چاي مهيل ومخدر على الأصول، يعدّل الراس والمزاج! 🫖✨",
    ),
    "دولمة": (
        ["🍲 جاري ترتيب ورق العنب والسلك...", "🔥💨 جدر الدولمة على النار الهادئة...", "🍲💥 انقلب الجدر واللاجعة تلمع!"],
        "🍲🔥 عزيمة دولمة عراقية",
        "ألف عافية يا {t}! أحلى جدر دولمة عراقية حامضة ولاجعة مخصوص إلك 😋🍋",
    ),
    "مسكوف": (
        ["🐟 جاري تجهيز سمجة شط العرب...", "🔥🪵 تنشوي على حطب الصفصاف...", "🐟🍋 صينية المسكوف وصلت ساخنة!"],
        "🐟🔥 عزيمة مسكوف بغدادي",
        "حيّاك الله يا {t}! صينية مسكوف بغدادي ويا خبز حار وطرشي ونارنج، بالعافية! 🇮🇶✨",
    ),
    "باجة": (
        ["🍖 من الساعة 6 الصبح والجدر يفور...", "🔥🥣 تشريب باجة ثخين وليمون...", "🍖👑 صحن الباجة الفاخر جاهز!"],
        "🍖👑 عزيمة باجة أصلية",
        "صباح الخير والعافية يا {t}! أحلى صحن باجة عراقية دسمة، بعدها نومة 10 ساعات 😂🍖",
    ),
    "كباب_عراقي": (
        ["🍢 جاري شوي شيش الكباب على الفحم...", "🔥💨 الدخان والريحة وصلت لآخر الكروب...", "🍢🍅 نفرين كباب ويا سماق وطرشي!"],
        "🍢🔥 ضيافة كباب عراقي",
        "تفضل يا {t} نفرين كباب عراقي معدل ويا بصل مشوي وسماق وخبز تنور حار! 😋🔥",
    ),
    "قوزي": (
        ["🍛 جاري تجهيز التمن الأحمر والمكسرات...", "🍖🔥 لحم قوزي ذايب ومحمّر...", "👑🍛 صينية القوزي وصلت للديوان!"],
        "🍛👑 عزيمة قوزي ملكي",
        "العزيمة الفخمة تستاهلك يا {t}! صينية قوزي عراقي على الأصول وألف عافية 🤍✨",
    ),
    "كاهي_وكيمر": (
        ["🥐 كاهي حار توه طالع من الفرن...", "🍯🥛 كيمر عرب أصلي وشيرة دافية...", "☕🥐 أحلى ريوك بغدادي جاهز!"],
        "🥐🍯 ريوك كاهي وكيمر",
        "أحلى صباح لـ {t}! كاهي حار وكيمر عرب وشيرة واستكان چاي، سعادة ما تنوصف 😍☀️",
    ),
    "طرشي": (
        ["🥒 جاري تحضير خلطة الطرشي البغدادي...", "🌶️🧄 طرشي مدبس وحار...", "🥒✨ صحن الطرشي وصل!"],
        "🥒🌶️ ضيافة طرشي عراقي",
        "لـ {t} أحلى صحن طرشي عراقي مدبس يفتح النفس على كل أكلة 😋🇮🇶",
    ),
    "عزيمة_ديوان": (
        ["🏛️ جاري فرش سفرة الديوان الكبرى...", "🍛🍢🐟🍲 تنزيل القوزي والمسكوف والدولمة والكباب...", "☕👑 الديوان عامر بوجودكم!"],
        "🏛️👑 عزيمة ديوان 777 الكبرى",
        "يا هلا ومية هلا بـ {t}! السفرة مفروشة والديوان منور بوجودك، حيّاك الله 🇮🇶🤍",
    ),
    "استكان": (
        ["🫖 صبّ استكان چاي خدر...", "☕✨ تفضل الاستكان!"],
        "☕ استكان چاي عراقي",
        "استكان چاي مخصوص لـ {t} حتى يصحصح ويروق ☕✨",
    ),
    "كهوة_عربية": (
        ["☕ دلة الكهوة العربية على النار...", "✨ فنجان كهوة عربية أصيلة بالهيل!"],
        "☕👑 فنجان كهوة عربية",
        "تفضل فنجان الكهوة العربية يا {t} — فنجان الهيبة والكرم والديوان 🤍✨",
    ),
    "فلافل_بغدادي": (
        ["🧆 الفلافل تتقلى مقرمشة بالزيت...", "🥪🥭 صمون حجري وعمبة وزلاطة...", "🧆🔥 أطيب لفة فلافل جاهزة!"],
        "🧆🥪 لفة فلافل بغدادية",
        "بالعافية يا {t}! لفة فلافل صمون حجري ويا عمبة حارة — أطيب أكلة بـ 500 دينار 😂🔥",
    ),
    "لفة_كص": (
        ["🌯 تقطيع شاورما الكص من السيخ...", "🔥🧄 ثومية وطرشي وخبز صاج محمّص...", "🌯✨ لفة الكص وصلت حارة!"],
        "🌯🔥 لفة كص عراقي",
        "لعيون {t} أحلى لفة كص لحم صاج مقرمشة، ألف عافية 😋🔥",
    ),
    "باميا": (
        ["🍅 جدر مرقة الباميا باللحم والثوم...", "🍚🔥 تمن عنبر يفوح بالريحة...", "🍲✨ تشريب الباميا جاهز!"],
        "🍲🇮🇶 عزيمة باميا وتمن عنبر",
        "ماكو أطيب من مرقة الباميا ويا تمن عنبر! بالعافية عليك يا {t} 😋🍲",
    ),
}

_FOOD_PAT = "(" + "|".join(_IRAQI_FOODS.keys()) + r")(?:\s|$)([\s\S]*)"


@rthon_bot.rthon_cmd(pattern=_FOOD_PAT, command=("تسليه6", plugin_category))
async def _iraqi_foods_handler(event):
    key = event.pattern_match.group(1)
    arg = (event.pattern_match.group(2) or "").strip()
    me = await event.client.get_me()
    if event.is_reply:
        rep = await event.get_reply_message()
        snd = await rep.get_sender() if rep else None
        if snd:
            nm = html.escape((getattr(snd, "first_name", None) or "الضيف").strip())
            t_html = f'<a href="tg://user?id={snd.id}"><b>{nm}</b></a>'
        else:
            t_html = "<b>الضيف الغالي</b>"
    elif arg:
        t_html = f"<b>{html.escape(arg[:32])}</b>"
    else:
        nm = html.escape((me.first_name or "الضيف").strip())
        t_html = f'<a href="tg://user?id={me.id}"><b>{nm}</b></a>'

    frames, title, body_tpl = _IRAQI_FOODS[key]
    final_html = f"<b>{title}</b>\n<blockquote>{body_tpl.format(t=t_html)}</blockquote>\n" + RIGHTS_BOX
    await _anim(event, frames, final_html, delay=0.28)


MENU_HTML = '<b>777 RTHON  COMMAND CENTER</b>\n🟢 ONLINE     PREMIUM COMMANDS\n<b>〔.تسليه6〕 الضيافة والأكل والمجالس العراقية (6) 🆕</b>\n<i>اضغط على الأمر لنسخه · الشرح لا يُنسخ</i>\n<blockquote expandable><code>.چاي_مهيل</code> + بالرد/نص — تقديم استكان چاي مهيل على الفحم\n<code>.دولمة</code> + بالرد/نص — عزيمة جدر دولمة عراقية لاجعة\n<code>.مسكوف</code> + بالرد/نص — عزيمة صينية سمك مسكوف بغدادي\n<code>.باجة</code> + بالرد/نص — عزيمة باجة فاخرة من الصبح\n<code>.كباب_عراقي</code> + بالرد/نص — تقديم نفرين كباب مشوي وطرشي\n<code>.قوزي</code> + بالرد/نص — عزيمة قوزي عراقي على التمن الأحمر\n<code>.كاهي_وكيمر</code> + بالرد/نص — ريوك بغدادي كاهي وكيمر عرب\n<code>.طرشي</code> + بالرد/نص — ضيافة طرشي عراقي أصلي\n<code>.عزيمة_ديوان</code> + بالرد/نص — سفرة ديوان كاملة لكل الكروب\n<code>.استكان</code> + بالرد/نص — توزيع استكانات چاي ساخن\n<code>.كهوة_عربية</code> + بالرد/نص — فنجان كهوة عربية بالهيل\n<code>.فلافل_بغدادي</code> + بالرد/نص — لفة فلافل بغدادية ويا عمبة\n<code>.لفة_كص</code> + بالرد/نص — لفة كص لحم صاج ساخنة\n<code>.باميا</code> + بالرد/نص — عزيمة تشريب باميا عراقية</blockquote>\n<blockquote>👨\u200d💻 @QQCQQC | 📢 @Source_R777</blockquote>'


@rthon_bot.rthon_cmd(pattern=r"تسليه6$")
async def _taslia6_menu_cmd(rthon_ev):
    await edit_or_reply(rthon_ev, MENU_HTML, parse_mode="html")
