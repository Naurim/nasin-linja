from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

SAMPLE = """\
\\sitelen | \\nasin | \\linja
~| \\tan|\\soweli Nalin

|||||||| sitelen nasin linja
|||||||tan soweli[nasin,,linja,,,]

|||\\ABCDEFGHIJKLM
|||\\NOPQRSTUVWXYZ
|||abcdefghijklm
|||nopqrstuvwxyz
~||||0123456789
||||| , . .. ... !? | :;
~|| \\~ @#$%^&*- \\_ + \\= / \\\\
~||| <>() \\[ \\]{} | `'" 

||||[|, ijo&wan,, . ijo&tu,,, .. ijo&mute,,,, ... ijo&ale,,,,, :]mu2

a akesi ala alasa ale anpa ante anu awen e en esun ijo ike ilo insa jaki jan jelo
jo kala kalama kama kasi ken kepeken kili kiwen ko kon kule kulupu kute la lape laso lawa len
lete li lili linja lipu loje lon luka lukin lupa ma mama mani meli mi mije moku moli monsi
mu mun musi mute nanpa nasa nasin nena ni nimi noka o olin ona open pakala pali palisa pan
pana pi pilin pimeja pini pipi poka poki pona sama seli selo seme sewi sijelo sike sin sina sinpin
sitelen sona soweli suli suno supa suwi tan taso tawa telo tenpo toki tomo tu unpa uta utala walo
wan waso wawa weka wile namako kin oko kipisi leko monsuta tonsi kijetesantakalu soko lanpan n misikeke majuna kiki
|||| soto teje | mute mute2 | sewi sewi2 | te|to

||||||| seme & a \\= seme&a

~|||| a aa aaa | a_ aa_ aaa_
~|||| n nn nnn | n_ nn_ nnn_
~|||| o oo ooo

~|||| ni: niV niV< ni< ni^< ni^ ni^> ni> niV>\
"""

FONT_PATH = "nasin-linja.otf"
OUTPUT_PATH = "preview.png"

FONT_SIZE = 75
PADDING = 40
SPACING = 0

BACKGROUND = "#ffffff"
FOREGROUND = "#000000"


def create_preview():
    if not features.check_feature("raqm"):
        raise RuntimeError("Pillow requires RAQM support")

    font = ImageFont.truetype(
        FONT_PATH,
        FONT_SIZE,
        layout_engine=ImageFont.Layout.RAQM
    )

    # Временный холст для измерения текста
    temp = Image.new("RGB", (1, 1))
    draw = ImageDraw.Draw(temp)

    bbox = draw.multiline_textbbox(
        (0, 0),
        SAMPLE,
        font=font,
        spacing=SPACING,
        features=["liga"]
    )

    left, top, right, bottom = bbox

    width = round(right - left) + PADDING * 2
    height = round(bottom - top) + PADDING * 2

    image = Image.new(
        "RGB",
        (width, height),
        BACKGROUND
    )

    draw = ImageDraw.Draw(image)

    draw.multiline_text(
        (PADDING - left, PADDING - top),
        SAMPLE,
        font=font,
        fill=FOREGROUND,
        spacing=SPACING,
        features=["liga"]
    )

    image.save(OUTPUT_PATH)


if __name__ == "__main__":
    create_preview()