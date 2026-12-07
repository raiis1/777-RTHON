# @Source_R777 - 777 RTHON
# Copyright (C) 2022-2026 TRalls. All Rights Reserved
# <https://t.me/Source_R777> | <https://github.com/raiis1/777-RTHON/>

from __future__ import annotations

import asyncio
import email.utils
import hashlib
import html
import io
import math
import os
import re
import time
import urllib.request
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageDraw, ImageFont, features
from telethon import utils
from telethon.errors import FloodWaitError
from telethon.tl import functions
from telethon.tl.functions.users import GetFullUserRequest

try:
    import pytz
except Exception:
    pytz = None

from ..Config import Config
from ..helpers.utils import _format
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from . import edit_delete, edit_or_reply, logging, rthon_bot

plugin_category = "الادوات"
LOGS = logging.getLogger(__name__)
CHANGE_TIME = max(60, int(gvarstatus("CHANGE_TIME"))) if (gvarstatus("CHANGE_TIME") and str(gvarstatus("CHANGE_TIME")).isdigit()) else 60
NORM_DIGITS = "1234567890"

digitalpic_path = os.path.join(os.getcwd(), "rthon", "digital_pic.png")
autophoto_path = os.path.join(os.getcwd(), "rthon", "photo_pfp.jpg")
custom_bg_path = os.path.join(os.getcwd(), "rthon", "custom_clock_bg.jpg")

NAUTO = gvarstatus("Z_NAUTO") or r"(?:الاسم تلقائي|الاسم التلقائي|الاسم الوقتي|اسم وقتي|اسم تلقائي)"
PAUTO = gvarstatus("Z_PAUTO") or r"(?:البروفايل تلقائي|البروفايل التلقائي|الصوره الوقتيه|الصورة الوقتية|صوره وقتيه|البروفايل)"
BAUTO = gvarstatus("Z_BAUTO") or r"(?:البايو تلقائي|البايو التلقائي|البايو الوقتي|بايو وقتي|نبذه وقتيه|النبذه الوقتيه|النبذة الوقتية)"

_AUTO_TASKS: dict[str, asyncio.Task] = {}
_WAKE_EVENTS: dict[str, asyncio.Event] = {}
_FORCE_FLAGS: dict[str, bool] = {"pic": False, "name": False, "bio": False}
_LAST_PHOTO: dict[str, object] = {"photo": None}
_LAST_UPDATE_TS: dict[str, float] = {"pic": 0.0, "name": 0.0, "bio": 0.0}

# مزامنة وقت الإنترنت + سيرفر تليغرام (لمنع أي خلل في ساعة اللينكس أو البروكسي)
_NET_CLOCK_STATE: dict[str, object] = {
    "offset_sec": 0.0,
    "last_sync": 0.0,
    "synced": 0.0,
    "source": "النظام",
}

_TZ_ALIASES = {
    "بغداد": ("Asia/Baghdad", "BAGHDAD", 3),
    "العراق": ("Asia/Baghdad", "BAGHDAD", 3),
    "عراق": ("Asia/Baghdad", "BAGHDAD", 3),
    "الرياض": ("Asia/Riyadh", "RIYADH", 3),
    "السعودية": ("Asia/Riyadh", "RIYADH", 3),
    "السعوديه": ("Asia/Riyadh", "RIYADH", 3),
    "الكويت": ("Asia/Kuwait", "KUWAIT", 3),
    "قطر": ("Asia/Qatar", "DOHA", 3),
    "البحرين": ("Asia/Bahrain", "MANAMA", 3),
    "اليمن": ("Asia/Aden", "SANAA", 3),
    "سوريا": ("Asia/Damascus", "DAMASCUS", 3),
    "الاردن": ("Asia/Amman", "AMMAN", 3),
    "الأردن": ("Asia/Amman", "AMMAN", 3),
    "دبي": ("Asia/Dubai", "DUBAI", 4),
    "الامارات": ("Asia/Dubai", "DUBAI", 4),
    "الإمارات": ("Asia/Dubai", "DUBAI", 4),
    "عمان": ("Asia/Muscat", "MUSCAT", 4),
    "القاهرة": ("Africa/Cairo", "CAIRO", 2),
    "مصر": ("Africa/Cairo", "CAIRO", 2),
    "اسطنبول": ("Europe/Istanbul", "ISTANBUL", 3),
    "تركيا": ("Europe/Istanbul", "ISTANBUL", 3),
    "لندن": ("Europe/London", "LONDON", 0),
    "المانيا": ("Europe/Berlin", "BERLIN", 1),
    "ألمانيا": ("Europe/Berlin", "BERLIN", 1),
}

CLOCK_THEMES = {
    "1": {
        "name": "سايبر أزرق وذهبي",
        "bg_top": (10, 15, 32),
        "bg_bot": (26, 44, 78),
        "outer_ring": (0, 205, 255),
        "inner_ring": (255, 205, 80),
        "tick": (70, 165, 210),
        "title": (255, 212, 95),
        "time": (255, 255, 255),
        "sub": (115, 228, 255),
        "date": (205, 218, 238),
    },
    "2": {
        "name": "ملكي أسود وذهبي",
        "bg_top": (10, 10, 12),
        "bg_bot": (34, 27, 14),
        "outer_ring": (218, 175, 62),
        "inner_ring": (255, 224, 130),
        "tick": (165, 132, 48),
        "title": (245, 206, 95),
        "time": (255, 250, 235),
        "sub": (230, 190, 90),
        "date": (205, 195, 170),
    },
    "3": {
        "name": "بنفسجي كوني",
        "bg_top": (18, 10, 36),
        "bg_bot": (58, 20, 88),
        "outer_ring": (235, 95, 225),
        "inner_ring": (130, 180, 255),
        "tick": (175, 105, 220),
        "title": (255, 165, 240),
        "time": (255, 255, 255),
        "sub": (165, 210, 255),
        "date": (225, 205, 245),
    },
    "4": {
        "name": "زمردي فاخر",
        "bg_top": (8, 24, 20),
        "bg_bot": (18, 62, 48),
        "outer_ring": (45, 225, 160),
        "inner_ring": (238, 198, 88),
        "tick": (60, 175, 130),
        "title": (245, 210, 105),
        "time": (248, 255, 250),
        "sub": (115, 245, 195),
        "date": (198, 232, 218),
    },
    "5": {
        "name": "أحمر ناري",
        "bg_top": (26, 8, 12),
        "bg_bot": (72, 16, 22),
        "outer_ring": (255, 82, 65),
        "inner_ring": (255, 195, 85),
        "tick": (190, 75, 65),
        "title": (255, 195, 100),
        "time": (255, 250, 248),
        "sub": (255, 145, 125),
        "date": (235, 200, 198),
    },
    "6": {
        "name": "منتصف الليل الفضي",
        "bg_top": (14, 18, 26),
        "bg_bot": (36, 44, 58),
        "outer_ring": (205, 220, 238),
        "inner_ring": (125, 148, 178),
        "tick": (130, 148, 172),
        "title": (220, 232, 248),
        "time": (255, 255, 255),
        "sub": (175, 198, 225),
        "date": (195, 208, 225),
    },
}

