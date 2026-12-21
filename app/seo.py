"""SEO page definitions, Server-Side Rendered metadata, and Schema.org JSON-LD builders for ClipsVault."""

from __future__ import annotations

import base64
import html
import json
import os
from datetime import date
from typing import Any

SITE_NAME = "ClipsVault"
SITE_URL = os.environ.get("SITE_URL", "https://clipsvault.me").rstrip("/")
OG_IMAGE_URL = f"{SITE_URL}/static/og-image.png"


SEO_PAGES: dict[str, dict[str, Any]] = {
    "/": {
        "slug": "/",
        "platform": "",
        "nav_label": "All-in-One Downloader",
        "priority": "1.0",
        "changefreq": "daily",
        "title": "ClipsVault — Free Social Video Downloader (No Watermark, 4K + Caption)",
        "description": (
            "Download TikTok, Instagram Reels, Facebook, YouTube 4K, and X videos in every quality "
            "with one click — zero watermark, audio guaranteed, and full caption copy."
        ),
        "keywords": (
            "social media video downloader, tiktok downloader no watermark, instagram reels downloader, "
            "facebook video downloader hd, youtube 4k downloader, twitter x video downloader, copy video caption"
        ),
        "hero_line1": "Download Any Social Video",
        "hero_line2": "Every Quality. Zero Watermark.",
        "hero_subtitle": (
            "Just paste a link from TikTok, Instagram, Facebook, YouTube, or X to download clean HD/4K "
            "MP4 video with audio and copy the full caption in one click."
        ),
        "placeholder": "Paste TikTok, Instagram, Facebook, YouTube, or X video link...",
        "howto_title": "How to Download Videos Without Watermark on ClipsVault",
        "howto_steps": [
            (
                "Copy the Video Link",
                "Open TikTok, Instagram, Facebook, YouTube, or X (Twitter), tap Share on any public video or Reel, and copy the link.",
            ),
            (
                "Paste Link & Choose Quality",
                "Paste the URL into ClipsVault and click Get Video. Instantly view every available resolution (4K, 2K, 1080p, 720p, 480p, 360p) plus MP3 audio and the full caption.",
            ),
            (
                "One-Click Download & Copy Caption",
                "Click Download on your preferred quality for a universal H.264 MP4 with audio — and hit Copy Caption or Hashtags in one click.",
            ),
        ],
        "faqs": [
            (
                "Is ClipsVault free to use with no watermark?",
                "Yes. ClipsVault is 100% free and automatically skips watermarked TikTok streams so every video saves clean with original clarity and zero logo overlays.",
            ),
            (
                "Do downloaded 1080p and 4K videos include audio?",
                "Yes. Even when platforms separate high-resolution video and audio tracks, ClipsVault automatically merges them with AAC audio via FFmpeg so every download plays with full sound.",
            ),
            (
                "Will downloaded Instagram Reels and videos upload cleanly to TikTok, WhatsApp, and CapCut?",
                "Yes. ClipsVault automatically ensures downloaded MP4 files use universal H.264 (yuv420p) video and AAC-LC stereo audio so they play and upload cleanly across TikTok, iPhone, Android, WhatsApp, and video editors.",
            ),
            (
                "Can I copy the full post caption and hashtags?",
                "Yes. ClipsVault extracts the full original caption (preserving line breaks and emojis) along with clickable hashtag pills and one-click Copy Caption and Copy Hashtags buttons.",
            ),
            (
                "Does ClipsVault store my download history?",
                "No. ClipsVault is privacy-first — it does not require registration, keeps no user download history, and automatically cleans temporary server files.",
            ),
        ],
    },
    "/tiktok-downloader": {
        "slug": "/tiktok-downloader",
        "platform": "tiktok",
        "nav_label": "TikTok Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "TikTok Video Downloader Without Watermark — HD MP4, MP3 & Caption | ClipsVault",
        "description": (
            "Save TikTok videos without watermark in Full HD 1080p, 720p, or MP3 audio in one click. "
            "Copy the full TikTok caption and hashtags instantly on mobile or PC."
        ),
        "keywords": (
            "tiktok video downloader without watermark, download tiktok no watermark hd, "
            "save tiktok video mp4, tiktok mp3 audio downloader, copy tiktok caption and hashtags"
        ),
        "hero_line1": "TikTok Video Downloader",
        "hero_line2": "No Watermark. Full HD & Caption.",
        "hero_subtitle": (
            "Paste any TikTok video link (tiktok.com, vm.tiktok.com, vt.tiktok.com) to download clean "
            "watermark-free HD MP4 or MP3 audio and copy the full TikTok caption in one click."
        ),
        "placeholder": "Paste TikTok video link (https://www.tiktok.com/...)",
        "howto_title": "How to Download TikTok Videos Without Watermark",
        "howto_steps": [
            (
                "Copy the TikTok Link",
                "Open the TikTok app or website, tap the Share arrow on the video you want, and choose Copy Link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste your TikTok URL into the input bar above and click Get Video to fetch all watermark-free qualities.",
            ),
            (
                "Save HD MP4 & Copy Caption",
                "Click Download on 1080p, 720p, or MP3 audio — and click Copy Caption or # Hashtags to grab the exact original text.",
            ),
        ],
        "faqs": [
            (
                "How does ClipsVault remove the TikTok watermark?",
                "ClipsVault fetches TikTok's clean original playback stream and filters out watermarked download streams automatically, preserving crisp original video quality without cropping or blurring.",
            ),
            (
                "Does this work on iPhone, Android, and PC?",
                "Yes. ClipsVault runs directly in Safari, Chrome, Edge, and mobile browsers with zero app installation required, outputting universal H.264 MP4 files.",
            ),
            (
                "Can I extract only the TikTok sound as MP3?",
                "Yes. Every TikTok link includes a one-click Audio Only (MP3 192 kbps) button right below the video qualities.",
            ),
        ],
    },
    "/instagram-downloader": {
        "slug": "/instagram-downloader",
        "platform": "instagram",
        "nav_label": "Instagram Reels Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "Instagram Reels & Video Downloader HD — With Audio & Caption Copy | ClipsVault",
        "description": (
            "Download Instagram Reels and public videos in 1080p Full HD MP4 with audio — fully "
            "H.264 compatible for TikTok, CapCut & WhatsApp — plus one-click full caption copy."
        ),
        "keywords": (
            "instagram reels downloader, download instagram video 1080p, ig reel saver with audio, "
            "copy instagram caption, instagram to mp4 h264"
        ),
        "hero_line1": "Instagram Reels Downloader",
        "hero_line2": "1080p HD. Audio & Full Caption.",
        "hero_subtitle": (
            "Paste any public Instagram Reel or post link to save universal H.264 1080p/720p MP4 video "
            "with audio and copy the complete Instagram caption and hashtags in one click."
        ),
        "placeholder": "Paste Instagram Reel or Post link (https://www.instagram.com/reel/...)",
        "howto_title": "How to Download Instagram Reels in 1080p with Audio",
        "howto_steps": [
            (
                "Copy the Reel Link",
                "On Instagram, open any public Reel or video post, tap the Share / three-dots menu, and tap Copy Link.",
            ),
            (
                "Analyze All Qualities",
                "Paste the Instagram link above and click Get Video to load 1080p Full HD, 720p HD, 540p, MP3 audio, and the full caption.",
            ),
            (
                "Download Compatible MP4",
                "Click Download — ClipsVault automatically converts VP9 Reels into universal H.264 + AAC MP4 so they upload smoothly to TikTok, WhatsApp, and CapCut.",
            ),
        ],
        "faqs": [
            (
                "Why do my downloaded Instagram Reels work smoothly on TikTok and iPhone?",
                "Instagram often delivers 1080p Reels in VP9 codec, which causes decode errors on TikTok and mobile apps. ClipsVault automatically outputs universal H.264 (yuv420p) + AAC-LC MP4.",
            ),
            (
                "Can I copy the full Instagram caption and hashtags?",
                "Yes. Every emoji, line break, and hashtag from the original Reel caption is extracted with one-click Copy Caption and Copy Hashtags buttons.",
            ),
            (
                "Can I download Instagram Reels audio as MP3?",
                "Yes. Click the Download MP3 button under Audio Only to save just the Reel soundtrack.",
            ),
        ],
    },
    "/facebook-downloader": {
        "slug": "/facebook-downloader",
        "platform": "facebook",
        "nav_label": "Facebook Video Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "Facebook Video & Reels Downloader HD — Free MP4, MP3 & Caption | ClipsVault",
        "description": (
            "Download Facebook videos, Reels, Watch clips, and fb.watch links in 1080p/720p HD MP4 "
            "with audio and full caption copy — fast, free, no login required."
        ),
        "keywords": (
            "facebook video downloader hd, download facebook reels, fb watch downloader, "
            "facebook video to mp4 1080p, save facebook video with audio"
        ),
        "hero_line1": "Facebook Video Downloader",
        "hero_line2": "Reels & Watch in Full HD MP4.",
        "hero_subtitle": (
            "Paste any public Facebook video, Reel, Watch, or fb.watch link to save HD MP4 with audio "
            "and copy the full post caption in one click."
        ),
        "placeholder": "Paste Facebook Video, Reel, or fb.watch link...",
        "howto_title": "How to Download Facebook Videos & Reels in HD",
        "howto_steps": [
            (
                "Copy the Facebook Video Link",
                "Tap Share on any public Facebook Reel, Watch clip, or page video and choose Copy Link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the Facebook URL (facebook.com or fb.watch) into the search bar and hit Get Video.",
            ),
            (
                "Save HD MP4 or MP3",
                "Pick your preferred resolution (1080p, 720p, SD, or MP3 audio) for an instant one-click download.",
            ),
        ],
        "faqs": [
            (
                "Does ClipsVault support Facebook Reels and fb.watch links?",
                "Yes. ClipsVault works with facebook.com/reel/, facebook.com/watch/, facebook.com/share/r/, facebook.com/share/v/, and fb.watch public links.",
            ),
            (
                "Are Facebook HD downloads merged with sound?",
                "Yes. When Facebook serves separate 1080p HD video and audio streams, ClipsVault merges them automatically via FFmpeg into a ready-to-play MP4 with audio.",
            ),
            (
                "Do I need to install software or log in?",
                "No. Public Facebook videos download directly from your browser on Android, iPhone, Windows, or Mac with no login needed.",
            ),
        ],
    },
    "/youtube-downloader": {
        "slug": "/youtube-downloader",
        "platform": "youtube",
        "nav_label": "YouTube 4K Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "YouTube Video & Shorts Downloader 4K, 1080p60 MP4 & MP3 | ClipsVault",
        "description": (
            "Download YouTube videos and Shorts in 4K 2160p, 2K 1440p, 1080p60 Full HD, 720p, or MP3 "
            "audio with automatic FFmpeg audio merge and full description copy."
        ),
        "keywords": (
            "youtube video downloader 4k, download youtube 1080p mp4 with audio, youtube shorts downloader, "
            "youtube to mp3 converter, copy youtube description"
        ),
        "hero_line1": "YouTube Video Downloader",
        "hero_line2": "Up to 4K 60fps. Audio Merged.",
        "hero_subtitle": (
            "Paste any YouTube video or Shorts link (youtube.com or youtu.be) to download 4K, 2K, "
            "1080p60, 720p MP4 with merged AAC audio, MP3 audio, and full video description."
        ),
        "placeholder": "Paste YouTube video or Shorts link (https://www.youtube.com/watch?v=...)",
        "howto_title": "How to Download YouTube Videos & Shorts in 1080p / 4K",
        "howto_steps": [
            (
                "Copy the YouTube URL",
                "Copy the link of any YouTube video or YouTube Short from the address bar or Share button.",
            ),
            (
                "Select Your Exact Resolution",
                "Paste the URL above and click Get Video to see every available format from 4K (2160p60) down to 360p plus MP3 audio.",
            ),
            (
                "One-Click Merged MP4 Download",
                "Click Download — ClipsVault automatically pairs high-resolution video with high-bitrate AAC audio via FFmpeg and delivers a clean MP4.",
            ),
        ],
        "faqs": [
            (
                "Why do 1080p and 4K YouTube downloads on ClipsVault always have sound?",
                "YouTube streams 1080p, 1440p, and 4K video separately from audio. ClipsVault downloads both streams and merges them into one MP4 with AAC audio automatically.",
            ),
            (
                "Can I download YouTube Shorts in 1080p vertical HD?",
                "Yes. Vertical YouTube Shorts (1080×1920) are cleanly detected as 1080p HD and saved without cropping or quality loss.",
            ),
            (
                "Can I convert YouTube videos to MP3?",
                "Yes. Use the dedicated Download MP3 (192 kbps HQ) option below the video quality list.",
            ),
        ],
    },
    "/twitter-downloader": {
        "slug": "/twitter-downloader",
        "platform": "x",
        "nav_label": "X / Twitter Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "X (Twitter) Video Downloader HD — Save MP4, GIF & Tweet Text | ClipsVault",
        "description": (
            "Download X (Twitter) videos and GIFs in 1080p/720p HD MP4 with audio in one click, "
            "and copy the full tweet text and hashtags effortlessly."
        ),
        "keywords": (
            "twitter video downloader, x video downloader hd, download x.com video mp4, "
            "save twitter gif to mp4, copy tweet caption"
        ),
        "hero_line1": "X / Twitter Video Downloader",
        "hero_line2": "HD MP4 & Full Tweet Text.",
        "hero_subtitle": (
            "Paste any X (x.com) or Twitter (twitter.com) post link to save crisp 1080p/720p MP4 video "
            "with audio and copy the full tweet text and hashtags in one click."
        ),
        "placeholder": "Paste X or Twitter post link (https://x.com/.../status/...)",
        "howto_title": "How to Download Videos from X (Twitter)",
        "howto_steps": [
            (
                "Copy the X / Tweet Link",
                "Tap the Share icon under any public X (Twitter) video post and select Copy link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the x.com or twitter.com URL above and press Get Video.",
            ),
            (
                "Download HD MP4 & Copy Tweet",
                "Pick 1080p, 720p, or MP3 audio for an instant download, or copy the full tweet caption in one click.",
            ),
        ],
        "faqs": [
            (
                "Does ClipsVault work with both x.com and twitter.com links?",
                "Yes. Both x.com and twitter.com status links are supported automatically.",
            ),
            (
                "Can I choose the highest HD video resolution on X?",
                "Yes. ClipsVault lists every MP4 resolution X provides (such as 1080p, 720p, 480p, and 360p) sorted from highest quality first.",
            ),
            (
                "Does it save X / Twitter GIFs too?",
                "Yes. Animated GIF posts on X are converted and saved as clean, shareable MP4 videos.",
            ),
        ],
    },
    "/youtube-to-mp3": {
        "slug": "/youtube-to-mp3",
        "platform": "youtube",
        "nav_label": "YouTube to MP3",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "YouTube to MP3 Converter Free — Fast 192kbps HQ Audio | ClipsVault",
        "description": (
            "Convert any YouTube video or YouTube Shorts link to crisp 192kbps MP3 audio in seconds. "
            "100% free, no registration, works on Android, iPhone, Windows, and Mac."
        ),
        "keywords": (
            "youtube to mp3, youtube to mp3 converter free, convert youtube video to mp3, "
            "youtube shorts to mp3, download youtube audio 192kbps, yt mp3 downloader"
        ),
        "hero_line1": "YouTube to MP3 Converter",
        "hero_line2": "Crisp 192kbps Audio. Instant Save.",
        "hero_subtitle": (
            "Paste any YouTube video or Shorts URL to extract clean, high-bitrate 192kbps MP3 audio "
            "and copy the video title and full description in one click."
        ),
        "placeholder": "Paste YouTube link to convert to MP3 (https://www.youtube.com/watch?v=...)",
        "howto_title": "How to Convert YouTube Videos to MP3 Free",
        "howto_steps": [
            (
                "Copy the YouTube URL",
                "Open any YouTube video or YouTube Short, click Share, and copy the link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the YouTube URL above and tap Get Video to load instant MP3 and HD video options.",
            ),
            (
                "Download 192kbps MP3",
                "Scroll to Audio Only and click Download MP3 to save clean, universal audio straight to your device.",
            ),
        ],
        "faqs": [
            (
                "What audio bitrate does ClipsVault use for YouTube to MP3?",
                "ClipsVault converts the highest-quality YouTube audio stream via FFmpeg into clean 192kbps stereo MP3 compatible with every phone, car stereo, and music player.",
            ),
            (
                "Can I convert YouTube Shorts to MP3 audio?",
                "Yes. Paste any youtube.com/shorts/ link to extract its audio track as an MP3 file in seconds.",
            ),
            (
                "Is there any download limit or signup required?",
                "No. ClipsVault is completely free with unlimited conversions, zero account signup, and zero stored history.",
            ),
        ],
    },
    "/youtube-shorts-downloader": {
        "slug": "/youtube-shorts-downloader",
        "platform": "youtube",
        "nav_label": "YouTube Shorts Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "YouTube Shorts Downloader 1080p HD & MP3 — Free Online | ClipsVault",
        "description": (
            "Download YouTube Shorts in crisp 1080p vertical HD MP4 with sound or MP3 audio in one click. "
            "No watermark, no login, works directly on mobile and desktop."
        ),
        "keywords": (
            "youtube shorts downloader, download youtube shorts 1080p, save yt shorts video hd, "
            "youtube shorts downloader with audio, youtube shorts to mp4"
        ),
        "hero_line1": "YouTube Shorts Downloader",
        "hero_line2": "1080p Vertical HD. Sound Included.",
        "hero_subtitle": (
            "Save vertical YouTube Shorts in crisp 1080p Full HD MP4 with merged AAC audio, "
            "extract MP3 sound, and copy the full Shorts title and hashtags."
        ),
        "placeholder": "Paste YouTube Shorts link (https://www.youtube.com/shorts/...)",
        "howto_title": "How to Download YouTube Shorts in 1080p HD",
        "howto_steps": [
            (
                "Copy the Shorts Link",
                "Tap Share on any YouTube Short and select Copy link.",
            ),
            (
                "Paste & Analyze",
                "Paste the Shorts URL above and hit Get Video to see 1080p HD, 720p, and MP3 options.",
            ),
            (
                "Save Clean Vertical MP4",
                "Click Download for a crystal-clear 1080×1920 MP4 video with full audio — ready for gallery or editing.",
            ),
        ],
        "faqs": [
            (
                "Does ClipsVault keep YouTube Shorts in original 1080p vertical quality?",
                "Yes. Vertical Shorts (1080×1920) are preserved at full resolution with zero cropping and merged AAC audio.",
            ),
            (
                "Can I save YouTube Shorts on Android and iPhone?",
                "Yes. Works right inside Chrome or Safari with zero install, or via the ClipsVault Android app.",
            ),
            (
                "Can I extract just the music from a YouTube Short?",
                "Yes. Select the Audio Only MP3 button to save the Short's sound track as a 192kbps MP3.",
            ),
        ],
    },
    "/youtube-4k-downloader": {
        "slug": "/youtube-4k-downloader",
        "platform": "youtube",
        "nav_label": "YouTube 4K / 1080p60 Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "YouTube 4K & 1080p60 Video Downloader — Audio Merged MP4 | ClipsVault",
        "description": (
            "Download YouTube videos in 4K 2160p, 2K 1440p, and 1080p60 60fps MP4 with automatic FFmpeg audio merge. "
            "Free online YouTube 4K & 60fps video saver."
        ),
        "keywords": (
            "youtube downloader 1080p60, youtube 4k video downloader, youtube downloader 60fps, "
            "download youtube 2160p mp4 with audio, youtube 2k 1440p downloader"
        ),
        "hero_line1": "YouTube 4K & 1080p60 Downloader",
        "hero_line2": "2160p Ultra HD & 60fps. Full Audio.",
        "hero_subtitle": (
            "Download crisp 4K 2160p, 2K 1440p, and smooth 1080p60 60fps YouTube MP4 videos "
            "with automatic FFmpeg AAC audio merging — free and unlimited."
        ),
        "placeholder": "Paste 4K or 60fps YouTube link (https://www.youtube.com/watch?v=...)",
        "howto_title": "How to Download 4K & 1080p60 YouTube Videos with Audio",
        "howto_steps": [
            (
                "Copy Any 4K / 60fps Video URL",
                "Copy the link of any high-definition YouTube video from your browser or the YouTube app.",
            ),
            (
                "Pick 4K 2160p or 1080p60",
                "Paste the URL above and click Get Video — ClipsVault lists every Ultra HD and 60fps resolution available.",
            ),
            (
                "Download Merged MP4",
                "ClipsVault merges the high-bitrate video and AAC audio streams automatically via FFmpeg into one playable MP4.",
            ),
        ],
        "faqs": [
            (
                "Does 1080p60 and 4K download include sound?",
                "Yes. YouTube separates high-resolution streams from audio, and ClipsVault automatically merges both tracks using FFmpeg before delivering your MP4.",
            ),
            (
                "Why don't all videos show a 4K option?",
                "4K (2160p) and 60fps options appear automatically whenever the original YouTube creator uploaded the video in 4K or 60fps.",
            ),
            (
                "Is ClipsVault free for 4K downloads?",
                "Yes. 4K, 2K, 1080p60, and MP3 downloads are all 100% free with no login required.",
            ),
        ],
    },
    "/instagram-reels-downloader": {
        "slug": "/instagram-reels-downloader",
        "platform": "instagram",
        "nav_label": "Instagram Reels Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "Instagram Reels Downloader 1080p HD — No Watermark H.264 MP4 | ClipsVault",
        "description": (
            "Download Instagram Reels in crisp 1080p Full HD universal H.264 MP4 with sound and copy the full caption & hashtags. "
            "Plays cleanly on iPhone, Android, TikTok, and CapCut."
        ),
        "keywords": (
            "instagram reels downloader, download instagram reels 1080p, ig reels saver hd, "
            "save instagram reels with audio, instagram reel downloader no watermark"
        ),
        "hero_line1": "Instagram Reels Downloader",
        "hero_line2": "1080p Universal MP4. Full Caption.",
        "hero_subtitle": (
            "Save public Instagram Reels in sharp 1080p H.264 MP4 with stereo AAC audio — "
            "guaranteed compatible with Android, iPhone, WhatsApp, CapCut, and TikTok."
        ),
        "placeholder": "Paste Instagram Reel URL (https://www.instagram.com/reel/...)",
        "howto_title": "How to Download Instagram Reels in 1080p HD",
        "howto_steps": [
            (
                "Copy the Instagram Reel Link",
                "Open any public Instagram Reel, tap the Share icon, and choose Copy link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the Reel URL above and click Get Video to fetch HD MP4, MP3 audio, and the full caption.",
            ),
            (
                "Save HD Reel & Copy Hashtags",
                "Download a universal H.264 MP4 with full sound and copy the original Reel caption in one click.",
            ),
        ],
        "faqs": [
            (
                "Why do Reels saved from ClipsVault never have black-screen or audio bugs?",
                "ClipsVault automatically converts incompatible VP9/DASH Reel streams into universal H.264 (yuv420p) + AAC-LC MP4 so they play smoothly on every phone and editor.",
            ),
            (
                "Can I copy the Reel's original caption and hashtags?",
                "Yes. Every Instagram Reel analysis extracts the complete caption and hashtags with one-click copy buttons.",
            ),
            (
                "Do I need to log into my Instagram account?",
                "No. ClipsVault downloads public Instagram Reels without asking for your Instagram login or password.",
            ),
        ],
    },
    "/instagram-audio-downloader": {
        "slug": "/instagram-audio-downloader",
        "platform": "instagram",
        "nav_label": "Instagram Audio / MP3",
        "priority": "0.8",
        "changefreq": "weekly",
        "title": "Instagram Reels Audio & MP3 Downloader Free — Save IG Sound | ClipsVault",
        "description": (
            "Extract and download audio from any public Instagram Reel or video as a high-quality 192kbps MP3 file in one click. "
            "Free online Instagram audio saver."
        ),
        "keywords": (
            "instagram audio downloader, download instagram reels audio mp3, save ig reel sound, "
            "instagram to mp3 converter free, extract audio from instagram reel"
        ),
        "hero_line1": "Instagram Audio Downloader",
        "hero_line2": "Save Reels Sound as MP3.",
        "hero_subtitle": (
            "Paste any public Instagram Reel or video URL to extract clean 192kbps MP3 audio "
            "instantly — no app login or account required."
        ),
        "placeholder": "Paste Instagram Reel link to extract MP3 audio...",
        "howto_title": "How to Download Audio from Instagram Reels",
        "howto_steps": [
            (
                "Copy the Reel Link",
                "Tap Share -> Copy link on any public Instagram Reel with the audio or music you want.",
            ),
            (
                "Analyze on ClipsVault",
                "Paste the link above and press Get Video to extract the clean audio track.",
            ),
            (
                "Download MP3 Audio",
                "Click Download MP3 under Audio Only to save a crisp 192kbps MP3 straight to your phone or PC.",
            ),
        ],
        "faqs": [
            (
                "What format is Instagram Reel audio saved in?",
                "ClipsVault converts the original Reel sound into a clean 192kbps MP3 file playable on every device and editor.",
            ),
            (
                "Does this work on iPhone and Android?",
                "Yes. It runs directly in Safari and Chrome on iOS and Android, plus inside the free ClipsVault Android app.",
            ),
            (
                "Can I also save the full HD video from the same link?",
                "Yes. Both 1080p HD MP4 video and MP3 audio options appear together after pasting the link.",
            ),
        ],
    },
    "/instagram-caption-downloader": {
        "slug": "/instagram-caption-downloader",
        "platform": "instagram",
        "nav_label": "Instagram Caption Copier",
        "priority": "0.8",
        "changefreq": "weekly",
        "title": "Instagram Caption & Hashtag Copier — Copy Full Reels Caption | ClipsVault",
        "description": (
            "Copy full Instagram Reels and video captions, emojis, line breaks, and hashtags in one click — "
            "plus download the HD MP4 video free."
        ),
        "keywords": (
            "instagram caption copier, copy instagram reel caption, extract instagram hashtags, "
            "instagram caption downloader online, copy ig post text"
        ),
        "hero_line1": "Instagram Caption & Hashtag Copier",
        "hero_line2": "Copy Full Text & Hashtags in 1 Click.",
        "hero_subtitle": (
            "Extract the complete Instagram Reel caption with preserved line breaks, emojis, "
            "and clickable hashtags — plus save the 1080p video in one place."
        ),
        "placeholder": "Paste Instagram Reel or post link to copy caption & hashtags...",
        "howto_title": "How to Copy Instagram Captions & Hashtags",
        "howto_steps": [
            (
                "Copy the Instagram Link",
                "Open any public Instagram Reel or video post, tap Share, and select Copy link.",
            ),
            (
                "Extract Full Caption",
                "Paste the URL into ClipsVault and click Get Video to view the complete formatted caption and extracted hashtags.",
            ),
            (
                "One-Click Copy",
                "Tap Copy Caption to copy the full text, or Copy Hashtags to grab only the hashtags cleanly.",
            ),
        ],
        "faqs": [
            (
                "Does ClipsVault keep original emojis and line breaks?",
                "Yes. The caption extractor preserves exact formatting, paragraph line breaks, emojis, and hashtags.",
            ),
            (
                "Can I copy only the hashtags without the rest of the caption?",
                "Yes. ClipsVault automatically detects every hashtag and gives you a dedicated Copy Hashtags button.",
            ),
            (
                "Is an Instagram login required to copy captions?",
                "No. Any public Instagram Reel or video post caption can be copied completely free without logging in.",
            ),
        ],
    },
    "/tiktok-mp3-downloader": {
        "slug": "/tiktok-mp3-downloader",
        "platform": "tiktok",
        "nav_label": "TikTok to MP3",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "TikTok to MP3 Downloader Free — Save TikTok Sounds & Music | ClipsVault",
        "description": (
            "Download TikTok sounds, trending music, and audio tracks as crisp 192kbps MP3 files in one click. "
            "Fast, free TikTok MP3 converter on mobile and desktop."
        ),
        "keywords": (
            "tiktok to mp3, tiktok mp3 downloader, download tiktok sound mp3, "
            "tiktok audio downloader free, convert tiktok video to mp3"
        ),
        "hero_line1": "TikTok to MP3 Downloader",
        "hero_line2": "Save Any TikTok Sound in 1 Click.",
        "hero_subtitle": (
            "Paste any TikTok video URL to download the original sound or music track as crisp "
            "192kbps MP3 audio — free, instant, and zero watermark."
        ),
        "placeholder": "Paste TikTok link to download MP3 sound (https://www.tiktok.com/...)",
        "howto_title": "How to Download TikTok Sounds as MP3",
        "howto_steps": [
            (
                "Copy the TikTok Link",
                "Tap Share on any TikTok video with the sound or song you want and hit Copy link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the TikTok URL above and press Get Video.",
            ),
            (
                "Save 192kbps MP3",
                "Tap Download MP3 under Audio Only to save the sound file directly to your phone or PC.",
            ),
        ],
        "faqs": [
            (
                "Does ClipsVault work with short vm.tiktok.com and vt.tiktok.com links?",
                "Yes. Full tiktok.com links as well as short mobile vm.tiktok.com and vt.tiktok.com links work automatically.",
            ),
            (
                "Can I use downloaded TikTok MP3 files as ringtones or in video editors?",
                "Yes. Standard 192kbps MP3 files work seamlessly in CapCut, VN, Premiere, Android, and iPhone.",
            ),
            (
                "Is TikTok to MP3 conversion free and unlimited?",
                "Yes. Convert as many public TikTok sounds as you want for free with zero login.",
            ),
        ],
    },
    "/tiktok-caption-downloader": {
        "slug": "/tiktok-caption-downloader",
        "platform": "tiktok",
        "nav_label": "TikTok Caption Copier",
        "priority": "0.8",
        "changefreq": "weekly",
        "title": "TikTok Caption & Hashtag Copier + No Watermark Saver | ClipsVault",
        "description": (
            "Copy any TikTok video's full caption, emojis, and hashtags in one click — and download the clean "
            "HD video without watermark free."
        ),
        "keywords": (
            "tiktok caption copier, copy tiktok caption and hashtags, tiktok hashtag extractor, "
            "download tiktok caption text, save tiktok without watermark"
        ),
        "hero_line1": "TikTok Caption & Hashtag Copier",
        "hero_line2": "Copy Caption + Save No-Watermark HD.",
        "hero_subtitle": (
            "Grab the full TikTok description, trending hashtags, and clean watermark-free HD MP4 "
            "from any public TikTok link in one click."
        ),
        "placeholder": "Paste TikTok link to copy caption, hashtags & video...",
        "howto_title": "How to Copy TikTok Captions & Hashtags",
        "howto_steps": [
            (
                "Copy the TikTok Link",
                "Open the TikTok video, tap Share, and select Copy link.",
            ),
            (
                "Analyze on ClipsVault",
                "Paste the link above and click Get Video — ClipsVault displays the complete caption and clickable hashtags.",
            ),
            (
                "Copy Caption or Hashtags",
                "Click Copy Caption for the entire description or Copy Hashtags to grab all #tags immediately.",
            ),
        ],
        "faqs": [
            (
                "Can I copy hashtags separately from the TikTok caption?",
                "Yes. ClipsVault separates all hashtags into pills and provides dedicated Copy Caption and Copy Hashtags buttons.",
            ),
            (
                "Does it also let me download the TikTok without watermark?",
                "Yes. Clean watermark-free HD MP4 and MP3 download buttons appear right beside the caption.",
            ),
            (
                "Is any TikTok login required?",
                "No. Just paste any public TikTok link — zero account or history stored.",
            ),
        ],
    },
    "/facebook-reels-downloader": {
        "slug": "/facebook-reels-downloader",
        "platform": "facebook",
        "nav_label": "Facebook Reels Downloader",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "Facebook Reels Downloader 1080p HD — Free No Watermark MP4 | ClipsVault",
        "description": (
            "Download Facebook Reels in Full HD 1080p or 720p MP4 with audio — completely free, no watermark, "
            "plus one-click caption & hashtag copy."
        ),
        "keywords": (
            "facebook reels video download without watermark free, facebook reels downloader 1080p, "
            "facebook reel to mp4, save fb reels hd with audio, facebook video hashtag download"
        ),
        "hero_line1": "Facebook Reels Downloader",
        "hero_line2": "1080p HD. No Watermark. Free.",
        "hero_subtitle": (
            "Paste any Facebook Reel link (facebook.com/reel/, share/r/, or fb.watch) to save "
            "clean 1080p HD MP4 with audio and copy the Reel caption and hashtags."
        ),
        "placeholder": "Paste Facebook Reel link (https://www.facebook.com/reel/...)",
        "howto_title": "How to Download Facebook Reels Without Watermark",
        "howto_steps": [
            (
                "Copy the Facebook Reel URL",
                "Tap Share on any public Facebook Reel and click Copy link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the link into the bar above and click Get Video.",
            ),
            (
                "Save 1080p HD MP4 & Copy Hashtags",
                "Choose 1080p HD, 720p, or MP3 audio for an instant clean download — plus copy the full Reel caption and hashtags.",
            ),
        ],
        "faqs": [
            (
                "Do Facebook Reels downloaded with ClipsVault have any watermark?",
                "No. ClipsVault saves clean original Facebook Reels MP4 files with zero watermarks and full audio.",
            ),
            (
                "Does ClipsVault support facebook.com/share/r/ mobile links?",
                "Yes. All Facebook mobile share links (share/r/, share/v/, fb.watch, and /reel/) work seamlessly.",
            ),
            (
                "Can I also copy Facebook Reel captions and hashtags?",
                "Yes. The full post caption and hashtags are extracted automatically with one-click copy buttons.",
            ),
        ],
    },
    "/facebook-to-mp3": {
        "slug": "/facebook-to-mp3",
        "platform": "facebook",
        "nav_label": "Facebook to MP3",
        "priority": "0.8",
        "changefreq": "weekly",
        "title": "Facebook Video & Reels to MP3 Converter Free — 192kbps Audio | ClipsVault",
        "description": (
            "Convert any public Facebook video or Reel into a high-quality 192kbps MP3 audio file free online. "
            "Works on Android, iPhone, Windows, and Mac."
        ),
        "keywords": (
            "facebook to mp3, facebook video to mp3 converter, download facebook reel audio, "
            "fb to mp3 free online, extract audio from facebook video"
        ),
        "hero_line1": "Facebook to MP3 Converter",
        "hero_line2": "Extract Clean 192kbps Audio Free.",
        "hero_subtitle": (
            "Convert public Facebook Watch videos and Facebook Reels into clean 192kbps MP3 audio "
            "directly in your browser — fast, free, and zero signup."
        ),
        "placeholder": "Paste Facebook video or Reel link to convert to MP3...",
        "howto_title": "How to Convert Facebook Videos to MP3",
        "howto_steps": [
            (
                "Copy the Facebook Video Link",
                "Tap Share on any public Facebook video or Reel and click Copy link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the URL above and click Get Video to extract available audio and HD video formats.",
            ),
            (
                "Download MP3 Audio",
                "Click Download MP3 under Audio Only for an instant 192kbps stereo MP3 download.",
            ),
        ],
        "faqs": [
            (
                "Can I extract audio from Facebook Reels as well as long Facebook Watch videos?",
                "Yes. Both short Facebook Reels and full Facebook Watch videos convert cleanly to MP3.",
            ),
            (
                "Do I need to install software to convert Facebook videos to MP3?",
                "No. Conversion runs online in any browser, or offline inside the free ClipsVault Android app.",
            ),
            (
                "Is my download history saved?",
                "No. ClipsVault stores zero links or user download history.",
            ),
        ],
    },
    "/twitter-gif-downloader": {
        "slug": "/twitter-gif-downloader",
        "platform": "x",
        "nav_label": "X / Twitter 1080p & GIF",
        "priority": "0.9",
        "changefreq": "weekly",
        "title": "X (Twitter) 1080p Video & GIF Downloader Free — Save HD MP4 | ClipsVault",
        "description": (
            "Download X (Twitter) videos in 1080p Full HD and save Twitter GIFs as crisp MP4 files in one click. "
            "Includes full tweet text and hashtag copy."
        ),
        "keywords": (
            "twitter video downloader 1080p, twitter gif downloader, download x video hd, "
            "save twitter gif as mp4, x.com 1080p video saver"
        ),
        "hero_line1": "X / Twitter 1080p & GIF Downloader",
        "hero_line2": "Full HD Video, GIFs & Tweet Text.",
        "hero_subtitle": (
            "Save X (Twitter) 1080p HD videos and animated GIFs as clean MP4 files with sound, "
            "and copy the full tweet text and hashtags in one tap."
        ),
        "placeholder": "Paste X / Twitter video or GIF post link (https://x.com/.../status/...)",
        "howto_title": "How to Save 1080p Videos & GIFs from X (Twitter)",
        "howto_steps": [
            (
                "Copy the Tweet Link",
                "Tap Share on any public X / Twitter video or GIF post and select Copy link.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the x.com or twitter.com status link above and press Get Video.",
            ),
            (
                "Download 1080p HD MP4 or GIF",
                "Pick 1080p Full HD, 720p, or MP3 audio to save immediately — and copy the tweet text in one click.",
            ),
        ],
        "faqs": [
            (
                "Can I download Twitter / X videos in true 1080p HD?",
                "Yes. ClipsVault fetches every bitrate X publishes and lists 1080p Full HD at the top whenever available.",
            ),
            (
                "How are Twitter GIFs saved?",
                "X hosts GIFs as looping MP4 videos, so ClipsVault saves them as crisp, universally shareable MP4 files ready for WhatsApp and gallery playback.",
            ),
            (
                "Does it work with both x.com and twitter.com URLs?",
                "Yes. Both domains work identically with no account or login required.",
            ),
        ],
    },
    "/video-caption-downloader": {
        "slug": "/video-caption-downloader",
        "platform": "",
        "nav_label": "Caption & Hashtag Copier",
        "priority": "0.8",
        "changefreq": "weekly",
        "title": "Social Video Caption & Hashtag Copier — TikTok, IG, YT, FB, X | ClipsVault",
        "description": (
            "Extract and copy full video captions, descriptions, emojis, and hashtags from TikTok, Instagram Reels, "
            "YouTube, Facebook, and X in one click — 100% free."
        ),
        "keywords": (
            "video caption downloader, copy social media caption, extract hashtags from video link, "
            "tiktok instagram youtube caption copier, facebook video hashtag download"
        ),
        "hero_line1": "Video Caption & Hashtag Copier",
        "hero_line2": "Copy Full Text & Tags From Any Link.",
        "hero_subtitle": (
            "Paste any public TikTok, Instagram Reel, Facebook, YouTube, or X link to copy the full "
            "formatted caption and hashtags in one click — plus save the HD video."
        ),
        "placeholder": "Paste any TikTok, Instagram, Facebook, YouTube, or X link...",
        "howto_title": "How to Extract & Copy Captions From Any Social Video",
        "howto_steps": [
            (
                "Copy the Post Link",
                "Copy the link of any public video or Reel on TikTok, Instagram, Facebook, YouTube, or X.",
            ),
            (
                "Paste into ClipsVault",
                "Paste the URL into the input bar and click Get Video to extract metadata, caption, and hashtags.",
            ),
            (
                "One-Click Copy",
                "Use Copy Caption to copy the full post text with line breaks, or Copy Hashtags to copy all tags cleanly.",
            ),
        ],
        "faqs": [
            (
                "Which platforms support caption and hashtag copying?",
                "ClipsVault extracts full captions, descriptions, and hashtags from TikTok, Instagram Reels, Facebook, YouTube, and X (Twitter).",
            ),
            (
                "Are emojis and line breaks preserved?",
                "Yes. Captions preserve original line breaks, emojis, and punctuation so they paste cleanly anywhere.",
            ),
            (
                "Is the caption copier free to use?",
                "Yes. Unlimited caption extraction and video downloads are 100% free with zero registration.",
            ),
        ],
    },
}


