"""
777 RTHON — Smart Profile Impersonation & Exact Restore System
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import os
from telethon.errors import AboutTooLongError
from telethon.tl import functions
from telethon.tl.functions.users import GetFullUserRequest

from ..Config import Config
from ..core.managers import edit_delete, edit_or_reply
from ..sql_helper.globals import addgvar, delgvar, gvarstatus
from . import ALIVE_NAME, BOTLOG, BOTLOG_CHATID, get_user_from_event, rthon_bot

plugin_category = "العروض"
DEV_ID = 5773122107


async def _backup_original_profile(client) -> None:
    """Save the user's REAL profile once before the first impersonation."""
    if gvarstatus("CLONE_ACTIVE") == "1":
        return
    me = await client.get_me()
    full_me = (await client(GetFullUserRequest("me"))).full_user
    orig_first = (me.first_name or ALIVE_NAME or "777").strip()
    orig_last = (me.last_name or "").strip()
    orig_bio = (full_me.about or "").strip()
    addgvar("CLONE_ORIG_FIRST", orig_first)
    addgvar("CLONE_ORIG_LAST", orig_last)
    addgvar("CLONE_ORIG_BIO", orig_bio)
    addgvar("CLONE_PHOTOS_ADDED", "0")
    addgvar("CLONE_ACTIVE", "1")


async def _do_impersonate(event) -> None:
    replied_user, error_i_a = await get_user_from_event(event)
    if replied_user is None:
        return await edit_delete(event, "❌ ردّ على رسالة شخص أو اكتب معرفه/آيديه بعد الأمر.")

    me = await event.client.get_me()
    if replied_user.id == me.id:
        return await edit_delete(event, "❌ ما تكدر تنتحل نفسك!")
    if replied_user.id == DEV_ID and me.id != DEV_ID:
        return await edit_delete(event, "**╮ ❐ لك دي . . ما تكدر تنتحل مطور السورس @QQCQQC ❏╰**")

    status = await edit_or_reply(event, "🎭 **جاري حفظ بياناتك الأصلية ونسخ حساب الهدف...**")
    try:
        await _backup_original_profile(event.client)
    except Exception as exc:
        return await edit_delete(status, f"❌ تعذر حفظ بياناتك الأصلية قبل الانتحال: `{exc}`")

    user_id = replied_user.id
    first_name = (replied_user.first_name or "User").replace("\u2060", "").strip()[:64]
    last_name = (replied_user.last_name or "").replace("\u2060", "").strip()[:64]

    user_bio = ""
    try:
        full_target = (await event.client(GetFullUserRequest(user_id))).full_user
        user_bio = (full_target.about or "").strip()
    except Exception:
        user_bio = ""

    # Update name and bio safely
    try:
        await event.client(
            functions.account.UpdateProfileRequest(
                first_name=first_name,
                last_name=last_name,
            )
        )
    except Exception as exc:
        return await edit_delete(status, f"❌ تعذر تحديث الاسم: `{exc}`")

    try:
        await event.client(functions.account.UpdateProfileRequest(about=user_bio[:70]))
    except AboutTooLongError:
        try:
            await event.client(functions.account.UpdateProfileRequest(about=user_bio[:65]))
        except Exception:
            pass
    except Exception:
        pass

    # Download & upload profile photo if target has one
    photo_uploaded = False
    os.makedirs(Config.TEMP_DIR, exist_ok=True)
    profile_pic = None
    try:
        profile_pic = await event.client.download_profile_photo(user_id, file=Config.TEMP_DIR)
        if profile_pic and os.path.isfile(profile_pic):
            pfile = await event.client.upload_file(profile_pic)
            await event.client(functions.photos.UploadProfilePhotoRequest(file=pfile))
            prev_cnt = int(gvarstatus("CLONE_PHOTOS_ADDED") or "0")
            addgvar("CLONE_PHOTOS_ADDED", str(prev_cnt + 1))
            photo_uploaded = True
    except Exception:
        photo_uploaded = False
    finally:
        if profile_pic and os.path.isfile(profile_pic):
            try:
                os.remove(profile_pic)
            except OSError:
                pass

    addgvar("CLONE_TARGET_NAME", f"{first_name} {last_name}".strip())
    pic_note = "✅ تم نسخ الصورة" if photo_uploaded else "ℹ️ لا توجد صورة بروفايل للهدف"
    await edit_delete(
        status,
        f"🎭 **تم انتحال حساب الهدف بنجاح!**\n"
        f"• الاسم: `{first_name} {last_name}`\n"
        f"• الصورة: {pic_note}\n"
        f"• لإرجاع حسابك الأصلي اكتب: `.ايقاف انتحال`",
        time=6,
    )
    if BOTLOG:
        try:
            await event.client.send_message(
                BOTLOG_CHATID,
                f"#الانتحـــال\n⪼ تم انتحال حساب [{first_name}](tg://user?id={user_id}) بنجاح ✅",
            )
        except Exception:
            pass


