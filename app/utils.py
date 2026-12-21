"""Utility functions for URL validation, SSRF protection, and formatting."""

from __future__ import annotations

import ipaddress
import re
import socket
from urllib.parse import urlparse

ALLOWED_SCHEMES = {"http", "https"}

PLATFORM_PATTERNS: list[tuple[str, str, list[str]]] = [
    ("tiktok", "TikTok", ["tiktok.com", "vm.tiktok.com", "vt.tiktok.com"]),
    ("instagram", "Instagram", ["instagram.com", "instagr.am"]),
    ("youtube", "YouTube", ["youtube.com", "youtu.be", "music.youtube.com"]),
    ("x", "X (Twitter)", ["x.com", "twitter.com", "fxtwitter.com", "vxtwitter.com"]),
    ("facebook", "Facebook", ["facebook.com", "fb.watch", "fb.com"]),
    ("reddit", "Reddit", ["reddit.com", "redd.it"]),
    ("vimeo", "Vimeo", ["vimeo.com"]),
    ("threads", "Threads", ["threads.net", "threads.com"]),
    ("pinterest", "Pinterest", ["pinterest.com", "pin.it"]),
]


def detect_platform(url: str) -> tuple[str, str]:
    """Return (platform_id, platform_display_name) for a given URL."""
    try:
        host = (urlparse(url).hostname or "").lower().lstrip("www.")
    except Exception:
        return ("other", "Social Media")

    for pid, label, domains in PLATFORM_PATTERNS:
        for domain in domains:
            if host == domain or host.endswith("." + domain):
                return (pid, label)
    return ("other", "Web Video")


def is_safe_public_url(url: str) -> tuple[bool, str]:
    """Validate URL format and block private/loopback hosts to prevent SSRF."""
    if not url or not isinstance(url, str):
        return False, "Please enter a valid video URL."

    url = url.strip()
    if len(url) > 2048:
        return False, "URL is too long."

    try:
        parsed = urlparse(url)
    except Exception:
        return False, "Invalid URL format."

    if parsed.scheme.lower() not in ALLOWED_SCHEMES:
        return False, "URL must start with http:// or https://"

    hostname = parsed.hostname
    if not hostname:
        return False, "URL is missing a valid domain name."

    lower_host = hostname.lower()
    if lower_host in {"localhost", "localhost.localdomain"} or lower_host.endswith(".local"):
        return False, "Local addresses are not allowed."

    # Check if hostname is a direct IP address
    try:
        ip = ipaddress.ip_address(lower_host)
        if _is_restricted_ip(ip):
            return False, "Private or internal IP addresses are not allowed."
        return True, ""
    except ValueError:
        pass

    # Resolve hostname and reject private/loopback targets
    try:
        infos = socket.getaddrinfo(hostname, None)
        for info in infos:
            addr = info[4][0]
            ip = ipaddress.ip_address(addr)
            if _is_restricted_ip(ip):
                return False, "Target host resolves to a restricted network address."
    except socket.gaierror:
        return False, "Could not resolve the website domain. Please check the link."
    except Exception:
        return False, "Unable to validate the link."

    return True, ""


def _is_restricted_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def sanitize_filename(name: str, max_length: int = 80) -> str:
    """Create a clean, cross-platform safe filename stem."""
    if not name:
        return "video"
    # Replace line breaks and whitespace runs with spaces
    cleaned = re.sub(r"[\r\n\t]+", " ", name)
    # Remove hashtags-only clutter if filename is overly long, keep readable chars
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", cleaned)
    # Remove emojis/non-BMP or keep safe unicode? Keep standard letters, digits, spaces, dashes, underscores
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ._-")
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip(" ._-")
    return cleaned or "video"


def format_duration(seconds: int | float | None) -> str:
    """Format duration in seconds to M:SS or H:MM:SS."""
    if seconds is None or seconds < 0:
        return ""
    total = int(round(seconds))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def format_filesize(size_bytes: int | float | None) -> str:
    """Human-readable file size string."""
    if not size_bytes or size_bytes <= 0:
        return ""
    size = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0 or unit == "GB":
            if unit in ("B", "KB"):
                return f"{size:.0f} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return ""


def extract_hashtags(text: str, extra_tags: list[str] | None = None) -> list[str]:
    """Extract unique hashtags from caption text and optional tag list."""
    seen: set[str] = set()
    result: list[str] = []

    if text:
        for match in re.findall(r"#[\w\u0600-\u06FF\u0900-\u097F]+", text):
            lower = match.lower()
            if lower not in seen:
                seen.add(lower)
                result.append(match)

    if extra_tags and not result:
        for tag in extra_tags[:16]:
            cleaned = re.sub(r"[^\w\u0600-\u06FF\u0900-\u097F]", "", str(tag).strip())
            if cleaned and len(cleaned) <= 32:
                ht = f"#{cleaned}"
                if ht.lower() not in seen:
                    seen.add(ht.lower())
                    result.append(ht)

    return result


def quality_tier(short_side: int) -> tuple[str, str]:
    """Return (quality_label, tier_badge) based on shorter video dimension."""
    if short_side >= 2160:
        return (f"{short_side}p", "4K Ultra HD")
    if short_side >= 1440:
        return (f"{short_side}p", "2K QHD")
    if short_side >= 1080:
        return ("1080p", "Full HD")
    if short_side >= 720:
        return ("720p", "HD")
    if short_side >= 540:
        return (f"{short_side}p", "High SD")
    if short_side >= 480:
        return ("480p", "SD")
    if short_side >= 360:
        return ("360p", "Medium")
    if short_side >= 240:
        return ("240p", "Data Saver")
    return (f"{short_side}p" if short_side > 0 else "Auto", "Standard")