def build_json_ld(page: dict[str, Any]) -> str:
    """Build valid Schema.org JSON-LD graph (WebApplication, HowTo, FAQPage, BreadcrumbList)."""
    canonical = f"{SITE_URL}{'' if page['slug'] == '/' else page['slug']}"

    graph: list[dict[str, Any]] = [
        {
            "@type": "WebApplication",
            "@id": f"{SITE_URL}/#webapp",
            "name": SITE_NAME,
            "url": canonical,
            "description": page["description"],
            "applicationCategory": "MultimediaApplication",
            "operatingSystem": "Web, iOS, Android, Windows, macOS",
            "browserRequirements": "Requires JavaScript",
            "offers": {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "USD",
            },
            "featureList": [
                "TikTok video downloader without watermark",
                "Instagram Reels 1080p H.264 MP4 downloader",
                "Facebook Watch and Reels HD downloader",
                "YouTube 4K and 1080p60 downloader with automatic FFmpeg audio merge",
                "X (Twitter) HD video and GIF downloader",
                "Audio-only MP3 extraction",
                "Full post caption and hashtag one-click copy",
            ],
        },
        {
            "@type": "HowTo",
            "name": page["howto_title"],
            "description": page["description"],
            "step": [
                {
                    "@type": "HowToStep",
                    "position": idx,
                    "name": step_title,
                    "text": step_text,
                }
                for idx, (step_title, step_text) in enumerate(page["howto_steps"], start=1)
            ],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": a,
                    },
                }
                for q, a in page["faqs"]
            ],
        },
    ]

    if page["slug"] != "/":
        graph.append(
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": "Home",
                        "item": f"{SITE_URL}/",
                    },
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": page["nav_label"],
                        "item": canonical,
                    },
                ],
            }
        )

    payload = {"@context": "https://schema.org", "@graph": graph}
    # Escape closing script tags defensively
    return json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")


