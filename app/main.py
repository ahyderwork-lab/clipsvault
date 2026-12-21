"""FastAPI server for ClipVault — Universal Social Media Video & Caption Downloader."""

from __future__ import annotations

import asyncio
import json
import os
import re
from pathlib import Path
from urllib.parse import quote

import httpx
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    PlainTextResponse,
    RedirectResponse,
    Response,
    StreamingResponse,
)
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.cookies_config import get_runtime_capabilities
from app.downloader import download_manager
from app.extractor import analyze_url
from app.seo import SEO_PAGES, build_robots_txt, build_sitemap_xml, render_app_ad_html, render_page_html
from app.utils import is_safe_public_url

FAVICON_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
    "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
    "<stop offset='0' stop-color='#6366f1'/><stop offset='1' stop-color='#8b5cf6'/>"
    "</linearGradient></defs>"
    "<rect width='32' height='32' rx='8' fill='url(#g)'/>"
    "<path d='M16 7v12m-5-4.5L16 19.5l5-5M9 24h14' fill='none' stroke='#fff' "
    "stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'/></svg>"
)

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="ClipsVault",
    description="Download TikTok, Instagram, Facebook, YouTube, and X videos in any quality without watermark, with audio and full captions.",
    version="1.1.0",
)

class SelectiveGZipMiddleware(GZipMiddleware):
    """Skip GZip for binary downloads and SSE streams to preserve Content-Length and zero-buffer speed."""

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            path = scope.get("path", "")
            if (
                path.startswith("/download/")
                or path.startswith("/api/download/file/")
                or path.startswith("/api/download/progress/")
            ):
                await self.app(scope, receive, send)
                return
        await super().__call__(scope, receive, send)


app.add_middleware(SelectiveGZipMiddleware, minimum_size=500)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_seo_and_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    proto = (request.headers.get("x-forwarded-proto") or request.url.scheme or "").lower()
    if proto == "https":
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
        )
    path = request.url.path
    if path.startswith("/static/"):
        response.headers.setdefault("Cache-Control", "public, max-age=86400")
    elif path.startswith("/api/"):
        response.headers.setdefault("X-Robots-Tag", "noindex, nofollow")
    return response


class AnalyzeRequest(BaseModel):
    url: str = Field(..., min_length=4, max_length=2048)


class DownloadStartRequest(BaseModel):
    url: str = Field(..., min_length=4, max_length=2048)
    format_id: str = Field(..., min_length=1, max_length=128)
    mode: str = Field(default="video", pattern="^(video|audio)$")
    quality_label: str = Field(default="HD", max_length=40)
    title: str = Field(default="video", max_length=200)
    needs_merge: bool = Field(default=False)
    direct_url: str = Field(default="", max_length=4096)


def _friendly_error(exc: Exception) -> str:
    msg = re.sub(r"\x1b\[[0-9;]*m", "", str(exc)).strip()
    lower = msg.lower()

    if any(k in lower for k in ("429", "too many requests", "rate-limit", "rate limit", "1675004")):
        if "instagram" in lower:
            return (
                "Instagram is temporarily limiting requests right now. "
                "Please wait a few seconds and click Retry, or make sure the post is public."
            )
        return "This platform is temporarily limiting requests. Please wait a few seconds and click Retry."

    if "not a bot" in lower or "sign in to confirm" in lower:
        return "YouTube is temporarily verifying requests right now. Please wait a moment and click Retry."

    if "no video" in lower or "there is no video" in lower:
        return "No downloadable video was found in this post (it may be an image-only or text-only post)."

    if "private" in lower or "login required" in lower or "login page" in lower or "sign in" in lower or "cookies" in lower:
        return (
            "This post is private or restricted to logged-in users by the platform. "
            "Please make sure the link is a public video post and try again."
        )

    if "unsupported url" in lower:
        return "This URL is not a supported video post link. Please paste a direct TikTok, Instagram, Facebook, YouTube, or X video link."

    if "video unavailable" in lower or "not available" in lower or "removed" in lower:
        return "This video is unavailable, deleted, or restricted in this region."

    if "timed out" in lower or "timeout" in lower:
        return "The platform took too long to respond. Please click Retry in a moment."

    if len(msg) > 220:
        msg = msg[:217] + "..."
    return msg or "Could not fetch video information. Please double-check the link and try again."


@app.get("/api/health")
async def health() -> dict[str, object]:
    return {
        "status": "ok",
        "service": "ClipsVault",
        "capabilities": get_runtime_capabilities(),
    }