_AR_FORMS = {
    "\u0621": ("\ufe80", None, None, None),
    "\u0622": ("\ufe81", "\ufe82", None, None),
    "\u0623": ("\ufe83", "\ufe84", None, None),
    "\u0624": ("\ufe85", "\ufe86", None, None),
    "\u0625": ("\ufe87", "\ufe88", None, None),
    "\u0626": ("\ufe89", "\ufe8a", "\ufe8b", "\ufe8c"),
    "\u0627": ("\ufe8d", "\ufe8e", None, None),
    "\u0628": ("\ufe8f", "\ufe90", "\ufe91", "\ufe92"),
    "\u0629": ("\ufe93", "\ufe94", None, None),
    "\u062a": ("\ufe95", "\ufe96", "\ufe97", "\ufe98"),
    "\u062b": ("\ufe99", "\ufe9a", "\ufe9b", "\ufe9c"),
    "\u062c": ("\ufe9d", "\ufe9e", "\ufe9f", "\ufea0"),
    "\u062d": ("\ufea1", "\ufea2", "\ufea3", "\ufea4"),
    "\u062e": ("\ufea5", "\ufea6", "\ufea7", "\ufea8"),
    "\u062f": ("\ufea9", "\ufeaa", None, None),
    "\u0630": ("\ufeab", "\ufeac", None, None),
    "\u0631": ("\ufead", "\ufeae", None, None),
    "\u0632": ("\ufeaf", "\ufeb0", None, None),
    "\u0633": ("\ufeb1", "\ufeb2", "\ufeb3", "\ufeb4"),
    "\u0634": ("\ufeb5", "\ufeb6", "\ufeb7", "\ufeb8"),
    "\u0635": ("\ufeb9", "\ufeba", "\ufebb", "\ufebc"),
    "\u0636": ("\ufebd", "\ufebe", "\ufebf", "\ufec0"),
    "\u0637": ("\ufec1", "\ufec2", "\ufec3", "\ufec4"),
    "\u0638": ("\ufec5", "\ufec6", "\ufec7", "\ufec8"),
    "\u0639": ("\ufec9", "\ufeca", "\ufecb", "\ufecc"),
    "\u063a": ("\ufecd", "\ufece", "\ufecf", "\ufed0"),
    "\u0640": ("\u0640", "\u0640", "\u0640", "\u0640"),
    "\u0641": ("\ufed1", "\ufed2", "\ufed3", "\ufed4"),
    "\u0642": ("\ufed5", "\ufed6", "\ufed7", "\ufed8"),
    "\u0643": ("\ufed9", "\ufeda", "\ufedb", "\ufedc"),
    "\u0644": ("\ufedd", "\ufede", "\ufedf", "\ufee0"),
    "\u0645": ("\ufee1", "\ufee2", "\ufee3", "\ufee4"),
    "\u0646": ("\ufee5", "\ufee6", "\ufee7", "\ufee8"),
    "\u0647": ("\ufee9", "\ufeea", "\ufeeb", "\ufeec"),
    "\u0648": ("\ufeed", "\ufeee", None, None),
    "\u0649": ("\ufeef", "\ufef0", None, None),
    "\u064a": ("\ufef1", "\ufef2", "\ufef3", "\ufef4"),
    "\u06cc": ("\ufbfc", "\ufbfd", "\ufbfe", "\ufbff"),
    "\u06a9": ("\ufb8e", "\ufb8f", "\ufb90", "\ufb91"),
    "\u0686": ("\ufb7a", "\ufb7b", "\ufb7c", "\ufb7d"),
    "\u067e": ("\ufb56", "\ufb57", "\ufb58", "\ufb59"),
    "\u06af": ("\ufb92", "\ufb93", "\ufb94", "\ufb95"),
}


def _has_arabic(text: str) -> bool:
    return any("\u0600" <= ch <= "\u06ff" for ch in text)


def _shape_arabic_rtl(text: str) -> str:
    if not _has_arabic(text) or features.check("raqm"):
        return text
    chars = list(text)
    shaped: list[str] = []
    n = len(chars)
    for i, ch in enumerate(chars):
        forms = _AR_FORMS.get(ch)
        if not forms:
            shaped.append(ch)
            continue
        prev_connects = i > 0 and chars[i - 1] in _AR_FORMS and _AR_FORMS[chars[i - 1]][2] is not None
        next_connects = i + 1 < n and chars[i + 1] in _AR_FORMS and _AR_FORMS[chars[i + 1]][1] is not None
        if prev_connects and next_connects and forms[3]:
            shaped.append(forms[3])
        elif prev_connects and forms[1]:
            shaped.append(forms[1])
        elif next_connects and forms[2]:
            shaped.append(forms[2])
        else:
            shaped.append(forms[0])
    tokens = re.findall(r"[A-Za-z0-9:._+-]+|[^A-Za-z0-9:._+-]+", "".join(shaped))
    return "".join(tok if re.fullmatch(r"[A-Za-z0-9:._+-]+", tok) else tok[::-1] for tok in reversed(tokens))


def _is_enabled(key: str) -> bool:
    val = gvarstatus(key)
    return str(val).strip().lower() in ("true", "1", "yes", "on")


def _get_change_time() -> int:
    raw = gvarstatus("CHANGE_TIME")
    if raw and str(raw).isdigit():
        return max(60, min(600, int(raw)))
    return CHANGE_TIME


def _get_mtproto_offset() -> float | None:
    try:
        sender = getattr(rthon_bot, "_sender", None)
        state = getattr(sender, "_state", None)
        if state is not None and hasattr(state, "time_offset"):
            off = float(state.time_offset)
            if abs(off) < 86400 * 30:
                return off
    except Exception:
        pass
    return None


