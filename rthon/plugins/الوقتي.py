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

from PIL import Image, ImageDraw, ImageFilter, ImageFont, features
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

# 0 = بدون ثيم (الساعة صافية فقط) + 10 ثيمات فخمة احترافية
CLOCK_THEMES = {
    "0": {
        "name": "بدون ثيم (الساعة صافية فقط)",
        "plain": True,
        "bg_top": (6, 6, 8),
        "bg_bot": (6, 6, 8),
        "glow": (0, 0, 0),
        "outer_ring": (255, 255, 255),
        "inner_ring": (200, 200, 200),
        "tick": (120, 120, 120),
        "title": (225, 225, 232),
        "time": (255, 255, 255),
        "sub": (195, 200, 210),
        "date": (175, 180, 190),
        "shadow": (0, 0, 0),
    },
    "1": {
        "name": "سايبر أزرق وذهبي",
        "bg_top": (7, 13, 30),
        "bg_bot": (20, 38, 72),
        "glow": (0, 165, 255),
        "outer_ring": (0, 212, 255),
        "inner_ring": (255, 208, 86),
        "tick": (56, 155, 205),
        "title": (255, 216, 104),
        "time": (255, 255, 255),
        "sub": (120, 232, 255),
        "date": (202, 220, 242),
        "shadow": (0, 0, 0),
    },
    "2": {
        "name": "ملكي أسود وذهبي",
        "bg_top": (8, 8, 10),
        "bg_bot": (32, 24, 11),
        "glow": (212, 162, 46),
        "outer_ring": (228, 184, 68),
        "inner_ring": (255, 230, 145),
        "tick": (158, 122, 42),
        "title": (248, 212, 106),
        "time": (255, 251, 238),
        "sub": (236, 198, 96),
        "date": (210, 196, 165),
        "shadow": (0, 0, 0),
    },
    "3": {
        "name": "بنفسجي نيون مجرّي",
        "bg_top": (15, 7, 34),
        "bg_bot": (54, 16, 86),
        "glow": (196, 62, 245),
        "outer_ring": (236, 98, 240),
        "inner_ring": (136, 190, 255),
        "tick": (162, 96, 218),
        "title": (255, 174, 246),
        "time": (255, 255, 255),
        "sub": (172, 216, 255),
        "date": (226, 206, 248),
        "shadow": (0, 0, 0),
    },
    "4": {
        "name": "زمردي فاخر",
        "bg_top": (6, 22, 18),
        "bg_bot": (14, 58, 44),
        "glow": (28, 205, 142),
        "outer_ring": (46, 232, 166),
        "inner_ring": (242, 202, 92),
        "tick": (52, 168, 124),
        "title": (248, 214, 110),
        "time": (248, 255, 252),
        "sub": (122, 248, 198),
        "date": (198, 234, 220),
        "shadow": (0, 0, 0),
    },
    "5": {
        "name": "أحمر قرمزي ناري",
        "bg_top": (22, 6, 10),
        "bg_bot": (68, 12, 20),
        "glow": (238, 48, 52),
        "outer_ring": (255, 86, 72),
        "inner_ring": (255, 200, 92),
        "tick": (182, 66, 60),
        "title": (255, 202, 110),
        "time": (255, 250, 248),
        "sub": (255, 152, 134),
        "date": (238, 204, 200),
        "shadow": (0, 0, 0),
    },
    "6": {
        "name": "تيتانيوم فضي فاخر",
        "bg_top": (12, 16, 24),
        "bg_bot": (34, 42, 56),
        "glow": (145, 175, 215),
        "outer_ring": (212, 226, 244),
        "inner_ring": (132, 156, 188),
        "tick": (126, 146, 172),
        "title": (226, 236, 250),
        "time": (255, 255, 255),
        "sub": (182, 204, 230),
        "date": (198, 212, 228),
        "shadow": (0, 0, 0),
    },
    "7": {
        "name": "وردي روز قولد أنيق",
        "bg_top": (26, 14, 22),
        "bg_bot": (64, 30, 46),
        "glow": (244, 138, 168),
        "outer_ring": (248, 168, 188),
        "inner_ring": (252, 212, 178),
        "tick": (186, 114, 138),
        "title": (255, 218, 198),
        "time": (255, 248, 250),
        "sub": (252, 186, 204),
        "date": (238, 208, 218),
        "shadow": (0, 0, 0),
    },
    "8": {
        "name": "أوشن فيروزي نيون",
        "bg_top": (5, 20, 28),
        "bg_bot": (10, 56, 72),
        "glow": (0, 215, 215),
        "outer_ring": (42, 242, 234),
        "inner_ring": (150, 245, 255),
        "tick": (44, 168, 178),
        "title": (156, 248, 245),
        "time": (248, 255, 255),
        "sub": (108, 238, 235),
        "date": (192, 232, 236),
        "shadow": (0, 0, 0),
    },
    "9": {
        "name": "كاربون رياضي برتقالي",
        "bg_top": (12, 12, 14),
        "bg_bot": (32, 24, 18),
        "glow": (255, 122, 24),
        "outer_ring": (255, 138, 36),
        "inner_ring": (255, 214, 118),
        "tick": (166, 94, 38),
        "title": (255, 186, 96),
        "time": (255, 252, 246),
        "sub": (255, 162, 82),
        "date": (218, 204, 190),
        "shadow": (0, 0, 0),
    },
    "10": {
        "name": "لؤلؤي أبيض ملكي",
        "bg_top": (245, 243, 238),
        "bg_bot": (218, 214, 204),
        "glow": (205, 170, 82),
        "outer_ring": (176, 138, 46),
        "inner_ring": (68, 72, 82),
        "tick": (146, 136, 118),
        "title": (156, 116, 28),
        "time": (22, 26, 36),
        "sub": (118, 92, 34),
        "date": (84, 88, 98),
        "shadow": (255, 255, 255),
        "light": True,
    },
}

