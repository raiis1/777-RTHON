"""
777 RTHON — Pro Video & Audio Effects Studio (FFmpeg Powered)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import tempfile

from rthon import rthon_bot
from ..core.managers import edit_delete, edit_or_reply

plugin_category = "استوديو_الميديا"
RIGHTS_BOX = "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>"


async def _run_ff(args: list[str], timeout: float = 120.0) -> tuple[int, str]:
    proc = await asyncio.create_subprocess_exec(
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        return 124, "انتهت مهلة معالجة الميديا."
    return proc.returncode, (err or out).decode("utf-8", errors="ignore")[-400:]


async def _media_pipeline(event, ff_builder, out_ext: str, caption: str, need: str = "any"):
    if not shutil.which("ffmpeg"):
        return await edit_delete(event, "⚠️ أداة `ffmpeg` غير مثبّتة على السيرفر. ثبّتها بـ: `sudo apt install -y ffmpeg`")
    if not event.is_reply:
        return await edit_delete(event, "❌ ردّ على فيديو أو ملف صوتي لتطبيق هذا الأمر.")
    rep = await event.get_reply_message()
    if not rep or not rep.media:
        return await edit_delete(event, "❌ الرسالة المردود عليها لا تحتوي على ميديا.")
    if need == "video" and not (rep.video or (rep.document and "video" in (rep.document.mime_type or ""))):
        return await edit_delete(event, "❌ هذا الأمر مخصص للرد على **فيديو**.")
    if need == "audio" and not (rep.audio or rep.voice or rep.video):
        return await edit_delete(event, "❌ ردّ على **صوت أو بصمة أو فيديو**.")

    st = await edit_or_reply(event, "🎬 **جاري معالجة الميديا في استوديو 777...**")
    with tempfile.TemporaryDirectory(prefix="rthon_ff_") as td:
        in_path = await event.client.download_media(rep, file=os.path.join(td, "input"))
        if not in_path or not os.path.isfile(in_path):
            return await edit_delete(st, "❌ تعذر تحميل الميديا.")
        out_path = os.path.join(td, f"output_777.{out_ext}")
        cmd = ff_builder(in_path, out_path)
        rc, log = await _run_ff(cmd)
        if rc != 0 or not os.path.isfile(out_path) or os.path.getsize(out_path) < 100:
            return await edit_delete(st, f"❌ فشلت المعالجة:\n`{log[:250]}`")
        await event.client.send_file(event.chat_id, out_path, caption=f"✨ **{caption}** — 777 RTHON", reply_to=event.reply_to_msg_id)
        await st.delete()


@rthon_bot.rthon_cmd(pattern=r"تسريع فيديو(?:\s+(\S+))?$", command=("تسريع فيديو", plugin_category), info={"header": "تسريع الفيديو (افتراضي 1.5x)"})
async def ff_vfast(e):
    spd = float(e.pattern_match.group(1)) if (e.pattern_match.group(1) and re.fullmatch(r"\d+(?:\.\d+)?", e.pattern_match.group(1))) else 1.5
    spd = max(1.1, min(4.0, spd))
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-filter:v", f"setpts={1.0/spd:.3f}*PTS", "-filter:a", f"atempo={min(2.0, spd):.2f}", "-preset", "veryfast", o], "mp4", f"تسريع فيديو ({spd}x)", "video")


@rthon_bot.rthon_cmd(pattern=r"تبطيء فيديو(?:\s+(\S+))?$", command=("تبطيء فيديو", plugin_category), info={"header": "تبطيء الفيديو (سلو موشن)"})
async def ff_vslow(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-filter:v", "setpts=1.6*PTS", "-filter:a", "atempo=0.65", "-preset", "veryfast", o], "mp4", "تبطيء فيديو (سلو موشن)", "video")


@rthon_bot.rthon_cmd(pattern=r"عكس فيديو$", command=("عكس فيديو", plugin_category), info={"header": "عكس اتجاه تشغيل الفيديو من النهاية للبداية"})
async def ff_vrev(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vf", "reverse", "-af", "areverse", "-preset", "veryfast", o], "mp4", "عكس الفيديو", "video")


@rthon_bot.rthon_cmd(pattern=r"كتم فيديو$", command=("كتم فيديو", plugin_category), info={"header": "إزالة الصوت نهائياً من الفيديو"})
async def ff_vmute(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-c", "copy", "-an", o], "mp4", "كتم صوت الفيديو", "video")


@rthon_bot.rthon_cmd(pattern=r"قص فيديو(?:\s+(\d+)\s+(\d+))?$", command=("قص فيديو", plugin_category), info={"header": "قص جزء من الفيديو بالثواني (مثال: .قص فيديو 5 20)"})
async def ff_vtrim(e):
    s = int(e.pattern_match.group(1) or 0)
    en = int(e.pattern_match.group(2) or 15)
    dur = max(1, en - s)
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-ss", str(s), "-i", i, "-t", str(dur), "-c", "copy", o], "mp4", f"قص الفيديو ({s}ث ← {en}ث)", "video")


@rthon_bot.rthon_cmd(pattern=r"غلاف فيديو$", command=("غلاف فيديو", plugin_category), info={"header": "استخراج صورة مصغّرة HD من الفيديو"})
async def ff_vthumb(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-ss", "00:00:01", "-i", i, "-vframes", "1", "-q:v", "2", o], "jpg", "غلاف الفيديو المستخرج", "video")


@rthon_bot.rthon_cmd(pattern=r"استخراج mp3$", command=("استخراج mp3", plugin_category), info={"header": "استخراج الصوت بجودة MP3 من أي فيديو"})
async def ff_vmp3(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vn", "-ab", "192k", o], "mp3", "استخراج صوت MP3", "any")


@rthon_bot.rthon_cmd(pattern=r"تسريع صوت(?:\s+(\S+))?$", command=("تسريع صوت", plugin_category), info={"header": "تسريع الملف الصوتي أو البصمة"})
async def ff_afast(e):
    spd = float(e.pattern_match.group(1)) if (e.pattern_match.group(1) and re.fullmatch(r"\d+(?:\.\d+)?", e.pattern_match.group(1))) else 1.4
    spd = max(1.1, min(2.0, spd))
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vn", "-filter:a", f"atempo={spd:.2f}", o], "mp3", f"تسريع صوت ({spd}x)", "audio")


@rthon_bot.rthon_cmd(pattern=r"تبطيء صوت$", command=("تبطيء صوت", plugin_category), info={"header": "تبطيء الصوت مع إحساس سينمائي هادئ"})
async def ff_aslow(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vn", "-filter:a", "asetrate=44100*0.82,aresample=44100,atempo=0.95", o], "mp3", "تبطيء صوت (Slowed)", "audio")


@rthon_bot.rthon_cmd(pattern=r"صوت سنجاب$", command=("صوت سنجاب", plugin_category), info={"header": "تحويل الصوت إلى صوت سنجاب مضحك"})
async def ff_chipmunk(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vn", "-filter:a", "asetrate=44100*1.45,aresample=44100", o], "mp3", "تأثير صوت السنجاب", "audio")


@rthon_bot.rthon_cmd(pattern=r"صوت عميق$", command=("صوت عميق", plugin_category), info={"header": "تحويل الصوت إلى صوت ضخم وعميق جداً"})
async def ff_deep(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vn", "-filter:a", "asetrate=44100*0.72,aresample=44100", o], "mp3", "تأثير الصوت العميق", "audio")


@rthon_bot.rthon_cmd(pattern=r"صوت روبوت$", command=("صوت روبوت", plugin_category), info={"header": "تحويل الصوت إلى صوت آلي (روبوت)"})
async def ff_robot(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vn", "-filter:a", "afftfilt=real='hypot(re,im)*sin(0)':imag='hypot(re,im)*cos(0)':win_size=512:overlap=0.75", o], "mp3", "تأثير صوت الروبوت", "audio")


@rthon_bot.rthon_cmd(pattern=r"صوت صدى$", command=("صوت صدى", plugin_category), info={"header": "إضافة صدى صوتي سينمائي على البصمة أو الأغنية"})
async def ff_echo(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vn", "-filter:a", "aecho=0.8:0.88:60:0.4", o], "mp3", "تأثير الصدى الصوتي", "audio")


@rthon_bot.rthon_cmd(pattern=r"صوت ثلاثي$", command=("صوت ثلاثي", plugin_category), info={"header": "تحويل الصوت إلى تأثير محيطي 8D للسماعات"})
async def ff_8d(e):
    await _media_pipeline(e, lambda i, o: ["ffmpeg", "-y", "-i", i, "-vn", "-filter:a", "apulsator=hz=0.15", o], "mp3", "تأثير صوت محيطي 8D", "audio")


@rthon_bot.rthon_cmd(pattern=r"دمج صورة وصوت$", command=("دمج صورة وصوت", plugin_category), info={"header": "تحويل صوت إلى فيديو بخلفية سوداء أنيقة للنشر"})
async def ff_audiovid(e):
    await _media_pipeline(
        e,
        lambda i, o: [
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=#0d1324:s=720x720:r=10",
            "-i", i, "-shortest", "-c:v", "libx264", "-tune", "stillimage",
            "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", o,
        ],
        "mp4",
        "تحويل الصوت إلى فيديو جاهز للنشر",
        "audio",
    )


@rthon_bot.rthon_cmd(pattern=r"معلومات الميديا$", command=("معلومات الميديا", plugin_category), info={"header": "عرض التفاصيل الفنية الكاملة للفيديو أو الصوت عبر ffprobe"})
async def ff_probe(e):
    if not e.is_reply:
        return await edit_delete(e, "❌ ردّ على ملف ميديا لفحص تفاصيله.")
    rep = await e.get_reply_message()
    if not rep or not rep.media:
        return await edit_delete(e, "❌ لا توجد ميديا في الرسالة المردود عليها.")
    if not shutil.which("ffprobe"):
        size_kb = (getattr(rep.file, "size", 0) or 0) / 1024.0
        return await edit_or_reply(
            e,
            f"<b>📊 تفاصيل الميديا</b>\n<blockquote>• النوع: <code>{getattr(rep.file, 'mime_type', 'غير معروف')}</code>\n• الحجم: <code>{size_kb:.1f} KB</code></blockquote>\n" + RIGHTS_BOX,
            parse_mode="html",
        )
    st = await edit_or_reply(e, "🔎 **جاري فحص بيانات الميديا...**")
    with tempfile.TemporaryDirectory(prefix="rthon_pr_") as td:
        in_p = await e.client.download_media(rep, file=os.path.join(td, "media"))
        proc = await asyncio.create_subprocess_exec(
            "ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", in_p,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
        )
        out, _ = await proc.communicate()
        try:
            info = json.loads(out.decode("utf-8", errors="ignore"))
            fmt = info.get("format", {})
            dur = float(fmt.get("duration", 0))
            br = int(fmt.get("bit_rate", 0)) // 1000
            sz = int(fmt.get("size", 0)) / (1024 * 1024)
            st_lines = []
            for s in info.get("streams", [])[:3]:
                st_lines.append(f"• {s.get('codec_type','?').upper()}: <code>{s.get('codec_name','?')}</code>" + (f" ({s.get('width')}x{s.get('height')})" if s.get("width") else ""))
            await edit_or_reply(
                st,
                "<b>🎬 التقرير الفني للميديا</b>\n<blockquote>"
                f"• الصيغة: <code>{fmt.get('format_name','?')}</code>\n"
                f"• المدة: <code>{dur:.1f}ث</code> | الحجم: <code>{sz:.2f} MB</code> | البت ريت: <code>{br} kbps</code>\n"
                + "\n".join(st_lines)
                + "</blockquote>\n" + RIGHTS_BOX,
                parse_mode="html",
            )
        except Exception as exc:
            await edit_delete(st, f"❌ تعذر قراءة بيانات الميديا: `{exc}`")