def _sync_network_utc_offset(force: bool = False) -> float:
    now_mono = time.time()
    if not force and _NET_CLOCK_STATE["synced"] and (now_mono - float(_NET_CLOCK_STATE["last_sync"]) < 1800):
        return float(_NET_CLOCK_STATE["offset_sec"])

    for url in (
        "https://www.google.com/generate_204",
        "https://1.1.1.1/cdn-cgi/trace",
        "https://api.telegram.org/",
    ):
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "777-RTHON/7.0"})
            t0 = time.time()
            with urllib.request.urlopen(req, timeout=5) as resp:
                t1 = time.time()
                date_hdr = resp.headers.get("Date")
                if date_hdr:
                    dt_net = email.utils.parsedate_to_datetime(date_hdr)
                    if dt_net.tzinfo is None:
                        dt_net = dt_net.replace(tzinfo=timezone.utc)
                    offset = dt_net.timestamp() - ((t0 + t1) / 2.0)
                    _NET_CLOCK_STATE["offset_sec"] = 0.0 if abs(offset) < 2.0 else round(offset, 2)
                    _NET_CLOCK_STATE["last_sync"] = t1
                    _NET_CLOCK_STATE["synced"] = 1.0
                    _NET_CLOCK_STATE["source"] = "HTTP UTC"
                    return float(_NET_CLOCK_STATE["offset_sec"])
        except Exception:
            continue

    mt_off = _get_mtproto_offset()
    if mt_off is not None:
        _NET_CLOCK_STATE["offset_sec"] = 0.0 if abs(mt_off) < 2.0 else round(mt_off, 2)
        _NET_CLOCK_STATE["last_sync"] = time.time()
        _NET_CLOCK_STATE["synced"] = 1.0
        _NET_CLOCK_STATE["source"] = "Telegram MTProto"
        return float(_NET_CLOCK_STATE["offset_sec"])

    return float(_NET_CLOCK_STATE["offset_sec"])


def _resolve_tz():
    tz_raw = (gvarstatus("TZ") or getattr(Config, "TZ", None) or os.environ.get("TZ") or "Asia/Baghdad").strip()

    m_off = re.fullmatch(r"([+-]?\d{1,2}(?:\.\d+)?)", tz_raw)
    if m_off:
        hrs = max(-12.0, min(14.0, float(m_off.group(1))))
        sign = "+" if hrs >= 0 else ""
        return timezone(timedelta(hours=hrs)), f"UTC{sign}{hrs:g}"

    if tz_raw in _TZ_ALIASES:
        tz_name, label, fb_hrs = _TZ_ALIASES[tz_raw]
        if pytz is not None:
            try:
                return pytz.timezone(tz_name), label
            except Exception:
                pass
        return timezone(timedelta(hours=fb_hrs)), label

    label = tz_raw.split("/")[-1].replace("_", " ").upper()[:12]
    if pytz is not None:
        try:
            return pytz.timezone(tz_raw), label
        except Exception:
            pass
    return timezone(timedelta(hours=3)), "BAGHDAD"


def _baghdad_now(lead_seconds: int = 0) -> datetime:
    offset_sec = float(_NET_CLOCK_STATE["offset_sec"])
    manual_min = 0
    raw_man = gvarstatus("CLOCK_MANUAL_OFFSET_MIN")
    if raw_man:
        try:
            manual_min = int(raw_man)
        except ValueError:
            manual_min = 0
    true_utc_ts = time.time() + offset_sec + (manual_min * 60) + lead_seconds
    tz_obj, _ = _resolve_tz()
    return datetime.fromtimestamp(true_utc_ts, tz=timezone.utc).astimezone(tz_obj)


def _format_hm(dt: datetime, with_ampm: bool = False) -> str:
    mode = (gvarstatus("CLOCK_MODE") or "12").strip()
    if mode == "24":
        return dt.strftime("%H:%M")
    if with_ampm:
        ar_ampm = (gvarstatus("CLOCK_AR_AMPM") or "0").strip() == "1"
        suffix = ("ص" if dt.hour < 12 else "م") if ar_ampm else dt.strftime("%p")
        return f"{dt.strftime('%I:%M')} {suffix}"
    return dt.strftime("%I:%M")


def _seconds_until_next_minute() -> float:
    now = _baghdad_now()
    rem = 60.0 - now.second - (now.microsecond / 1_000_000.0)
    base_interval = _get_change_time()
    if base_interval > 60:
        return float(base_interval)
    return max(3.0, rem + 0.5)


def _stylize_digits(text: str) -> str:
    raw_style = gvarstatus("ZI_FN") or Config.ZI_FN or "𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵𝟬"
    style = "".join(str(raw_style).split())
    if len(style) >= 10:
        for idx, ch in enumerate(NORM_DIGITS):
            text = text.replace(ch, style[idx])
    return text


