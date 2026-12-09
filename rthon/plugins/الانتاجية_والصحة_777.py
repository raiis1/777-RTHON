"""
777 RTHON — Daily Expenses, Profit/Loan, Calories, Workouts, Diary & Calendar (16 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import calendar
import html
import json
import random
import re
from datetime import datetime

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus

plugin_category = "الانتاجية_والصحة"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"

BODYWEIGHT_WORKOUTS = [
    ("تمرين شامل بوزن الجسم (20 دقيقة)", "1) مشي سريع 5 دقائق إحماء\n2) ضغط (Push-ups): 3×12\n3) سكوات بوزن الجسم (Squats): 3×15\n4) بلانك (Plank): 3×30 ثانية\n5) تمارين إطالة 3 دقائق"),
    ("تمرين كارديو وحرق دهون منزلي", "1) مشي أو جهاز إيليبتكال 30-40 دقيقة بوتيرة ثابتة\n2) رفع ركب بالمكان 3×30 ثانية\n3) لانجز (Lunges): 3×10 لكل رجل\n4) شرب لتر ماء بعد التمرين"),
    ("تمرين الجزء العلوي بوزن الجسم", "1) ضغط مائل على الحائط أو الأرض: 4×10\n2) ديبس على الكرسي (Tricep Dips): 3×12\n3) سوبرمان للظهر (Superman Hold): 3×15\n4) بلانك جانبي: 2×25 ثانية لكل جهة"),
]


def _load_list(key: str) -> list:
    raw = gvarstatus(key)
    if not raw:
        return []
    try:
        data = json.loads(raw)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_list(key: str, items: list) -> None:
    addgvar(key, json.dumps(items, ensure_ascii=False))


@rthon_bot.rthon_cmd(pattern=r"سجل مصروف(?:\s+([\s\S]+))?$", command=("سجل مصروف", plugin_category), info={"header": "تسجيل مصروف يومي (مثال: .سجل مصروف 15000 غداء)"})
async def pr_addexp(e):
    arg = (e.pattern_match.group(1) or "").strip()
    m = re.match(r"(\d+(?:\.\d+)?)\s*(.*)", arg)
    if not m:
        return await edit_delete(e, "❌ الصيغة: `.سجل مصروف 15000 غداء`")
    amt = float(m.group(1))
    note = (m.group(2) or "مصروف عام").strip()[:40]
    items = _load_list("RTHON_EXPENSES")
    items.append({"amt": amt, "note": note, "date": datetime.now().strftime("%m-%d %H:%M")})
    _save_list("RTHON_EXPENSES", items[-100:])
    total = sum(x["amt"] for x in items)
    await edit_or_reply(e, f"<b>💵 تم تسجيل المصروف بنجاح</b>\n<blockquote>• المبلغ: <code>{amt:,.0f}</code> — {html.escape(note)}\n• إجمالي مصاريفك المسجلة: <code>{total:,.0f}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مصاريفي$", command=("مصاريفي", plugin_category), info={"header": "عرض كشف مصاريفك المسجلة والمجموع الكلي"})
async def pr_listexp(e):
    items = _load_list("RTHON_EXPENSES")
    if not items:
        return await edit_or_reply(e, "📒 لا توجد مصاريف مسجلة بعد. سجّل بأمر: `.سجل مصروف 10000 قهوة`")
    total = sum(x["amt"] for x in items)
    lines = [f"{i}. <code>{x['amt']:,.0f}</code> — {html.escape(x['note'])} <i>({x['date']})</i>" for i, x in enumerate(items[-25:], 1)]
    await edit_or_reply(e, f"<b>💼 كشف مصاريفك ({len(items)} عملية)</b>\n<blockquote expandable>" + "\n".join(lines) + f"\n\n💰 <b>المجموع الكلي:</b> <code>{total:,.0f}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تصفير مصاريفي$", command=("تصفير مصاريفي", plugin_category), info={"header": "تصفير ومسح جميع المصاريف المسجلة"})
async def pr_clearexp(e):
    delgvar("RTHON_EXPENSES")
    await edit_or_reply(e, "✅ **تم تصفير سجل مصاريفك بالكامل.**")


@rthon_bot.rthon_cmd(pattern=r"حاسبة ربح(?:\s+([\s\S]+))?$", command=("حاسبة ربح", plugin_category), info={"header": "حساب صافي الربح ونسبة العائد (مثال: .حاسبة ربح 100 145)"})
async def pr_profit(e):
    nums = re.findall(r"\d+(?:\.\d+)?", e.pattern_match.group(1) or "")
    if len(nums) < 2:
        return await edit_delete(e, "❌ الصيغة: `.حاسبة ربح [سعر الشراء/التكلفة] [سعر البيع]`")
    cost, sell = float(nums[0]), float(nums[1])
    diff = sell - cost
    pct = (diff / cost * 100.0) if cost > 0 else 0.0
    st = "ربح صافي 📈" if diff >= 0 else "خسارة 📉"
    await edit_or_reply(e, f"<b>📊 حاسبة الربح والخسارة</b>\n<blockquote>• التكلفة: <code>{cost:,.2f}</code> | البيع: <code>{sell:,.2f}</code>\n• النتيجة ({st}): <code>{diff:+,.2f}</code> (<code>{pct:+.1f}%</code>)</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"حاسبة تقسيط(?:\s+([\s\S]+))?$", command=("حاسبة تقسيط", plugin_category), info={"header": "حساب القسط الشهري (مبلغ عدد_الأشهر فائدة_اختياري)"})
async def pr_loan(e):
    nums = re.findall(r"\d+(?:\.\d+)?", e.pattern_match.group(1) or "")
    if len(nums) < 2:
        return await edit_delete(e, "❌ الصيغة: `.حاسبة تقسيط [المبلغ] [عدد الأشهر] [نسبة الفائدة%]`\nمثال: `.حاسبة تقسيط 1200 12 10`")
    amount, months = float(nums[0]), max(1, int(float(nums[1])))
    rate = float(nums[2]) if len(nums) >= 3 else 0.0
    total = amount * (1.0 + rate / 100.0)
    monthly = total / months
    await edit_or_reply(e, f"<b>💳 حاسبة الأقساط الشهرية</b>\n<blockquote>• المبلغ الأصلي: <code>{amount:,.2f}</code> | الفائدة: <code>{rate}%</code>\n• الإجمالي: <code>{total:,.2f}</code> على <code>{months}</code> شهر\n• القسط الشهري: <code>{monthly:,.2f}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"حاسبة سعرات(?:\s+([\s\S]+))?$", command=("حاسبة سعرات", plugin_category), info={"header": "حساب السعرات اليومية (الوزن الطول العمر)"})
async def pr_cal(e):
    nums = re.findall(r"\d+(?:\.\d+)?", e.pattern_match.group(1) or "")
    if len(nums) < 3:
        return await edit_delete(e, "❌ الصيغة: `.حاسبة سعرات [الوزن كغم] [الطول سم] [العمر]`\nمثال: `.حاسبة سعرات 90 180 28`")
    w, h, age = float(nums[0]), float(nums[1]), float(nums[2])
    bmr = 10 * w + 6.25 * h - 5 * age + 5
    maint = bmr * 1.375
    cut = maint - 500
    bulk = maint + 350
    await edit_or_reply(e, f"<b>🔥 حاسبة السعرات الحرارية اليومية</b>\n<blockquote>• الحرق الأساسي (BMR): <code>{bmr:.0f}</code> سعرة\n• للمحافظة على الوزن: <code>{maint:.0f}</code> سعرة\n• للتنشيف وخسارة الوزن: <code>{cut:.0f}</code> سعرة\n• لزيادة الوزن والعضل: <code>{bulk:.0f}</code> سعرة</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"احتياج الماء(?:\s+(\d+(?:\.\d+)?))?$", command=("احتياج الماء", plugin_category), info={"header": "حساب احتياجك اليومي من الماء حسب الوزن بالكيلوغرام"})
async def pr_water(e):
    if not e.pattern_match.group(1):
        return await edit_delete(e, "❌ الصيغة: `.احتياج الماء [وزنك بالكيلو]` — مثال: `.احتياج الماء 85`")
    w = float(e.pattern_match.group(1))
    liters = w * 0.033
    cups = liters / 0.25
    await edit_or_reply(e, f"<b>💧 احتياجك اليومي من الماء</b>\n<blockquote>• الوزن: <code>{w:g} كغم</code>\n• الكمية الموصى بها: <code>{liters:.2f} لتر</code> يومياً (حوالي <code>{cups:.0f}</code> كوب)</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"الوزن المثالي(?:\s+(\d+(?:\.\d+)?))?$", command=("الوزن المثالي", plugin_category), info={"header": "حساب نطاق الوزن الصحي المثالي حسب الطول بالسنتيمتر"})
async def pr_ideal(e):
    if not e.pattern_match.group(1):
        return await edit_delete(e, "❌ الصيغة: `.الوزن المثالي [طولك بالسم]` — مثال: `.الوزن المثالي 180`")
    h_m = float(e.pattern_match.group(1)) / 100.0
    lo, hi = 18.5 * h_m * h_m, 24.9 * h_m * h_m
    await edit_or_reply(e, f"<b>⚖️ نطاق الوزن الصحي المثالي</b>\n<blockquote>• الطول: <code>{h_m*100:.0f} سم</code>\n• النطاق الصحي (BMI 18.5–24.9): من <code>{lo:.1f}</code> إلى <code>{hi:.1f} كغم</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تمرين اليوم$", command=("تمرين اليوم", plugin_category), info={"header": "خطة تمرين رياضية يومية بوزن الجسم فقط بدون أوزان"})
async def pr_workout(e):
    t, b = random.choice(BODYWEIGHT_WORKOUTS)
    await edit_or_reply(e, f"<b>💪 {t}</b>\n<blockquote>{b}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"بومودورو(?:\s+(\d{1,2}))?$", command=("بومودورو", plugin_category), info={"header": "تشغيل جلسة تركيز بومودورو مع تنبيه عند انتهائها (افتراضي 25 دقيقة)"})
async def pr_pomo(e):
    mins = max(1, min(60, int(e.pattern_match.group(1) or 25)))
    await edit_or_reply(e, f"<b>🍅 بدأت جلسة التركيز (بومودورو)</b>\n<blockquote>• المدة: <code>{mins} دقيقة</code>\n• ركّز على عملك الآن وسأرسل لك تنبيهاً فور انتهاء الجلسة ✓</blockquote>\n" + RIGHTS_BOX, parse_mode="html")

    async def _remind():
        await asyncio.sleep(mins * 60)
        try:
            await e.client.send_message(e.chat_id, f"🔔 <b>انتهت جلسة البومودورو ({mins} دقيقة)!</b>\nخذ استراحة 5 دقائق الآن ☕✨", parse_mode="html")
        except Exception:
            pass

    e.client.loop.create_task(_remind())


@rthon_bot.rthon_cmd(pattern=r"مذكرة يومية(?:\s+([\s\S]+))?$", command=("مذكرة يومية", plugin_category), info={"header": "حفظ تدوينة أو فكرة في مذكراتك اليومية"})
async def pr_adddiary(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t:
        return await edit_delete(e, "❌ اكتب مذكرتك بعد الأمر: `.مذكرة يومية أنهيت برمجة البوت بنجاح`")
    items = _load_list("RTHON_DIARY")
    items.append({"t": t[:250], "d": datetime.now().strftime("%Y-%m-%d %H:%M")})
    _save_list("RTHON_DIARY", items[-50:])
    await edit_or_reply(e, f"📓 **تم حفظ المذكرة بنجاح!** (الإجمالي: `{len(items)}`)")


@rthon_bot.rthon_cmd(pattern=r"مذكراتي$", command=("مذكراتي", plugin_category), info={"header": "عرض جميع مذكراتك اليومية المحفوظة"})
async def pr_listdiary(e):
    items = _load_list("RTHON_DIARY")
    if not items:
        return await edit_or_reply(e, "📓 لا توجد مذكرات محفوظة بعد. أضف بـ: `.مذكرة يومية [نص]`")
    body = "\n\n".join(f"<b>{i}. [{x['d']}]</b>\n{html.escape(x['t'])}" for i, x in enumerate(items[-15:], 1))
    await edit_or_reply(e, f"<b>📓 مذكراتي اليومية ({len(items)})</b>\n<blockquote expandable>{body}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"مسح مذكراتي$", command=("مسح مذكراتي", plugin_category), info={"header": "مسح جميع المذكرات اليومية المحفوظة"})
async def pr_cleardiary(e):
    delgvar("RTHON_DIARY")
    await edit_or_reply(e, "✅ **تم مسح جميع المذكرات اليومية بنجاح.**")


@rthon_bot.rthon_cmd(pattern=r"مدة القراءة(?:\s+([\s\S]+))?$", command=("مدة القراءة", plugin_category), info={"header": "حساب الوقت اللازم لقراءة نص أو مقال بالرد عليه"})
async def pr_readtime(e):
    t = (e.pattern_match.group(1) or "").strip()
    if not t and e.is_reply:
        rep = await e.get_reply_message(); t = (rep.raw_text or "").strip() if rep else ""
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    words = len(t.split())
    secs = max(5, int(words / 3.0))
    await edit_or_reply(e, f"<b>📖 تقدير مدة القراءة</b>\n<blockquote>• عدد الكلمات: <code>{words}</code> كلمة\n• مدة القراءة التقريبية: <code>{secs // 60} دقيقة و {secs % 60} ثانية</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"فرق التواريخ(?:\s+([\s\S]+))?$", command=("فرق التواريخ", plugin_category), info={"header": "حساب عدد الأيام بين تاريخين (YYYY-MM-DD | YYYY-MM-DD)"})
async def pr_datediff(e):
    arg = (e.pattern_match.group(1) or "").strip()
    dates = re.findall(r"\d{4}-\d{2}-\d{2}", arg)
    if len(dates) < 2:
        return await edit_delete(e, "❌ الصيغة: `.فرق التواريخ 2026-01-01 | 2026-12-31`")
    try:
        d1 = datetime.strptime(dates[0], "%Y-%m-%d")
        d2 = datetime.strptime(dates[1], "%Y-%m-%d")
    except ValueError:
        return await edit_delete(e, "❌ تأكد من صحة التاريخين بصيغة `YYYY-MM-DD`.")
    days = abs((d2 - d1).days)
    await edit_or_reply(e, f"<b>📅 الفرق بين التاريخين</b>\n<blockquote>• من: <code>{dates[0]}</code> إلى <code>{dates[1]}</code>\n• الفرق: <code>{days:,} يوم</code> (حوالي <code>{days/7:.1f}</code> أسبوع / <code>{days/30.44:.1f}</code> شهر)</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تقويم الشهر(?:\s+(\d{4})\s+(\d{1,2}))?$", command=("تقويم الشهر", plugin_category), info={"header": "عرض تقويم الشهر الحالي أو أي شهر تختاره"})
async def pr_cal_month(e):
    now = datetime.now()
    yr = int(e.pattern_match.group(1) or now.year)
    mo = max(1, min(12, int(e.pattern_match.group(2) or now.month)))
    cal_txt = calendar.month(yr, mo)
    await edit_or_reply(e, f"<b>🗓️ تقويم {yr}/{mo:02d}</b>\n<pre>{cal_txt}</pre>\n" + RIGHTS_BOX, parse_mode="html")
