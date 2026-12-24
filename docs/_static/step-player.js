/* 统一操作指引交互：视频/图文同步切换（标签页内与标签同行合并）+ 分步视频跳转 + 图文灯箱翻步 */
document.addEventListener("DOMContentLoaded", () => {
    const STORAGE_KEY = "orca-guide-mode";
    const players = [...document.querySelectorAll(".orca-step-player")];
    const sharedSwitches = [];

    const syncSwitchUI = (switchEl, useImage) => {
        switchEl.querySelectorAll(".orca-mode-btn").forEach((btn) => {
            const active = btn.dataset.view === (useImage ? "image" : "video");
            btn.classList.toggle("is-active", active);
            btn.setAttribute("aria-selected", active ? "true" : "false");
        });
    };

    const applyModeToPlayer = (wrap, mode) => {
        const videoPane = wrap.querySelector(".orca-pane-video");
        const imagePane = wrap.querySelector(".orca-pane-image");
        if (!videoPane || !imagePane) return;
        const useImage = mode === "image";
        wrap.dataset.mode = useImage ? "image" : "video";
        videoPane.hidden = useImage;
        imagePane.hidden = !useImage;
        const hint = wrap.querySelector(".orca-guide-hint");
        if (hint) {
            hint.textContent = useImage
                ? "点击任意截图放大查看，支持 ← / → 键翻步"
                : "点击下方步骤跳到对应画面";
        }
        if (useImage) {
            const vid = videoPane.querySelector("video");
            if (vid && !vid.paused) vid.pause();
        }
        syncSwitchUI(wrap, useImage);
    };

    const setGlobalMode = (mode, anchorEl) => {
        const beforeTop = anchorEl ? anchorEl.getBoundingClientRect().top : null;
        const useImage = mode === "image";
        players.forEach((p) => applyModeToPlayer(p, mode));
        sharedSwitches.forEach((sw) => syncSwitchUI(sw, useImage));
        try {
            window.localStorage.setItem(STORAGE_KEY, mode);
        } catch (_) {}
        if (anchorEl && beforeTop !== null) {
            const delta = anchorEl.getBoundingClientRect().top - beforeTop;
            if (Math.abs(delta) > 1) window.scrollBy(0, delta);
        }
    };

    // 将标签页内所有操作指引的模式切换合并到标签栏右侧，避免标签栏与工具栏双层叠放
    document.querySelectorAll(".sd-tab-set").forEach((tabSet) => {
        const innerPlayers = [...tabSet.querySelectorAll(".orca-step-player")];
        if (!innerPlayers.length) return;
        const firstSwitch = innerPlayers[0].querySelector(".orca-mode-switch");
        if (!firstSwitch) return;
        tabSet.classList.add("orca-tab-guide");
        const shared = firstSwitch.cloneNode(true);
        shared.classList.add("orca-tab-mode-switch");
        tabSet.appendChild(shared);
        sharedSwitches.push(shared);
        shared.querySelectorAll(".orca-mode-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                const target = btn.dataset.view === "image" ? "image" : "video";
                setGlobalMode(target, tabSet);
            });
        });
        // 切换标签时自动暂停被隐藏标签页里的视频
        tabSet.querySelectorAll(':scope > input[type="radio"]').forEach((radio) => {
            radio.addEventListener("change", () => {
                tabSet.querySelectorAll(".sd-tab-content video").forEach((v) => {
                    if (!v.paused) v.pause();
                });
            });
        });
    });

    let savedMode = "video";
    try {
        const v = window.localStorage.getItem(STORAGE_KEY);
        if (v === "image" || v === "video") savedMode = v;
    } catch (_) {}

    players.forEach((wrap) => {
        wrap.querySelectorAll(".orca-mode-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                const target = btn.dataset.view === "image" ? "image" : "video";
                setGlobalMode(target, wrap);
            });
        });
        applyModeToPlayer(wrap, savedMode);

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
    sharedSwitches.forEach((sw) => syncSwitchUI(sw, savedMode === "image"));

    // 图文版截图点击放大 + 同组内左右翻步
    const stepImgs = [...document.querySelectorAll(".orca-step-card img")];
    if (stepImgs.length) {
        const box = document.createElement("div");
        box.className = "orca-lightbox";
        box.hidden = true;

        const btnPrev = document.createElement("button");
        btnPrev.type = "button";
        btnPrev.className = "orca-lightbox-nav orca-lightbox-prev";
        btnPrev.setAttribute("aria-label", "上一步");
        btnPrev.textContent = "‹";

        const btnNext = document.createElement("button");
        btnNext.type = "button";
        btnNext.className = "orca-lightbox-nav orca-lightbox-next";
        btnNext.setAttribute("aria-label", "下一步");
        btnNext.textContent = "›";

        const lbCap = document.createElement("div");
        lbCap.className = "orca-lightbox-cap";

        box.append(btnPrev, btnNext, lbCap);
        document.body.appendChild(box);

        let lbImg = null;
        let groupImgs = [];
        let curIdx = 0;

        const getCaption = (img, idx, total) => {
            const head = img.closest(".orca-step-card")?.querySelector(".orca-step-head");
            if (!head) return img.alt;
            const num = head.querySelector(".orca-step-num")?.textContent.trim();
            const title = head.querySelector(".orca-step-title")?.textContent.trim();
            const label = num && title ? `第 ${num} 步 · ${title}` : head.textContent.trim();
            return total > 1 ? `${label}（${idx + 1} / ${total}）` : label;
        };

        const showAt = (idx) => {
            if (!groupImgs.length) return;
            curIdx = (idx + groupImgs.length) % groupImgs.length;
            const img = groupImgs[curIdx];
            if (!lbImg) {
                lbImg = document.createElement("img");
                lbImg.addEventListener("click", (e) => e.stopPropagation());
                box.insertBefore(lbImg, lbCap);
            }
            lbImg.src = img.src;
            lbImg.alt = img.alt;
            lbCap.textContent = getCaption(img, curIdx, groupImgs.length);
            const multi = groupImgs.length > 1;
            btnPrev.hidden = !multi;
            btnNext.hidden = !multi;
            box.hidden = false;
        };

        const close = () => {
            box.hidden = true;
        };

        btnPrev.addEventListener("click", (e) => {
            e.stopPropagation();
            showAt(curIdx - 1);
        });
        btnNext.addEventListener("click", (e) => {
            e.stopPropagation();
            showAt(curIdx + 1);
        });
        box.addEventListener("click", close);
        document.addEventListener("keydown", (e) => {
            if (box.hidden) return;
            if (e.key === "Escape") close();
            else if (e.key === "ArrowLeft" && groupImgs.length > 1) showAt(curIdx - 1);
            else if (e.key === "ArrowRight" && groupImgs.length > 1) showAt(curIdx + 1);
        });

        stepImgs.forEach((img) => {
            img.addEventListener("click", () => {
                const container = img.closest(".orca-step-shots");
                groupImgs = container ? [...container.querySelectorAll(".orca-step-card img")] : [img];
                showAt(Math.max(0, groupImgs.indexOf(img)));
            });
        });
    }
});