def render_howto_html(page: dict[str, Any]) -> str:
    items: list[str] = []
    for idx, (step_title, step_text) in enumerate(page["howto_steps"], start=1):
        items.append(
            f'<div class="step-card">'
            f'<span class="step-num">{idx}</span>'
            f'<h3>{html.escape(step_title)}</h3>'
            f'<p>{html.escape(step_text)}</p>'
            f'</div>'
        )
    return "\n".join(items)


def render_faq_html(page: dict[str, Any]) -> str:
    items: list[str] = []
    for idx, (q, a) in enumerate(page["faqs"]):
        open_attr = " open" if idx == 0 else ""
        items.append(
            f'<details class="faq-item"{open_attr}>'
            f'<summary>{html.escape(q)}</summary>'
            f'<p>{html.escape(a)}</p>'
            f'</details>'
        )
    return "\n".join(items)


def _read_ad_env(raw_key: str, b64_key: str) -> str:
    b64_val = (os.environ.get(b64_key) or "").strip()
    if b64_val:
        try:
            return base64.b64decode(b64_val).decode("utf-8", errors="ignore").strip()
        except Exception:
            pass
    return (os.environ.get(raw_key) or "").strip()


def _wrap_ad_slot(raw_html: str, extra_class: str = "") -> str:
    if not raw_html:
        return ""
    cls = f"ad-slot {extra_class}".strip()
    return (
        f'<aside class="{cls}" aria-label="Sponsored advertisement">'
        f'<span class="ad-label">Sponsored</span>'
        f'<div class="ad-frame">{raw_html}</div>'
        f"</aside>"
    )