TIME_COLORS = {
    "تلقائي": None,
    "ابيض": (255, 255, 255),
    "أبيض": (255, 255, 255),
    "ذهبي": (255, 212, 92),
    "سماوي": (88, 224, 255),
    "وردي": (255, 148, 198),
    "اخضر": (82, 242, 166),
    "أخضر": (82, 242, 166),
    "احمر": (255, 86, 86),
    "أحمر": (255, 86, 86),
    "اصفر": (255, 234, 92),
    "أصفر": (255, 234, 92),
    "بنفسجي": (214, 146, 255),
    "برتقالي": (255, 152, 62),
    "اسود": (18, 18, 22),
    "أسود": (18, 18, 22),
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
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "777-RTHON/8.0"})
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


def _get_effective_theme_id(now_dt: datetime | None = None) -> str:
    if _is_enabled("AUTOPIC_AUTO_THEME"):
        dt = now_dt or _baghdad_now()
        return str((dt.hour % 10) + 1)
    tid = (gvarstatus("AUTOPIC_THEME") or "1").strip()
    if tid in ("بدون", "صافي", "off", "none"):
        return "0"
    return tid if tid in CLOCK_THEMES else "1"


def _get_effective_title(title_text: str | None = None) -> str:
    raw = gvarstatus("AUTOPIC_TITLE") if title_text is None else title_text
    if raw is None:
        return ""
    s = str(raw).strip()
    if s in ("", "__NONE__", "بدون", "none", "off"):
        return ""
    return s[:22]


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


def _draw_centered_text(draw, img_w: int, text: str, y_pos: float, font, fill, shadow_fill=(0, 0, 0), shadow_offset: int = 4, rtl: bool = False):
    kw = {"direction": "rtl"} if (rtl and features.check("raqm")) else {}
    try:
        bb = draw.textbbox((0, 0), text, font=font, **kw)
    except Exception:
        kw = {}
        bb = draw.textbbox((0, 0), text, font=font)
    tw, th_px = bb[2] - bb[0], bb[3] - bb[1]
    x = (img_w - tw) / 2.0 - bb[0]
    y = y_pos - th_px / 2.0 - bb[1]
    if shadow_offset > 0 and shadow_fill is not None:
        # Clean soft multi-directional shadow so text pops sharply on any photo or dark/light theme
        for dx, dy in ((shadow_offset, shadow_offset), (-2, 2), (2, -2), (0, shadow_offset)):
            draw.text((x + dx, y + dy), text, font=font, fill=shadow_fill, **kw)
    draw.text((x, y), text, font=font, fill=fill, **kw)


