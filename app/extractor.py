"""Media metadata extraction, TikTok watermark filtering, quality grouping, and caption parsing."""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import time
from typing import Any

import httpx
import yt_dlp

from app.cache import metadata_cache
from app.cookies_config import get_cookie_file, get_proxy_url
from app.utils import (
    detect_platform,
    extract_hashtags,
    format_duration,
    format_filesize,
    quality_tier,
)

STANDARD_BUCKETS = [2160, 1440, 1080, 720, 540, 480, 360, 240, 144]

try:
    from yt_dlp.networking.impersonate import ImpersonateTarget
    import curl_cffi  # noqa: F401
    _IMPERSONATE_CHROME = ImpersonateTarget.from_str("chrome")
except Exception:
    _IMPERSONATE_CHROME = None


def get_base_ydl_opts(
    platform_id: str | None = None,
    *,
    use_impersonate: bool = True,
    extra_extractor_args: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Shared yt-dlp options for both extraction and downloading."""
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "noplaylist": True,
        "socket_timeout": 25,
        "retries": 3,
        "fragment_retries": 3,
        "extractor_retries": 2,
        "geo_bypass": True,
        "nocheckcertificate": False,
        # Force IPv4 to prevent slow IPv6 connection stalls on Windows/dual-stack networks
        "source_address": "0.0.0.0",
    }

    # Enable Chrome TLS impersonation (curl_cffi) when available; avoids bot-fingerprint blocks
    if use_impersonate and _IMPERSONATE_CHROME is not None:
        opts["impersonate"] = _IMPERSONATE_CHROME
    else:
        opts["http_headers"] = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            )
        }

    # Enable installed JS runtime (Node/Deno/Bun) so yt-dlp unlocks all HD/4K YouTube formats
    js_runtimes: dict[str, dict[str, Any]] = {}
    if shutil.which("node"):
        js_runtimes["node"] = {}
    if shutil.which("deno"):
        js_runtimes["deno"] = {}
    if shutil.which("bun"):
        js_runtimes["bun"] = {}
    if js_runtimes:
        opts["js_runtimes"] = js_runtimes
        opts["remote_components"] = ["ejs:github"]

    cookiefile = get_cookie_file(platform_id)
    if cookiefile:
        opts["cookiefile"] = cookiefile

    proxy = get_proxy_url(platform_id)
    if proxy:
        opts["proxy"] = proxy

    if extra_extractor_args:
        opts["extractor_args"] = extra_extractor_args

    ffmpeg_env = os.environ.get("FFMPEG_PATH")
    if ffmpeg_env:
        opts["ffmpeg_location"] = ffmpeg_env

    return opts


def _normalize_bucket(short_side: int) -> int:
    """Snap near-standard resolutions (e.g. 1072, 1088 -> 1080; 576 -> 540/576)."""
    if short_side <= 0:
        return 0
    for std in STANDARD_BUCKETS:
        if abs(short_side - std) <= 24:
            return std
    # Round to nearest 10 for uncommon heights like 576p or 960p
    return int(round(short_side / 10.0) * 10)


def _is_watermarked(fmt: dict[str, Any], platform_id: str) -> bool:
    """Detect whether a format is known to carry a platform watermark."""
    fid = str(fmt.get("format_id") or "").lower()
    note = str(fmt.get("format_note") or "").lower()
    fdesc = str(fmt.get("format") or "").lower()
    combined = f"{fid} {note} {fdesc}"

    no_wm_markers = ("no watermark", "no_watermark", "nowatermark", "without watermark")
    if any(marker in combined for marker in no_wm_markers):
        return False

    if "watermark" in combined:
        return True

    if platform_id == "tiktok":
        # TikTok's download_addr / download streams typically include the TikTok watermark
        if fid == "download" or fid.startswith("download_") or "download_addr" in combined:
            return True

    return False


def _estimate_size(fmt: dict[str, Any], duration: float | None) -> int:
    """Return exact or approximated file size in bytes."""
    size = fmt.get("filesize") or fmt.get("filesize_approx")
    if size and size > 0:
        return int(size)
    tbr = fmt.get("tbr") or fmt.get("vbr") or fmt.get("abr")
    if tbr and duration and duration > 0:
        # tbr is in kilobits per second
        return int((float(tbr) * 1000.0 / 8.0) * float(duration))
    return 0


def _codec_preference_score(vcodec: str) -> int:
    """Strongly prefer native H.264 (avc1) or muxed progressive MP4 for universal TikTok/mobile compatibility."""
    vc = (vcodec or "").lower()
    if vc.startswith("avc") or "h264" in vc or "x264" in vc:
        return 120
    if not vc:
        # Unspecified vcodec on muxed MP4 progressive streams (typically H.264 on Instagram/TikTok)
        return 90
    if vc.startswith("vp9") or "vp09" in vc:
        return 25
    if vc.startswith("hev") or vc.startswith("hvc") or "h265" in vc or "bytevc1" in vc:
        return 20
    if vc.startswith("av01") or "av1" in vc:
        return 15
    return 10


def _pick_best_audio_size(formats: list[dict[str, Any]], duration: float | None) -> int:
    """Estimate the size of the best standard audio stream (preferring M4A/AAC to match merger)."""
    m4a_size = 0
    m4a_abr = 0.0
    fallback_size = 0
    fallback_abr = 0.0

    for fmt in formats:
        vcodec = (fmt.get("vcodec") or "none").lower()
        acodec = (fmt.get("acodec") or "none").lower()
        ext = (fmt.get("ext") or "").lower()
        if vcodec == "none" and acodec != "none" and not acodec.startswith("iamf"):
            abr = float(fmt.get("abr") or fmt.get("tbr") or 0)
            size = _estimate_size(fmt, duration)
            if ext == "m4a" and abr >= m4a_abr:
                m4a_abr = abr
                m4a_size = size
            elif abr >= fallback_abr:
                fallback_abr = abr
                fallback_size = size

    best_size = m4a_size or fallback_size
    if best_size == 0 and duration and duration > 0:
        best_size = int((128_000 / 8) * duration)
    return best_size


def _pick_best_thumbnail(info: dict[str, Any]) -> str:
    """Select the highest quality valid thumbnail URL."""
    thumbs = info.get("thumbnails") or []
    best_url = ""
    best_score = -1
    for t in thumbs:
        url = t.get("url")
        if not url or not str(url).startswith(("http://", "https://")):
            continue
        # Skip webp/unusual formats only if better jpg/png exists at similar size
        w = int(t.get("width") or 0)
        h = int(t.get("height") or 0)
        pref = int(t.get("preference") or 0)
        score = (w * h) + (pref * 1000)
        if score >= best_score:
            best_score = score
            best_url = url

    return best_url or str(info.get("thumbnail") or "")


def _format_upload_date(raw_date: str | None) -> str:
    """Convert YYYYMMDD into readable 'Mon DD, YYYY'."""
    if not raw_date or len(raw_date) != 8 or not raw_date.isdigit():
        return ""
    months = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    year = raw_date[:4]
    month_idx = int(raw_date[4:6]) - 1
    day = int(raw_date[6:8])
    if 0 <= month_idx < 12:
        return f"{months[month_idx]} {day}, {year}"
    return raw_date


def _build_quality_options(
    info: dict[str, Any],
    platform_id: str,
    duration: float | None,
) -> tuple[list[dict[str, Any]], dict[str, Any] | None, bool]:
    """Group formats into clean one-click video+audio options + audio-only option."""
    raw_formats: list[dict[str, Any]] = info.get("formats") or []
    best_audio_size = _pick_best_audio_size(raw_formats, duration)

    has_any_audio_stream = any(
        (f.get("acodec") or "none").lower() != "none" for f in raw_formats
    )

    # Filter candidate video formats
    video_candidates: list[dict[str, Any]] = []
    watermarked_found = False
    clean_video_found = False

    for fmt in raw_formats:
        ext = (fmt.get("ext") or "").lower()
        raw_vcodec = fmt.get("vcodec")
        vcodec = raw_vcodec.lower() if isinstance(raw_vcodec, str) else ""
        note = (fmt.get("format_note") or "").lower()
        protocol = (fmt.get("protocol") or "").lower()

        if ext in {"mhtml", "jpg", "jpeg", "png", "webp", "vtt", "srt"}:
            continue
        if "storyboard" in note:
            continue
        if vcodec == "none":
            continue
        # Guard against audio-only when vcodec is omitted
        width = int(fmt.get("width") or 0)
        height = int(fmt.get("height") or 0)
        if width <= 0 and height <= 0:
            continue
        # Skip DRM-protected streams
        if fmt.get("has_drm"):
            continue
        # Skip dash/hls fragments only if unreadable? yt-dlp handles m3u8/http fine!
        if protocol.startswith("rtmp"):
            continue

        is_wm = _is_watermarked(fmt, platform_id)
        if is_wm:
            watermarked_found = True
        else:
            clean_video_found = True

        video_candidates.append({**fmt, "_is_wm": is_wm})

    # If clean non-watermarked formats exist, drop all watermarked ones!
    if clean_video_found:
        video_candidates = [f for f in video_candidates if not f["_is_wm"]]

    watermark_free = clean_video_found and (
        platform_id in {"tiktok", "instagram", "facebook", "youtube", "x"} or watermarked_found
    )

    # Group by normalized shorter dimension (handles both landscape 1920x1080 and portrait 1080x1920 as 1080p!)
    buckets: dict[int, dict[str, Any]] = {}

    for fmt in video_candidates:
        width = int(fmt.get("width") or 0)
        height = int(fmt.get("height") or 0)
        short_side = min(width, height) if (width > 0 and height > 0) else max(width, height)
        bucket = _normalize_bucket(short_side)
        if bucket <= 0:
            continue

        raw_acodec = fmt.get("acodec")
        acodec = raw_acodec.lower() if isinstance(raw_acodec, str) else ""
        raw_vcodec = fmt.get("vcodec")
        vcodec = raw_vcodec.lower() if isinstance(raw_vcodec, str) else ""
        ext = (fmt.get("ext") or "").lower()
        protocol = (fmt.get("protocol") or "").lower()
        fps = float(fmt.get("fps") or 0)
        tbr = float(fmt.get("tbr") or fmt.get("vbr") or 0)

        has_embedded_audio = acodec != "none"
        needs_merge = (not has_embedded_audio) and has_any_audio_stream

        # Compute quality score to pick the best candidate for this resolution bucket
        score = 0.0
        # Prefer direct HTTP(S) over HLS/m3u8 for speed & reliability
        if protocol in {"http", "https"}:
            score += 35
        elif "m3u8" in protocol:
            score += 10
        # Prefer mp4 container
        if ext == "mp4":
            score += 25
        # Prefer universal H.264 codec
        score += _codec_preference_score(vcodec)
        # Prefer embedded audio slightly if comparable (faster, no merge wait)
        if has_embedded_audio:
            score += 18
        # Prefer higher fps (60fps over 30fps)
        if fps >= 50:
            score += 12
        # Tie-breaker: higher bitrate (capped so codec/container still matters)
        score += min(tbr / 500.0, 20.0)

        est_video_size = _estimate_size(fmt, duration)
        est_total_size = est_video_size + (best_audio_size if (needs_merge and est_video_size > 0) else 0)

        existing = buckets.get(bucket)
        if existing is None or score > existing["_score"]:
            label, tier = quality_tier(bucket)
            fps_int = int(round(fps)) if fps >= 45 else 0
            display_label = f"{label}{fps_int}" if fps_int >= 50 else label

            buckets[bucket] = {
                "_score": score,
                "_bucket": bucket,
                "format_id": str(fmt.get("format_id")),
                "label": display_label,
                "resolution_label": label,
                "tier": tier,
                "width": width,
                "height": height,
                "dimensions": f"{width}×{height}" if (width > 0 and height > 0) else "",
                "fps": int(round(fps)) if fps > 0 else None,
                "ext": "mp4",
                "vcodec": vcodec.split(".")[0] if vcodec and vcodec != "none" else "",
                "has_audio": has_embedded_audio or has_any_audio_stream,
                "needs_merge": needs_merge,
                "filesize": est_total_size if est_total_size > 0 else None,
                "filesize_text": format_filesize(est_total_size) if est_total_size > 0 else "Auto",
                "mode": "video",
                "direct_url": fmt.get("url") if fmt.get("_direct_fallback") else "",
            }

    # Sort descending by resolution bucket (4K -> 2K -> 1080p -> 720p -> ...)
    sorted_qualities = [
        {k: v for k, v in item.items() if not k.startswith("_")}
        for item in sorted(buckets.values(), key=lambda x: x["_bucket"], reverse=True)
    ]

    # Fallback if extractor returned a single direct URL without a formats list
    if not sorted_qualities and info.get("url"):
        width = int(info.get("width") or 0)
        height = int(info.get("height") or 0)
        short_side = min(width, height) if (width > 0 and height > 0) else max(width, height)
        bucket = _normalize_bucket(short_side) if short_side > 0 else 720
        label, tier = quality_tier(bucket)
        est = _estimate_size(info, duration)
        sorted_qualities.append(
            {
                "format_id": str(info.get("format_id") or "best"),
                "label": label,
                "resolution_label": label,
                "tier": tier,
                "width": width,
                "height": height,
                "dimensions": f"{width}×{height}" if (width > 0 and height > 0) else "",
                "fps": int(round(info["fps"])) if info.get("fps") else None,
                "ext": "mp4",
                "vcodec": "",
                "has_audio": True,
                "needs_merge": False,
                "filesize": est if est > 0 else None,
                "filesize_text": format_filesize(est) if est > 0 else "Auto",
                "mode": "video",
            }
        )

    # Mark the highest quality as recommended
    if sorted_qualities:
        sorted_qualities[0]["recommended"] = True

    # Build audio-only MP3 option
    audio_option = None
    if has_any_audio_stream or sorted_qualities:
        # Estimate MP3 192kbps size if duration is known
        mp3_size = int((192_000 / 8) * duration) if (duration and duration > 0) else best_audio_size
        audio_option = {
            "format_id": "bestaudio/best",
            "label": "MP3",
            "resolution_label": "Audio Only",
            "tier": "192 kbps HQ",
            "ext": "mp3",
            "has_audio": True,
            "needs_merge": False,
            "filesize": mp3_size if mp3_size > 0 else None,
            "filesize_text": format_filesize(mp3_size) if mp3_size > 0 else "Auto",
            "mode": "audio",
        }

    return sorted_qualities, audio_option, watermark_free


def _should_retry_with_fallback(exc: Exception) -> bool:
    """Identify rate-limit, bot-check, or transient extraction failures worth retrying."""
    msg = str(exc).lower()
    markers = (
        "429",
        "too many requests",
        "rate-limit",
        "rate limit",
        "not a bot",
        "sign in to confirm",
        "login page",
        "empty media response",
        "not granting access",
        "guest token",
        "timed out",
        "timeout",
    )
    return any(m in msg for m in markers)


def _extract_x_syndication_fallback(url: str) -> dict[str, Any] | None:
    """Fallback extractor for X/Twitter via official public embed syndication JSON."""
    m = re.search(r"/status/(\d+)", url)
    if not m:
        return None
    tweet_id = m.group(1)

    # Syndication token algorithm used by Twitter's public embed widget
    num = (int(tweet_id) / 1e15) * math.pi
    base36_chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    int_part = int(num)
    frac_part = num - int_part
    digits: list[str] = []
    if int_part == 0:
        digits.append("0")
    while int_part > 0:
        int_part, rem = divmod(int_part, 36)
        digits.append(base36_chars[rem])
    token = "".join(reversed(digits))
    for _ in range(8):
        frac_part *= 36
        d = int(frac_part)
        token += base36_chars[d]
        frac_part -= d
    token = re.sub(r"[0.]", "", token)

    try:
        transport = httpx.HTTPTransport(local_address="0.0.0.0", retries=1)
        with httpx.Client(transport=transport, follow_redirects=True, timeout=12.0) as client:
            resp = client.get(
                "https://cdn.syndication.twimg.com/tweet-result",
                params={"id": tweet_id, "lang": "en", "token": token},
                headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
            )
            if resp.status_code != 200:
                return None
            data = resp.json()
    except Exception:
        return None

    media_list = data.get("mediaDetails") or []
    video_media = next(
        (item for item in media_list if item.get("type") in {"video", "animated_gif"}),
        None,
    )
    if not video_media:
        return None

    variants = [
        v
        for v in (video_media.get("video_info") or {}).get("variants", [])
        if (v.get("content_type") or "").lower() == "video/mp4" and v.get("url")
    ]
    if not variants:
        return None

    duration_ms = (video_media.get("video_info") or {}).get("duration_millis") or 0
    duration = (duration_ms / 1000.0) if duration_ms > 0 else None

    formats: list[dict[str, Any]] = []
    for idx, v in enumerate(variants):
        vurl = v["url"]
        res_m = re.search(r"/(\d+)x(\d+)/", vurl)
        w = int(res_m.group(1)) if res_m else int((video_media.get("original_info") or {}).get("width") or 0)
        h = int(res_m.group(2)) if res_m else int((video_media.get("original_info") or {}).get("height") or 0)
        bitrate = int(v.get("bitrate") or 0)
        formats.append(
            {
                "format_id": f"http-{bitrate or idx}",
                "url": vurl,
                "_direct_fallback": True,
                "ext": "mp4",
                "protocol": "https",
                "vcodec": "avc1",
                "acodec": "aac",
                "width": w,
                "height": h,
                "tbr": bitrate / 1000.0 if bitrate > 0 else None,
            }
        )

    user = data.get("user") or {}
    text = (data.get("text") or "").strip()
    return {
        "webpage_url": url,
        "extractor_key": "Twitter",
        "title": text[:120] or f"X Post {tweet_id}",
        "fulltitle": text or f"X Post {tweet_id}",
        "description": text,
        "uploader": user.get("name") or user.get("screen_name") or "X User",
        "uploader_id": user.get("screen_name") or "",
        "duration": duration,
        "thumbnail": video_media.get("media_url_https") or "",
        "like_count": data.get("favorite_count"),
        "formats": formats,
    }


def _extract_instagram_embed_fallback(url: str) -> dict[str, Any] | None:
    """Fallback extractor parsing Instagram's public /embed/captioned/ page if unauthenticated API 429s."""
    m = re.search(r"instagram\.com/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)", url)
    if not m:
        return None
    shortcode = m.group(1)
    embed_url = f"https://www.instagram.com/p/{shortcode}/embed/captioned/"

    try:
        if _IMPERSONATE_CHROME is not None:
            from curl_cffi import requests as cffi_requests
            proxy = get_proxy_url("instagram")
            proxies = {"http": proxy, "https": proxy} if proxy else None
            resp = cffi_requests.get(embed_url, impersonate="chrome", timeout=15, proxies=proxies)
            if resp.status_code != 200 or "/accounts/login" in str(resp.url):
                return None
            html = resp.text
        else:
            transport = httpx.HTTPTransport(local_address="0.0.0.0", retries=1)
            with httpx.Client(transport=transport, follow_redirects=True, timeout=15.0) as client:
                resp = client.get(embed_url, headers={"User-Agent": "Mozilla/5.0"})
                if resp.status_code != 200 or "/accounts/login" in str(resp.url):
                    return None
                html = resp.text
    except Exception:
        return None

    # Look for embedded JSON payload containing video_url / gql_data
    video_match = re.search(r'"video_url"\s*:\s*"([^"]+)"', html)
    if not video_match:
        return None

    try:
        video_url = json.loads(f'"{video_match.group(1)}"')
    except Exception:
        video_url = video_match.group(1).replace("\\/", "/").replace("\\u0026", "&")

    if not video_url.startswith(("http://", "https://")):
        return None

    thumb_m = re.search(r'"display_url"\s*:\s*"([^"]+)"', html)
    thumb_url = ""
    if thumb_m:
        try:
            thumb_url = json.loads(f'"{thumb_m.group(1)}"')
        except Exception:
            thumb_url = thumb_m.group(1).replace("\\/", "/").replace("\\u0026", "&")

    author_m = re.search(r'"username"\s*:\s*"([^"]+)"', html)
    author = author_m.group(1) if author_m else "Instagram Creator"

    caption = ""
    cap_m = re.search(r'"edge_media_to_caption".*?"text"\s*:\s*"((?:[^"\\]|\\.)*)"', html, re.S)
    if cap_m:
        try:
            caption = json.loads(f'"{cap_m.group(1)}"')
        except Exception:
            caption = cap_m.group(1)

    w_m = re.search(r'"dimensions"\s*:\s*\{\s*"height"\s*:\s*(\d+)\s*,\s*"width"\s*:\s*(\d+)', html)
    h = int(w_m.group(1)) if w_m else 1280
    w = int(w_m.group(2)) if w_m else 720

    return {
        "webpage_url": url,
        "extractor_key": "Instagram",
        "title": caption[:120] or f"Instagram Reel {shortcode}",
        "fulltitle": caption or f"Instagram Reel {shortcode}",
        "description": caption,
        "uploader": author,
        "uploader_id": author,
        "thumbnail": thumb_url,
        "formats": [
            {
                "format_id": "embed-hd",
                "url": video_url,
                "_direct_fallback": True,
                "ext": "mp4",
                "protocol": "https",
                "vcodec": "avc1",
                "acodec": "aac",
                "width": w,
                "height": h,
            }
        ],
    }


def _extract_info_resilient(url: str, platform_id: str) -> dict[str, Any]:
    """Run yt-dlp with platform-specific fallback strategies to minimize 429 / bot blocks."""
    attempts: list[tuple[str, dict[str, Any] | None, float]] = [
        ("default", None, 0.0),
    ]

    if platform_id == "youtube":
        # Fallback clients when cloud datacenter IPs trigger YouTube web bot-checks
        attempts.append(
            ("yt_android_vr", {"youtube": {"player_client": ["android_vr", "tv_embedded", "ios", "mweb"]}}, 0.4)
        )
    elif platform_id == "instagram":
        # Fallback to Instagram iOS API app_id when web endpoint hits 429 / empty response
        attempts.append(
            ("ig_ios_api", {"instagram": {"app_id": ["ios"]}}, 1.2)
        )
    else:
        # One transient retry with brief backoff for TikTok / other platforms
        attempts.append(("retry", None, 1.2))

    last_exc: Exception | None = None
    for idx, (_label, extra_args, delay) in enumerate(attempts):
        if delay > 0:
            time.sleep(delay)
        opts = get_base_ydl_opts(platform_id, extra_extractor_args=extra_args)
        opts["skip_download"] = True
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if info:
                    return info
        except Exception as exc:
            last_exc = exc
            if idx == 0 and not _should_retry_with_fallback(exc):
                break

    # Final platform-specific public fallbacks if yt-dlp exhausted attempts
    if platform_id == "x":
        fallback = _extract_x_syndication_fallback(url)
        if fallback:
            return fallback
    elif platform_id == "instagram":
        fallback = _extract_instagram_embed_fallback(url)
        if fallback:
            return fallback

    if last_exc is not None:
        raise last_exc
    raise ValueError("Could not extract media information from this link.")


def analyze_url(url: str) -> dict[str, Any]:
    """Extract video metadata, full caption, hashtags, and all watermark-free qualities."""
    cached = metadata_cache.get(url)
    if cached is not None:
        return cached

    initial_platform, _ = detect_platform(url)
    info = _extract_info_resilient(url, initial_platform)

    if not info:
        raise ValueError("Could not extract media information from this link.")

    # Handle multi-item posts / carousels cleanly (pick first video entry, keep parent metadata)
    parent_info = info
    if info.get("_type") == "playlist" and info.get("entries"):
        entries = [e for e in info["entries"] if e]
        if not entries:
            raise ValueError("No downloadable video found at this link.")
        info = entries[0]

    webpage_url = info.get("webpage_url") or parent_info.get("webpage_url") or url
    platform_id, platform_name = detect_platform(webpage_url)
    if platform_id == "other":
        # Check extractor key as fallback
        ext_key = (info.get("extractor_key") or info.get("extractor") or "").lower()
        if "tiktok" in ext_key:
            platform_id, platform_name = "tiktok", "TikTok"
        elif "instagram" in ext_key:
            platform_id, platform_name = "instagram", "Instagram"
        elif "youtube" in ext_key:
            platform_id, platform_name = "youtube", "YouTube"
        elif "twitter" in ext_key:
            platform_id, platform_name = "x", "X (Twitter)"
        elif "facebook" in ext_key:
            platform_id, platform_name = "facebook", "Facebook"
        elif info.get("extractor_key"):
            platform_name = str(info["extractor_key"])

    raw_title = (info.get("fulltitle") or info.get("title") or parent_info.get("title") or "").strip()
    raw_desc = (info.get("description") or parent_info.get("description") or "").strip()

    # Build full caption:
    # For TikTok / Instagram / X, description is usually the full untruncated caption.
    # For YouTube, description is the full caption/description while title is the headline.
    if raw_desc:
        full_caption = raw_desc
    else:
        full_caption = raw_title

    # Clean display title (shortened cleanly if it's just a massive TikTok/IG/FB/X caption)
    display_title = raw_title or (full_caption.splitlines()[0] if full_caption else "Untitled Video")
    if len(display_title) > 120 and platform_id in {"tiktok", "instagram", "facebook", "x"}:
        display_title = display_title[:117].rstrip() + "..."

    author = (
        info.get("uploader")
        or info.get("channel")
        or info.get("creator")
        or parent_info.get("uploader")
        or ""
    ).strip()

    author_id = (
        info.get("uploader_id")
        or parent_info.get("uploader_id")
        or ""
    ).strip()
    if author_id and not author_id.startswith("@") and not author_id.startswith("UC"):
        author_handle = f"@{author_id}"
    else:
        author_handle = author_id

    duration = info.get("duration")
    qualities, audio_option, watermark_free = _build_quality_options(info, platform_id, duration)

    if not qualities and not audio_option:
        raise ValueError("No downloadable video or audio formats were found for this link.")

    hashtags = extract_hashtags(
        full_caption + ("\n" + raw_title if raw_title != full_caption else ""),
        info.get("tags"),
    )

    thumbnail_url = _pick_best_thumbnail(info) or _pick_best_thumbnail(parent_info)

    result = {
        "url": webpage_url,
        "platform": platform_id,
        "platform_name": platform_name,
        "title": display_title,
        "raw_title": raw_title,
        "caption": full_caption,
        "hashtags": hashtags,
        "author": author or author_handle or "Creator",
        "author_handle": author_handle,
        "duration": duration,
        "duration_text": format_duration(duration),
        "upload_date": _format_upload_date(info.get("upload_date") or parent_info.get("upload_date")),
        "view_count": info.get("view_count"),
        "like_count": info.get("like_count"),
        "comment_count": info.get("comment_count"),
        "thumbnail": thumbnail_url,
        "watermark_free": watermark_free,
        "qualities": qualities,
        "audio_option": audio_option,
    }
    metadata_cache.set(url, result)
    if webpage_url and webpage_url != url:
        metadata_cache.set(webpage_url, result)
    return result