def render_page_html(template_html: str, slug: str) -> str:
    """Inject per-page SSR SEO metadata, structured data, HowTo steps, FAQs, and clean Ad Slots into index.html."""
    page = SEO_PAGES.get(slug, SEO_PAGES["/"])
    canonical = f"{SITE_URL}{'' if page['slug'] == '/' else page['slug']}"

    gsc_token = (os.environ.get("GOOGLE_SITE_VERIFICATION") or "").strip()
    gsc_meta = (
        f'  <meta name="google-site-verification" content="{html.escape(gsc_token)}" />\n'
        if gsc_token
        else ""
    )

    monetag_token = (os.environ.get("MONETAG_SITE_VERIFICATION") or "").strip()
    monetag_meta = (
        f'  <meta name="monetag" content="{html.escape(monetag_token)}" />\n'
        if monetag_token
        else ""
    )
    ad_head_extra = _read_ad_env("AD_HEAD_HTML", "AD_HEAD_B64")
    ad_head_block = monetag_meta + (f"  {ad_head_extra}\n" if ad_head_extra else "")

    ad_top_slot = _wrap_ad_slot(_read_ad_env("AD_SLOT_TOP_HTML", "AD_SLOT_TOP_B64"), "ad-slot-banner")
    ad_native_slot = _wrap_ad_slot(_read_ad_env("AD_SLOT_NATIVE_HTML", "AD_SLOT_NATIVE_B64"), "ad-slot-native")
    ad_body_end = _read_ad_env("AD_BODY_END_HTML", "AD_BODY_END_B64")
    ad_social_bar = _read_ad_env("AD_SOCIAL_BAR_HTML", "AD_SOCIAL_BAR_B64")
    ad_footer_scripts = "\n  ".join(x for x in (ad_body_end, ad_social_bar) if x)

    replacements = {
        "__SEO_TITLE__": html.escape(page["title"]),
        "__SEO_DESCRIPTION__": html.escape(page["description"]),
        "__SEO_KEYWORDS__": html.escape(page["keywords"]),
        "__SEO_CANONICAL__": html.escape(canonical),
        "__SEO_OG_IMAGE__": html.escape(OG_IMAGE_URL),
        "__SEO_GSC_META__": gsc_meta + ad_head_block,
        "__SEO_JSON_LD__": build_json_ld(page),
        "__SEO_DEFAULT_PLATFORM__": html.escape(page["platform"]),
        "__SEO_HERO_LINE1__": html.escape(page["hero_line1"]),
        "__SEO_HERO_LINE2__": html.escape(page["hero_line2"]),
        "__SEO_HERO_SUBTITLE__": html.escape(page["hero_subtitle"]),
        "__SEO_PLACEHOLDER__": html.escape(page["placeholder"]),
        "__SEO_HOWTO_TITLE__": html.escape(page["howto_title"]),
        "__SEO_HOWTO_ITEMS__": render_howto_html(page),
        "__SEO_FAQ_ITEMS__": render_faq_html(page),
        "__AD_SLOT_TOP__": ad_top_slot,
        "__AD_SLOT_NATIVE__": ad_native_slot,
        "__AD_BODY_END__": ad_footer_scripts,
    }

    rendered = template_html
    for token, value in replacements.items():
        rendered = rendered.replace(token, value)
    return rendered


