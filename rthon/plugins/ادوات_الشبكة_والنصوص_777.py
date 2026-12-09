"""
777 RTHON — Network Diagnostics, Text Files, Compression & Text Processors (14 Commands)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import base64
import collections
import html
import io
import json
import re
import socket
import time
import urllib.request
import zlib

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "ادوات_الشبكة_والنصوص"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


async def _txt(e) -> str:
    arg = (e.pattern_match.group(1) if e.pattern_match and e.pattern_match.lastindex else "") or ""
    if arg.strip():
        return arg.strip()
    if e.is_reply:
        rep = await e.get_reply_message()
        if rep and rep.raw_text:
            return rep.raw_text.strip()
    return ""


@rthon_bot.rthon_cmd(pattern=r"فحص ايبي(?:\s+(\S+))?$", command=("فحص ايبي", plugin_category), info={"header": "معرفة الدولة والشركة والموقع التقريبي لعنوان IP"})
async def nt_ip(e):
    ip = (e.pattern_match.group(1) or "").strip()
    if not ip: return await edit_delete(e, "❌ الصيغة: `.فحص ايبي 8.8.8.8`")
    st = await edit_or_reply(e, f"🌐 **جاري فحص IP:** `{ip}`...")
    def _lookup():
        req = urllib.request.Request(f"http://ip-api.com/json/{ip}?fields=status,country,city,isp,org,as,query", headers={"User-Agent": "777-RTHON"})
        with urllib.request.urlopen(req, timeout=8) as r:
            return json.loads(r.read().decode("utf-8"))
    try:
        d = await asyncio.to_thread(_lookup)
        if d.get("status") != "success":
            return await edit_delete(st, f"❌ عنوان IP غير صالح أو لم يتم العثور على بيانات: `{ip}`")
        await edit_or_reply(
            st,
            f"<b>🌐 تفاصيل عنوان IP: <code>{html.escape(d.get('query', ip))}</code></b>\n"
            f"<blockquote>• الدولة: <code>{html.escape(str(d.get('country','?')))}</code> | المدينة: <code>{html.escape(str(d.get('city','?')))}</code>\n"
            f"• المزود (ISP): <code>{html.escape(str(d.get('isp','?')))}</code>\n"
            f"• المنظمة: <code>{html.escape(str(d.get('org','?')))}</code></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    except Exception as exc:
        await edit_delete(st, f"❌ تعذر الفحص: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"فحص دومين(?:\s+(\S+))?$", command=("فحص دومين", plugin_category), info={"header": "استخراج عناوين IP الخاصة بأي دومين عبر DNS"})
async def nt_dns(e):
    dom = re.sub(r"^https?://", "", (e.pattern_match.group(1) or "").strip()).split("/")[0]
    if not dom: return await edit_delete(e, "❌ الصيغة: `.فحص دومين google.com`")
    try:
        ips = sorted({info[4][0] for info in await asyncio.to_thread(socket.getaddrinfo, dom, None)})[:8]
        await edit_or_reply(e, f"<b>🔎 فحص DNS — <code>{html.escape(dom)}</code></b>\n<blockquote>" + "\n".join(f"• <code>{x}</code>" for x in ips) + "</blockquote>\n" + RIGHTS_BOX, parse_mode="html")
    except Exception as exc:
        await edit_delete(e, f"❌ تعذر حل الدومين: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"فحص استجابة(?:\s+(\S+))?$", command=("فحص استجابة", plugin_category), info={"header": "قياس سرعة استجابة وكود HTTP لأي موقع"})
async def nt_http(e):
    url = (e.pattern_match.group(1) or "").strip()
    if not url: return await edit_delete(e, "❌ الصيغة: `.فحص استجابة https://google.com`")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    st = await edit_or_reply(e, "⚡ **جاري قياس استجابة الموقع...**")
    def _ping():
        t0 = time.perf_counter()
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "777-RTHON"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, (time.perf_counter() - t0) * 1000, r.headers.get("Server", "غير معروف")
    try:
        code, ms, srv = await asyncio.to_thread(_ping)
        await edit_or_reply(st, f"<b>⚡ استجابة الموقع</b>\n<blockquote>• الرابط: <code>{html.escape(url)}</code>\n• الكود: <code>{code} OK</code> | السرعة: <code>{ms:.0f} ms</code>\n• السيرفر: <code>{html.escape(srv)}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")
    except Exception as exc:
        await edit_delete(st, f"❌ فشل الاتصال بالموقع: `{exc}`")


@rthon_bot.rthon_cmd(pattern=r"تحويل لملف(?:\s+(\S+))?$", command=("تحويل لملف", plugin_category), info={"header": "تحويل النص المردود عليه إلى ملف TXT قابل للتحميل"})
async def nt_tofile(e):
    if not e.is_reply: return await edit_delete(e, "❌ ردّ على رسالة نصية لتحويلها إلى ملف.")
    rep = await e.get_reply_message()
    txt = (rep.raw_text or "").strip() if rep else ""
    if not txt: return await edit_delete(e, "❌ الرسالة لا تحتوي على نص.")
    fn = re.sub(r"[^\w.\-]", "_", (e.pattern_match.group(1) or "text_777.txt").strip())
    if "." not in fn: fn += ".txt"
    bio = io.BytesIO(txt.encode("utf-8")); bio.name = fn
    await e.client.send_file(e.chat_id, bio, caption=f"📄 **تم التحويل إلى ملف:** `{fn}`")
    await e.delete()


@rthon_bot.rthon_cmd(pattern=r"قراءة ملف$", command=("قراءة ملف", plugin_category), info={"header": "قراءة محتوى ملف نصي أو برمجي بالرد عليه مباشرة"})
async def nt_readfile(e):
    if not e.is_reply: return await edit_delete(e, "❌ ردّ على ملف نصي أو كود (.txt / .py / .json).")
    rep = await e.get_reply_message()
    if not rep or not rep.document: return await edit_delete(e, "❌ الرسالة المردود عليها ليست ملفاً.")
    data = await e.client.download_media(rep, file=bytes)
    if not data: return await edit_delete(e, "❌ تعذر تحميل الملف.")
    txt = data[:3600].decode("utf-8", errors="replace")
    await edit_or_reply(e, f"<b>📄 محتوى الملف (أول 3600 حرف)</b>\n<pre>{html.escape(txt)}</pre>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تشفير ضغط(?:\s+([\s\S]+))?$", command=("تشفير ضغط", plugin_category), info={"header": "ضغط نص طويل باستخدام zlib + Base64"})
async def nt_zcomp(e):
    t = await _txt(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    comp = base64.b64encode(zlib.compress(t.encode("utf-8"), 9)).decode("ascii")
    await edit_or_reply(e, f"<b>🗜️ نص مضغوط (zlib)</b>\n<blockquote>• قبل: <code>{len(t.encode())}</code> بايت | بعد: <code>{len(comp)}</code> بايت\n• الكود: <code>{comp[:3000]}</code></blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تحويل جدول(?:\s+([\s\S]+))?$", command=("تحويل جدول", plugin_category), info={"header": "تحويل أسطر مفصولة بـ | إلى جدول منسّق"})
async def nt_table(e):
    t = await _txt(e)
    if not t: return await edit_delete(e, "❌ اكتب أسطراً مفصولة بـ `|` أو ردّ على رسالة.")
    rows = [[c.strip() for c in ln.split("|")] for ln in t.splitlines() if ln.strip()]
    cols = max(len(r) for r in rows)
    widths = [max(len(r[i]) if i < len(r) else 0 for r in rows) for i in range(cols)]
    lines = []
    for r in rows[:25]:
        lines.append(" | ".join((r[i] if i < len(r) else "").ljust(widths[i]) for i in range(cols)))
    await edit_or_reply(e, f"<pre>{html.escape(chr(10).join(lines))}</pre>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ازالة التشكيل(?:\s+([\s\S]+))?$", command=("ازالة التشكيل", plugin_category), info={"header": "إزالة الحركات والتشكيل والتطويل من النص العربي"})
async def nt_nodiac(e):
    t = await _txt(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    clean = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", t)
    await edit_or_reply(e, f"<b>✨ النص بدون تشكيل</b>\n<blockquote>{html.escape(clean)}</blockquote>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"استخراج ايميلات(?:\s+([\s\S]+))?$", command=("استخراج ايميلات", plugin_category), info={"header": "استخراج جميع عناوين البريد الإلكتروني من النص"})
async def nt_emails(e):
    t = await _txt(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    found = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", t)))
    if not found: return await edit_delete(e, "❌ لم يتم العثور على أي بريد إلكتروني.")
    await edit_or_reply(e, f"<b>📧 الإيميلات المستخرجة ({len(found)})</b>\n<blockquote>" + "\n".join(f"• <code>{html.escape(x)}</code>" for x in found) + "</blockquote>\n" + RIGHTS_BOX, parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"استخراج هاشتاك(?:\s+([\s\S]+))?$", command=("استخراج هاشتاك", plugin_category), info={"header": "استخراج جميع الهاشتاكات من النص"})
async def nt_tags(e):
    t = await _txt(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    found = sorted(set(re.findall(r"#[\w\u0600-\u06FF]+", t)))
    if not found: return await edit_delete(e, "❌ لا توجد هاشتاكات في النص.")
    await edit_or_reply(e, f"<b>#️⃣ الهاشتاكات ({len(found)})</b>\n<blockquote><code>{' '.join(found)}</code></blockquote>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"عكس الاسطر(?:\s+([\s\S]+))?$", command=("عكس الاسطر", plugin_category), info={"header": "عكس ترتيب الأسطر من الأسفل للأعلى"})
async def nt_revlines(e):
    t = await _txt(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    res = "\n".join(reversed(t.splitlines()))
    await edit_or_reply(e, html.escape(res), parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"ترقيم الاسطر(?:\s+([\s\S]+))?$", command=("ترقيم الاسطر", plugin_category), info={"header": "إضافة أرقام متسلسلة بداية كل سطر"})
async def nt_numl(e):
    t = await _txt(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    res = "\n".join(f"{i:02d}) {ln}" for i, ln in enumerate(t.splitlines(), 1))
    await edit_or_reply(e, f"<pre>{html.escape(res[:3800])}</pre>", parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"تبديل كلمة(?:\s+([\s\S]+))?$", command=("تبديل كلمة", plugin_category), info={"header": "استبدال كلمة بأخرى داخل رسالة بالرد عليها (قديم | جديد)"})
async def nt_repword(e):
    arg = (e.pattern_match.group(1) or "").strip()
    if not e.is_reply or "|" not in arg:
        return await edit_delete(e, "❌ ردّ على رسالة واكتب: `.تبديل كلمة قديم | جديد`")
    old, new = [x.strip() for x in arg.split("|", 1)]
    rep = await e.get_reply_message()
    txt = (rep.raw_text or "") if rep else ""
    res = txt.replace(old, new)
    await edit_or_reply(e, html.escape(res[:3900]), parse_mode="html")


@rthon_bot.rthon_cmd(pattern=r"احصاء الكلمات(?:\s+([\s\S]+))?$", command=("احصاء الكلمات", plugin_category), info={"header": "تحليل أكثر الكلمات تكراراً داخل النص"})
async def nt_wordfreq(e):
    t = await _txt(e)
    if not t: return await edit_delete(e, "❌ اكتب نصاً أو ردّ على رسالة.")
    words = re.findall(r"[\w\u0600-\u06FF]+", t.lower())
    top = collections.Counter(words).most_common(10)
    body = "\n".join(f"• <code>{html.escape(w)}</code> — {c} مرة" for w, c in top)
    await edit_or_reply(e, f"<b>📊 أكثر الكلمات تكراراً (الإجمالي: {len(words)})</b>\n<blockquote>{body}</blockquote>\n" + RIGHTS_BOX, parse_mode="html")
