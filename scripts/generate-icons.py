#!/usr/bin/env python3
"""홈 화면 아이콘과 favicon 생성.

사용법:  python3 scripts/generate-icons.py
필요 항목:  Pillow, 나눔스퀘어라운드 Bold (Ubuntu: fonts-nanum)
            다른 위치의 글꼴은 환경 변수 ICON_FONT 로 지정
입력:  scripts/icon-source/logo-simple.png (투명 배경 로고)
출력:  public/ 의 icon-*.png, apple-touch-icon.png, favicon.ico
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / 'public'
LOGO = Image.open(ROOT / 'scripts' / 'icon-source' / 'logo-simple.png').convert('RGBA')
FONT = os.environ.get('ICON_FONT', '/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf')

TEXT = 'PULSPIA'
TOP, BOTTOM = (229, 249, 255), (160, 234, 255)  # 배경 그라데이션 위/아래 색
BLUE = (0, 0, 255)


def premul_resize(im, w, h):
    # premultiplied alpha 로 축소해 가장자리 색 번짐 방지
    return im.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA')


def wordmark():
    # 외곽선을 더해 글자를 굵게 렌더링
    font = ImageFont.truetype(FONT, 600)
    stroke = 11
    left, top, right, bottom = font.getbbox(TEXT, stroke_width=stroke)
    im = Image.new('RGBA', (right - left, bottom - top), BLUE + (0,))
    ImageDraw.Draw(im).text((-left, -top), TEXT, font=font, fill=BLUE,
                            stroke_width=stroke, stroke_fill=BLUE)
    return im


def lockup():
    # 로고 아래에 글자 배치 (비율은 로고 너비 기준)
    width = LOGO.width
    text = wordmark()
    text_width = round(width * 0.988)
    text = premul_resize(text, text_width, round(text_width * text.height / text.width))
    gap = round(width * 0.163)
    im = Image.new('RGBA', (width, LOGO.height + gap + text.height), (0, 0, 0, 0))
    im.alpha_composite(LOGO, (0, 0))
    im.alpha_composite(text, ((width - text_width) // 2, LOGO.height + gap))
    return im


def gradient(size):
    column = Image.new('RGBA', (1, size))
    for y in range(size):
        k = y / (size - 1)
        column.putpixel((0, y), tuple(round(a + (b - a) * k) for a, b in zip(TOP, BOTTOM)) + (255,))
    return column.resize((size, size))


def icon(art, size, ratio):
    """ratio: 아이콘 너비에서 로고+글자가 차지하는 비율"""
    w = round(size * ratio)
    h = round(w * art.height / art.width)
    canvas = gradient(size)
    canvas.alpha_composite(premul_resize(art, w, h), ((size - w) // 2, (size - h) // 2))
    return canvas.convert('RGB')


def main():
    art = lockup()
    for size in (192, 512):
        icon(art, size, 0.84).save(PUBLIC / f'icon-{size}.png', optimize=True)
        # maskable: 원형 등으로 잘려도 보이도록 안전 영역(지름 80%) 안에 배치
        icon(art, size, 0.65).save(PUBLIC / f'icon-maskable-{size}.png', optimize=True)
    icon(art, 180, 0.82).save(PUBLIC / 'apple-touch-icon.png', optimize=True)

    # 탭 아이콘은 작은 크기에서 글자를 읽을 수 없으므로 로고만 사용
    favicon = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    height = round(256 * LOGO.height / LOGO.width)
    favicon.alpha_composite(premul_resize(LOGO, 256, height), (0, (256 - height) // 2))
    favicon.save(PUBLIC / 'favicon.ico', sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64)])
    print(f'아이콘 생성 완료: {PUBLIC}')


if __name__ == '__main__':
    main()
