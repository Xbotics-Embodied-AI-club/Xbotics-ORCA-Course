/* 点击步骤按钮跳转对应操作时间点，并随播放实时高亮当前步骤 */
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".orca-step-player").forEach((wrap) => {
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
});