def build_sitemap_xml() -> str:
    """Generate a clean XML sitemap for all canonical SEO landing pages."""
    today = date.today().isoformat()
    entries: list[str] = []
    for slug, page in SEO_PAGES.items():
        loc = f"{SITE_URL}{'' if slug == '/' else slug}"
        entries.append(
            "  <url>\n"
            f"    <loc>{html.escape(loc)}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n"
            f"    <changefreq>{page['changefreq']}</changefreq>\n"
            f"    <priority>{page['priority']}</priority>\n"
            "  </url>"
        )
    entries.append(
        "  <url>\n"
        f"    <loc>{html.escape(f'{SITE_URL}/privacy-policy')}</loc>\n"
        f"    <lastmod>{today}</lastmod>\n"
        "    <changefreq>monthly</changefreq>\n"
        "    <priority>0.3</priority>\n"
        "  </url>"
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )


def render_app_ad_html(slot: str, theme: str = "light") -> str:
    """Render a minimal, theme-matched HTML page for ClipsVault Android app's verified Adsterra ad slots."""
    is_dark = theme.lower() == "dark"
    if slot == "banner":
        snippet = _read_ad_env("AD_SLOT_TOP_HTML", "AD_SLOT_TOP_B64")
        bg = "#0d1017" if is_dark else "#ffffff"
        return (
            "<!DOCTYPE html><html lang='en'><head>"
            "<meta charset='UTF-8'/>"
            "<meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no'/>"
            "<meta name='robots' content='noindex,nofollow'/>"
            "<style>"
            f"html,body{{margin:0;padding:0;width:100%;height:50px;overflow:hidden;background:{bg};"
            "display:flex;align-items:center;justify-content:center;}"
            "#slot{width:320px;height:50px;overflow:hidden;display:flex;align-items:center;justify-content:center;}"
            "#slot iframe{max-width:320px!important;max-height:50px!important;border:0!important;}"
            "</style></head><body>"
            f"<div id='slot'>{snippet}</div>"
            "<script>"
            "(function(){"
            "var sent=false,t=0;"
            "function check(){"
            "  var s=document.getElementById('slot');"
            "  if(!s)return;"
            "  var hasAd=s.querySelector('iframe,img,ins,a,object')!==null;"
            "  if(hasAd&&!sent){sent=true;try{window.ClipsVaultAd&&window.ClipsVaultAd.onReady(52);}catch(e){}}"
            "}"
            "var iv=setInterval(function(){check();t++;if(sent||t>35)clearInterval(iv);},400);"
            "window.addEventListener('load',function(){check();setTimeout(check,1200);});"
            "})();"
            "</script></body></html>"
        )

    snippet = _read_ad_env("AD_SLOT_NATIVE_HTML", "AD_SLOT_NATIVE_B64")
    bg = "#111521" if is_dark else "#ffffff"
    fg = "#e2e8f0" if is_dark else "#0f172a"
    muted = "#94a3b8" if is_dark else "#64748b"
    return (
        "<!DOCTYPE html><html lang='en'><head>"
        "<meta charset='UTF-8'/>"
        "<meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no'/>"
        "<meta name='robots' content='noindex,nofollow'/>"
        "<style>"
        f"html,body{{margin:0;padding:0;width:100%;overflow-x:hidden;background:{bg};color:{fg};"
        "font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;}"
        ".wrap{padding:6px 8px 8px;}"
        f".lbl{{font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:{muted};margin:0 0 6px 2px;}}"
        f"#slot a{{color:{fg}!important;text-decoration:none!important;}}"
        "#slot img{border-radius:8px;max-width:100%;height:auto;}"
        "</style></head><body>"
        "<div class='wrap'><div class='lbl'>Sponsored</div>"
        f"<div id='slot'>{snippet}</div></div>"
        "<script>"
        "(function(){"
        "var lastH=0,t=0;"
        "function report(){"
        "  var s=document.getElementById('slot');"
        "  if(!s)return;"
        "  var hasAd=s.querySelector('a,img,iframe,[class*=container]')!==null && s.offsetHeight>24;"
        "  if(!hasAd)return;"
        "  var h=Math.ceil(document.body.scrollHeight||document.documentElement.scrollHeight);"
        "  if(h>=60 && h!==lastH){lastH=h;try{window.ClipsVaultAd&&window.ClipsVaultAd.onReady(Math.min(h,460));}catch(e){}}"
        "}"
        "if(typeof ResizeObserver!=='undefined'){try{new ResizeObserver(report).observe(document.body);}catch(e){}}"
        "var iv=setInterval(function(){report();t++;if(t>40)clearInterval(iv);},500);"
        "window.addEventListener('load',function(){report();setTimeout(report,1500);});"
        "})();"
        "</script></body></html>"
    )


def build_robots_txt() -> str:
    """Generate robots.txt pointing crawlers to sitemap.xml and excluding /api/ endpoints."""
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        "Disallow: /app-ads/\n"
        "\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )
