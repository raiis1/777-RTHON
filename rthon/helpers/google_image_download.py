# -*- coding: utf-8 -*-
"""
777 RTHON — Modern Multi-Source Image Downloader (google_image_download.py)
محرك بحث وتحميل صور سريع بدون selenium (Bing + DuckDuckGo + Wikimedia Commons).
يحافظ على نفس واجهة googleimagesdownload القديمة للتوافق مع كل ملفات السورس.
"""

from __future__ import annotations

import html
import json
import os
import re
import tempfile
import urllib.parse
import urllib.request


def _http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 15) -> bytes:
    hdrs = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "ar,en-US;q=0.9,en;q=0.8",
    }
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def search_image_urls(query: str, limit: int = 4) -> list[str]:
    urls: list[str] = []
    q_enc = urllib.parse.quote(query)

    # 1. Bing Images
    try:
        raw = _http_get(f"https://www.bing.com/images/search?q={q_enc}&first=1&form=HDRSC2", timeout=15)
        text = raw.decode("utf-8", errors="ignore")
        for m in re.findall(r"murl&quot;:&quot;(https?://[^&]+?)&quot;", text):
            u = html.unescape(m)
            if u not in urls and not any(bad in u.lower() for bad in (".svg", "gstatic", "bing.com")):
                urls.append(u)
            if len(urls) >= limit * 3:
                break
    except Exception:
        pass

    # 2. DuckDuckGo Images
    if len(urls) < limit:
        try:
            page = _http_get(
                f"https://duckduckgo.com/?q={q_enc}&iax=images&ia=images", timeout=15
            ).decode("utf-8", errors="ignore")
            vqd_m = re.search(r'vqd=["\']?([^"\'&]+)', page)
            if vqd_m:
                vqd = vqd_m.group(1)
                jraw = _http_get(
                    f"https://duckduckgo.com/i.js?l=wt-wt&o=json&q={q_enc}&vqd={urllib.parse.quote(vqd)}&f=,,,&p=1",
                    headers={"Referer": "https://duckduckgo.com/"},
                    timeout=15,
                )
                for item in json.loads(jraw.decode("utf-8", errors="ignore")).get("results", []):
                    u = item.get("image")
                    if u and u.startswith("http") and u not in urls:
                        urls.append(u)
                    if len(urls) >= limit * 3:
                        break
        except Exception:
            pass

    # 3. Wikimedia Commons API
    if len(urls) < limit:
        try:
            wurl = (
                "https://commons.wikimedia.org/w/api.php?action=query&generator=search"
                f"&gsrnamespace=6&gsrsearch={q_enc}&gsrlimit={limit * 3}"
                "&prop=imageinfo&iiprop=url&format=json"
            )
            wdata = json.loads(_http_get(wurl, timeout=15).decode("utf-8", errors="ignore"))
            for p in ((wdata.get("query") or {}).get("pages") or {}).values():
                infos = p.get("imageinfo") or []
                if infos:
                    u = infos[0].get("url", "")
                    if u.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) and u not in urls:
                        urls.append(u)
        except Exception:
            pass

    return urls[: limit * 3]


def download_image_bytes(url: str) -> bytes | None:
    try:
        data = _http_get(url, timeout=12)
        if len(data) < 2048 or len(data) > 8 * 1024 * 1024:
            return None
        if data[:5].lower() in (b"<!doc", b"<html"):
            return None
        return data
    except Exception:
        return None


class googleimagesdownload:
    """واجهة متوافقة تماماً مع الاستدعاءات القديمة داخل السورس."""

    def download(self, arguments: dict) -> tuple[dict[str, list[str]], int]:
        keywords = str(arguments.get("keywords", "")).strip()
        limit = int(arguments.get("limit", 3) or 3)
        limit = max(1, min(15, limit))
        out_dir = arguments.get("output_directory") or tempfile.mkdtemp(prefix="rthon_imgs_")
        os.makedirs(out_dir, exist_ok=True)

        urls = search_image_urls(keywords, limit=limit)
        saved: list[str] = []
        errors = 0

        for idx, u in enumerate(urls, 1):
            if len(saved) >= limit:
                break
            data = download_image_bytes(u)
            if not data:
                errors += 1
                continue
            ext = ".png" if data.startswith(b"\x89PNG") else ".jpg"
            fpath = os.path.join(out_dir, f"img_{idx}{ext}")
            with open(fpath, "wb") as fh:
                fh.write(data)
            saved.append(fpath)

        return ({keywords: saved}, errors)