def _load_font(size: int, clean_only: bool = False, arabic: bool = False) -> ImageFont.ImageFont:
    arabic_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "TRalls/media/zarz.ttf",
        "TRallstests/media/zarz.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    ]
    clean_candidates = [
        "rthon/helpers/styles/ProductSans-BoldItalic.ttf",
        "rthon/helpers/styles/RThon.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    if arabic:
        candidates = (
            ["TRalls/media/zarz.ttf", "TRallstests/media/zarz.ttf", *arabic_candidates]
            if features.check("raqm")
            else arabic_candidates
        )
    elif clean_only:
        candidates = clean_candidates
    else:
        candidates = [
            gvarstatus("DEFAULT_PIC") or "",
            "rthon/helpers/styles/RThon.ttf",
            "rthon/helpers/styles/digital.ttf",
            *clean_candidates,
        ]
    for fp in candidates:
        if fp and os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _download_bg_if_needed() -> str | None:
    if gvarstatus("AUTOPIC_LOCAL_BG") == "1" and os.path.isfile(custom_bg_path):
        return custom_bg_path
    src = gvarstatus("DIGITAL_PIC")
    if not src:
        return None
    if os.path.isfile(src):
        return src
    if src.startswith(("http://", "https://")):
        url_hash = hashlib.md5(src.encode("utf-8")).hexdigest()
        if gvarstatus("DIGITAL_PIC_HASH") == url_hash and os.path.isfile(digitalpic_path) and os.path.getsize(digitalpic_path) > 1024:
            return digitalpic_path
        try:
            req = urllib.request.Request(
                src,
                headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
            if len(data) > 1024:
                os.makedirs(os.path.dirname(digitalpic_path), exist_ok=True)
                with open(digitalpic_path, "wb") as fh:
                    fh.write(data)
                addgvar("DIGITAL_PIC_HASH", url_hash)
                return digitalpic_path
        except Exception as exc:
            LOGS.warning("تعذر تحميل DIGITAL_PIC، سيتم استخدام التصميم المدمج: %s", exc)
    return None


def _render_clock_avatar(title_text: str, now_dt: datetime | None = None) -> bytes:
    now = now_dt or _baghdad_now()
    mode = (gvarstatus("CLOCK_MODE") or "12").strip()
    time_str = now.strftime("%H:%M") if mode == "24" else now.strftime("%I:%M")
    ampm_str = "24H" if mode == "24" else now.strftime("%p")
    date_str = now.strftime("%Y - %m - %d")
    _, tz_label = _resolve_tz()
    theme_id = (gvarstatus("AUTOPIC_THEME") or "1").strip()
    th = CLOCK_THEMES.get(theme_id, CLOCK_THEMES["1"])

    bg_path = _download_bg_if_needed()
    if bg_path and os.path.isfile(bg_path):
        try:
            base = Image.open(bg_path).convert("RGBA")
            w, h = base.size
            side = min(w, h)
            left, top = (w - side) // 2, (h - side) // 2
            base = base.crop((left, top, left + side, top + side)).resize((640, 640), Image.Resampling.LANCZOS)

            overlay = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
            od = ImageDraw.Draw(overlay)
            od.rounded_rectangle((70, 215, 570, 445), radius=42, fill=(8, 12, 22, 160), outline=(*th["outer_ring"], 210), width=4)
            composed = Image.alpha_composite(base, overlay).convert("RGB")
            draw = ImageDraw.Draw(composed)

            f_big = _load_font(122, clean_only=False)
            f_small = _load_font(30, clean_only=True)
            bb = draw.textbbox((0, 0), time_str, font=f_big)
            tw, th_px = bb[2] - bb[0], bb[3] - bb[1]
            tx, ty = (640 - tw) / 2 - bb[0], 305 - th_px / 2 - bb[1]
            draw.text((tx + 3, ty + 3), time_str, font=f_big, fill=(0, 0, 0))
            draw.text((tx, ty), time_str, font=f_big, fill=(255, 255, 255))

            sub_txt = f"{ampm_str}  •  {tz_label}"
            sb = draw.textbbox((0, 0), sub_txt, font=f_small)
            stw = sb[2] - sb[0]
            draw.text(((640 - stw) / 2, 392), sub_txt, font=f_small, fill=th["sub"])

            buf = io.BytesIO()
            composed.save(buf, format="JPEG", quality=93)
            return buf.getvalue()
        except Exception as exc:
            LOGS.warning("فشل الرسم على الخلفية المخصصة: %s", exc)

    size = 640
    img = Image.new("RGB", (size, size), th["bg_top"])
    draw = ImageDraw.Draw(img)
    t_r, t_g, t_b = th["bg_top"]
    b_r, b_g, b_b = th["bg_bot"]
    for y in range(size):
        ratio = y / float(size)
        r = int(t_r + (b_r - t_r) * ratio)
        g = int(t_g + (b_g - t_g) * ratio)
        b = int(t_b + (b_b - t_b) * ratio)
        draw.line([(0, y), (size, y)], fill=(r, g, b))

    cx, cy = size // 2, size // 2
    for idx in range(60):
        ang = math.radians(idx * 6 - 90)
        is_major = (idx % 5 == 0)
        r_out = 282
        r_in = 264 if is_major else 273
        draw.line(
            [(cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)), (cx + r_out * math.cos(ang), cy + r_out * math.sin(ang))],
            fill=th["inner_ring"] if is_major else th["tick"],
            width=4 if is_major else 2,
        )

    draw.ellipse((24, 24, size - 24, size - 24), outline=th["outer_ring"], width=6)
    draw.ellipse((42, 42, size - 42, size - 42), outline=th["inner_ring"], width=2)

    clean_title = title_text.strip()[:22] or "777 RTHON"
    is_ar_title = _has_arabic(clean_title)
    display_title = _shape_arabic_rtl(clean_title) if is_ar_title else clean_title

    f_big = _load_font(124, clean_only=False)
    f_med = _load_font(42, clean_only=True, arabic=is_ar_title)
    f_small = _load_font(31, clean_only=True)

    def _center(text: str, y_pos: int, font, fill, shadow: bool = True, rtl: bool = False):
        kw = {"direction": "rtl"} if (rtl and features.check("raqm")) else {}
        try:
            bb = draw.textbbox((0, 0), text, font=font, **kw)
        except Exception:
            kw = {}
            bb = draw.textbbox((0, 0), text, font=font)
        tw, th_px = bb[2] - bb[0], bb[3] - bb[1]
        x = (size - tw) / 2 - bb[0]
        y = y_pos - th_px / 2 - bb[1]
        if shadow:
            draw.text((x + 3, y + 3), text, font=font, fill=(0, 0, 0), **kw)
        draw.text((x, y), text, font=font, fill=fill, **kw)

    _center(display_title, 172, f_med, th["title"], shadow=True, rtl=is_ar_title)
    _center(time_str, 312, f_big, th["time"], shadow=True)
    _center(f"{ampm_str}  •  {tz_label}", 422, f_small, th["sub"], shadow=False)
    _center(date_str, 488, f_small, th["date"], shadow=False)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=93)
    return buf.getvalue()


def trigger_instant_refresh(kind: str = "all") -> None:
    targets = ("pic", "name", "bio") if kind == "all" else (kind,)
    for t in targets:
        _FORCE_FLAGS[t] = True
        ev = _WAKE_EVENTS.get(t)
        if ev is not None:
            ev.set()


async def _sleep_or_wake(kind: str, seconds: float) -> None:
    ev = _WAKE_EVENTS.setdefault(kind, asyncio.Event())
    ev.clear()
    try:
        await asyncio.wait_for(ev.wait(), timeout=max(1.0, seconds))
    except asyncio.TimeoutError:
        pass


