"""
777 RTHON — Internet Speed Test (Resilient Dual Engine)
Developer: @QQCQQC | Channel: @Source_R777
"""

from __future__ import annotations

import asyncio
from time import perf_counter, time

import aiohttp

from rthon import rthon_bot
from ..core.managers import edit_or_reply
from ..helpers.utils import reply_id

try:
    import speedtest  # type: ignore
except ImportError:
    speedtest = None

plugin_category = "الادوات"


def convert_from_bytes(size: float) -> str:
    power = 2**10
    n = 0
    units = {0: "bps", 1: "Kbps", 2: "Mbps", 3: "Gbps", 4: "Tbps"}
    while size > power and n < 4:
        size /= power
        n += 1
    return f"{round(size, 2)} {units[n]}"


async def _fallback_http_speedtest() -> tuple[float, float]:
    test_url = "https://speed.cloudflare.com/__down?bytes=5000000"
    t0 = perf_counter()
    total_bytes = 0
    async with aiohttp.ClientSession() as session:
        async with session.get(test_url, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            ping_ms = round((perf_counter() - t0) * 1000, 1)
            t_dl = perf_counter()
            async for chunk in resp.content.iter_chunked(65536):
                total_bytes += len(chunk)
            elapsed = max(perf_counter() - t_dl, 0.05)
    mbps = round((total_bytes * 8) / (elapsed * 1_000_000), 2)
    return ping_ms, mbps


@rthon_bot.rthon_cmd(
    pattern=r"سرعه النت(?:\s|$)([\s\S]*)",
    command=("سرعه النت", plugin_category),
    info={"header": "قياس سرعة الإنترنت والبنج للسيرفر"},
)
async def speedtest_cmd(event):
    rthon_event = await edit_or_reply(event, "⚡ **جاري قياس سرعة الإنترنت والبنج...**")
    if speedtest is not None:
        try:
            start = time()
            def _run_st():
                s = speedtest.Speedtest()
                s.get_best_server()
                s.download()
                s.upload()
                return s.results.dict()
            res = await asyncio.to_thread(_run_st)
            ms = round(time() - start, 2)
            dl = convert_from_bytes(res.get("download", 0))
            ul = convert_from_bytes(res.get("upload", 0))
            ping = round(res.get("ping", 0), 1)
            isp = (res.get("client") or {}).get("isp", "غير معروف")
            return await rthon_event.edit(
                "<b>⚡ نتيجة قياس سرعة الإنترنت</b>\n"
                "<blockquote>"
                f"• التحميل: <code>{dl}</code>\n"
                f"• الرفع: <code>{ul}</code>\n"
                f"• البنج: <code>{ping} ms</code>\n"
                f"• المزود: <code>{isp}</code>\n"
                f"• زمن الفحص: <code>{ms}s</code>"
                "</blockquote>\n"
                "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
                parse_mode="html",
            )
        except Exception:
            pass

    try:
        ping_ms, mbps = await _fallback_http_speedtest()
        await rthon_event.edit(
            "<b>⚡ نتيجة قياس سرعة الإنترنت (فحص مباشر)</b>\n"
            "<blockquote>"
            f"• سرعة التحميل: <code>{mbps} Mbps</code>\n"
            f"• سرعة الاستجابة (Ping): <code>{ping_ms} ms</code>"
            "</blockquote>\n"
            "<blockquote>👨‍💻 @QQCQQC | 📢 @Source_R777</blockquote>",
            parse_mode="html",
        )
    except Exception as exc:
        await rthon_event.edit(f"❌ تعذر قياس سرعة الإنترنت: `{exc}`")