def _render_clock_avatar(
    title_text: str | None = None,
    now_dt: datetime | None = None,
    override_theme: str | None = None,
    ignore_bg: bool = False,
) -> bytes:
    """
    Renders a razor-sharp 640x640 clock avatar using 2x supersampling (1280x1280 -> 640x640).
    - Zero city/BAGHDAD clutter.
    - Supports theme '0' (بدون ثيم: pure clean clock without glass box, rings, or borders).
    - Supports 10 luxury radial-glow watch themes ('1'..'10').
    - Supports optional custom name, toggleable date, digit color, clock position & size.
    """
    now = now_dt or _baghdad_now()
    mode = (gvarstatus("CLOCK_MODE") or "12").strip()
    time_str = now.strftime("%H:%M") if mode == "24" else now.strftime("%I:%M")
    ampm_str = "" if mode == "24" else now.strftime("%p")
    date_str = now.strftime("%Y • %m • %d")

    theme_id = override_theme if override_theme in CLOCK_THEMES else _get_effective_theme_id(now)
    th = CLOCK_THEMES.get(theme_id, CLOCK_THEMES["1"])
    is_plain = bool(th.get("plain"))

    clean_title = _get_effective_title(title_text)
    is_ar_title = _has_arabic(clean_title)
    display_title = _shape_arabic_rtl(clean_title) if is_ar_title else clean_title

    show_date_raw = gvarstatus("AUTOPIC_SHOW_DATE")
    # Default: date OFF in plain mode (pure clock), ON in themed mode unless disabled
    if show_date_raw is None:
        show_date = not is_plain
    else:
        show_date = str(show_date_raw).strip().lower() in ("true", "1", "yes", "on")

    color_name = (gvarstatus("AUTOPIC_COLOR") or "تلقائي").strip()
    custom_time_color = TIME_COLORS.get(color_name)
    time_fill = custom_time_color if custom_time_color is not None else th["time"]
    shadow_fill = (240, 240, 240) if (time_fill == (18, 18, 22)) else th.get("shadow", (0, 0, 0))

    pos_mode = (gvarstatus("AUTOPIC_POS") or "وسط").strip()
    size_mode = (gvarstatus("AUTOPIC_SIZE") or "وسط").strip()
    size_mult = {"صغير": 0.80, "وسط": 1.0, "كبير": 1.18}.get(size_mode, 1.0)

    # Render at 2x resolution (1280x1280) for razor-sharp anti-aliased rings and text
    S = 1280
    bg_path = None if ignore_bg else _download_bg_if_needed()

    if bg_path and os.path.isfile(bg_path):
        try:
            base = Image.open(bg_path).convert("RGBA")
            w, h = base.size
            side = min(w, h)
            left, top = (w - side) // 2, (h - side) // 2
            base = base.crop((left, top, left + side, top + side)).resize((S, S), Image.Resampling.LANCZOS)

            if pos_mode == "فوق":
                cy_main = 340
            elif pos_mode == "تحت":
                cy_main = 940
            else:
                cy_main = 640

            if is_plain:
                # وضع بدون ثيم على صورتك: الساعة فقط صافية بدون أي صندوق أو إطار أو دوائر
                composed = base.convert("RGB")
                draw = ImageDraw.Draw(composed)
                f_big = _load_font(int(265 * size_mult), clean_only=False)
                f_med = _load_font(74, clean_only=True, arabic=is_ar_title)
                f_small = _load_font(54, clean_only=True)

                _draw_centered_text(draw, S, time_str, cy_main, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=6)
                if display_title:
                    _draw_centered_text(draw, S, display_title, cy_main - int(190 * size_mult), f_med, time_fill, shadow_fill=shadow_fill, shadow_offset=4, rtl=is_ar_title)
                if show_date:
                    _draw_centered_text(draw, S, date_str, cy_main + int(175 * size_mult), f_small, time_fill, shadow_fill=shadow_fill, shadow_offset=3)
            else:
                # وضع ثيم فوق صورتك: كبسولة زجاجية أنيقة بلون الثيم بدون كلمة بغداد
                overlay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
                od = ImageDraw.Draw(overlay)
                box_h = 440 if (display_title or show_date) else 340
                y0 = max(60, int(cy_main - box_h / 2))
                y1 = min(S - 60, int(cy_main + box_h / 2))
                is_light = bool(th.get("light"))
                glass_fill = (248, 246, 240, 185) if is_light else (8, 12, 22, 165)
                od.rounded_rectangle((130, y0, S - 130, y1), radius=80, fill=glass_fill, outline=(*th["outer_ring"], 230), width=8)
                composed = Image.alpha_composite(base, overlay).convert("RGB")
                draw = ImageDraw.Draw(composed)

                f_big = _load_font(int(238 * size_mult), clean_only=False)
                f_med = _load_font(68, clean_only=True, arabic=is_ar_title)
                f_small = _load_font(52, clean_only=True)

                center_y = (y0 + y1) / 2.0
                if display_title and show_date:
                    _draw_centered_text(draw, S, display_title, y0 + 82, f_med, th["title"], shadow_fill=shadow_fill, shadow_offset=3, rtl=is_ar_title)
                    _draw_centered_text(draw, S, time_str, center_y + 4, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=5)
                    _draw_centered_text(draw, S, date_str, y1 - 68, f_small, th["sub"], shadow_fill=None, shadow_offset=0)
                elif display_title:
                    _draw_centered_text(draw, S, display_title, y0 + 92, f_med, th["title"], shadow_fill=shadow_fill, shadow_offset=3, rtl=is_ar_title)
                    _draw_centered_text(draw, S, time_str, center_y + 46, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=5)
                elif show_date:
                    _draw_centered_text(draw, S, time_str, center_y - 36, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=5)
                    _draw_centered_text(draw, S, date_str, y1 - 76, f_small, th["sub"], shadow_fill=None, shadow_offset=0)
                else:
                    _draw_centered_text(draw, S, time_str, center_y, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=5)

            final_img = composed.resize((640, 640), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            final_img.save(buf, format="JPEG", quality=94)
            return buf.getvalue()
        except Exception as exc:
            LOGS.warning("فشل الرسم على الخلفية المخصصة: %s", exc)

    # ---- التصاميم المدمجة (بدون ثيم أو أحد الثيمات الـ 10 الفخمة) ----
    if is_plain:
        img = Image.new("RGB", (S, S), th["bg_top"])
        draw = ImageDraw.Draw(img)
        f_big = _load_font(int(290 * size_mult), clean_only=False)
        f_med = _load_font(78, clean_only=True, arabic=is_ar_title)
        f_small = _load_font(56, clean_only=True)

        if display_title and show_date:
            _draw_centered_text(draw, S, display_title, 390, f_med, th["title"], shadow_fill=None, shadow_offset=0, rtl=is_ar_title)
            _draw_centered_text(draw, S, time_str, 640, f_big, time_fill, shadow_fill=None, shadow_offset=0)
            _draw_centered_text(draw, S, date_str, 880, f_small, th["date"], shadow_fill=None, shadow_offset=0)
        elif display_title:
            _draw_centered_text(draw, S, display_title, 440, f_med, th["title"], shadow_fill=None, shadow_offset=0, rtl=is_ar_title)
            _draw_centered_text(draw, S, time_str, 690, f_big, time_fill, shadow_fill=None, shadow_offset=0)
        elif show_date:
            _draw_centered_text(draw, S, time_str, 590, f_big, time_fill, shadow_fill=None, shadow_offset=0)
            _draw_centered_text(draw, S, date_str, 840, f_small, th["date"], shadow_fill=None, shadow_offset=0)
        else:
            _draw_centered_text(draw, S, time_str, 640, f_big, time_fill, shadow_fill=None, shadow_offset=0)

        final_img = img.resize((640, 640), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        final_img.save(buf, format="JPEG", quality=94)
        return buf.getvalue()

    # Luxury Theme Canvas (Smooth vertical gradient + ambient radial glow + crisp watch bezel)
    img = Image.new("RGBA", (S, S), (*th["bg_top"], 255))
    draw = ImageDraw.Draw(img)
    t_r, t_g, t_b = th["bg_top"]
    b_r, b_g, b_b = th["bg_bot"]
    for y in range(S):
        ratio = y / float(S)
        r = int(t_r + (b_r - t_r) * ratio)
        g = int(t_g + (b_g - t_g) * ratio)
        b = int(t_b + (b_b - t_b) * ratio)
        draw.line([(0, y), (S, y)], fill=(r, g, b, 255))

    # Soft ambient radial glow behind center dial
    glow_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gr, gg, gb = th["glow"]
    glow_alpha = 52 if th.get("light") else 92
    gd.ellipse((230, 230, S - 230, S - 230), fill=(gr, gg, gb, glow_alpha))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=140))
    img = Image.alpha_composite(img, glow_layer)

    # Subtle glowing outer ring halo
    ring_glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rgd = ImageDraw.Draw(ring_glow)
    rgd.ellipse((54, 54, S - 54, S - 54), outline=(*th["outer_ring"], 130), width=18)
    ring_glow = ring_glow.filter(ImageFilter.GaussianBlur(radius=18))
    img = Image.alpha_composite(img, ring_glow)

    img_rgb = img.convert("RGB")
    draw = ImageDraw.Draw(img_rgb)
    cx, cy = S // 2, S // 2

    # Precision watch bezel 60 ticks (12 bold hour markers + 48 fine minute ticks)
    for idx in range(60):
        ang = math.radians(idx * 6 - 90)
        is_cardinal = (idx % 15 == 0)
        is_major = (idx % 5 == 0)
        r_out = 556
        r_in = 502 if is_cardinal else (518 if is_major else 538)
        w_tick = 10 if is_cardinal else (7 if is_major else 3)
        col = th["outer_ring"] if is_cardinal else (th["inner_ring"] if is_major else th["tick"])
        draw.line(
            [(cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)), (cx + r_out * math.cos(ang), cy + r_out * math.sin(ang))],
            fill=col,
            width=w_tick,
        )

    # Crisp double concentric watch rings
    draw.ellipse((46, 46, S - 46, S - 46), outline=th["outer_ring"], width=10)
    draw.ellipse((78, 78, S - 78, S - 78), outline=th["inner_ring"], width=3)

    # Clean minimal typography (NO "BAGHDAD" city text!)
    f_big = _load_font(int(262 * size_mult), clean_only=False)
    f_med = _load_font(80, clean_only=True, arabic=is_ar_title)
    f_ampm = _load_font(56, clean_only=True)
    f_date = _load_font(52, clean_only=True)

    # Decorative minimal divider bar color
    div_col = th["inner_ring"]

    if display_title and show_date:
        _draw_centered_text(draw, S, display_title, 365, f_med, th["title"], shadow_fill=shadow_fill, shadow_offset=4, rtl=is_ar_title)
        draw.rounded_rectangle((cx - 110, 442, cx + 110, 448), radius=3, fill=div_col)
        _draw_centered_text(draw, S, time_str, 635, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=6)
        if ampm_str:
            _draw_centered_text(draw, S, ampm_str, 835, f_ampm, th["sub"], shadow_fill=None, shadow_offset=0)
            _draw_centered_text(draw, S, date_str, 930, f_date, th["date"], shadow_fill=None, shadow_offset=0)
        else:
            _draw_centered_text(draw, S, date_str, 875, f_date, th["date"], shadow_fill=None, shadow_offset=0)
    elif display_title:
        _draw_centered_text(draw, S, display_title, 415, f_med, th["title"], shadow_fill=shadow_fill, shadow_offset=4, rtl=is_ar_title)
        draw.rounded_rectangle((cx - 110, 492, cx + 110, 498), radius=3, fill=div_col)
        _draw_centered_text(draw, S, time_str, 685, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=6)
        if ampm_str:
            _draw_centered_text(draw, S, ampm_str, 885, f_ampm, th["sub"], shadow_fill=None, shadow_offset=0)
    elif show_date:
        _draw_centered_text(draw, S, time_str, 585, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=6)
        if ampm_str:
            _draw_centered_text(draw, S, ampm_str, 790, f_ampm, th["sub"], shadow_fill=None, shadow_offset=0)
            draw.rounded_rectangle((cx - 95, 845, cx + 95, 851), radius=3, fill=div_col)
            _draw_centered_text(draw, S, date_str, 912, f_date, th["date"], shadow_fill=None, shadow_offset=0)
        else:
            draw.rounded_rectangle((cx - 95, 780, cx + 95, 786), radius=3, fill=div_col)
            _draw_centered_text(draw, S, date_str, 852, f_date, th["date"], shadow_fill=None, shadow_offset=0)
    else:
        # ساعة فقط نظيفة تماماً بالمنتصف
        _draw_centered_text(draw, S, time_str, 615 if ampm_str else 640, f_big, time_fill, shadow_fill=shadow_fill, shadow_offset=6)
        if ampm_str:
            _draw_centered_text(draw, S, ampm_str, 830, f_ampm, th["sub"], shadow_fill=None, shadow_offset=0)

    final_img = img_rgb.resize((640, 640), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    final_img.save(buf, format="JPEG", quality=94)
    return buf.getvalue()


def _render_themes_gallery() -> bytes:
    """Renders a high-res visual gallery showing all 11 themes (0 = بدون ثيم + 1..10 luxury themes)."""
    cols, rows = 4, 3
    tile = 260
    pad = 22
    head_h = 84
    w = cols * tile + (cols + 1) * pad
    h = head_h + rows * (tile + 36) + (rows + 1) * pad

    canvas = Image.new("RGB", (w, h), (10, 14, 24))
    draw = ImageDraw.Draw(canvas)
    f_head = _load_font(34, clean_only=True)
    f_lbl = _load_font(22, clean_only=True)

    draw.text((pad, 24), "777 RTHON — Clock Themes Preview (0 - 10)", fill=(255, 212, 95), font=f_head)

    sample_dt = _baghdad_now()
    for idx in range(0, 11):
        tid = str(idx)
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (tile + pad)
        y0 = head_h + pad + r * (tile + 36 + pad)

        jpg = _render_clock_avatar(title_text="", now_dt=sample_dt, override_theme=tid, ignore_bg=True)
        thumb = Image.open(io.BytesIO(jpg)).resize((tile, tile), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x0, y0))
        border_col = (180, 180, 180) if tid == "0" else CLOCK_THEMES[tid]["outer_ring"]
        draw.rectangle((x0, y0, x0 + tile, y0 + tile), outline=border_col, width=3)

        tag = "#0  NO THEME" if tid == "0" else f"#{tid}"
        draw.text((x0 + 8, y0 + tile + 6), tag, fill=(255, 216, 108), font=f_lbl)

    buf = io.BytesIO()
    canvas.save(buf, format="JPEG", quality=92)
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
        try:
            await asyncio.to_thread(_sync_network_utc_offset)
            forced = _FORCE_FLAGS.pop("pic", False)
            now_dt = _baghdad_now(lead_seconds=0 if forced else 4)
            minute_key = now_dt.strftime("%Y-%m-%d %H:%M")
            if forced or minute_key != last_minute_key:
                jpg_bytes = await asyncio.to_thread(_render_clock_avatar, None, now_dt)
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
    info={"header": "تفعيل البروفايل التلقائي (ساعة دقيقة + ثيمات أو بدون ثيم)", "usage": "{tr}البروفايل تلقائي [اسم اختياري]"},
)
async def start_autopic_cmd(event):
    await asyncio.to_thread(_sync_network_utc_offset, True)
    custom_title = (event.pattern_match.group(1) or "").strip()
    if custom_title in ("بدون", "بدون اسم", "off", "none"):
        addgvar("AUTOPIC_TITLE", "__NONE__")
    elif custom_title:
        addgvar("AUTOPIC_TITLE", custom_title)
    addgvar("digitalpic", "true")
    _start_task("pic", digitalpicloop)
    title = _get_effective_title() or "بدون اسم (الساعة فقط)"
    now_dt = _baghdad_now()
    theme_id = _get_effective_theme_id(now_dt)
    theme_name = CLOCK_THEMES.get(theme_id, CLOCK_THEMES["1"])["name"]
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل البروفايل التلقائي بنجاح</b>\n"
        f"<blockquote>• الاسم على الصورة: <code>{html.escape(title)}</code>\n"
        f"• الثيم: <code>{theme_name}</code> (رقم {theme_id})\n"
        f"• الوقت الدقيق الآن: <code>{_format_hm(now_dt, True)}</code>\n"
        f"• التحديث: متزامن كل {_get_change_time()} ثانية على رأس الدقيقة\n"
        f"• للإيقاف: <code>.ايقاف البروفايل تلقائي</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=rf"{NAUTO}(?:\s+([\s\S]+))?$",
    command=("الاسم تلقائي", plugin_category),
    info={"header": "تفعيل الاسم التلقائي بوقت الإنترنت الدقيق", "usage": "{tr}الاسم تلقائي [اسم اختياري]"},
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
    hm = _stylize_digits(_format_hm(now_dt, False))
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل الاسم التلقائي بنجاح</b>\n"
        f"<blockquote>• الاسم الأساسي: <code>{html.escape(base)}</code>\n"
        f"• التوقيت الآن: <code>{hm}</code>\n"
        f"• للإيقاف وإرجاع اسمك: <code>.ايقاف الاسم تلقائي</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=rf"{BAUTO}(?:\s+([\s\S]+))?$",
    command=("البايو تلقائي", plugin_category),
    info={"header": "تفعيل البايو التلقائي بوقت الإنترنت الدقيق", "usage": "{tr}البايو تلقائي [نص اختياري]"},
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
    hm = _stylize_digits(_format_hm(now_dt, True))
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل البايو التلقائي بنجاح</b>\n"
        f"<blockquote>• النص: <code>{html.escape(base)}</code>\n"
        f"• التوقيت الآن: <code>{hm}</code>\n"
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
    now_dt = _baghdad_now()
    theme_id = _get_effective_theme_id(now_dt)
    theme_name = CLOCK_THEMES.get(theme_id, CLOCK_THEMES["1"])["name"]
    try:
        jpg_bytes = await asyncio.to_thread(_render_clock_avatar, None, now_dt)
        bio = io.BytesIO(jpg_bytes)
        bio.name = "preview_clock_777.jpg"
        await event.client.send_file(
            event.chat_id,
            bio,
            caption=(
                f"🎨 **معاينة البروفايل الوقتي — 777 RTHON**\n"
                f"• الثيم: `{theme_name}` (`{theme_id}`) | الوقت: `{_format_hm(now_dt, True)}`\n"
                f"• للتشغيل: `.البروفايل تلقائي`"
            ),
        )
        await status.delete()
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر إنشاء المعاينة: `{exc}`")


