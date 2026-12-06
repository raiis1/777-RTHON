# @Source_R777 - 777 RTHON
# Copyright (C) 2022-2026 TRalls. All Rights Reserved
# <https://t.me/Source_R777> | <https://github.com/raiis1/777-RTHON/>

from __future__ import annotations

import asyncio
import html
import io
import os
import urllib.request
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageDraw, ImageFont
from telethon.errors import FloodWaitError
from telethon.tl import functions
from telethon import utils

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

NAUTO = gvarstatus("Z_NAUTO") or r"(?:الاسم تلقائي|الاسم التلقائي|الاسم الوقتي|اسم وقتي|اسم تلقائي)"
PAUTO = gvarstatus("Z_PAUTO") or r"(?:البروفايل تلقائي|البروفايل التلقائي|الصوره الوقتيه|الصورة الوقتية|صوره وقتيه|البروفايل)"
BAUTO = gvarstatus("Z_BAUTO") or r"(?:البايو تلقائي|البايو التلقائي|البايو الوقتي|بايو وقتي|نبذه وقتيه|النبذه الوقتيه|النبذة الوقتية)"

_AUTO_TASKS: dict[str, asyncio.Task] = {}
_LAST_PHOTO: dict[str, object] = {"photo": None}


def _is_enabled(key: str) -> bool:
    val = gvarstatus(key)
    return str(val).strip().lower() in ("true", "1", "yes", "on")


def _baghdad_now() -> datetime:
    if pytz is not None:
        return datetime.now(pytz.timezone("Asia/Baghdad"))
    return datetime.now(timezone(timedelta(hours=3)))


def _stylize_digits(text: str) -> str:
    style = gvarstatus("ZI_FN") or Config.ZI_FN or "𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵𝟬"
    if len(style) >= 10:
        for idx, ch in enumerate(NORM_DIGITS):
            text = text.replace(ch, style[idx])
    return text