@rthon_bot.rthon_cmd(
    pattern=r"(?:انتحال|نسخ)(?:\s|$)([\s\S]*)",
    command=("انتحال", plugin_category),
    info={
        "header": "انتحال اسم وصورة وبايو شخص محدد مع حفظ بياناتك الأصلية تلقائياً",
        "usage": "{tr}انتحال بالرد / المعرف / الآيدي",
    },
)
async def impersonate_cmd(event):
    await _do_impersonate(event)


@rthon_bot.rthon_cmd(
    pattern=r"(?:ايقاف|إيقاف|الغاء|إلغاء)\s+(?:انتحال|الانتحال)$|(?:اعاده|اعادة)$",
    command=("ايقاف انتحال", plugin_category),
    info={
        "header": "إيقاف الانتحال وإرجاع اسمك وصورتك وبايوك الأصلي كما كان بالضبط",
        "usage": "{tr}ايقاف انتحال",
    },
)
async def revert_impersonate_cmd(event):
    status = await edit_or_reply(event, "🔄 **جاري إيقاف الانتحال واستعادة حسابك الأصلي...**")
    orig_first = gvarstatus("CLONE_ORIG_FIRST") or gvarstatus("FIRST_NAME") or ALIVE_NAME or "777"
    orig_last = gvarstatus("CLONE_ORIG_LAST")
    if orig_last is None:
        orig_last = gvarstatus("LAST_NAME") or ""
    orig_bio = gvarstatus("CLONE_ORIG_BIO")
    if orig_bio is None:
        orig_bio = gvarstatus("DEFAULT_BIO") or ""

    photos_added = int(gvarstatus("CLONE_PHOTOS_ADDED") or "0")
    if photos_added <= 0 and gvarstatus("CLONE_ACTIVE") == "1":
        photos_added = 0

    deleted_photos = 0
    if photos_added > 0:
        try:
            photos = await event.client.get_profile_photos("me", limit=min(photos_added, 5))
            if photos:
                await event.client(functions.photos.DeletePhotosRequest(list(photos)))
                deleted_photos = len(photos)
        except Exception:
            pass

    try:
        await event.client(
            functions.account.UpdateProfileRequest(
                first_name=orig_first[:64],
                last_name=orig_last[:64],
            )
        )
    except Exception:
        pass

    try:
        await event.client(functions.account.UpdateProfileRequest(about=orig_bio[:70]))
    except Exception:
        pass

    for key in ("CLONE_ACTIVE", "CLONE_PHOTOS_ADDED", "CLONE_TARGET_NAME"):
        try:
            delgvar(key)
        except Exception:
            pass

    await edit_delete(
        status,
        f"✅ **تم إيقاف الانتحال وإرجاع حسابك الأصلي بنجاح!**\n"
        f"• الاسم المستعاد: `{orig_first} {orig_last}`\n"
        f"• الصور المنتحلة المحذوفة: `{deleted_photos}`",
        time=6,
    )
    if BOTLOG:
        try:
            await event.client.send_message(
                BOTLOG_CHATID,
                "#الغـاء_الانتحـال\n**⪼ تم إيقاف الانتحال وإعادة معلوماتك الأصلية بنجاح ✅**",
            )
        except Exception:
            pass


@rthon_bot.rthon_cmd(
    pattern=r"حالة الانتحال$",
    command=("حالة الانتحال", plugin_category),
    info={"header": "عرض حالة الانتحال الحالية والبيانات الأصلية المحفوظة"},
)
async def clone_status_cmd(event):
    active = gvarstatus("CLONE_ACTIVE") == "1"
    target = gvarstatus("CLONE_TARGET_NAME") or "لا يوجد"
    orig_first = gvarstatus("CLONE_ORIG_FIRST") or "غير محفوظ بعد"
    orig_last = gvarstatus("CLONE_ORIG_LAST") or ""
    photos_added = gvarstatus("CLONE_PHOTOS_ADDED") or "0"
    state_txt = "🎭 مفعّل (وضع الانتحال)" if active else "✅ طبيعي (حسابك الأصلي)"
    await edit_or_reply(
        event,
        "<b>🎭 حالة نظام الانتحال — 777 RTHON</b>\n"
        "<blockquote>"
        f"• الحالة: <b>{state_txt}</b>\n"
        f"• الهدف الحالي: <code>{target}</code>\n"
        f"• اسمك الأصلي المحفوظ: <code>{orig_first} {orig_last}</code>\n"
        f"• صور الانتحال المضافة: <code>{photos_added}</code>"
        "</blockquote>\n"
        "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
        parse_mode="html",
    )