@rthon_bot.rthon_cmd(
    pattern=r"معاينة الثيمات$",
    command=("معاينة الثيمات", plugin_category),
    info={"header": "إرسال لوحة معاينة لجميع ثيمات البروفايل الوقتي (0 - 10)"},
)
async def preview_themes_cmd(event):
    status = await edit_or_reply(event, "🎨 **جاري تصميم لوحة معاينة جميع الثيمات (0 - 10)...**")
    try:
        jpg_bytes = await asyncio.to_thread(_render_themes_gallery)
        bio = io.BytesIO(jpg_bytes)
        bio.name = "themes_preview_777.jpg"
        await event.client.send_file(
            event.chat_id,
            bio,
            caption="🎨 **معاينة جميع ثيمات البروفايل الوقتي (`0` بدون ثيم حتى `10`)**\n• للاختيار: `.ثيم الوقتي [الرقم]`",
        )
        await status.delete()
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر إنشاء لوحة الثيمات: `{exc}`")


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
            "• لعرض الساعة صافية فوق الصورة بدون إطار: `.ثيم الوقتي 0`\n"
            "• لتغيير مكان الساعة: `.موقع الوقت تحت` | للمعاينة: `.معاينة الوقتي`",
        )
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر حفظ الصورة: `{exc}`")