@app.get("/favicon.ico")
async def favicon() -> Response:
    return Response(content=FAVICON_SVG, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


@app.post("/api/analyze")
async def api_analyze(payload: AnalyzeRequest) -> JSONResponse:
    url = payload.url.strip()
    safe, err = is_safe_public_url(url)
    if not safe:
        raise HTTPException(status_code=400, detail=err)

    try:
        data = await asyncio.to_thread(analyze_url, url)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=_friendly_error(exc)) from exc

    # Proxy thumbnail URL so Instagram/TikTok hotlink protection never breaks previews
    if data.get("thumbnail"):
        data["thumbnail_proxy"] = f"/api/thumbnail?url={quote(data['thumbnail'], safe='')}"
    else:
        data["thumbnail_proxy"] = ""

    return JSONResponse(content=data)


@app.post("/api/download/start")
async def api_download_start(payload: DownloadStartRequest) -> JSONResponse:
    url = payload.url.strip()
    safe, err = is_safe_public_url(url)
    if not safe:
        raise HTTPException(status_code=400, detail=err)

    direct_url = (payload.direct_url or "").strip()
    if direct_url:
        d_safe, d_err = is_safe_public_url(direct_url)
        if not d_safe:
            raise HTTPException(status_code=400, detail=d_err)

    job = download_manager.start_job(
        url=url,
        format_id=payload.format_id,
        mode=payload.mode,
        quality_label=payload.quality_label,
        title=payload.title,
        needs_merge=payload.needs_merge,
        direct_url=direct_url,
    )
    return JSONResponse(content=job.to_dict())


@app.get("/api/download/status/{job_id}")
async def api_download_status(job_id: str) -> JSONResponse:
    job = download_manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Download session expired or not found.")
    return JSONResponse(content=job.to_dict())


@app.get("/api/download/progress/{job_id}")
async def api_download_progress(job_id: str) -> StreamingResponse:
    """Server-Sent Events stream reporting real-time download & FFmpeg merge progress."""
    job = download_manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Download session expired or not found.")

    async def event_stream():
        last_payload = ""
        while True:
            current = download_manager.get_job(job_id)
            if not current:
                yield f"data: {json.dumps({'status': 'error', 'error': 'Job expired'})}\n\n"
                break

            snapshot = json.dumps(current.to_dict())
            if snapshot != last_payload:
                yield f"data: {snapshot}\n\n"
                last_payload = snapshot

            if current.status in {"ready", "error"}:
                break

            await asyncio.sleep(0.25)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/download/file/{job_id}")
async def api_download_file(job_id: str) -> FileResponse:
    job = download_manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Download expired. Please click Download again.")
    if job.status != "ready" or not job.file_path or not job.file_path.exists():
        raise HTTPException(status_code=409, detail="File is not ready yet.")

    # RFC 5987 Content-Disposition for full unicode + ASCII filename support
    ascii_fallback = re.sub(r"[^\x20-\x7E]", "_", job.download_filename).replace('"', "")
    encoded_name = quote(job.download_filename)

    return FileResponse(
        path=str(job.file_path),
        media_type=job.media_type,
        headers={
            "Content-Disposition": (
                f'attachment; filename="{ascii_fallback}"; '
                f"filename*=UTF-8''{encoded_name}"
            )
        },
    )


@app.get("/api/thumbnail")
async def api_thumbnail(url: str = Query(..., min_length=8, max_length=2048)) -> Response:
    """Safely proxy social media thumbnail images to bypass hotlink/CORS restrictions."""
    safe, err = is_safe_public_url(url)
    if not safe:
        raise HTTPException(status_code=400, detail=err)

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
    }

    try:
        transport = httpx.AsyncHTTPTransport(local_address="0.0.0.0", retries=2)
        async with httpx.AsyncClient(
            transport=transport, follow_redirects=True, timeout=15.0
        ) as client:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            content_type = resp.headers.get("content-type", "image/jpeg").split(";")[0].strip()
            if not content_type.startswith("image/"):
                raise HTTPException(status_code=400, detail="URL did not return an image.")
            if len(resp.content) > 12 * 1024 * 1024:
                raise HTTPException(status_code=413, detail="Thumbnail too large.")

            return Response(
                content=resp.content,
                media_type=content_type,
                headers={"Cache-Control": "public, max-age=3600"},
            )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Could not load thumbnail.") from exc


# Serve frontend assets
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_INDEX_TEMPLATE: str | None = None


