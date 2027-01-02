# -*- coding: utf-8 -*-
"""去抖器：顶带互相关估计帧间水平平移 → 平滑 → 累计偏移。
stabilize_affine(i, cum, zoom) 返回 PIL AFFINE 六元组（并入既有 1101/裁切几何）。"""
import numpy as np


def estimate_cum_offsets(frs, band=(40, 240), stride=1):
    """frs: ndarray 帧列表（原始生成分辨率）。返回累计水平偏移数组（输入像素，相对首帧）。"""
    strips = []
    for i in range(0, len(frs), stride):
        a = frs[i][band[0]:band[1]].astype(np.float32).mean(axis=2)
        strips.append((i, a))
    per = [0.0]
    for k in range(1, len(strips)):
        a, b = strips[k - 1][1], strips[k][1]
        a = a - a.mean(axis=1, keepdims=True)
        b = b - b.mean(axis=1, keepdims=True)
        n = a.shape[1]
        fa = np.fft.rfft(a, axis=1)
        fb = np.fft.rfft(b, axis=1)
        cc = np.fft.irfft(fa * np.conj(fb), axis=1).mean(axis=0)
        lag = int(np.argmax(cc))
        if lag > n // 2:
            lag -= n
        per.append(lag * stride)
    per = np.array(per, dtype=np.float64)
    # 平滑（5 点滑窗）
    if len(per) > 7:
        ker = np.ones(5) / 5
        per = np.convolve(np.pad(per, (2, 2), mode='edge'), ker, 'valid')
    cum = np.cumsum(per)
    # 插值回每一帧
    idx = np.array([s[0] for s in strips])
    full = np.interp(np.arange(len(frs)), idx, cum)
    return full


def plan_zoom(cum, width=1952, cap=1.35):
    rng = float(cum.max() - cum.min())
    if rng <= 0:
        return 1.0, 0.0
    z = width / max(width - rng, width / cap) + 0.005
    return min(z, cap), rng


def affine_for(i, cum, zoom, w_out=1920, h_out=1080, w_in=1952, h_in=1120):
    """输出(x,y) 采样输入 x' = (x−960)·1.01667/z + 976 + o_i；y 同理并入原 1101/裁切几何。
    zoom>1 为放大（窗口变窄）。o 为该帧背景相对基准的漂移（已居中）。"""
    o = float(cum[i])
    sx = 1.01667 / zoom
    sy = 1.01730 / zoom
    c = 976.0 + o - 960.0 * sx
    f = 559.5 - 540.0 * sy
    return (sx, 0.0, c, 0.0, sy, f)