@rthon_bot.rthon_cmd(
    pattern=r"خلفية حسابي$",
    command=("خلفية حسابي", plugin_category),
    info={"header": "سحب صورة حسابك الحالية تلقائياً كخلفية للبروفايل الوقتي"},
)
async def set_my_pfp_bg_cmd(event):
    status = await edit_or_reply(event, "🖼️ **جاري سحب صورة حسابك الأصلية وتعيينها كخلفية للساعة...**")
    try:
        photos = await event.client.get_profile_photos("me", limit=5)
        if not photos:
            return await edit_delete(status, "❌ لا توجد صورة بروفايل في حسابك حالياً.")
        saved_clock_id = gvarstatus("LAST_AUTOPIC_ID")
        chosen = None
        for ph in photos:
            if saved_clock_id and str(getattr(ph, "id", "")) == str(saved_clock_id):
                continue
            chosen = ph
            break
        chosen = chosen or photos[0]
        os.makedirs(os.path.dirname(custom_bg_path), exist_ok=True)
        await event.client.download_media(chosen, file=custom_bg_path)
        addgvar("AUTOPIC_LOCAL_BG", "1")
        trigger_instant_refresh("pic")
        await edit_or_reply(
            status,
            "✅ **تم سحب صورة حسابك وتعيينها كخلفية للبروفايل الوقتي بنجاح!**\n"
            "• لعرض الوقت فقط بدون صندوق أو إطار: `.ثيم الوقتي 0`\n"
            "• للمعاينة: `.معاينة الوقتي`",
        )
    except Exception as exc:
        await edit_delete(status, f"❌ تعذر سحب صورة حسابك: `{exc}`")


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
    pattern=r"(?:اسم الوقتي|حذف اسم الوقتي)(?:\s+([\s\S]+))?$",
    command=("اسم الوقتي", plugin_category),
    info={"header": "تعيين أو إخفاء الاسم الظاهر فوق الساعة في البروفايل الوقتي"},
)
async def set_clock_title_cmd(event):
    raw_cmd = (event.raw_text or "").strip()
    arg = (event.pattern_match.group(1) or "").strip()
    if "حذف اسم الوقتي" in raw_cmd or arg in ("بدون", "بدون اسم", "اخفاء", "إخفاء", "حذف", "off", "none"):
        addgvar("AUTOPIC_TITLE", "__NONE__")
        trigger_instant_refresh("pic")
        return await edit_or_reply(event, "✅ **تم إخفاء الاسم من صورة البروفايل — ستظهر الساعة فقط بشكل نظيف!**")
    if not arg:
        cur = _get_effective_title() or "مخفي (الساعة فقط)"
        return await edit_or_reply(
            event,
            f"<b>🏷️ الاسم المعروض على البروفايل الوقتي</b>\n"
            f"<blockquote>• الحالي: <code>{html.escape(cur)}</code>\n"
            f"• للتعيين: <code>.اسم الوقتي علي</code>\n"
            f"• للإخفاء (الساعة فقط): <code>.اسم الوقتي بدون</code></blockquote>",
            parse_mode="html",
        )
    addgvar("AUTOPIC_TITLE", arg[:22])
    trigger_instant_refresh("pic")
    await edit_or_reply(event, f"✅ **تم تحديث الاسم على صورة البروفايل الوقتي إلى:** `{arg[:22]}`")


