"""
make_screenshots.py
Turns query_output.log into terminal-style PNG screenshots, one per
section (A-F), so we have visual "screenshots of output" for submission.
"""

import re
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_SIZE = 15
PADDING = 22
LINE_SPACING = 6
BG = (30, 32, 38)
FG = (223, 227, 233)
HEADER_BG = (45, 48, 56)
ACCENT = (98, 197, 150)
WIN_RED = (255, 95, 86)
WIN_YELLOW = (255, 189, 46)
WIN_GREEN = (39, 201, 63)

font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
font_bold = ImageFont.truetype(FONT_BOLD_PATH, FONT_SIZE)


def load_sections():
    text = open("query_output.log").read()
    parts = re.split(r"\n(?===+\n\[[A-F]\d+\])", text)
    sections = {}
    for part in parts:
        m = re.match(r"=+\n\[([A-F])\d+\]", part)
        if m:
            sec = m.group(1)
            sections.setdefault(sec, []).append(part.strip())
    return sections


SECTION_TITLES = {
    "A": "SECTION A -- SELECT, WHERE, ORDER BY, GROUP BY",
    "B": "SECTION B -- JOINS (INNER, LEFT, RIGHT)",
    "C": "SECTION C -- SUBQUERIES",
    "D": "SECTION D -- AGGREGATE FUNCTIONS (SUM, AVG)",
    "E": "SECTION E -- VIEWS",
    "F": "SECTION F -- OPTIMIZE QUERIES WITH INDEXES",
}


def wrap_line(line, max_chars):
    if len(line) <= max_chars:
        return [line]
    out = []
    while len(line) > max_chars:
        out.append(line[:max_chars])
        line = "  " + line[max_chars:]
    out.append(line)
    return out


def render_section(sec, blocks, out_path, max_chars=98):
    title_bar_h = 40
    body_lines = []
    for i, block in enumerate(blocks):
        lines = block.split("\n")
        for line in lines:
            for wrapped in wrap_line(line, max_chars):
                body_lines.append(wrapped)
        if i != len(blocks) - 1:
            body_lines.append("")
            body_lines.append("-" * max_chars)
            body_lines.append("")

    line_h = FONT_SIZE + LINE_SPACING
    width = 1000
    height = title_bar_h + PADDING * 2 + line_h * len(body_lines)

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    # title bar (mac-style)
    draw.rectangle([0, 0, width, title_bar_h], fill=HEADER_BG)
    for cx, color in zip([24, 46, 68], [WIN_RED, WIN_YELLOW, WIN_GREEN]):
        draw.ellipse([cx - 7, title_bar_h // 2 - 7, cx + 7, title_bar_h // 2 + 7], fill=color)
    title = f"sqlite3 -- Ecommerce_SQL_Database.db -- {SECTION_TITLES[sec]}"
    draw.text((92, title_bar_h // 2 - FONT_SIZE // 2), title, font=font_bold, fill=(210, 214, 220))

    y = title_bar_h + PADDING
    for line in body_lines:
        color = FG
        if line.startswith("[") and "]" in line[:6]:
            color = ACCENT
        elif line.startswith("Result:"):
            color = WIN_YELLOW
        elif line.startswith("SQL:"):
            color = (120, 170, 255)
        elif line.strip().startswith("-" * 5):
            color = (90, 94, 102)
        draw.text((PADDING, y), line, font=font, fill=color)
        y += line_h

    img.save(out_path)
    print(f"Saved {out_path}  ({width}x{height})")


def main():
    sections = load_sections()
    for sec in ["A", "B", "C", "D", "E", "F"]:
        if sec in sections:
            render_section(sec, sections[sec], f"screenshots/section_{sec}_output.png")


if __name__ == "__main__":
    main()
