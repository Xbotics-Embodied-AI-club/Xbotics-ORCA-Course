/* 统一操作指引交互：视频版/图文版二选一同步切换 + 分步视频跳转 + 图文点击放大 */
document.addEventListener("DOMContentLoaded", () => {
    const STORAGE_KEY = "orca-guide-mode";
    const players = [...document.querySelectorAll(".orca-step-player")];

    const applyModeToPlayer = (wrap, mode) => {
        const videoPane = wrap.querySelector(".orca-pane-video");
        const imagePane = wrap.querySelector(".orca-pane-image");
        if (!videoPane || !imagePane) return;
        const useImage = mode === "image";
        wrap.dataset.mode = useImage ? "image" : "video";
        videoPane.hidden = useImage;
        imagePane.hidden = !useImage;
        if (useImage) {
            const vid = videoPane.querySelector("video");
            if (vid && !vid.paused) vid.pause();
        }
        wrap.querySelectorAll(".orca-mode-btn").forEach((btn) => {
            const active = btn.dataset.view === (useImage ? "image" : "video");
            btn.classList.toggle("is-active", active);
            btn.setAttribute("aria-selected", active ? "true" : "false");
        });
    };

    const setGlobalMode = (mode, anchorWrap) => {
        const beforeTop = anchorWrap ? anchorWrap.getBoundingClientRect().top : null;
        players.forEach((p) => applyModeToPlayer(p, mode));
        try {
            window.localStorage.setItem(STORAGE_KEY, mode);
        } catch (_) {}
        if (anchorWrap && beforeTop !== null) {
            const delta = anchorWrap.getBoundingClientRect().top - beforeTop;
            if (Math.abs(delta) > 1) window.scrollBy(0, delta);
        }
    };

    // 恢复学员上次偏好的阅读模式（默认视频版）
    let savedMode = "video";
    try {
        const v = window.localStorage.getItem(STORAGE_KEY);
        if (v === "image" || v === "video") savedMode = v;
    } catch (_) {}

    players.forEach((wrap) => {
        // 1. 视频版 / 图文版切换按钮
        wrap.querySelectorAll(".orca-mode-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                const target = btn.dataset.view === "image" ? "image" : "video";
                setGlobalMode(target, wrap);
            });
        });
        applyModeToPlayer(wrap, savedMode);

        // 2. 视频分步跳转与实时高亮
        const video = wrap.querySelector("video");
        const buttons = [...wrap.querySelectorAll(".orca-step-btn")];
        if (!video || !buttons.length) return;

        const times = buttons.map((b) => parseFloat(b.dataset.t || "0"));
        let seekLockUntil = 0;

        const setActive = (idx) => {
            buttons.forEach((b, i) => b.classList.toggle("is-active", i === idx));
        };

        const seekTo = (idx) => {
            const target = times[idx];
            setActive(idx);
            seekLockUntil = Date.now() + 600;
            const apply = () => {
                try {
                    video.currentTime = target;
                } catch (_) {}
                video.play().catch(() => {});
            };
            if (video.readyState >= 1) {
                apply();
            } else {
                video.addEventListener("loadedmetadata", apply, { once: true });
                video.load();
            }
        };

        buttons.forEach((btn, idx) => {
            btn.addEventListener("click", () => seekTo(idx));
        });

        video.addEventListener("timeupdate", () => {
            if (video.seeking || Date.now() < seekLockUntil) return;
            const cur = video.currentTime;
            let active = 0;
            for (let i = 0; i < times.length; i++) {
                if (cur + 0.15 >= times[i]) active = i;
            }
            setActive(active);
        });
    });

    // 3. 图文版截图点击放大查看（首次点击时创建 img，避免初始空 src）
    const stepImgs = [...document.querySelectorAll(".orca-step-card img")];
    if (stepImgs.length) {
        const box = document.createElement("div");
        box.className = "orca-lightbox";
        box.hidden = true;
        const lbCap = document.createElement("div");
        lbCap.className = "orca-lightbox-cap";
        box.appendChild(lbCap);
        document.body.appendChild(box);
        let lbImg = null;

        const close = () => {
            box.hidden = true;
        };
        box.addEventListener("click", close);
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && !box.hidden) close();
        });

        stepImgs.forEach((img) => {
            img.addEventListener("click", () => {
                if (!lbImg) {
                    lbImg = document.createElement("img");
                    box.insertBefore(lbImg, lbCap);
                }
                lbImg.src = img.src;
                lbImg.alt = img.alt;
                const head = img.closest(".orca-step-card")?.querySelector(".orca-step-head");
                lbCap.textContent = head ? head.textContent.trim() : img.alt;
                box.hidden = false;
            });
        });
    }
});