@rthon_bot.rthon_cmd(
    pattern=r"تاريخ الوقتي(?:\s+(\S+))?$",
    command=("تاريخ الوقتي", plugin_category),
    info={"header": "إظهار أو إخفاء التاريخ أسفل الساعة في البروفايل الوقتي"},
)
async def toggle_clock_date_cmd(event):
    arg = (event.pattern_match.group(1) or "").strip()
    if arg in ("تشغيل", "تفعيل", "اظهار", "إظهار", "on", "1"):
        new_val = "1"
    elif arg in ("ايقاف", "إيقاف", "اخفاء", "إخفاء", "off", "0", "بدون"):
        new_val = "0"
    else:
        cur = gvarstatus("AUTOPIC_SHOW_DATE")
        new_val = "0" if (cur in ("1", "true", "on")) else "1"
    addgvar("AUTOPIC_SHOW_DATE", new_val)
    trigger_instant_refresh("pic")
    state_txt = "إظهار التاريخ ✅" if new_val == "1" else "إخفاء التاريخ (الساعة فقط) ⛔"
    await edit_or_reply(event, f"📅 **تم تحديث تاريخ البروفايل الوقتي:** `{state_txt}`")


@rthon_bot.rthon_cmd(
    pattern=r"لون الوقت(?:\s+(\S+))?$",
    command=("لون الوقت", plugin_category),
    info={"header": "تغيير لون أرقام الساعة في البروفايل الوقتي"},
)
async def set_clock_color_cmd(event):
    arg = (event.pattern_match.group(1) or "").strip()
    if not arg or arg not in TIME_COLORS:
        avail = " • ".join(f"<code>{k}</code>" for k in ("تلقائي", "ابيض", "ذهبي", "سماوي", "وردي", "اخضر", "احمر", "اصفر", "بنفسجي", "برتقالي", "اسود"))
        return await edit_or_reply(
            event,
            f"<b>🎨 ألوان أرقام الساعة المتاحة</b>\n<blockquote>{avail}\n\n• مثال: <code>.لون الوقت ذهبي</code> أو <code>.لون الوقت تلقائي</code></blockquote>",
            parse_mode="html",
        )
    if arg == "تلقائي":
        delgvar("AUTOPIC_COLOR")
    else:
        addgvar("AUTOPIC_COLOR", arg)
    trigger_instant_refresh("pic")
    await edit_or_reply(event, f"🎨 **تم تغيير لون أرقام البروفايل الوقتي إلى:** `{arg}` ✅")


@rthon_bot.rthon_cmd(
    pattern=r"موقع الوقت(?:\s+(\S+))?$",
    command=("موقع الوقت", plugin_category),
    info={"header": "تحديد مكان الساعة فوق صورتك (فوق / وسط / تحت)"},
)
async def set_clock_pos_cmd(event):
    arg = (event.pattern_match.group(1) or "").strip()
    mapping = {"فوق": "فوق", "اعلى": "فوق", "أعلى": "فوق", "وسط": "وسط", "منتصف": "وسط", "تحت": "تحت", "اسفل": "تحت", "أسفل": "تحت"}
    if arg not in mapping:
        return await edit_or_reply(
            event,
            "<b>📍 موقع الساعة على الخلفية المخصصة</b>\n"
            "<blockquote>• <code>.موقع الوقت فوق</code>\n• <code>.موقع الوقت وسط</code>\n• <code>.موقع الوقت تحت</code></blockquote>",
            parse_mode="html",
        )
    chosen = mapping[arg]
    addgvar("AUTOPIC_POS", chosen)
    trigger_instant_refresh("pic")
    await edit_or_reply(event, f"📍 **تم ضبط موقع الساعة على الخلفية:** `{chosen}` ✅")


@rthon_bot.rthon_cmd(
    pattern=r"حجم الوقت(?:\s+(\S+))?$",
    command=("حجم الوقت", plugin_category),
    info={"header": "تغيير حجم خط الساعة في البروفايل الوقتي (صغير / وسط / كبير)"},
)
async def set_clock_size_cmd(event):
    arg = (event.pattern_match.group(1) or "").strip()
    if arg not in ("صغير", "وسط", "كبير"):
        return await edit_or_reply(
            event,
            "<b>🔠 حجم أرقام الساعة</b>\n<blockquote>• <code>.حجم الوقت صغير</code>\n• <code>.حجم الوقت وسط</code>\n• <code>.حجم الوقت كبير</code></blockquote>",
            parse_mode="html",
        )
    addgvar("AUTOPIC_SIZE", arg)
    trigger_instant_refresh("pic")
    await edit_or_reply(event, f"🔠 **تم ضبط حجم أرقام الساعة إلى:** `{arg}` ✅")


@rthon_bot.rthon_cmd(
    pattern=r"ثيم تلقائي(?:\s+(\S+))?$",
    command=("ثيم تلقائي", plugin_category),
    info={"header": "تبديل تلقائي بين الثيمات الفخمة (1-10) كل ساعة"},
)
async def toggle_auto_theme_cmd(event):
    arg = (event.pattern_match.group(1) or "").strip()
    if arg in ("تشغيل", "تفعيل", "on", "1"):
        val = "true"
    elif arg in ("ايقاف", "إيقاف", "تعطيل", "off", "0"):
        val = "false"
    else:
        val = "false" if _is_enabled("AUTOPIC_AUTO_THEME") else "true"
    if val == "true":
        addgvar("AUTOPIC_AUTO_THEME", "true")
        msg = "🌈 **تم تفعيل تبديل الثيم التلقائي كل ساعة (بين الثيمات 1 إلى 10)!**"
    else:
        delgvar("AUTOPIC_AUTO_THEME")
        msg = "⛔ **تم إيقاف تبديل الثيم التلقائي والعودة للثيم الثابت المختار.**"
    trigger_instant_refresh("pic")
    await edit_or_reply(event, msg)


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
    theme_id = _get_effective_theme_id(real_dt)
    theme_name = CLOCK_THEMES.get(theme_id, CLOCK_THEMES["1"])["name"]
    sync_src = str(_NET_CLOCK_STATE.get("source") or "النظام")
    interval = _get_change_time()
    title_s = _get_effective_title() or "بدون اسم"
    color_s = gvarstatus("AUTOPIC_COLOR") or "تلقائي"
    pos_s = gvarstatus("AUTOPIC_POS") or "وسط"
    size_s = gvarstatus("AUTOPIC_SIZE") or "وسط"
    auto_th = "✅" if _is_enabled("AUTOPIC_AUTO_THEME") else "⛔"
    await edit_or_reply(
        event,
        "<b>🕒 فحص دقة ومزامنة الأوامر الوقتية</b>\n"
        "<blockquote>"
        f"• المنطقة المعتمدة: <code>{tz_label}</code> (نظام <code>{mode}</code> ساعة)\n"
        f"• مصدر المزامنة: <code>{sync_src}</code> | فرق السيرفر: <code>{offset:+.1f}ث</code>\n"
        f"• ساعة نظام اللينكس: <code>{sys_dt.strftime('%I:%M:%S %p')}</code> | فرق يدوي: <code>{man_min}د</code>\n"
        f"• ✅ <b>الوقت الفعلي المعروض:</b> <code>{_format_hm(real_dt, True)}</code> ({real_dt.strftime('%S')}ث)\n"
        f"• الثيم: <code>{theme_name}</code> (<code>{theme_id}</code>) | تلقائي: {auto_th}\n"
        f"• الاسم: <code>{html.escape(title_s)}</code> | اللون: <code>{color_s}</code> | الموقع: <code>{pos_s}</code> | الحجم: <code>{size_s}</code>\n"
        f"• البروفايل: {'✅' if _is_enabled('digitalpic') else '⛔'} | الاسم الوقتي: {'✅' if _is_enabled('autoname') else '⛔'} | البايو: {'✅' if _is_enabled('autobio') else '⛔'} | كل <code>{interval}ث</code>"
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
