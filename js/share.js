(() => {
    const isJa = document.documentElement.lang === "ja";
    const siteName = isJa ? "坪井祥吾" : "Shogo Tsuboi";
    const suffixRe = isJa ? /\s*\|\s*坪井祥吾$/ : /\s*\|\s*Shogo Tsuboi$/;
    const copiedLabel = isJa ? "コピー済み" : "Copied";
    const promptMessage = isJa ? "URLをコピーしてください:" : "Copy this URL:";

    const canonical = document.querySelector('link[rel="canonical"]');
    const url = canonical ? canonical.href : window.location.href;
    const rawTitle = document.title.replace(suffixRe, "");

    const encUrl = encodeURIComponent(url);
    const encText = encodeURIComponent(`${rawTitle} | ${siteName}`);

    document.querySelectorAll(".js-share-x").forEach((el) => {
        el.href = `https://twitter.com/intent/tweet?text=${encText}&url=${encUrl}`;
    });

    document.querySelectorAll(".js-share-bsky").forEach((el) => {
        el.href = `https://bsky.app/intent/compose?text=${encodeURIComponent(`${rawTitle} | ${siteName} ${url}`)}`;
    });

    document.querySelectorAll(".js-share-hatena").forEach((el) => {
        el.href = `https://b.hatena.ne.jp/entry/${url.replace(/^https?:\/\//, "")}`;
    });

    const checkIcon = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>';

    document.querySelectorAll(".js-copy-url").forEach((el) => {
        el.addEventListener("click", async (e) => {
            e.preventDefault();
            try {
                await navigator.clipboard.writeText(url);
                const prevHtml = el.innerHTML;
                const prevLabel = el.getAttribute("aria-label");
                const prevTitle = el.getAttribute("title");

                el.innerHTML = checkIcon;
                el.setAttribute("aria-label", copiedLabel);
                el.setAttribute("title", copiedLabel);

                setTimeout(() => {
                    el.innerHTML = prevHtml;
                    if (prevLabel) el.setAttribute("aria-label", prevLabel);
                    if (prevTitle) el.setAttribute("title", prevTitle);
                }, 1500);
            } catch {
                window.prompt(promptMessage, url);
            }
        });
    });
})();