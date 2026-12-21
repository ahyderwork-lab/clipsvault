/* ClipVault Frontend Controller */
(() => {
  "use strict";

  const THEME_KEY = "clipvault_theme";

  // DOM Elements
  const htmlEl = document.documentElement;
  const themeToggle = document.getElementById("themeToggle");
  const brandReset = document.getElementById("brandReset");

  const heroSection = document.getElementById("heroSection");
  const platformStrip = document.getElementById("platformStrip");
  const analyzeForm = document.getElementById("analyzeForm");
  const urlInput = document.getElementById("urlInput");
  const detectedIcon = document.getElementById("detectedIcon");
  const clearBtn = document.getElementById("clearBtn");
  const pasteBtn = document.getElementById("pasteBtn");
  const fetchBtn = document.getElementById("fetchBtn");
  const fetchLabel = fetchBtn.querySelector(".btn-label");
  const fetchArrow = fetchBtn.querySelector(".btn-arrow");
  const fetchSpinner = fetchBtn.querySelector(".spinner");

  const errorBanner = document.getElementById("errorBanner");
  const errorMessage = document.getElementById("errorMessage");
  const errorRetry = document.getElementById("errorRetry");
  const errorClose = document.getElementById("errorClose");

  const loadingSkeleton = document.getElementById("loadingSkeleton");
  const resultWorkspace = document.getElementById("resultWorkspace");
  const featuresGrid = document.getElementById("featuresGrid");

  // Media preview & caption elements
  const thumbBackdrop = document.getElementById("thumbBackdrop");
  const mediaThumb = document.getElementById("mediaThumb");
  const resultPlatformBadge = document.getElementById("resultPlatformBadge");
  const watermarkBadge = document.getElementById("watermarkBadge");
  const saveThumbBtn = document.getElementById("saveThumbBtn");
  const resultDuration = document.getElementById("resultDuration");
  const mediaTitle = document.getElementById("mediaTitle");
  const mediaAuthor = document.getElementById("mediaAuthor");
  const dateDot = document.getElementById("dateDot");
  const mediaDate = document.getElementById("mediaDate");
  const mediaStats = document.getElementById("mediaStats");

  const captionStats = document.getElementById("captionStats");
  const copyHashtagsBtn = document.getElementById("copyHashtagsBtn");
  const copyCaptionBtn = document.getElementById("copyCaptionBtn");
  const captionText = document.getElementById("captionText");
  const expandCaptionBtn = document.getElementById("expandCaptionBtn");
  const hashtagsList = document.getElementById("hashtagsList");

  // Downloads elements
  const qualityList = document.getElementById("qualityList");
  const audioSection = document.getElementById("audioSection");
  const audioRowContainer = document.getElementById("audioRowContainer");

  const toastContainer = document.getElementById("toastContainer");

  let currentMedia = null;
  let activeStreams = new Map();

  const PLATFORM_SVGS = {
    default: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>`,
    tiktok: `<svg viewBox="0 0 24 24" fill="#fe2c55"><path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-5.2 1.74 2.89 2.89 0 0 1 2.31-4.64 2.93 2.93 0 0 1 .88.13V9.4a6.84 6.84 0 0 0-1-.05A6.33 6.33 0 0 0 5 20.1a6.34 6.34 0 0 0 10.86-4.43v-7a8.16 8.16 0 0 0 4.77 1.52v-3.4a4.85 4.85 0 0 1-1-.1z"/></svg>`,
    instagram: `<svg viewBox="0 0 24 24" fill="none" stroke="#e1306c" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="#e1306c" stroke="none"/></svg>`,
    facebook: `<svg viewBox="0 0 24 24" fill="#1877f2"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>`,
    youtube: `<svg viewBox="0 0 24 24" fill="#ff2b4a"><path d="M23.5 6.19a3.02 3.02 0 0 0-2.12-2.14C19.5 3.5 12 3.5 12 3.5s-7.5 0-9.38.55A3.02 3.02 0 0 0 .5 6.19 31.6 31.6 0 0 0 0 12a31.6 31.6 0 0 0 .5 5.81 3.02 3.02 0 0 0 2.12 2.14c1.88.55 9.38.55 9.38.55s7.5 0 9.38-.55a3.02 3.02 0 0 0 2.12-2.14A31.6 31.6 0 0 0 24 12a31.6 31.6 0 0 0-.5-5.81zM9.75 15.52V8.48L15.82 12l-6.07 3.52z"/></svg>`,
    x: `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>`,
  };

  // Theme initialization
  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === "light" || saved === "dark") {
      htmlEl.setAttribute("data-theme", saved);
    }
  }

  themeToggle.addEventListener("click", () => {
    const next = htmlEl.getAttribute("data-theme") === "dark" ? "light" : "dark";
    htmlEl.setAttribute("data-theme", next);
    localStorage.setItem(THEME_KEY, next);
  });

  // Toast helper
  function showToast(message, type = "success") {
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span class="toast-dot"></span><span></span>`;
    toast.querySelector("span:last-child").textContent = message;
    toastContainer.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transform = "translateY(8px)";
      toast.style.transition = "all 0.2s ease";
      setTimeout(() => toast.remove(), 220);
    }, 2800);
  }

  // Platform auto-detection from input text
  function detectPlatformFromText(text) {
    const lower = (text || "").toLowerCase();
    if (lower.includes("tiktok.com")) return "tiktok";
    if (lower.includes("instagram.com") || lower.includes("instagr.am")) return "instagram";
    if (lower.includes("facebook.com") || lower.includes("fb.watch") || lower.includes("fb.com")) return "facebook";
    if (lower.includes("youtube.com") || lower.includes("youtu.be")) return "youtube";
    if (lower.includes("x.com") || lower.includes("twitter.com")) return "x";
    return "default";
  }

  const defaultPlatform = (document.body.dataset.defaultPlatform || "").trim();

  function updatePlatformHighlight(urlText) {
    const detected = detectPlatformFromText(urlText);
    const platform = detected === "default" && !urlText.trim() && defaultPlatform ? defaultPlatform : detected;
    detectedIcon.innerHTML = PLATFORM_SVGS[platform] || PLATFORM_SVGS.default;
    detectedIcon.style.color = platform === "x" ? "var(--text-primary)" : "";

    platformStrip.querySelectorAll(".platform-chip").forEach((chip) => {
      chip.classList.toggle("active", chip.dataset.platform === platform);
    });

    clearBtn.classList.toggle("hidden", !urlText.trim());
  }

  urlInput.addEventListener("input", () => {
    updatePlatformHighlight(urlInput.value);
    hideError();
  });

  urlInput.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      urlInput.value = "";
      updatePlatformHighlight("");
      hideError();
    }
  });

  clearBtn.addEventListener("click", () => {
    urlInput.value = "";
    updatePlatformHighlight("");
    hideError();
    urlInput.focus();
  });

  brandReset.addEventListener("click", (e) => {
    if (window.location.pathname !== "/") {
      // Allow navigating back to All-in-One home page from dedicated SEO pages
      return;
    }
    e.preventDefault();
    closeActiveStreams();
    currentMedia = null;
    urlInput.value = "";
    updatePlatformHighlight("");
    hideError();
    resultWorkspace.classList.add("hidden");
    loadingSkeleton.classList.add("hidden");
    featuresGrid.classList.remove("hidden");
    heroSection.classList.remove("compact");
    urlInput.focus();
  });

  // Extract first http(s) URL even if shared text includes extra words/captions
  function extractFirstUrl(text) {
    const match = String(text || "").match(/https?:\/\/[^\s"'<>]+/i);
    return match ? match[0].trim() : "";
  }

  // One-click clipboard Paste & auto-fetch
  pasteBtn.addEventListener("click", async () => {
    try {
      const raw = (await navigator.clipboard.readText()).trim();
      if (!raw) {
        showToast("Clipboard is empty", "error");
        return;
      }
      const extracted = extractFirstUrl(raw) || raw;
      urlInput.value = extracted;
      updatePlatformHighlight(extracted);
      hideError();
      if (/^https?:\/\//i.test(extracted)) {
        analyzeLink(extracted);
      } else {
        urlInput.focus();
      }
    } catch {
      urlInput.focus();
      showToast("Press Ctrl+V to paste your link", "error");
    }
  });

  function showError(msg) {
    errorMessage.textContent = msg;
    errorBanner.classList.remove("hidden");
  }

  function hideError() {
    errorBanner.classList.add("hidden");
  }

  errorClose.addEventListener("click", hideError);
  errorRetry.addEventListener("click", () => {
    const raw = urlInput.value.trim();
    if (raw) {
      analyzeLink(raw);
    }
  });

  function setFetchingState(isLoading) {
    fetchBtn.disabled = isLoading;
    fetchLabel.textContent = isLoading ? "Fetching..." : "Get Video";
    fetchArrow.classList.toggle("hidden", isLoading);
    fetchSpinner.classList.toggle("hidden", !isLoading);
  }

  function closeActiveStreams() {
    for (const es of activeStreams.values()) {
      try {
        es.close();
      } catch {}
    }
    activeStreams.clear();
  }

  // Format numbers like 1.2M, 84.5K
  function formatCount(num) {
    if (num === null || num === undefined || Number.isNaN(Number(num))) return "";
    const n = Number(num);
    if (n >= 1_000_000_000) return `${(n / 1_000_000_000).toFixed(1).replace(/\.0$/, "")}B`;
    if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1).replace(/\.0$/, "")}M`;
    if (n >= 1_000) return `${(n / 1_000).toFixed(1).replace(/\.0$/, "")}K`;
    return String(n);
  }

  // Copy text helper with fallback
  async function copyToClipboard(text) {
    if (!text) return false;
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand("copy");
      ta.remove();
      return ok;
    }
  }

  // Analyze submitted URL
  analyzeForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const raw = urlInput.value.trim();
    if (!raw) {
      showError("Please paste a TikTok, Instagram, Facebook, YouTube, or X video link.");
      return;
    }
    analyzeLink(raw);
  });

  async function analyzeLink(rawUrl) {
    let cleanUrl = rawUrl.trim();
    if (!/^https?:\/\//i.test(cleanUrl)) {
      cleanUrl = "https://" + cleanUrl;
      urlInput.value = cleanUrl;
    }
    updatePlatformHighlight(cleanUrl);
    hideError();
    closeActiveStreams();

    setFetchingState(true);
    featuresGrid.classList.add("hidden");
    resultWorkspace.classList.add("hidden");
    loadingSkeleton.classList.remove("hidden");
    heroSection.classList.add("compact");

    try {
      const resp = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: cleanUrl }),
      });

      const data = await resp.json().catch(() => ({}));
      if (!resp.ok) {
        throw new Error(data.detail || "Could not fetch video information. Please verify the link.");
      }

      currentMedia = data;
      renderMediaResult(data);
    } catch (err) {
      loadingSkeleton.classList.add("hidden");
      if (!currentMedia) {
        featuresGrid.classList.remove("hidden");
        heroSection.classList.remove("compact");
      } else {
        resultWorkspace.classList.remove("hidden");
      }
      showError(err.message || "Something went wrong while analyzing this link.");
    } finally {
      setFetchingState(false);
    }
  }

  // Render full result workspace
  function renderMediaResult(data) {
    loadingSkeleton.classList.add("hidden");
    resultWorkspace.classList.remove("hidden");

    // Thumbnail + blurred backdrop (with direct-URL fallback if proxy fails)
    const thumbSrc = data.thumbnail_proxy || data.thumbnail || "";
    if (thumbSrc) {
      mediaThumb.onerror = () => {
        if (data.thumbnail && mediaThumb.src !== data.thumbnail) {
          mediaThumb.src = data.thumbnail;
          thumbBackdrop.style.backgroundImage = `url("${data.thumbnail}")`;
        }
      };
      mediaThumb.src = thumbSrc;
      mediaThumb.alt = data.title || "Video thumbnail";
      thumbBackdrop.style.backgroundImage = `url("${thumbSrc}")`;
      saveThumbBtn.href = thumbSrc;
      saveThumbBtn.setAttribute("download", `${(data.platform || "video")}_cover.jpg`);
      saveThumbBtn.classList.remove("hidden");
    } else {
      mediaThumb.onerror = null;
      mediaThumb.removeAttribute("src");
      thumbBackdrop.style.backgroundImage = "none";
      saveThumbBtn.classList.add("hidden");
    }

    resultPlatformBadge.textContent = data.platform_name || "Video";
    watermarkBadge.classList.toggle("hidden", !data.watermark_free);

    if (data.duration_text) {
      resultDuration.textContent = data.duration_text;
      resultDuration.classList.remove("hidden");
    } else {
      resultDuration.classList.add("hidden");
    }

    // Title & creator metadata
    mediaTitle.textContent = data.title || "Untitled Video";
    mediaTitle.title = data.raw_title || data.title || "";

    const authorLabel =
      data.author_handle && data.author && !data.author.includes(data.author_handle)
        ? `${data.author} (${data.author_handle})`
        : data.author || data.author_handle || "Creator";
    mediaAuthor.textContent = authorLabel;

    if (data.upload_date) {
      mediaDate.textContent = data.upload_date;
      dateDot.classList.remove("hidden");
    } else {
      mediaDate.textContent = "";
      dateDot.classList.add("hidden");
    }

    // Engagement stats
    const stats = [];
    if (data.view_count != null) stats.push(`${formatCount(data.view_count)} views`);
    if (data.like_count != null) stats.push(`${formatCount(data.like_count)} likes`);
    if (data.comment_count != null) stats.push(`${formatCount(data.comment_count)} comments`);

    if (stats.length) {
      mediaStats.innerHTML = stats.map((s) => `<span class="stat-chip">${escapeHtml(s)}</span>`).join("");
      mediaStats.classList.remove("hidden");
    } else {
      mediaStats.classList.add("hidden");
    }

    // Full Caption section
    const caption = (data.caption || "").trim();
    captionText.classList.remove("expanded");

    if (caption) {
      captionText.textContent = caption;
      captionText.classList.remove("empty-caption");
      const wordCount = caption.split(/\s+/).filter(Boolean).length;
      captionStats.textContent = `${caption.length} chars · ${wordCount} words`;
      copyCaptionBtn.disabled = false;

      // Show expand toggle if caption is tall
      requestAnimationFrame(() => {
        const isOverflowing = captionText.scrollHeight > captionText.clientHeight + 8;
        expandCaptionBtn.classList.toggle("hidden", !isOverflowing);
        expandCaptionBtn.textContent = "Show full caption";
      });
    } else {
      captionText.textContent = "No caption was provided on this post.";
      captionText.classList.add("empty-caption");
      captionStats.textContent = "0 chars";
      copyCaptionBtn.disabled = true;
      expandCaptionBtn.classList.add("hidden");
    }

    // Hashtags chips
    const hashtags = Array.isArray(data.hashtags) ? data.hashtags : [];
    if (hashtags.length) {
      copyHashtagsBtn.classList.remove("hidden");
      hashtagsList.classList.remove("hidden");
      hashtagsList.innerHTML = "";
      hashtags.forEach((tag) => {
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "hashtag-chip";
        chip.textContent = tag;
        chip.title = `Click to copy ${tag}`;
        chip.addEventListener("click", async () => {
          if (await copyToClipboard(tag)) {
            showToast(`Copied ${tag}`);
          }
        });
        hashtagsList.appendChild(chip);
      });
    } else {
      copyHashtagsBtn.classList.add("hidden");
      hashtagsList.classList.add("hidden");
    }

    // Render Quality Rows
    qualityList.innerHTML = "";
    const qualities = Array.isArray(data.qualities) ? data.qualities : [];
    qualities.forEach((q) => {
      qualityList.appendChild(buildQualityRow(q, data));
    });

    // Render Audio-Only Row
    audioRowContainer.innerHTML = "";
    if (data.audio_option) {
      audioRowContainer.appendChild(buildQualityRow(data.audio_option, data));
      audioSection.classList.remove("hidden");
    } else {
      audioSection.classList.add("hidden");
    }

    // Scroll smoothly to workspace on smaller screens
    if (window.innerWidth <= 960) {
      resultWorkspace.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  // Copy full caption button
  copyCaptionBtn.addEventListener("click", async () => {
    if (!currentMedia || !currentMedia.caption) return;
    const ok = await copyToClipboard(currentMedia.caption);
    if (!ok) {
      showToast("Failed to copy caption", "error");
      return;
    }

    const iconCopy = copyCaptionBtn.querySelector(".icon-copy");
    const iconCheck = copyCaptionBtn.querySelector(".icon-check");
    const label = copyCaptionBtn.querySelector(".copy-label");

    copyCaptionBtn.classList.add("copied");
    iconCopy.classList.add("hidden");
    iconCheck.classList.remove("hidden");
    label.textContent = "Copied!";
    showToast("Full caption copied to clipboard");

    setTimeout(() => {
      copyCaptionBtn.classList.remove("copied");
      iconCopy.classList.remove("hidden");
      iconCheck.classList.add("hidden");
      label.textContent = "Copy Caption";
    }, 2200);
  });

  // Copy all hashtags button
  copyHashtagsBtn.addEventListener("click", async () => {
    if (!currentMedia || !currentMedia.hashtags?.length) return;
    const text = currentMedia.hashtags.join(" ");
    if (await copyToClipboard(text)) {
      showToast(`Copied ${currentMedia.hashtags.length} hashtags`);
    }
  });

  // Expand / collapse long caption
  expandCaptionBtn.addEventListener("click", () => {
    const expanded = captionText.classList.toggle("expanded");
    expandCaptionBtn.textContent = expanded ? "Show less" : "Show full caption";
  });

  // Build individual one-click download quality row
  function buildQualityRow(q, media) {
    const isAudio = q.mode === "audio";
    const isUltra = !isAudio && (q.label.includes("2160") || q.label.includes("1440"));

    const row = document.createElement("div");
    row.className = `quality-row${q.recommended ? " is-recommended" : ""}`;

    const specsParts = [];
    if (!isAudio && q.dimensions) specsParts.push(q.dimensions);
    if (!isAudio && q.fps && q.fps >= 45) specsParts.push(`${q.fps}fps`);
    specsParts.push((q.ext || "mp4").toUpperCase());
    if (q.filesize_text && q.filesize_text !== "Auto") specsParts.push(`~${q.filesize_text}`);

    const badgeClass = isAudio
      ? "quality-badge badge-audio"
      : isUltra
        ? "quality-badge badge-4k"
        : "quality-badge";

    row.innerHTML = `
      <div class="quality-row-top">
        <div class="quality-info">
          <div class="${badgeClass}">${escapeHtml(isUltra && q.label.startsWith("2160") ? "4K" : q.label)}</div>
          <div class="quality-details">
            <div class="quality-title-line">
              <span class="quality-tier">${escapeHtml(q.tier || q.resolution_label)}</span>
              ${q.recommended ? `<span class="best-tag">Best</span>` : ""}
            </div>
            <div class="quality-specs">
              <span>${escapeHtml(specsParts.join(" · "))}</span>
              ${!isAudio && q.has_audio ? `<span class="spec-audio">· Audio</span>` : ""}
            </div>
          </div>
        </div>
        <button type="button" class="dl-btn${isAudio ? " is-audio" : ""}">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3v12" />
            <path d="m7 10 5 5 5-5" />
            <path d="M5 19h14" />
          </svg>
          <span>${isAudio ? "Download MP3" : "Download"}</span>
        </button>
      </div>
      <div class="row-progress hidden">
        <div class="progress-meta">
          <span class="progress-stage">Preparing...</span>
          <span class="progress-speed"></span>
        </div>
        <div class="progress-track">
          <div class="progress-fill"></div>
        </div>
      </div>
    `;

    const dlBtn = row.querySelector(".dl-btn");
    const dlBtnLabel = dlBtn.querySelector("span");
    const progressWrap = row.querySelector(".row-progress");
    const progressMeta = row.querySelector(".progress-meta");
    const progressStage = row.querySelector(".progress-stage");
    const progressSpeed = row.querySelector(".progress-speed");
    const progressFill = row.querySelector(".progress-fill");

    let completedJobId = null;

    dlBtn.addEventListener("click", async () => {
      // If already downloaded & cached on server, trigger instant re-save!
      if (completedJobId) {
        triggerBrowserSave(
          `/api/download/file/${completedJobId}`,
          "",
          isAudio ? "audio/mpeg" : "video/mp4"
        );
        showToast(`Downloading ${q.label}...`);
        return;
      }

      dlBtn.disabled = true;
      dlBtn.classList.remove("is-done");
      dlBtnLabel.textContent = "Preparing...";
      progressWrap.classList.remove("hidden");
      progressMeta.classList.remove("is-error");
      progressFill.classList.remove("is-done", "is-error");
      progressFill.style.width = "4%";
      progressStage.textContent = "Starting download...";
      progressSpeed.textContent = "";

      try {
        const startResp = await fetch("/api/download/start", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            url: media.url,
            format_id: q.format_id,
            mode: q.mode || "video",
            quality_label: q.label || "HD",
            title: media.title || "video",
            needs_merge: Boolean(q.needs_merge),
            direct_url: q.direct_url || "",
          }),
        });

        const job = await startResp.json().catch(() => ({}));
        if (!startResp.ok || !job.job_id) {
          throw new Error(job.detail || "Could not start download.");
        }

        const jobId = job.job_id;
        const es = new EventSource(`/api/download/progress/${jobId}`);
        activeStreams.set(jobId, es);

        es.onmessage = (event) => {
          let state;
          try {
            state = JSON.parse(event.data);
          } catch {
            return;
          }

          progressFill.style.width = `${Math.max(4, Math.min(100, state.progress || 0))}%`;
          progressStage.textContent = state.stage_text || "Processing...";
          progressSpeed.textContent = state.speed_text || state.downloaded_text || "";

          if (state.status === "downloading") {
            dlBtnLabel.textContent = `${Math.round(state.progress || 0)}%`;
          } else if (state.status === "merging") {
            dlBtnLabel.textContent = isAudio ? "Converting..." : "Merging...";
          } else if (state.status === "ready") {
            es.close();
            activeStreams.delete(jobId);
            completedJobId = jobId;

            progressFill.style.width = "100%";
            progressFill.classList.add("is-done");
            progressStage.textContent = `Ready · ${state.downloaded_text || "Complete"}`;
            progressSpeed.textContent = "Saved";

            dlBtn.disabled = false;
            dlBtn.classList.add("is-done");
            dlBtnLabel.textContent = "Save Again";

            triggerBrowserSave(
              `/api/download/file/${jobId}`,
              state.filename || "",
              isAudio ? "audio/mpeg" : "video/mp4"
            );
            showToast(
              window.ClipsVaultApp
                ? `Saving in ClipsVault Downloads (${q.label})`
                : `Download started (${q.label})`
            );
          } else if (state.status === "error") {
            es.close();
            activeStreams.delete(jobId);

            progressFill.classList.add("is-error");
            progressMeta.classList.add("is-error");
            progressStage.textContent = state.error || "Download failed";
            progressSpeed.textContent = "";

            dlBtn.disabled = false;
            dlBtnLabel.textContent = "Retry";
            showToast(state.error || "Download failed", "error");
          }
        };

        es.onerror = () => {
          if (completedJobId) return;
          es.close();
          activeStreams.delete(jobId);
          // Fallback single status check in case connection closed right after ready
          fetch(`/api/download/status/${jobId}`)
            .then((r) => r.json())
            .then((state) => {
              if (state.status === "ready") {
                completedJobId = jobId;
                progressFill.style.width = "100%";
                progressFill.classList.add("is-done");
                progressStage.textContent = "Ready!";
                dlBtn.disabled = false;
                dlBtn.classList.add("is-done");
                dlBtnLabel.textContent = "Save Again";
                triggerBrowserSave(
                  `/api/download/file/${jobId}`,
                  state.filename || "",
                  isAudio ? "audio/mpeg" : "video/mp4"
                );
              } else {
                progressFill.classList.add("is-error");
                progressMeta.classList.add("is-error");
                progressStage.textContent = state.error || "Connection interrupted. Click Retry.";
                dlBtn.disabled = false;
                dlBtnLabel.textContent = "Retry";
              }
            })
            .catch(() => {
              dlBtn.disabled = false;
              dlBtnLabel.textContent = "Retry";
            });
        };
      } catch (err) {
        progressFill.classList.add("is-error");
        progressMeta.classList.add("is-error");
        progressStage.textContent = err.message || "Failed to start download";
        dlBtn.disabled = false;
        dlBtnLabel.textContent = "Retry";
        showToast(err.message || "Failed to start download", "error");
      }
    });

    return row;
  }

  function triggerBrowserSave(downloadUrl, suggestedName = "", mimeType = "") {
    if (window.ClipsVaultApp && typeof window.ClipsVaultApp.startDownload === "function") {
      try {
        const absoluteUrl = new URL(downloadUrl, window.location.origin).href;
        window.ClipsVaultApp.startDownload(absoluteUrl, suggestedName || "", mimeType || "");
        return;
      } catch {}
    }
    const a = document.createElement("a");
    a.href = downloadUrl;
    a.setAttribute("download", "");
    a.rel = "noopener";
    a.style.display = "none";
    document.body.appendChild(a);
    a.click();
    setTimeout(() => a.remove(), 500);
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  // PWA Service Worker + Install App Prompt + Android APK detection
  const navAppBtn = document.getElementById("navAppBtn");
  const getAppSection = document.getElementById("getAppSection");
  const pwaInstallBtn = document.getElementById("pwaInstallBtn");
  const pwaInstallLabel = document.getElementById("pwaInstallLabel");
  const iosInstallHint = document.getElementById("iosInstallHint");

  let deferredInstallPrompt = null;

  const isRunningInApp = (() => {
    const params = new URLSearchParams(window.location.search);
    const inAndroidApp =
      params.get("app") === "android" || /ClipsVaultAndroid/i.test(navigator.userAgent || "");
    const inStandalonePwa =
      window.matchMedia("(display-mode: standalone)").matches ||
      window.navigator.standalone === true;
    return inAndroidApp || inStandalonePwa;
  })();

  if (isRunningInApp) {
    if (navAppBtn) navAppBtn.classList.add("hidden");
    if (getAppSection) getAppSection.classList.add("hidden");
  }

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    });
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredInstallPrompt = e;
    if (pwaInstallLabel) pwaInstallLabel.textContent = "Install App (1-Click)";
  });

  window.addEventListener("appinstalled", () => {
    deferredInstallPrompt = null;
    if (navAppBtn) navAppBtn.classList.add("hidden");
    if (getAppSection) getAppSection.classList.add("hidden");
    showToast("ClipsVault App installed!");
  });

  if (pwaInstallBtn) {
    pwaInstallBtn.addEventListener("click", async () => {
      if (deferredInstallPrompt) {
        deferredInstallPrompt.prompt();
        try {
          const { outcome } = await deferredInstallPrompt.userChoice;
          if (outcome === "accepted") {
            deferredInstallPrompt = null;
          }
        } catch {}
        return;
      }

      const isIos = /iphone|ipad|ipod/i.test(navigator.userAgent || "");
      if (isIos) {
        if (iosInstallHint) iosInstallHint.classList.remove("hidden");
        showToast("Tap Share → Add to Home Screen in Safari");
      } else {
        showToast("Open browser menu (⋮) → Install App / Add to Home Screen");
      }
    });
  }

  // Handle incoming Share-to-ClipsVault URLs (?url=... or ?text=...) from Android APK & PWA
  function handleIncomingSharedLink() {
    const params = new URLSearchParams(window.location.search);
    const candidate = params.get("url") || params.get("text") || "";
    const sharedUrl = extractFirstUrl(candidate);
    if (!sharedUrl) return;

    urlInput.value = sharedUrl;
    updatePlatformHighlight(sharedUrl);
    hideError();

    // Clean query string while preserving app=android flag if present
    const cleanUrl = params.get("app") === "android" ? `${window.location.pathname}?app=android` : window.location.pathname;
    try {
      window.history.replaceState({}, "", cleanUrl);
    } catch {}

    analyzeLink(sharedUrl);
  }

  // Expose instant bridge for ClipsVault Android App (Browse FAB & Share Sheet)
  window.ClipsVaultLoadUrl = (raw) => {
    const extracted = extractFirstUrl(raw);
    if (!extracted) return;
    urlInput.value = extracted;
    updatePlatformHighlight(extracted);
    hideError();
    analyzeLink(extracted);
  };

  // Boot
  try {
    localStorage.removeItem("clipvault_history_v1");
  } catch {}
  initTheme();
  updatePlatformHighlight(urlInput.value);
  handleIncomingSharedLink();
})();