def _load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        gvarstatus("DEFAULT_PIC") or "",
        "rthon/helpers/styles/RThon.ttf",
        "rthon/helpers/styles/digital.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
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
    src = gvarstatus("DIGITAL_PIC")
    if not src:
        return None
    if os.path.isfile(src):
        return src
    if src.startswith(("http://", "https://")):
        try:
            req = urllib.request.Request(
                src,
                headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
            if len(data) > 1024:
                with open(digitalpic_path, "wb") as fh:
                    fh.write(data)
                return digitalpic_path
        except Exception as exc:
            LOGS.warning("تعذر تحميل DIGITAL_PIC، سيتم استخدام التصميم المدمج: %s", exc)
    return None


def _render_clock_avatar(title_text: str) -> bytes:
    now = _baghdad_now()
    time_str = now.strftime("%I:%M")
    ampm_str = now.strftime("%p")
    date_str = now.strftime("%Y - %m - %d")

    bg_path = _download_bg_if_needed()
    if bg_path and os.path.isfile(bg_path):
        try:
            img = Image.open(bg_path).convert("RGB")
            w, h = img.size
            draw = ImageDraw.Draw(img)
            fnt = _load_font(max(36, min(w, h) // 6))
            bbox = draw.textbbox((0, 0), time_str, font=fnt)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            x, y = (w - tw) / 2, (h - th) / 2
            draw.text((x + 2, y + 2), time_str, font=fnt, fill=(0, 0, 0))
            draw.text((x, y), time_str, font=fnt, fill=(255, 255, 255))
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=92)
            return buf.getvalue()
        except Exception as exc:
            LOGS.warning("فشل الرسم على الخلفية المخصصة: %s", exc)

    size = 640
    img = Image.new("RGB", (size, size), (12, 16, 28))
    draw = ImageDraw.Draw(img)
    for y in range(size):
        r = int(10 + (y / size) * 22)
        g = int(14 + (y / size) * 28)
        b = int(30 + (y / size) * 48)
        draw.line([(0, y), (size, y)], fill=(r, g, b))

    draw.ellipse((30, 30, size - 30, size - 30), outline=(0, 200, 255), width=6)
    draw.ellipse((44, 44, size - 44, size - 44), outline=(255, 205, 80), width=2)

    f_big = _load_font(120)
    f_med = _load_font(42)
    f_small = _load_font(32)

    def _center(text: str, y_pos: int, font, fill):
        bb = draw.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text(((size - tw) / 2, y_pos - th / 2), text, font=font, fill=fill)

    _center(title_text[:20], 175, f_med, (255, 210, 90))
    _center(time_str, 315, f_big, (255, 255, 255))
    _center(f"{ampm_str}  •  BAGHDAD", 418, f_small, (110, 225, 255))
    _center(date_str, 488, f_small, (200, 210, 230))

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


async def digitalpicloop():
    while _is_enabled("digitalpic"):
        title = gvarstatus("AUTOPIC_TITLE") or "777 RTHON"
        try:
            jpg_bytes = await asyncio.to_thread(_render_clock_avatar, title)
            bio = io.BytesIO(jpg_bytes)
            bio.name = "avatar_777.jpg"
            uploaded = await rthon_bot.upload_file(bio)
            res = await rthon_bot(functions.photos.UploadProfilePhotoRequest(file=uploaded))
            old_photo = _LAST_PHOTO.get("photo")
            if old_photo is not None:
                try:
                    await rthon_bot(functions.photos.DeletePhotosRequest([utils.get_input_photo(old_photo)]))
                except Exception:
                    pass
            if hasattr(res, "photo") and res.photo is not None:
                _LAST_PHOTO["photo"] = res.photo
        except FloodWaitError as ex:
            LOGS.warning("FloodWait in digitalpicloop: %s", ex)
            await asyncio.sleep(ex.seconds + 10)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            LOGS.warning("خطأ في البروفايل التلقائي: %s", exc)
        await asyncio.sleep(CHANGE_TIME)


async def autoname_loop():
    while _is_enabled("autoname"):
        hm = _stylize_digits(_baghdad_now().strftime("%I:%M"))
        base = gvarstatus("AUTONAME_BASE") or gvarstatus("ORIG_FIRST_NAME") or gvarstatus("ALIVE_NAME") or Config.ALIVE_NAME or "777"
        em = gvarstatus("CUSTOM_ALIVE_EMZED") or ""
        new_name = f"{em}{base[:42]} | {hm}".strip()[:64]
        try:
            await rthon_bot(functions.account.UpdateProfileRequest(first_name=new_name))
        except FloodWaitError as ex:
            LOGS.warning("FloodWait in autoname_loop: %s", ex)
            await asyncio.sleep(ex.seconds + 5)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            LOGS.warning("خطأ في الاسم التلقائي: %s", exc)
        await asyncio.sleep(CHANGE_TIME)


async def autobio_loop():
    while _is_enabled("autobio"):
        hm = _stylize_digits(_baghdad_now().strftime("%I:%M %p"))
        base_bio = gvarstatus("AUTOBIO_BASE") or gvarstatus("DEFAULT_BIO") or "الحمد الله على كل شئ - @Source_R777"
        bio = f"░ {base_bio[:45]} | ⏰ {hm}"[:70]
        try:
            await rthon_bot(functions.account.UpdateProfileRequest(about=bio))
        except FloodWaitError as ex:
            LOGS.warning("FloodWait in autobio_loop: %s", ex)
            await asyncio.sleep(ex.seconds + 5)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            LOGS.warning("خطأ في البايو التلقائي: %s", exc)
        await asyncio.sleep(CHANGE_TIME)


def _start_task(name: str, coro_fn):
    old = _AUTO_TASKS.get(name)
    if old and not old.done():
        old.cancel()
    _AUTO_TASKS[name] = rthon_bot.loop.create_task(coro_fn())


def _stop_task(name: str):
    old = _AUTO_TASKS.pop(name, None)
    if old and not old.done():
        old.cancel()


@rthon_bot.rthon_cmd(
    pattern=rf"{PAUTO}(?:\s+([\s\S]+))?$",
    command=("البروفايل تلقائي", plugin_category),
    info={"header": "تفعيل البروفايل التلقائي (ساعة بغداد)", "usage": "{tr}البروفايل تلقائي [عنوان اختياري]"},
)
async def start_autopic_cmd(event):
    custom_title = (event.pattern_match.group(1) or "").strip()
    if custom_title:
        addgvar("AUTOPIC_TITLE", custom_title)
    elif not gvarstatus("AUTOPIC_TITLE"):
        addgvar("AUTOPIC_TITLE", "777 RTHON")
    addgvar("digitalpic", "true")
    _start_task("pic", digitalpicloop)
    title = gvarstatus("AUTOPIC_TITLE") or "777 RTHON"
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل البروفايل التلقائي بنجاح</b>\n"
        f"<blockquote>• العنوان: <code>{html.escape(title)}</code>\n"
        f"• التحديث: كل {CHANGE_TIME} ثانية بتوقيت بغداد\n"
        f"• للإيقاف: <code>.ايقاف البروفايل تلقائي</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=rf"{NAUTO}(?:\s+([\s\S]+))?$",
    command=("الاسم تلقائي", plugin_category),
    info={"header": "تفعيل الاسم التلقائي بتوقيت بغداد", "usage": "{tr}الاسم تلقائي [اسم اختياري]"},
)
async def start_autoname_cmd(event):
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
    hm = _stylize_digits(_baghdad_now().strftime("%I:%M"))
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل الاسم التلقائي بنجاح</b>\n"
        f"<blockquote>• الاسم الأساسي: <code>{html.escape(base)}</code>\n"
        f"• التوقيت الآن (بغداد): <code>{hm}</code>\n"
        f"• للإيقاف وإرجاع اسمك: <code>.ايقاف الاسم تلقائي</code></blockquote>",
        parse_mode="html",
    )