async def _delete_previous_autopic(client) -> None:
    old_photo = _LAST_PHOTO.pop("photo", None)
    if old_photo is not None:
        try:
            await client(functions.photos.DeletePhotosRequest([utils.get_input_photo(old_photo)]))
            delgvar("LAST_AUTOPIC_ID")
            return
        except Exception:
            pass

    saved_id = gvarstatus("LAST_AUTOPIC_ID")
    if saved_id and str(saved_id).isdigit():
        target_id = int(saved_id)
        try:
            photos = await client.get_profile_photos("me", limit=5)
            for ph in photos:
                if getattr(ph, "id", None) == target_id:
                    await client(functions.photos.DeletePhotosRequest([utils.get_input_photo(ph)]))
                    break
        except Exception:
            pass
        delgvar("LAST_AUTOPIC_ID")


async def digitalpicloop():
    await asyncio.to_thread(_sync_network_utc_offset)
    last_minute_key = ""
    while _is_enabled("digitalpic"):
        title = gvarstatus("AUTOPIC_TITLE") or "777 RTHON"
        try:
            await asyncio.to_thread(_sync_network_utc_offset)
            forced = _FORCE_FLAGS.pop("pic", False)
            now_dt = _baghdad_now(lead_seconds=0 if forced else 4)
            minute_key = now_dt.strftime("%Y-%m-%d %H:%M")
            if forced or minute_key != last_minute_key:
                jpg_bytes = await asyncio.to_thread(_render_clock_avatar, title, now_dt)
                bio = io.BytesIO(jpg_bytes)
                bio.name = "avatar_777.jpg"
                uploaded = await rthon_bot.upload_file(bio)
                res = await rthon_bot(functions.photos.UploadProfilePhotoRequest(file=uploaded))
                await _delete_previous_autopic(rthon_bot)
                if hasattr(res, "photo") and res.photo is not None:
                    _LAST_PHOTO["photo"] = res.photo
                    addgvar("LAST_AUTOPIC_ID", str(res.photo.id))
                last_minute_key = minute_key
                _LAST_UPDATE_TS["pic"] = time.time()
        except FloodWaitError as ex:
            LOGS.warning("FloodWait in digitalpicloop: %s", ex)
            await _sleep_or_wake("pic", ex.seconds + 2)
            continue
        except asyncio.CancelledError:
            break
        except Exception as exc:
            LOGS.warning("خطأ في البروفايل التلقائي: %s", exc)
        await _sleep_or_wake("pic", _seconds_until_next_minute())


async def autoname_loop():
    await asyncio.to_thread(_sync_network_utc_offset)
    last_minute_key = ""
    while _is_enabled("autoname"):
        try:
            await asyncio.to_thread(_sync_network_utc_offset)
            forced = _FORCE_FLAGS.pop("name", False)
            now_dt = _baghdad_now(lead_seconds=0 if forced else 2)
            minute_key = now_dt.strftime("%Y-%m-%d %H:%M")
            if forced or minute_key != last_minute_key:
                hm = _stylize_digits(_format_hm(now_dt, with_ampm=False))
                base = gvarstatus("AUTONAME_BASE") or gvarstatus("ORIG_FIRST_NAME") or gvarstatus("ALIVE_NAME") or Config.ALIVE_NAME or "777"
                em = gvarstatus("CUSTOM_ALIVE_EMZED") or ""
                sep = gvarstatus("CLOCK_SEP") or "|"
                new_name = f"{em}{base[:42]} {sep} {hm}".strip()[:64]
                await rthon_bot(functions.account.UpdateProfileRequest(first_name=new_name))
                last_minute_key = minute_key
                _LAST_UPDATE_TS["name"] = time.time()
        except FloodWaitError as ex:
            LOGS.warning("FloodWait in autoname_loop: %s", ex)
            await _sleep_or_wake("name", ex.seconds + 2)
            continue
        except asyncio.CancelledError:
            break
        except Exception as exc:
            LOGS.warning("خطأ في الاسم التلقائي: %s", exc)
        await _sleep_or_wake("name", _seconds_until_next_minute())


async def autobio_loop():
    await asyncio.to_thread(_sync_network_utc_offset)
    last_minute_key = ""
    while _is_enabled("autobio"):
        try:
            await asyncio.to_thread(_sync_network_utc_offset)
            forced = _FORCE_FLAGS.pop("bio", False)
            now_dt = _baghdad_now(lead_seconds=0 if forced else 2)
            minute_key = now_dt.strftime("%Y-%m-%d %H:%M")
            if forced or minute_key != last_minute_key:
                hm = _stylize_digits(_format_hm(now_dt, with_ampm=True))
                base_bio = gvarstatus("AUTOBIO_BASE") or gvarstatus("ORIG_BIO") or gvarstatus("DEFAULT_BIO") or "الحمد الله على كل شئ - @Source_R777"
                sep = gvarstatus("CLOCK_SEP") or "|"
                bio = f"░ {base_bio[:44]} {sep} ⏰ {hm}"[:70]
                await rthon_bot(functions.account.UpdateProfileRequest(about=bio))
                last_minute_key = minute_key
                _LAST_UPDATE_TS["bio"] = time.time()
        except FloodWaitError as ex:
            LOGS.warning("FloodWait in autobio_loop: %s", ex)
            await _sleep_or_wake("bio", ex.seconds + 2)
            continue
        except asyncio.CancelledError:
            break
        except Exception as exc:
            LOGS.warning("خطأ في البايو التلقائي: %s", exc)
        await _sleep_or_wake("bio", _seconds_until_next_minute())


def _start_task(name: str, coro_fn):
    old = _AUTO_TASKS.get(name)
    if old and not old.done():
        old.cancel()
    _WAKE_EVENTS[name] = asyncio.Event()
    _FORCE_FLAGS[name] = True
    _AUTO_TASKS[name] = rthon_bot.loop.create_task(coro_fn())


def _stop_task(name: str):
    old = _AUTO_TASKS.pop(name, None)
    if old and not old.done():
        old.cancel()
    ev = _WAKE_EVENTS.pop(name, None)
    if ev is not None:
        ev.set()


