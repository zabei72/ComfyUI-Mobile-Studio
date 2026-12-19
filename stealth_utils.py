"""像素级隐写检测与清除工具（NovelAI Alpha/RGB stealth_*）。"""

from __future__ import annotations

import numpy as np
from PIL import Image


def _has_rgb_stealth_magic(rgb: np.ndarray) -> bool:
    """按列优先（x 优先、y 次之）检测 RGB 通道最低位是否含 stealth_rgbinfo / stealth_rgbcomp 魔数。"""
    height, width = rgb.shape[:2]
    if height * width * 3 < 120:
        return False
    # 15 字节 = 120 bit = 40 个像素（每像素 3 bit）
    bits = []
    for p in range(40):
        x = p // height
        y = p % height
        pixel = rgb[y, x]
        bits.append(int(pixel[0]) & 1)
        bits.append(int(pixel[1]) & 1)
        bits.append(int(pixel[2]) & 1)
    magic = bytes(
        sum(bits[i * 8 + b] << (7 - b) for b in range(8))
        for i in range(15)
    )
    return magic in (b"stealth_rgbinfo", b"stealth_rgbcomp")


def _strip_stealth_pixels(array: np.ndarray) -> Image.Image:
    """清除像素中的 NovelAI Alpha 隐写（stealth_png*）与 RGB 隐写（stealth_rgb*）。

    - 普通图或仅含 254/255 隐写的 RGBA 图：直接丢弃 Alpha，输出纯 RGB，RGB 逐像素 100% 无损。
    - 真透明背景图（存在 alpha < 254）：保留透明通道，将 >=254 归为 255 且其余清最低位。
    - 仅当检测到 RGB 隐写魔数时，才翻转前几个像素最低位以破坏魔数头；否则 RGB 一比特不动。
    """
    clean = np.array(array, dtype=np.uint8, copy=True)
    if clean.ndim == 3 and clean.shape[2] >= 4:
        alpha = clean[..., 3]
        if int(alpha.min()) >= 254:
            # 非真透明图（含 NovelAI 254/255 Alpha 隐写）：直接转纯 RGB，无损且更省空间
            clean = clean[..., :3]
        else:
            # 真透明背景图：保住透明抠图，同时彻底清洗 Alpha 最低位以破坏 stealth_png* 隐写
            cleaned_alpha = np.where(alpha >= 254, np.uint8(255), alpha & np.uint8(0xFE))
            clean = np.ascontiguousarray(clean[..., :4])
            clean[..., 3] = cleaned_alpha
    elif clean.ndim == 3 and clean.shape[2] > 3:
        clean = clean[..., :3]

    if clean.ndim == 3 and clean.shape[2] >= 3 and _has_rgb_stealth_magic(clean[..., :3]):
        # 仅翻转左上角首个像素 R 通道最低位即可破坏 15 字节魔数头，肉眼不可察觉
        clean[0, 0, 0] ^= np.uint8(1)

    mode = "RGBA" if (clean.ndim == 3 and clean.shape[2] == 4) else "RGB"
    return Image.fromarray(clean, mode=mode)