@rthon_bot.rthon_cmd(
    pattern=rf"{BAUTO}(?:\s+([\s\S]+))?$",
    command=("البايو تلقائي", plugin_category),
    info={"header": "تفعيل البايو التلقائي بتوقيت بغداد", "usage": "{tr}البايو تلقائي [نص اختياري]"},
)
async def start_autobio_cmd(event):
    custom_bio = (event.pattern_match.group(1) or "").strip()
    if custom_bio:
        addgvar("AUTOBIO_BASE", custom_bio)
    addgvar("autobio", "true")
    _start_task("bio", autobio_loop)
    base = gvarstatus("AUTOBIO_BASE") or gvarstatus("DEFAULT_BIO") or "الحمد الله على كل شئ - @Source_R777"
    hm = _stylize_digits(_baghdad_now().strftime("%I:%M %p"))
    await edit_or_reply(
        event,
        f"<b>✅ تم تفعيل البايو التلقائي بنجاح</b>\n"
        f"<blockquote>• النص: <code>{html.escape(base)}</code>\n"
        f"• التوقيت الآن (بغداد): <code>{hm}</code>\n"
        f"• للإيقاف: <code>.ايقاف البايو تلقائي</code></blockquote>",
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
        old_photo = _LAST_PHOTO.pop("photo", None)
        if old_photo is not None:
            try:
                await event.client(functions.photos.DeletePhotosRequest([utils.get_input_photo(old_photo)]))
            except Exception:
                pass
        elif was_on:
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
        default_bio = gvarstatus("DEFAULT_BIO") or "الحمد الله على كل شئ - @Source_R777"
        try:
            await event.client(functions.account.UpdateProfileRequest(about=default_bio))
        except Exception:
            pass
        return await edit_delete(event, "**⏹️ تم إيقاف البايو التلقائي بنجاح 𓆰**")

    if target in ("الوقتي", "التلقائي", "الكل"):
        _stop_task("pic")
        _stop_task("name")
        _stop_task("bio")
        delgvar("digitalpic")
        delgvar("autoname")
        delgvar("autobio")
        orig = gvarstatus("ORIG_FIRST_NAME") or gvarstatus("ALIVE_NAME") or Config.ALIVE_NAME
        if orig:
            try:
                await event.client(functions.account.UpdateProfileRequest(first_name=orig))
            except Exception:
                pass
        return await edit_delete(event, "**⏹️ تم إيقاف جميع الأوامر التلقائية (الاسم والبايو والبروفايل) 𓆰**")

    return await edit_delete(
        event,
        f"الأمر غير معروف: `{target}`\nاستخدم: `.ايقاف الاسم تلقائي` أو `.ايقاف البايو تلقائي` أو `.ايقاف البروفايل تلقائي`",
    )


@rthon_bot.rthon_cmd(
    pattern=r"(?:الغاء|إلغاء|انهاء|إنهاء|ايقاف|إيقاف|تعطيل)\s+(البروفايل تلقائي|البروفايل التلقائي|البروفايل|الصوره الوقتيه|الصورة الوقتية|صوره وقتيه|الاسم تلقائي|الاسم التلقائي|الاسم الوقتي|الاسم|اسم وقتي|اسم تلقائي|البايو تلقائي|البايو التلقائي|البايو الوقتي|البايو|النبذه الوقتيه|النبذة الوقتية|بايو وقتي|الوقتي)$",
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