@rthon_bot.rthon_cmd(
    pattern=rf"{PAUTO}(?:\s+([\s\S]+))?$",
    command=("البروفايل تلقائي", plugin_category),
    info={"header": "تفعيل البروفايل التلقائي (ساعة بغداد المضبوطة)", "usage": "{tr}البروفايل تلقائي [عنوان اختياري]"},
)
async def start_autopic_cmd(event):
    await asyncio.to_thread(_sync_network_utc_offset, True)
    custom_title = (event.pattern_match.group(1) or "").strip()
    if custom_title:
        addgvar("AUTOPIC_TITLE", custom_title)
    elif not gvarstatus("AUTOPIC_TITLE"):
        addgvar("AUTOPIC_TITLE", "777 RTHON")
    addgvar("digitalpic", "true")
    _start_task("pic", digitalpicloop)
    title = gvarstatus("AUTOPIC_TITLE") or "777 RTHON"
    now_dt = _baghdad_now()
    _, tz_label = _resolve_tz()
    theme_id = (gvarstatus("AUTOPIC_THEME") or "1").strip()
    theme_name = CLOCK_THEMES.get(theme_id, CLOCK_THEMES["1"])["name"]
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل البروفايل التلقائي بنجاح</b>\n"
        f"<blockquote>• العنوان: <code>{html.escape(title)}</code>\n"
        f"• الثيم: <code>{theme_name}</code> (رقم {theme_id})\n"
        f"• الوقت الدقيق الآن ({tz_label}): <code>{_format_hm(now_dt, True)}</code>\n"
        f"• التحديث: متزامن كل {_get_change_time()} ثانية على رأس الدقيقة\n"
        f"• للإيقاف: <code>.ايقاف البروفايل تلقائي</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=rf"{NAUTO}(?:\s+([\s\S]+))?$",
    command=("الاسم تلقائي", plugin_category),
    info={"header": "تفعيل الاسم التلقائي بتوقيت بغداد المضبوط", "usage": "{tr}الاسم تلقائي [اسم اختياري]"},
)
async def start_autoname_cmd(event):
    await asyncio.to_thread(_sync_network_utc_offset, True)
    custom_name = (event.pattern_match.group(1) or "").strip()
    if not gvarstatus("ORIG_FIRST_NAME"):
        try:
            me = await event.client.get_me()
            if me and me.first_name:
                addgvar("ORIG_FIRST_NAME", me.first_name)
        except Exception:
            pass
    if custom_name:
        addgvar("AUTONAME_BASE", custom_name)
    elif not gvarstatus("AUTONAME_BASE"):
        addgvar("AUTONAME_BASE", gvarstatus("ORIG_FIRST_NAME") or Config.ALIVE_NAME or "777")
    addgvar("autoname", "true")
    _start_task("name", autoname_loop)
    base = gvarstatus("AUTONAME_BASE") or "777"
    now_dt = _baghdad_now()
    _, tz_label = _resolve_tz()
    hm = _stylize_digits(_format_hm(now_dt, False))
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل الاسم التلقائي بنجاح</b>\n"
        f"<blockquote>• الاسم الأساسي: <code>{html.escape(base)}</code>\n"
        f"• التوقيت الآن ({tz_label}): <code>{hm}</code>\n"
        f"• للإيقاف وإرجاع اسمك: <code>.ايقاف الاسم تلقائي</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=rf"{BAUTO}(?:\s+([\s\S]+))?$",
    command=("البايو تلقائي", plugin_category),
    info={"header": "تفعيل البايو التلقائي بتوقيت بغداد المضبوط", "usage": "{tr}البايو تلقائي [نص اختياري]"},
)
async def start_autobio_cmd(event):
    await asyncio.to_thread(_sync_network_utc_offset, True)
    if not gvarstatus("ORIG_BIO"):
        try:
            full_me = (await event.client(GetFullUserRequest("me"))).full_user
            if full_me and full_me.about:
                addgvar("ORIG_BIO", full_me.about)
        except Exception:
            pass
    custom_bio = (event.pattern_match.group(1) or "").strip()
    if custom_bio:
        addgvar("AUTOBIO_BASE", custom_bio)
    addgvar("autobio", "true")
    _start_task("bio", autobio_loop)
    base = gvarstatus("AUTOBIO_BASE") or gvarstatus("ORIG_BIO") or gvarstatus("DEFAULT_BIO") or "الحمد الله على كل شئ - @Source_R777"
    now_dt = _baghdad_now()
    _, tz_label = _resolve_tz()
    hm = _stylize_digits(_format_hm(now_dt, True))
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل البايو التلقائي بنجاح</b>\n"
        f"<blockquote>• النص: <code>{html.escape(base)}</code>\n"
        f"• التوقيت الآن ({tz_label}): <code>{hm}</code>\n"
        f"• للإيقاف وإرجاع بايوك الأصلي: <code>.ايقاف البايو تلقائي</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:معاينة الوقتي|معاينة البروفايل)$",
    command=("معاينة الوقتي", plugin_category),
    info={"header": "معاينة صورة البروفايل الوقتي قبل التفعيل"},
)
async def preview_autopic_cmd(event):
    await asyncio.to_thread(_sync_network_utc_offset)
    status = await edit_or_reply(event, "🎨 **جاري تجهيز معاينة صورة البروفايل الوقتي...**")
    title = gvarstatus("AUTOPIC_TITLE") or "777 RTHON"
    now_dt = _baghdad_now()
    _, tz_label = _resolve_tz()
    theme_id = (gvarstatus("AUTOPIC_THEME") or "1").strip()
    theme_name = CLOCK_THEMES.get(theme_id, CLOCK_THEMES["1"])["name"]
    try:
        jpg_bytes = await asyncio.to_thread(_render_clock_avatar, title, now_dt)
        bio = io.BytesIO(jpg_bytes)
        bio.name = "preview_clock_777.jpg"
        await event.client.send_file(
            event.chat_id,
            bio,
            caption=(
                f"🎨 **معاينة البروفايل الوقتي — 777 RTHON**\n"
                f"• الثيم: `{theme_name}` (`{theme_id}`) | التوقيت ({tz_label}): `{_format_hm(now_dt, True)}`\n"
                f"• للتشغيل: `.البروفايل تلقائي`"
            ),
        )
        await status.delete()
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر إنشاء المعاينة: `{exc}`")