def _get_index_template() -> str:
    global _INDEX_TEMPLATE
    if _INDEX_TEMPLATE is None:
        _INDEX_TEMPLATE = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    return _INDEX_TEMPLATE


@app.get("/robots.txt", include_in_schema=False)
async def robots_txt() -> PlainTextResponse:
    return PlainTextResponse(
        content=build_robots_txt(),
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/ads.txt", include_in_schema=False)
async def ads_txt() -> PlainTextResponse:
    import base64
    import os

    b64_val = (os.environ.get("ADS_TXT_B64") or "").strip()
    content = ""
    if b64_val:
        try:
            content = base64.b64decode(b64_val).decode("utf-8", errors="ignore").strip()
        except Exception:
            content = ""
    if not content:
        content = (os.environ.get("ADS_TXT") or "").strip()
    return PlainTextResponse(
        content=(content + "\n") if content else "# ClipsVault ads.txt\n",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/app-ads.txt", include_in_schema=False)
async def app_ads_txt() -> Response:
    app_ads_path = STATIC_DIR / "app-ads.txt"
    if not app_ads_path.exists():
        return PlainTextResponse(
            content="start.io, 126015162, DIRECT\n",
            headers={"Cache-Control": "public, max-age=3600"},
        )
    return FileResponse(
        str(app_ads_path),
        media_type="text/plain; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/privacy-policy", include_in_schema=False)
async def privacy_policy() -> HTMLResponse:
    html_doc = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Privacy Policy | ClipsVault</title>
  <meta name="description" content="ClipsVault Privacy Policy — No account required, zero download history stored." />
  <link rel="canonical" href="https://clipsvault.me/privacy-policy" />
  <style>
    body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#0b0f19;color:#e2e8f0;margin:0;padding:32px 18px;line-height:1.65;}
    main{max-width:780px;margin:0 auto;background:#111827;border:1px solid #1f2937;border-radius:16px;padding:28px 26px;}
    h1{margin:0 0 8px;color:#fff;font-size:28px;}
    h2{margin:24px 0 8px;color:#c7d2fe;font-size:18px;}
    p,li{color:#cbd5e1;font-size:15px;}
    a{color:#818cf8;}
    .meta{color:#94a3b8;font-size:13px;margin-bottom:20px;}
  </style>
</head>
<body>
  <main>
    <h1>ClipsVault Privacy Policy</h1>
    <div class="meta">Effective Date: December 2026 &middot; Website: <a href="https://clipsvault.me">https://clipsvault.me</a> &middot; Android Package: <code>me.clipsvault.app</code></div>
    <p>ClipsVault respects your privacy. This policy explains what information is (and is not) collected when you use our website (<strong>clipsvault.me</strong>) and the <strong>ClipsVault</strong> Android application.</p>
    <h2>1. No Account &amp; Zero Download History</h2>
    <ul>
      <li>ClipsVault does <strong>not</strong> require registration, login, or personal account information.</li>
      <li>We do <strong>not</strong> log, store, or share the video URLs you paste or the files you download.</li>
      <li>All downloaded videos and MP3 audio files are saved directly to your own device's local storage (Movies / Music folders) and remain solely under your control.</li>
    </ul>
    <h2>2. Permissions Used by the Android App</h2>
    <ul>
      <li><strong>Internet &amp; Network State:</strong> Required to fetch publicly accessible media streams, display supported webpages in the in-app browser, and check for app updates.</li>
      <li><strong>Storage / Media Access:</strong> Used only to save your downloaded videos and MP3 files into your device's gallery and display them in the Downloads tab.</li>
      <li><strong>Notifications (Optional):</strong> Used to show active download progress notifications.</li>
      <li><strong>Install Packages (Optional):</strong> Used only when you manually tap "Update Now" inside ClipsVault's built-in updater.</li>
    </ul>
    <h2>3. Advertising</h2>
    <p>To keep ClipsVault 100% free, our website and app display non-intrusive advertisements served by third-party ad partners (including Adsterra and Monetag). These partners may use standard device or browser identifiers and cookies to serve relevant ads and prevent fraud in accordance with their own privacy policies.</p>
    <h2>4. Third-Party Content &amp; Copyright</h2>
    <p>ClipsVault is a technical utility tool. Users are solely responsible for respecting creators' copyrights and platform terms of service when saving publicly accessible media for personal use.</p>
    <h2>5. Children's Privacy</h2>
    <p>ClipsVault does not knowingly collect personal information from children under the age of 13.</p>
    <h2>6. Contact Us</h2>
    <p>If you have questions or requests regarding this Privacy Policy, please reach out via <a href="https://clipsvault.me">https://clipsvault.me</a> or email <a href="mailto:aicatstik@gmail.com">aicatstik@gmail.com</a>.</p>
  </main>
</body>
</html>"""
    return HTMLResponse(content=html_doc, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml() -> Response:
    return Response(
        content=build_sitemap_xml(),
        media_type="application/xml",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/manifest.webmanifest", include_in_schema=False)
async def web_manifest() -> FileResponse:
    return FileResponse(
        str(STATIC_DIR / "manifest.webmanifest"),
        media_type="application/manifest+json",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.get("/sw.js", include_in_schema=False)
async def service_worker() -> FileResponse:
    return FileResponse(
        str(STATIC_DIR / "sw.js"),
        media_type="application/javascript",
        headers={
            "Service-Worker-Allowed": "/",
            "Cache-Control": "no-cache",
        },
    )


@app.get("/app-ads/{slot}", include_in_schema=False)
async def app_ad_slot(slot: str, theme: str = Query(default="light")) -> HTMLResponse:
    if slot not in {"banner", "native"}:
        raise HTTPException(status_code=404, detail="Unknown ad slot")
    return HTMLResponse(
        content=render_app_ad_html(slot=slot, theme=theme),
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "X-Robots-Tag": "noindex, nofollow",
        },
    )


@app.get("/api/app/version", include_in_schema=False)
async def app_version_info() -> JSONResponse:
    """Version manifest used by ClipsVault Android app's built-in auto-updater."""
    import os

    version_code = int(os.environ.get("APP_LATEST_VERSION_CODE", "7"))
    version_name = os.environ.get("APP_LATEST_VERSION_NAME", "3.2.1")
    apk_url = os.environ.get("APP_LATEST_APK_URL", "https://clipsvault.me/download/clipsvault-v3.2.1.apk")
    notes = os.environ.get(
        "APP_RELEASE_NOTES",
        "• Cleaner Home header (Dark Mode switch kept in About tab)\n"
        "• Minor UI polish & stability improvements",
    )
    force_update = os.environ.get("APP_FORCE_UPDATE", "false").lower() == "true"
    return JSONResponse(
        content={
            "version_code": version_code,
            "version_name": version_name,
            "apk_url": apk_url,
            "release_notes": notes,
            "force_update": force_update,
        },
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/download/clipsvault.apk", include_in_schema=False)
@app.get("/download/clipsvault-v3.apk", include_in_schema=False)
@app.get("/download/clipsvault-v3.1.apk", include_in_schema=False)
@app.get("/download/clipsvault-v3.1.1.apk", include_in_schema=False)
@app.get("/download/clipsvault-v3.2.apk", include_in_schema=False)
@app.get("/download/clipsvault-v3.2.1.apk", include_in_schema=False)
async def download_android_apk() -> Response:
    apk_path = STATIC_DIR / "downloads" / "ClipsVault.apk"
    if apk_path.exists():
        return FileResponse(
            str(apk_path),
            media_type="application/vnd.android.package-archive",
            filename="ClipsVault-v3.2.1.apk",
            headers={
                "Content-Disposition": 'attachment; filename="ClipsVault-v3.2.1.apk"',
                "Cache-Control": "no-cache, no-store, must-revalidate",
            },
        )
    apk_redirect = (os.environ.get("APK_REDIRECT_URL") or "").strip()
    if apk_redirect.startswith(("https://", "http://")):
        return RedirectResponse(
            url=apk_redirect,
            status_code=302,
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
        )
    raise HTTPException(status_code=404, detail="Android APK is being prepared.")


@app.get("/.well-known/assetlinks.json", include_in_schema=False)
async def android_assetlinks() -> Response:
    assetlinks_path = STATIC_DIR / "assetlinks.json"
    if not assetlinks_path.exists():
        return Response(content="[]", media_type="application/json")
    return FileResponse(
        str(assetlinks_path),
        media_type="application/json",
        headers={"Cache-Control": "public, max-age=86400"},
    )


def _make_seo_page_handler(slug: str):
    async def _serve_seo_page() -> HTMLResponse:
        html_content = render_page_html(_get_index_template(), slug)
        return HTMLResponse(
            content=html_content,
            headers={"Cache-Control": "public, max-age=300"},
        )

    return _serve_seo_page


for _seo_slug in SEO_PAGES:
    app.add_api_route(
        _seo_slug,
        _make_seo_page_handler(_seo_slug),
        methods=["GET"],
        include_in_schema=False,
    )
