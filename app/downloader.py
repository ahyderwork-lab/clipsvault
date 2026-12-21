"""Background download & FFmpeg merge manager with live progress streaming and auto-cleanup."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yt_dlp

from app.extractor import get_base_ydl_opts, _should_retry_with_fallback
from app.utils import detect_platform, format_filesize, sanitize_filename

TEMP_BASE_DIR = Path(tempfile.gettempdir()) / "clipvault_downloads"
TEMP_BASE_DIR.mkdir(parents=True, exist_ok=True)

JOB_TTL_SECONDS = 600  # Keep prepared files for 10 minutes before auto-cleanup


@dataclass
class DownloadJob:
    job_id: str
    url: str
    format_id: str
    mode: str  # "video" or "audio"
    quality_label: str
    title: str
    needs_merge: bool
    direct_url: str = ""
    status: str = "queued"  # queued | downloading | merging | ready | error
    progress: float = 0.0
    stage_text: str = "Preparing download..."
    speed_text: str = ""
    downloaded_text: str = ""
    file_path: Path | None = None
    download_filename: str = "video.mp4"
    media_type: str = "video/mp4"
    error: str | None = None
    work_dir: Path | None = None
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "status": self.status,
            "progress": round(self.progress, 1),
            "stage_text": self.stage_text,
            "speed_text": self.speed_text,
            "downloaded_text": self.downloaded_text,
            "filename": self.download_filename,
            "error": self.error,
        }


class DownloadManager:
    """Thread-safe manager for yt-dlp + ffmpeg download jobs."""

    def __init__(self) -> None:
        self._jobs: dict[str, DownloadJob] = {}
        self._lock = threading.Lock()
        self._cleanup_stale_dirs()

    def _cleanup_stale_dirs(self) -> None:
        """Remove leftover temp directories on startup."""
        try:
            if TEMP_BASE_DIR.exists():
                for child in TEMP_BASE_DIR.iterdir():
                    if child.is_dir():
                        shutil.rmtree(child, ignore_errors=True)
        except Exception:
            pass

    def cleanup_expired(self) -> None:
        """Delete expired jobs and their temporary files."""
        now = time.time()
        to_remove: list[DownloadJob] = []
        with self._lock:
            for jid, job in list(self._jobs.items()):
                if now - job.updated_at > JOB_TTL_SECONDS:
                    to_remove.append(job)
                    del self._jobs[jid]

        for job in to_remove:
            if job.work_dir and job.work_dir.exists():
                shutil.rmtree(job.work_dir, ignore_errors=True)

    def start_job(
        self,
        *,
        url: str,
        format_id: str,
        mode: str = "video",
        quality_label: str = "HD",
        title: str = "video",
        needs_merge: bool = False,
        direct_url: str = "",
    ) -> DownloadJob:
        self.cleanup_expired()

        job_id = uuid.uuid4().hex[:14]
        work_dir = TEMP_BASE_DIR / job_id
        work_dir.mkdir(parents=True, exist_ok=True)

        safe_title = sanitize_filename(title, max_length=70)
        safe_q = sanitize_filename(quality_label, max_length=20)
        ext = "mp3" if mode == "audio" else "mp4"
        filename = f"{safe_title}_{safe_q}.{ext}" if safe_q else f"{safe_title}.{ext}"

        job = DownloadJob(
            job_id=job_id,
            url=url,
            format_id=format_id,
            mode=mode,
            quality_label=quality_label,
            title=title,
            needs_merge=needs_merge,
            direct_url=direct_url,
            download_filename=filename,
            media_type="audio/mpeg" if mode == "audio" else "video/mp4",
            work_dir=work_dir,
        )

        with self._lock:
            self._jobs[job_id] = job

        thread = threading.Thread(target=self._run_job, args=(job,), daemon=True)
        thread.start()
        return job

    def get_job(self, job_id: str) -> DownloadJob | None:
        with self._lock:
            return self._jobs.get(job_id)

    def _update(self, job: DownloadJob, **kwargs: Any) -> None:
        with self._lock:
            for k, v in kwargs.items():
                setattr(job, k, v)
            job.updated_at = time.time()

    def _run_job(self, job: DownloadJob) -> None:
        assert job.work_dir is not None
        outtmpl = str(job.work_dir / "media.%(ext)s")

        stream_index = {"count": 0}

        def progress_hook(d: dict[str, Any]) -> None:
            status = d.get("status")
            if status == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                downloaded = d.get("downloaded_bytes") or 0
                speed = d.get("speed") or 0

                if total > 0:
                    raw_pct = min(100.0, (downloaded / total) * 100.0)
                else:
                    raw_pct = 0.0

                # Map raw progress smoothly into 5%..88% so merging has room
                if job.needs_merge:
                    # Two streams: video (first, 5-75%) then audio (second, 75-88%)
                    if stream_index["count"] == 0:
                        scaled = 5.0 + raw_pct * 0.70
                        label = f"Downloading video... {raw_pct:.0f}%"
                    else:
                        scaled = 75.0 + raw_pct * 0.13
                        label = f"Downloading audio... {raw_pct:.0f}%"
                elif job.mode == "audio":
                    scaled = 5.0 + raw_pct * 0.75
                    label = f"Downloading audio... {raw_pct:.0f}%"
                else:
                    scaled = 5.0 + raw_pct * 0.88
                    label = f"Downloading... {raw_pct:.0f}%"

                speed_str = f"{format_filesize(speed)}/s" if speed > 0 else ""
                dl_str = (
                    f"{format_filesize(downloaded)} / {format_filesize(total)}"
                    if total > 0
                    else format_filesize(downloaded)
                )

                self._update(
                    job,
                    status="downloading",
                    progress=scaled,
                    stage_text=label,
                    speed_text=speed_str,
                    downloaded_text=dl_str,
                )
            elif status == "finished":
                stream_index["count"] += 1
                self._update(
                    job,
                    status="merging" if (job.needs_merge or job.mode == "audio") else "downloading",
                    progress=88.0 if job.mode == "audio" else (75.0 if (job.needs_merge and stream_index["count"] == 1) else 90.0),
                    stage_text=(
                        "Converting to MP3..."
                        if job.mode == "audio"
                        else ("Fetching audio track..." if (job.needs_merge and stream_index["count"] == 1) else "Finalizing MP4 with audio...")
                    ),
                    speed_text="",
                )

        def postprocessor_hook(d: dict[str, Any]) -> None:
            status = d.get("status")
            if status in {"started", "processing"}:
                self._update(
                    job,
                    status="merging",
                    progress=92.0,
                    stage_text=(
                        "Converting audio to MP3..."
                        if job.mode == "audio"
                        else "Merging video + audio (FFmpeg)..."
                    ),
                    speed_text="",
                )
            elif status == "finished":
                self._update(
                    job,
                    status="merging",
                    progress=97.0,
                    stage_text="Preparing file...",
                    speed_text="",
                )

        platform_id, _ = detect_platform(job.url)

        def build_opts(extra_extractor_args: dict[str, Any] | None = None, relax_format: bool = False) -> dict[str, Any]:
            opts = get_base_ydl_opts(platform_id, extra_extractor_args=extra_extractor_args)
            opts.update(
                {
                    "outtmpl": outtmpl,
                    "progress_hooks": [progress_hook],
                    "postprocessor_hooks": [postprocessor_hook],
                    "overwrites": True,
                    "continuedl": False,
                }
            )

            if job.mode == "audio":
                opts["format"] = "bestaudio/best"
                opts["postprocessors"] = [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }
                ]
            else:
                fid = job.format_id
                if job.needs_merge:
                    opts["format"] = (
                        "bestvideo+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
                        if relax_format
                        else f"{fid}+bestaudio[ext=m4a]/{fid}+bestaudio/bestvideo+bestaudio/best"
                    )
                    opts["merge_output_format"] = "mp4"
                    opts["postprocessor_args"] = {
                        "merger": [
                            "-c:v", "copy",
                            "-c:a", "aac",
                            "-b:a", "192k",
                            "-movflags", "+faststart",
                        ]
                    }
                else:
                    opts["format"] = "best[ext=mp4]/best" if relax_format else f"{fid}/best[ext=mp4]/best"
                    opts["merge_output_format"] = "mp4"
                    opts["postprocessors"] = [
                        {
                            "key": "FFmpegVideoRemuxer",
                            "preferedformat": "mp4",
                        }
                    ]
            return opts

        try:
            self._update(job, status="downloading", progress=3.0, stage_text="Connecting to media stream...")
            target_url = job.direct_url if job.direct_url else job.url
            try:
                with yt_dlp.YoutubeDL(build_opts(relax_format=bool(job.direct_url))) as ydl:
                    ydl.download([target_url])
            except Exception as first_exc:
                if job.direct_url or not _should_retry_with_fallback(first_exc):
                    raise
                fallback_args: dict[str, Any] | None = None
                if platform_id == "youtube":
                    fallback_args = {"youtube": {"player_client": ["android_vr", "tv_embedded", "ios", "mweb"]}}
                elif platform_id == "instagram":
                    fallback_args = {"instagram": {"app_id": ["ios"]}}
                stream_index["count"] = 0
                self._update(job, status="downloading", progress=4.0, stage_text="Retrying via alternate stream...")
                time.sleep(1.0)
                with yt_dlp.YoutubeDL(build_opts(fallback_args, relax_format=True)) as ydl:
                    ydl.download([job.url])

            # Locate the final output file in work_dir
            final_file = self._find_output_file(job.work_dir, expected_ext="mp3" if job.mode == "audio" else "mp4")
            if not final_file or not final_file.exists():
                raise RuntimeError("Download completed, but the output file could not be located.")

            # Guarantee universal H.264 (yuv420p) + AAC-LC MP4 so TikTok/WhatsApp/CapCut/iOS always decode cleanly
            if job.mode == "video":
                final_file = self._ensure_universal_mp4(job, final_file)

            # Ensure filename extension matches actual file extension
            actual_ext = final_file.suffix.lstrip(".").lower()
            if actual_ext:
                stem = Path(job.download_filename).stem
                job.download_filename = f"{stem}.{actual_ext}"
                if actual_ext == "mp3":
                    job.media_type = "audio/mpeg"
                elif actual_ext == "webm":
                    job.media_type = "video/webm"
                elif actual_ext == "mkv":
                    job.media_type = "video/x-matroska"
                else:
                    job.media_type = "video/mp4"

            self._update(
                job,
                status="ready",
                progress=100.0,
                stage_text="Ready! Starting download...",
                speed_text="",
                downloaded_text=format_filesize(final_file.stat().st_size),
                file_path=final_file,
            )
        except Exception as exc:
            msg = str(exc)
            # Strip ANSI color codes yt-dlp sometimes emits
            import re
            msg = re.sub(r"\x1b\[[0-9;]*m", "", msg).strip()
            if len(msg) > 220:
                msg = msg[:217] + "..."
            self._update(
                job,
                status="error",
                stage_text="Download failed",
                error=msg or "Failed to download this quality. Please try another option.",
            )

    def _ensure_universal_mp4(self, job: DownloadJob, file_path: Path) -> Path:
        """Convert VP9/AV1/HEVC/10-bit or non-AAC-LC videos to universal H.264 (yuv420p) + AAC-LC MP4."""
        ffprobe_bin = self._resolve_tool("ffprobe")
        ffmpeg_bin = self._resolve_tool("ffmpeg")
        if not ffprobe_bin or not ffmpeg_bin:
            return file_path

        try:
            probe_out = subprocess.check_output(
                [
                    ffprobe_bin,
                    "-v", "error",
                    "-show_entries", "stream=codec_type,codec_name,profile,pix_fmt,width,height:format=duration",
                    "-of", "json",
                    str(file_path),
                ],
                text=True,
                timeout=15,
            )
            meta = json.loads(probe_out)
        except Exception:
            return file_path

        streams = meta.get("streams") or []
        vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
        astream = next((s for s in streams if s.get("codec_type") == "audio"), None)
        if not vstream:
            return file_path

        vcodec = (vstream.get("codec_name") or "").lower()
        pix_fmt = (vstream.get("pix_fmt") or "").lower()
        width = int(vstream.get("width") or 0)
        height = int(vstream.get("height") or 0)
        short_side = min(width, height) if (width > 0 and height > 0) else max(width, height)
        try:
            duration = float((meta.get("format") or {}).get("duration") or 0)
        except Exception:
            duration = 0.0

        acodec = (astream.get("codec_name") or "").lower() if astream else ""
        aprofile = (astream.get("profile") or "").lower() if astream else ""

        video_ok = vcodec == "h264" and pix_fmt in {"yuv420p", "yuvj420p"}
        audio_ok = (not astream) or (acodec == "aac" and "he-aac" not in aprofile)
        is_mp4 = file_path.suffix.lower() == ".mp4"

        if video_ok and audio_ok and is_mp4:
            return file_path

        # Avoid exhausting CPU/RAM on huge multi-minute >1080p 4K films; always transcode <=1080p or <=120s clips
        transcode_video = (not video_ok) and (short_side <= 1080 or duration <= 120.0)

        self._update(
            job,
            status="merging",
            progress=94.0,
            stage_text="Optimizing video for TikTok/mobile playback..." if transcode_video else "Finalizing compatible MP4...",
            speed_text="",
        )

        compat_path = file_path.with_name("media_compat.mp4")
        cmd = [
            ffmpeg_bin,
            "-y",
            "-loglevel", "error",
            "-i", str(file_path),
            "-map", "0:v:0",
            "-map", "0:a:0?",
        ]

        if transcode_video:
            cmd += [
                "-c:v", "libx264",
                "-preset", "superfast",
                "-crf", "23",
                "-pix_fmt", "yuv420p",
                "-profile:v", "high",
                "-level:v", "4.1",
                "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                "-threads", "0",
            ]
        else:
            cmd += ["-c:v", "copy"]

        if astream:
            if audio_ok:
                cmd += ["-c:a", "copy"]
            else:
                cmd += ["-c:a", "aac", "-profile:a", "aac_low", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

        cmd += ["-movflags", "+faststart", str(compat_path)]

        try:
            subprocess.run(cmd, check=True, timeout=300)
            if compat_path.exists() and compat_path.stat().st_size > 0:
                try:
                    file_path.unlink(missing_ok=True)
                except Exception:
                    pass
                return compat_path
        except Exception:
            try:
                compat_path.unlink(missing_ok=True)
            except Exception:
                pass

        return file_path

    @staticmethod
    def _resolve_tool(name: str) -> str | None:
        ffmpeg_env = os.environ.get("FFMPEG_PATH")
        if ffmpeg_env:
            p = Path(ffmpeg_env)
            candidate = p / name if p.is_dir() else p.parent / name
            if candidate.exists():
                return str(candidate)
            if candidate.with_suffix(".exe").exists():
                return str(candidate.with_suffix(".exe"))
        return shutil.which(name)

    @staticmethod
    def _find_output_file(work_dir: Path, expected_ext: str) -> Path | None:
        """Find the final generated media file in the job directory."""
        preferred = work_dir / f"media.{expected_ext}"
        if preferred.exists() and preferred.stat().st_size > 0:
            return preferred

        candidates = [
            p
            for p in work_dir.iterdir()
            if p.is_file()
            and not p.name.endswith((".part", ".ytdl", ".temp"))
            and p.stat().st_size > 0
        ]
        if not candidates:
            return None
        # Return largest file (the merged video/audio)
        candidates.sort(key=lambda p: p.stat().st_size, reverse=True)
        return candidates[0]


download_manager = DownloadManager()