@rthon_bot.rthon_cmd(
    pattern=r"خلفية الوقتي$",
    command=("خلفية الوقتي", plugin_category),
    info={"header": "تعيين صورة مخصصة كخلفية للبروفايل الوقتي بالرد على صورة"},
)
async def set_local_bg_cmd(event):
    if not event.is_reply:
        return await edit_delete(event, "❌ ردّ على صورة لتعيينها كخلفية للبروفايل الوقتي.")
    rep = await event.get_reply_message()
    if not rep or not rep.photo:
        return await edit_delete(event, "❌ الرسالة المردود عليها لا تحتوي على صورة.")
    status = await edit_or_reply(event, "🖼️ **جاري حفظ الخلفية وتطبيقها على البروفايل الوقتي...**")
    os.makedirs(os.path.dirname(custom_bg_path), exist_ok=True)
    try:
        await event.client.download_media(rep, file=custom_bg_path)
        addgvar("AUTOPIC_LOCAL_BG", "1")
        trigger_instant_refresh("pic")
        await edit_or_reply(
            status,
            "✅ **تم تعيين الصورة كخلفية للبروفايل الوقتي بنجاح!**\n"
            "• للمعاينة: `.معاينة الوقتي` | للرجوع للتصميم المدمج: `.حذف خلفية الوقتي`",
        )
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر حفظ الصورة: `{exc}`")


@rthon_bot.rthon_cmd(
    pattern=r"حذف خلفية الوقتي$",
    command=("حذف خلفية الوقتي", plugin_category),
    info={"header": "إزالة الخلفية المخصصة والعودة للتصاميم المدمجة"},
)
async def clear_local_bg_cmd(event):
    delgvar("AUTOPIC_LOCAL_BG")
    delgvar("DIGITAL_PIC")
    delgvar("DIGITAL_PIC_HASH")
    for fp in (custom_bg_path, digitalpic_path):
        if os.path.isfile(fp):
            try:
                os.remove(fp)
            except OSError:
                pass
    trigger_instant_refresh("pic")
    await edit_or_reply(event, "✅ **تم حذف الخلفية المخصصة والعودة إلى التصاميم المدمجة الفخمة.**")


