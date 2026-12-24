/* 统一操作指引交互：首屏流式挂载（不等待 MathJax 下载）+ 视频/图文同步切换 + 分步视频跳转 + 灯箱翻步 */
(() => {
    const STORAGE_KEY = "orca-guide-mode";
    const players = [];
    const sharedSwitches = [];

    let savedMode = "video";
    try {
        const v = window.localStorage.getItem(STORAGE_KEY);
        if (v === "image" || v === "video") savedMode = v;
    } catch (_) {}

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
        if (useImage) {
            const vid = videoPane.querySelector("video");
            if (vid && !vid.paused) vid.pause();
        }
        syncSwitchUI(wrap, useImage);
    };

    const setGlobalMode = (mode, anchorEl) => {
        const beforeTop = anchorEl ? anchorEl.getBoundingClientRect().top : null;
        savedMode = mode === "image" ? "image" : "video";
        const useImage = savedMode === "image";
        players.forEach((p) => applyModeToPlayer(p, savedMode));
        sharedSwitches.forEach((sw) => syncSwitchUI(sw, useImage));
        try {
            window.localStorage.setItem(STORAGE_KEY, savedMode);
        } catch (_) {}
        if (anchorEl && beforeTop !== null) {
            const delta = anchorEl.getBoundingClientRect().top - beforeTop;
            if (Math.abs(delta) > 1) window.scrollBy(0, delta);
        }
    };

    // 图文灯箱（懒创建，点击任意步骤图即开，支持左右翻步）
    let lbBox = null;
    let lbImg = null;
    let lbCap = null;
    let btnPrev = null;
    let btnNext = null;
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

    const ensureLightbox = () => {
        if (lbBox) return;
        lbBox = document.createElement("div");
        lbBox.className = "orca-lightbox";
        lbBox.hidden = true;

        btnPrev = document.createElement("button");
        btnPrev.type = "button";
        btnPrev.className = "orca-lightbox-nav orca-lightbox-prev";
        btnPrev.setAttribute("aria-label", "上一步");
        btnPrev.textContent = "‹";

        btnNext = document.createElement("button");
        btnNext.type = "button";
        btnNext.className = "orca-lightbox-nav orca-lightbox-next";
        btnNext.setAttribute("aria-label", "下一步");
        btnNext.textContent = "›";

        lbCap = document.createElement("div");
        lbCap.className = "orca-lightbox-cap";

        lbBox.append(btnPrev, btnNext, lbCap);
        document.body.appendChild(lbBox);

        const close = () => {
            lbBox.hidden = true;
        };
        btnPrev.addEventListener("click", (e) => {
            e.stopPropagation();
            showAt(curIdx - 1);
        });
        btnNext.addEventListener("click", (e) => {
            e.stopPropagation();
            showAt(curIdx + 1);
        });
        lbBox.addEventListener("click", close);
        document.addEventListener("keydown", (e) => {
            if (!lbBox || lbBox.hidden) return;
            if (e.key === "Escape") close();
            else if (e.key === "ArrowLeft" && groupImgs.length > 1) showAt(curIdx - 1);
            else if (e.key === "ArrowRight" && groupImgs.length > 1) showAt(curIdx + 1);
        });
    };

    const showAt = (idx) => {
        if (!groupImgs.length) return;
        ensureLightbox();
        curIdx = (idx + groupImgs.length) % groupImgs.length;
        const img = groupImgs[curIdx];
        if (!lbImg) {
            lbImg = document.createElement("img");
            lbImg.addEventListener("click", (e) => e.stopPropagation());
            lbBox.insertBefore(lbImg, lbCap);
        }
        lbImg.src = img.src;
        lbImg.alt = img.alt;
        lbCap.textContent = getCaption(img, curIdx, groupImgs.length);
        const multi = groupImgs.length > 1;
        btnPrev.hidden = !multi;
        btnNext.hidden = !multi;
        lbBox.hidden = false;
    };

    const isNodeClosed = (el) => {
        if (document.readyState !== "loading") return true;
        let cur = el;
        while (cur) {
            if (cur.nextSibling) return true;
            cur = cur.parentNode;
        }
        return false;
    };

    const initTabSet = (tabSet) => {
        if (tabSet.dataset.orcaTabInit === "1") return;
        if (!isNodeClosed(tabSet)) return;
        const innerPlayers = [...tabSet.querySelectorAll(".orca-step-player")];
        if (!innerPlayers.length) {
            tabSet.dataset.orcaTabInit = "1";
            return;
        }
        const firstSwitch = innerPlayers[0].querySelector(".orca-mode-switch");
        if (!firstSwitch) return;
        tabSet.dataset.orcaTabInit = "1";
        tabSet.classList.add("orca-tab-guide");
        const shared = firstSwitch.cloneNode(true);
        shared.classList.add("orca-tab-mode-switch");
        tabSet.appendChild(shared);
        sharedSwitches.push(shared);
        syncSwitchUI(shared, savedMode === "image");
        shared.querySelectorAll(".orca-mode-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                const target = btn.dataset.view === "image" ? "image" : "video";
                setGlobalMode(target, tabSet);
            });
        });
        tabSet.querySelectorAll(':scope > input[type="radio"]').forEach((radio) => {
            radio.addEventListener("change", () => {
                tabSet.querySelectorAll(".sd-tab-content video").forEach((v) => {
                    if (!v.paused) v.pause();
                });
            });
        });
    };

    const initPlayer = (wrap) => {
        if (wrap.dataset.orcaPlayerInit === "1") return;
        if (!isNodeClosed(wrap)) return;
        wrap.dataset.orcaPlayerInit = "1";
        players.push(wrap);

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
    };

    const initStepImg = (img) => {
        if (img.dataset.orcaImgInit === "1") return;
        img.dataset.orcaImgInit = "1";
        img.addEventListener("click", () => {
            const container = img.closest(".orca-step-shots");
            groupImgs = container ? [...container.querySelectorAll(".orca-step-card img")] : [img];
            showAt(Math.max(0, groupImgs.indexOf(img)));
        });
    };

    // 行内公式与紧邻的标点绑在一起，避免「，」「）」落到行首、「（」留在行尾
    const bindMathPunctuation = () => {
        document.querySelectorAll('.bd-article mjx-container:not([display="true"])').forEach((math) => {
            const el = math.closest("span.math") || math;
            if (el.closest(".orca-nowrap")) return;
            const before = el.previousSibling;
            const after = el.nextSibling;
            const head = before?.nodeType === 3 ? before.data.match(/[（「]$/)?.[0] : null;
            const tail = after?.nodeType === 3 ? after.data.match(/^[，。；：、）」？！]+/)?.[0] : null;
            if (!head && !tail) return;
            const wrap = document.createElement("span");
            wrap.className = "orca-nowrap";
            el.before(wrap);
            wrap.append(head || "", el, tail || "");
            if (head) before.data = before.data.slice(0, -head.length);
            if (tail) after.data = after.data.slice(tail.length);
        });
    };
    window.addEventListener("load", () => {
        window.MathJax?.startup?.promise?.then(bindMathPunctuation);
    });

    // 把 pattern 捕获到的片段包成整体，折行只落在片段之间；复制得到的文本不变
    const wrapTokens = (root, pattern, className) => {
        const texts = [];
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        while (walker.nextNode()) texts.push(walker.currentNode);
        texts.forEach((node) => {
            const parts = node.data.split(pattern).map((part, i) => {
                if (i % 2 === 0) return part;
                const token = document.createElement("span");
                token.className = className;
                token.textContent = part;
                return token;
            });
            if (parts.length > 1) node.replaceWith(...parts.filter(Boolean));
        });
    };

    // 命令折行时「参数 + 取值」与路径整体换行，不在连字符处断开
    const keepTokensWhole = () => {
        const blocks = ".bd-article :is(.highlight-bash, .highlight-powershell, .highlight-markdown) pre, .orca-project-meta code";
        const token = /((?:--[\w-]+ (?!-)[!-~]+|(?:[!-~]+-|-(?=[!-~]))[!-~]*)[，。；：、）」]*)/;
        document.querySelectorAll(blocks).forEach((el) => wrapTokens(el, token, "orca-token"));
        // 语法高亮把参数与取值拆成相邻节点，这里把空格后面的取值收进参数所在的整体
        document.querySelectorAll(".bd-article .highlight-bash pre .orca-token").forEach((option) => {
            const space = option.nextSibling;
            if (!/^--[\w-]+$/.test(option.textContent) || space?.textContent !== " ") return;
            const value = [];
            for (let node = space.nextSibling; node && !/^\s/.test(node.textContent); node = node.nextSibling) {
                const end = node.nodeType === Node.TEXT_NODE ? node.data.search(/\s/) : -1;
                if (end > 0) node.splitText(end);
                value.push(node);
            }
            if (value.length && !value[0].textContent.startsWith("-")) option.append(space, ...value);
        });
    };

    // 手机端排版线索：表格按行叠成卡片时每格带上列名，超长的行内路径只在斜杠或空格处折行
    const markMobileHints = () => {
        document.querySelectorAll(".bd-article table.table").forEach((table) => {
            const names = [...table.querySelectorAll("thead th")].map((th) => th.textContent.trim());
            if (!names.length || table.closest(".orca-compact")) return;
            table.classList.add("orca-stack");
            table.querySelectorAll("tbody tr").forEach((row) => {
                [...row.children].forEach((cell, i) => {
                    cell.dataset.label = names[i];
                });
            });
        });
        document.querySelectorAll(".bd-article :is(p, li) code").forEach((code) => {
            if (code.textContent.length <= 35 || code.closest("pre, table, .orca-project-meta")) return;
            code.classList.add("orca-code-long");
            wrapTokens(code, /([^/\s]+\/?)/, "orca-nowrap");
            code.querySelectorAll(".orca-nowrap").forEach((part) => {
                if (part.nextSibling) part.after(document.createElement("wbr"));
            });
        });
    };

    const scan = () => {
        document.querySelectorAll(".sd-tab-set").forEach(initTabSet);
        document.querySelectorAll(".orca-step-player").forEach(initPlayer);
        document.querySelectorAll(".orca-step-card img").forEach(initStepImg);
    };

    if (document.readyState === "loading") {
        const obs = new MutationObserver(scan);
        obs.observe(document.documentElement, { childList: true, subtree: true });
        document.addEventListener("DOMContentLoaded", () => {
            obs.disconnect();
            scan();
            markMobileHints();
            keepTokensWhole();
        });
    } else {
        scan();
        markMobileHints();
        keepTokensWhole();
    }
})();
