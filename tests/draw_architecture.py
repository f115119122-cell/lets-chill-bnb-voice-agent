"""畫 README 用的系統架構圖 images/architecture.png。執行：python tests/draw_architecture.py"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "images" / "architecture.png"
W, H = 1800, 890
FONTS = Path("C:/Windows/Fonts")


def font(size, bold=False):
    for name in (("segoeuib.ttf", "arialbd.ttf") if bold else ("segoeui.ttf", "arial.ttf")):
        if (FONTS / name).exists():
            return ImageFont.truetype(str(FONTS / name), size)
    return ImageFont.load_default(size)


img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
TITLE, HEAD, BODY, SMALL = font(34, True), font(25, True), font(20), font(18)

# 顏色：新增的語音部分（耳朵、嘴巴）用暖色，期中沿用的大腦用藍色
NEW_FILL, NEW_LINE = "#fff3e0", "#e65100"
OLD_FILL, OLD_LINE = "#e3f2fd", "#1565c0"
TOOL_FILL = "#f5f5f5"


def box(x, y, w, h, title, lines, fill, line, title_font=HEAD):
    d.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=fill, outline=line, width=3)
    d.text((x + 18, y + 14), title, font=title_font, fill=line)
    for i, text in enumerate(lines):
        d.text((x + 18, y + 54 + i * 28), text, font=BODY, fill="#212121")


def arrow(x1, y1, x2, y2, label="", color="#424242"):
    d.line([x1, y1, x2, y2], fill=color, width=4)
    if x2 != x1:
        s = 1 if x2 > x1 else -1
        d.polygon([(x2, y2), (x2 - 16 * s, y2 - 9), (x2 - 16 * s, y2 + 9)], fill=color)
    else:
        s = 1 if y2 > y1 else -1
        d.polygon([(x2, y2), (x2 - 9, y2 - 16 * s), (x2 + 9, y2 - 16 * s)], fill=color)
    if label:
        d.text(((x1 + x2) / 2, min(y1, y2) - 30), label, font=SMALL, fill=color, anchor="mt")


d.text((W / 2, 28), "Let's Chill B&B Voice Agent: how one turn works", font=TITLE, fill="#212121", anchor="mt")

# 上排：客人 → 耳朵 → 大腦 → 嘴巴 → 客人
box(30, 110, 230, 200, "Guest", ["speaks Chinese,", "English or both", "into the browser", "microphone"],
    "#ede7f6", "#4527a0")
box(320, 110, 360, 250, "1. Ears (ASR)", ["NKUST Asr = Whisper large-v3", "skip silence (loudness check)", "pass 1: no prompt → language",
                                          "pass 2: prompt in that language", "keep the better one + the other"], NEW_FILL, NEW_LINE)
box(740, 110, 400, 250, "2. Brain (midterm agent)", ["NKUST Furen-large", "with tool calling", "reads both transcripts",
                                                     "reply language = guest's", "voice turn: 3 short sentences"],
    OLD_FILL, OLD_LINE)
box(1200, 110, 330, 250, "3. Mouth (TTS)", ["clean text for speech", "(no Markdown, NT$ → words)",
                                            "Traditional → Simplified", "NKUST Speaker =", "Fish Speech"],
    NEW_FILL, NEW_LINE)
box(1580, 110, 190, 200, "Guest", ["hears the", "answer and", "reads it on", "the screen"], "#ede7f6", "#4527a0")

arrow(260, 210, 318, 210, "wav")
arrow(680, 210, 738, 210, "text")
arrow(1140, 210, 1198, 210, "reply")
arrow(1530, 210, 1578, 210, "wav")

# 下排：大腦的工具
d.text((960, 400), "Tools the agent can call", font=HEAD, fill=OLD_LINE, anchor="lm")
arrow(940, 362, 940, 440)
tools = [
    ("get_bnb_info", ["short facts", "(check-in, pets)", "SQLite table"]),
    ("find_room_or_service", ["rooms and add-ons", "prices, capacity", "SQLite table"]),
    ("calculate_stay_cost", ["code adds the", "weekday/weekend", "price per night"]),
    ("search_bnb_rules", ["RAG: Embedding", "model + cosine", "score ≥ 0.50"]),
    ("transfer_to_human", ["complaints, refunds,", "anything not", "in our data"]),
]
tw, gap = 300, 30
x0 = (W - (len(tools) * tw + (len(tools) - 1) * gap)) / 2
for i, (name, lines) in enumerate(tools):
    x = x0 + i * (tw + gap)
    box(x, 450, tw, 160, name, lines, TOOL_FILL, OLD_LINE, title_font=font(22, True))
d.line([x0 + tw / 2, 440, x0 + 4 * (tw + gap) + tw / 2, 440], fill="#424242", width=4)

# 最下面：資料與畫面
box(30, 660, 830, 170, "Data (made-up B&B)", ["bnb_info.csv (12 topics), rooms_services.csv (15 rows) → SQLite",
                                               "bnb_rules.txt: 8 house-rule chunks in English and Chinese → RAG",
                                               "Chinese script: Simplified → Traditional after ASR, back before TTS"],
    TOOL_FILL, "#424242")
box(900, 660, 870, 170, "Gradio page (side panel)", ["what Whisper heard and the language it detected",
                                                     "seconds for each step: ASR → Agent → TTS",
                                                     "tools called, RAG chunks found and their scores"],
    TOOL_FILL, "#424242")

d.text((W - 30, H - 14), "orange = new in the final project · blue = from the midterm project",
       font=SMALL, fill="#616161", anchor="rb")
OUT.parent.mkdir(exist_ok=True)
img.save(OUT, optimize=True)
print("Saved:", OUT, OUT.stat().st_size, "bytes")