@rthon_bot.rthon_cmd(
    pattern=r"(?:ضبط الوقت|توقيت الوقتي)(?:\s+([\s\S]+))?$",
    command=("ضبط الوقت", plugin_category),
    info={"header": "ضبط منطقة الوقت أو نظام 12/24 ساعة للأوامر الوقتية"},
)
async def set_clock_config_cmd(event):
    arg = (event.pattern_match.group(1) or "").strip()
    if not arg:
        return await edit_or_reply(
            event,
            "<b>🕒 إعدادات ضبط الوقت التلقائي</b>\n"
            "<blockquote>"
            "• ضبط المدينة: <code>.ضبط الوقت بغداد</code> (أو الرياض / دبي / القاهرة / اسطنبول / +3)\n"
            "• نظام الساعات: <code>.ضبط الوقت 12</code> أو <code>.ضبط الوقت 24</code>\n"
            "• صيغة صباحاً/مساءً: <code>.ضبط الوقت عربي</code> (ص/م) أو <code>.ضبط الوقت انكليزي</code> (AM/PM)\n"
            "• تغيير الفاصل: <code>.ضبط الوقت فاصل •</code> (أو | أو ⌁)\n"
            "• مدة التحديث: <code>.ضبط الوقت تحديث 60</code> (ثانية)\n"
            "• تقديم/تأخير بالدقائق: <code>.ضبط الوقت فرق +60</code> أو <code>.ضبط الوقت فرق 0</code>\n"
            "• فحص المزامنة: <code>.فحص الوقت</code>"
            "</blockquote>",
            parse_mode="html",
        )

    if arg in ("12", "24"):
        addgvar("CLOCK_MODE", arg)
        trigger_instant_refresh("all")
        return await edit_or_reply(event, f"✅ **تم تغيير نظام ساعة البروفايل إلى نظام `{arg}` ساعة بنجاح.**")

    if arg in ("عربي", "ص/م"):
        addgvar("CLOCK_AR_AMPM", "1")
        trigger_instant_refresh("all")
        return await edit_or_reply(event, "✅ **تم تفعيل صيغة (ص / م) العربية للوقت التلقائي.**")

    if arg in ("انكليزي", "انجليزي", "AM/PM"):
        addgvar("CLOCK_AR_AMPM", "0")
        trigger_instant_refresh("all")
        return await edit_or_reply(event, "✅ **تم تفعيل صيغة (AM / PM) الإنجليزية للوقت التلقائي.**")

    m_sep = re.fullmatch(r"فاصل\s+(\S+)", arg)
    if m_sep:
        sep = m_sep.group(1)[:4]
        addgvar("CLOCK_SEP", sep)
        trigger_instant_refresh("all")
        return await edit_or_reply(event, f"✅ **تم تغيير فاصل الاسم والبايو الوقتي إلى:** `{sep}`")

    m_int = re.fullmatch(r"تحديث\s+(\d{2,3})", arg)
    if m_int:
        secs = max(60, min(600, int(m_int.group(1))))
        addgvar("CHANGE_TIME", str(secs))
        trigger_instant_refresh("all")
        return await edit_or_reply(event, f"✅ **تم ضبط سرعة التحديث على كل `{secs}` ثانية.**")

    m_man = re.fullmatch(r"فرق\s+([+-]?\d{1,4})", arg)
    if m_man:
        mins = int(m_man.group(1))
        if mins == 0:
            delgvar("CLOCK_MANUAL_OFFSET_MIN")
        else:
            addgvar("CLOCK_MANUAL_OFFSET_MIN", str(mins))
        trigger_instant_refresh("all")
        now_dt = _baghdad_now()
        return await edit_or_reply(
            event,
            f"✅ **تم ضبط الفرق اليدوي على `{mins:+d}` دقيقة.**\n• الوقت الآن: `{_format_hm(now_dt, True)}`",
        )

    addgvar("TZ", arg)
    await asyncio.to_thread(_sync_network_utc_offset, True)
    trigger_instant_refresh("all")
    now_dt = _baghdad_now()
    _, tz_label = _resolve_tz()
    await edit_or_reply(
        event,
        f"✅ **تم ضبط المنطقة الزمنية للأوامر الوقتية بنجاح!**\n"
        f"• المنطقة: `{tz_label}` (`{arg}`)\n"
        f"• الوقت الحقيقي الآن: `{_format_hm(now_dt, True)}`",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:فحص الوقت|حالة الوقتي)$",
    command=("فحص الوقت", plugin_category),
    info={"header": "فحص دقة ساعة السيرفر وحالة جميع الأوامر الوقتية"},
)
async def check_clock_cmd(event):
    offset = await asyncio.to_thread(_sync_network_utc_offset, True)
    tz_obj, tz_label = _resolve_tz()
    sys_dt = datetime.now(timezone.utc).astimezone(tz_obj)
    real_dt = _baghdad_now()
    mode = gvarstatus("CLOCK_MODE") or "12"
    man_min = gvarstatus("CLOCK_MANUAL_OFFSET_MIN") or "0"
    theme_id = (gvarstatus("AUTOPIC_THEME") or "1").strip()
    theme_name = CLOCK_THEMES.get(theme_id, CLOCK_THEMES["1"])["name"]
    sync_src = str(_NET_CLOCK_STATE.get("source") or "النظام")
    interval = _get_change_time()
    await edit_or_reply(
        event,
        "<b>🕒 فحص دقة ومزامنة الأوامر الوقتية</b>\n"
        "<blockquote>"
        f"• المنطقة المعتمدة: <code>{tz_label}</code> (نظام <code>{mode}</code> ساعة)\n"
        f"• مصدر المزامنة: <code>{sync_src}</code> | فرق السيرفر: <code>{offset:+.1f}ث</code>\n"
        f"• ساعة نظام اللينكس: <code>{sys_dt.strftime('%I:%M:%S %p')}</code> | فرق يدوي: <code>{man_min}د</code>\n"
        f"• ✅ <b>الوقت الفعلي المعروض:</b> <code>{_format_hm(real_dt, True)}</code> ({real_dt.strftime('%S')}ث)\n"
        f"• الثيم: <code>{theme_name}</code> | التحديث: كل <code>{interval}ث</code>\n"
        f"• البروفايل: {'✅' if _is_enabled('digitalpic') else '⛔'} | الاسم: {'✅' if _is_enabled('autoname') else '⛔'} | البايو: {'✅' if _is_enabled('autobio') else '⛔'}"
        "</blockquote>\n"
        "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )


async def _handle_stop_auto(event, input_str: str):
    target = input_str.strip()
    pic_aliases = {"البروفايل تلقائي", "البروفايل", "البروفايل التلقائي", "الصوره الوقتيه", "الصورة الوقتية", "صوره وقتيه"}
    name_aliases = {"الاسم تلقائي", "الاسم", "الاسم التلقائي", "الاسم الوقتي", "اسم وقتي", "اسم تلقائي"}
    bio_aliases = {"البايو تلقائي", "البايو", "البايو التلقائي", "البايو الوقتي", "النبذه الوقتيه", "النبذة الوقتية", "بايو وقتي"}

    if target in pic_aliases:
        _stop_task("pic")
        was_on = _is_enabled("digitalpic")
        delgvar("digitalpic")
        had_saved = bool(_LAST_PHOTO.get("photo") or gvarstatus("LAST_AUTOPIC_ID"))
        await _delete_previous_autopic(event.client)
        if not had_saved and was_on:
            try:
                photos = await event.client.get_profile_photos("me", limit=1)
                if photos:
                    await event.client(functions.photos.DeletePhotosRequest([utils.get_input_photo(photos[0])]))
            except Exception:
                pass
        return await edit_delete(event, "**⏹️ تم إيقاف البروفايل التلقائي وحذف الصورة المؤقتة بنجاح 𓆰**")

    if target in name_aliases:
        _stop_task("name")
        delgvar("autoname")
        delgvar("AUTONAME_BASE")
        orig = gvarstatus("ORIG_FIRST_NAME") or gvarstatus("ALIVE_NAME") or Config.ALIVE_NAME
        if orig:
            try:
                await event.client(functions.account.UpdateProfileRequest(first_name=orig))
            except Exception:
                pass
        return await edit_delete(event, "**⏹️ تم إيقاف الاسم التلقائي واستعادة اسمك الأصلي بنجاح 𓆰**")

    if target in bio_aliases:
        _stop_task("bio")
        delgvar("autobio")
        delgvar("AUTOBIO_BASE")
        default_bio = gvarstatus("ORIG_BIO") or gvarstatus("DEFAULT_BIO") or "الحمد الله على كل شئ - @Source_R777"
        try:
            await event.client(functions.account.UpdateProfileRequest(about=default_bio[:70]))
        except Exception:
            pass
        return await edit_delete(event, "**⏹️ تم إيقاف البايو التلقائي واستعادة بايوك الأصلي بنجاح 𓆰**")

    if target in ("الوقتي", "التلقائي", "الكل"):
        _stop_task("pic")
        _stop_task("name")
        _stop_task("bio")
        was_pic = _is_enabled("digitalpic")
        delgvar("digitalpic")
        delgvar("autoname")
        delgvar("autobio")
        if was_pic:
            await _delete_previous_autopic(event.client)
        orig = gvarstatus("ORIG_FIRST_NAME") or gvarstatus("ALIVE_NAME") or Config.ALIVE_NAME
        if orig:
            try:
                await event.client(functions.account.UpdateProfileRequest(first_name=orig))
            except Exception:
                pass
        orig_bio = gvarstatus("ORIG_BIO")
        if orig_bio is not None:
            try:
                await event.client(functions.account.UpdateProfileRequest(about=orig_bio[:70]))
            except Exception:
                pass
        return await edit_delete(event, "**⏹️ تم إيقاف جميع الأوامر التلقائية (الاسم والبايو والبروفايل) 𓆰**")

    return await edit_delete(
        event,
        f"الأمر غير معروف: `{target}`\nاستخدم: `.ايقاف الاسم تلقائي` أو `.ايقاف البايو تلقائي` أو `.ايقاف البروفايل تلقائي`",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:الغاء|إلغاء|انهاء|إنهاء|ايقاف|إيقاف|تعطيل)\s+(البروفايل تلقائي|البروفايل التلقائي|البروفايل|الصوره الوقتيه|الصورة الوقتية|صوره وقتيه|الاسم تلقائي|الاسم التلقائي|الاسم الوقتي|الاسم|اسم وقتي|اسم تلقائي|البايو تلقائي|البايو التلقائي|البايو الوقتي|البايو|النبذه الوقتيه|النبذة الوقتية|بايو وقتي|الوقتي|التلقائي|الكل)$",
    command=("ايقاف الوقتي", plugin_category),
    info={"header": "إيقاف الاسم أو البايو أو البروفايل التلقائي", "usage": "{tr}ايقاف الاسم تلقائي"},
)
async def stop_autoprofile_cmd(event):
    await _handle_stop_auto(event, event.pattern_match.group(1))


if _is_enabled("digitalpic"):
    _start_task("pic", digitalpicloop)
if _is_enabled("autoname"):
    _start_task("name", autoname_loop)
if _is_enabled("autobio"):
    _start_task("bio", autobio_loop)
