#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""앱 아이콘 생성 — 박자기(메트로놈) 캐릭터"""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
S = 1024

def draw(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = size / 1024.0
    # 배경 라운드 사각형 (스카이블루)
    d.rounded_rectangle([0, 0, size, size], radius=int(228 * k), fill=(232, 244, 255, 255))
    # 위쪽 옅은 원
    d.ellipse([-160 * k, -260 * k, size + 160 * k, 340 * k], fill=(214, 235, 255, 255))
    # 박자기 몸통
    body = [
        (512 * k, 150 * k), (566 * k, 176 * k), (600 * k, 232 * k),
        (688 * k, 800 * k), (662 * k, 884 * k), (560 * k, 906 * k),
        (464 * k, 906 * k), (362 * k, 884 * k), (336 * k, 800 * k),
        (424 * k, 232 * k), (458 * k, 176 * k),
    ]
    d.polygon(body, fill=(44, 107, 224, 255))
    d.line(body + [body[0]], fill=(22, 64, 127, 255), width=int(26 * k), joint="curve")
    # 앞면
    face = [(512 * k, 258 * k), (556 * k, 280 * k), (572 * k, 330 * k),
            (636 * k, 792 * k), (614 * k, 840 * k), (512 * k, 848 * k),
            (410 * k, 840 * k), (388 * k, 792 * k), (452 * k, 330 * k), (468 * k, 280 * k)]
    d.polygon(face, fill=(242, 250, 255, 255))
    # 진자
    d.line([(512 * k, 880 * k), (650 * k, 380 * k)], fill=(255, 138, 61, 255), width=int(34 * k))
    d.ellipse([606 * k, 336 * k, 700 * k, 430 * k], fill=(255, 210, 63, 255), outline=(232, 103, 26, 255), width=int(18 * k))
    # 얼굴
    for cx in (452, 572):
        d.ellipse([(cx - 26) * k, 470 * k, (cx + 26) * k, 522 * k], fill=(22, 64, 127, 255))
        d.ellipse([(cx - 8) * k, 480 * k, (cx + 8) * k, 496 * k], fill=(255, 255, 255, 255))
    d.arc([446 * k, 540 * k, 578 * k, 620 * k], start=20, end=160, fill=(22, 64, 127, 255), width=int(20 * k))
    d.ellipse([386 * k, 546 * k, 448 * k, 582 * k], fill=(255, 171, 152, 220))
    d.ellipse([576 * k, 546 * k, 638 * k, 582 * k], fill=(255, 171, 152, 220))
    return img

base = draw(S)
for s in (192, 512):
    base.resize((s, s), Image.LANCZOS).save(os.path.join(HERE, f"icon-{s}.png"))
base.save(os.path.join(HERE, "icon-1024.png"))
print("icons written")
