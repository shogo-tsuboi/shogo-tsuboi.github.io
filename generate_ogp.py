from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_URL = "https://shogo-tsuboi.github.io"
WIDTH = 1200
HEIGHT = 630
BG_COLOR = "#007E66"
TEXT_COLOR = "#FAFAFA"
SUB_COLOR = "#D8ECE7"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    vf_path = Path("C:/Windows/Fonts/NotoSansJP-VF.ttf")
    if vf_path.exists():
        font = ImageFont.truetype(str(vf_path), size=size)
        try:
            font.set_variation_by_axes([700 if bold else 400])
        except Exception:
            pass
        return font

    fallback_candidates = [
        Path("C:/Windows/Fonts/NotoSans-Bold.ttf") if bold else Path("C:/Windows/Fonts/NotoSans-Regular.ttf"),
        Path("C:/Windows/Fonts/meiryob.ttc") if bold else Path("C:/Windows/Fonts/meiryo.ttc"),
    ]
    for path in fallback_candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for ch in text:
        trial = current + ch
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)
    return lines


def extract_title(html_text: str) -> str | None:
    m = re.search(r"<h2[^>]*id=[\"']article-title[\"'][^>]*>(.*?)</h2>", html_text, re.DOTALL)
    if m:
        plain = re.sub(r"<[^>]+>", "", m.group(1))
        return html.unescape(plain).strip()

    m_title = re.search(r"<title>(.*?)</title>", html_text, re.DOTALL)
    if m_title:
        raw = re.sub(r"\s*\|\s*坪井祥吾\s*$", "", html.unescape(m_title.group(1)).strip())
        return raw
    return None


def render_ogp(title: str, url_str: str, out_path: Path, repo_root: Path) -> str:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)

    title_font = load_font(56, bold=True)
    sub_font = load_font(26, bold=False)

    max_w = WIDTH - 180
    lines = wrap_text(draw, title, title_font, max_w)
    if len(lines) > 4:
        lines = lines[:4]
        lines[-1] = lines[-1][:-1] + "…"

    line_gap = 18
    line_heights: list[int] = []
    line_boxes: list[tuple[int, int, int, int]] = []
    for ln in lines:
        b = draw.textbbox((0, 0), ln, font=title_font)
        line_boxes.append(b)
        line_heights.append(b[3] - b[1])

    title_block_h = sum(line_heights) + line_gap * max(0, len(lines) - 1)

    sub_text = url_str
    s_box = draw.textbbox((0, 0), sub_text, font=sub_font)
    s_w, s_h = s_box[2] - s_box[0], s_box[3] - s_box[1]
    sub_gap = 36

    total_h = title_block_h + sub_gap + s_h
    y_cursor = (HEIGHT - total_h) / 2

    for ln, b, lh in zip(lines, line_boxes, line_heights):
        lw = b[2] - b[0]
        x = (WIDTH - lw) / 2 - b[0]
        y = y_cursor - b[1]
        draw.text((x, y), ln, fill=TEXT_COLOR, font=title_font)
        y_cursor += lh + line_gap

    y_cursor += sub_gap - line_gap
    draw.text(
        ((WIDTH - s_w) / 2 - s_box[0], y_cursor - s_box[1]),
        sub_text,
        fill=SUB_COLOR,
        font=sub_font,
    )

    img.save(out_path, format="PNG", optimize=True)
    return f"generated: {out_path.relative_to(repo_root)}"


def main() -> None:
    repo_root = Path(sys.argv[1]).resolve() if len(sys.argv) >= 2 else Path.cwd()

    # 1. 固定ページ（ルート / 日本語トップ / ブログ一覧）
    static_pages = [
        ("Shogo Tsuboi", f"{BASE_URL}/", repo_root / "ogp.png"),
        ("坪井祥吾", f"{BASE_URL}/ja/", repo_root / "ja" / "ogp.png"),
        ("ブログ | 坪井祥吾", f"{BASE_URL}/ja/blog/", repo_root / "ja" / "blog" / "ogp.png"),
    ]
    for title, url_str, out_path in static_pages:
        print(render_ogp(title, url_str, out_path, repo_root))

    # 2. 各ブログ記事（ja/blog/<slug>/index.html -> ja/blog/<slug>/ogp.png）
    blog_dir = repo_root / "ja" / "blog"
    if blog_dir.is_dir():
        articles = sorted(p for p in blog_dir.glob("*/index.html") if p.parent != blog_dir)
        for article_html in articles:
            slug = article_html.parent.name
            raw_title = extract_title(article_html.read_text(encoding="utf-8"))
            if not raw_title:
                print(f"skip (no title): {article_html.relative_to(repo_root)}")
                continue
            title = f"{raw_title} | 坪井祥吾"
            url_str = f"{BASE_URL}/ja/blog/{slug}/"
            out_path = article_html.parent / "ogp.png"
            print(render_ogp(title, url_str, out_path, repo_root))


if __name__ == "__main__":
    main()