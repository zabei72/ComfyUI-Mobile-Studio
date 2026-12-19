"""浪白 NovelAI Studio 风格预设只读适配器（纯标准库，零 torch 依赖）。

从 %APPDATA%\\novelai-image-desktop\\novelai-image-desktop.json 读取风格提示词，
严格尊重 stylePromptPresetGroups 分组顺序与 stylePromptPresetSort 排序方式，
并提供安全的本地预览图解析接口。若本机未安装浪白软件，则静默返回空列表。
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional

USER_DATA = os.path.join(
    os.environ.get("APPDATA", os.path.expanduser("~")),
    "novelai-image-desktop",
)
STUDIO_SETTINGS = os.path.join(USER_DATA, "novelai-image-desktop.json")
PREVIEW_ROOT = os.path.join(USER_DATA, "style-prompt-previews")

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
MAX_PREVIEW = 9
EMPTY_CHOICE = "（风格库为空或未找到软件配置）"

_cache: dict = {"mtime": None, "options": None, "entries": {}}


def _as_float(value):
    """安全将排序数值字段转为 float，缺失或非法时返回 None。"""
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _sort_presets(presets, sort_mode="custom", groups=None):
    """按浪白软件的分组顺序（stylePromptPresetGroups）与排序方式重排预设列表。"""
    group_list = groups if isinstance(groups, list) else []
    group_rank = {
        str(g).strip(): idx
        for idx, g in enumerate(group_list)
        if isinstance(g, str) and g.strip()
    }
    fallback_group_rank = len(group_rank)

    indexed = []
    for orig_idx, preset in enumerate(presets or []):
        if not isinstance(preset, dict) or not preset.get("prompt"):
            continue
        group = (preset.get("group") or "Default").strip()
        g_rank = group_rank.get(group, fallback_group_rank)
        indexed.append((orig_idx, g_rank, preset))

    mode = str(sort_mode or "custom").strip().lower()

    if mode in ("usage", "usagecount", "mostused", "most_used"):
        indexed.sort(key=lambda item: (
            item[1],
            -(_as_float(item[2].get("usageCount")) or 0.0),
            item[0],
        ))
    elif mode == "rating":
        indexed.sort(key=lambda item: (
            item[1],
            -(_as_float(item[2].get("rating")) or 0.0),
            item[0],
        ))
    elif mode in ("name", "name_asc"):
        indexed.sort(key=lambda item: (
            item[1],
            str(item[2].get("name") or "未命名").strip().lower(),
            item[0],
        ))
    elif mode in ("newest", "created_desc", "createdat"):
        # Timsort 稳定排序：先按创建时间降序（同时间按原索引升序），再按分组升序
        indexed.sort(key=lambda item: item[0])
        indexed.sort(key=lambda item: str(item[2].get("createdAt") or ""), reverse=True)
        indexed.sort(key=lambda item: item[1])
    elif mode in ("oldest", "created_asc"):
        indexed.sort(key=lambda item: (
            item[1],
            str(item[2].get("createdAt") or ""),
            item[0],
        ))
    else:
        def _custom_key(item):
            orig_idx, g_rank, preset = item
            order = _as_float(preset.get("sortOrder"))
            return (g_rank, 0 if order is not None else 1, order if order is not None else 0.0, orig_idx)

        indexed.sort(key=_custom_key)

    return [item[2] for item in indexed]


def _read_presets():
    """读取风格预设，按 settings 文件修改时间缓存。"""
    try:
        stamp = os.path.getmtime(STUDIO_SETTINGS)
    except OSError:
        _cache.update({"mtime": None, "options": [EMPTY_CHOICE], "entries": {}})
        return _cache["options"]

    if _cache["mtime"] == stamp and _cache["options"] is not None:
        return _cache["options"]

    try:
        with open(STUDIO_SETTINGS, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        settings = data.get("settings") or {}
        presets = settings.get("stylePromptPresets") or []
        groups = settings.get("stylePromptPresetGroups") or []
        sort_mode = settings.get("stylePromptPresetSort") or "custom"
    except (OSError, ValueError):
        presets, groups, sort_mode = [], [], "custom"

    presets = _sort_presets(presets, sort_mode=sort_mode, groups=groups)

    options, entries, used = [], {}, set()
    for preset in presets:
        if not isinstance(preset, dict) or not preset.get("prompt"):
            continue
        name = (preset.get("name") or "未命名").strip()
        group = (preset.get("group") or "Default").strip()
        label = f"{group} / {name}"
        if label in used:
            label = f"{label} #{str(preset.get('id', ''))[:6]}"
        used.add(label)
        options.append(label)
        entries[label] = {
            "id": str(preset.get("id") or ""),
            "name": name,
            "group": group,
            "prompt": str(preset["prompt"]),
            "rating": preset.get("rating", 0),
            "usageCount": preset.get("usageCount", 0),
            "previewImages": preset.get("previewImages") or [],
        }

    if not options:
        options = [EMPTY_CHOICE]

    _cache.update({"mtime": stamp, "options": options, "entries": entries})
    return options


def _entries():
    _read_presets()
    return _cache["entries"]


def _preset_directory(preset_id: str) -> Optional[str]:
    """只允许访问风格预览根目录下的合法子目录，严格防路径穿越。"""
    raw = str(preset_id or "")
    if not raw or any(ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for ch in raw):
        return None
    root = Path(PREVIEW_ROOT).resolve()
    target = (root / raw).resolve()
    if target.parent != root or not target.is_dir():
        return None
    return str(target)


def _preview_files(preset_id: str):
    """按 manifest 顺序返回 [(文件名, 绝对路径)]，最多 9 张。"""
    directory = _preset_directory(preset_id)
    if directory is None:
        return []

    ordered, seen = [], set()
    manifest = os.path.join(directory, "manifest.json")
    try:
        with open(manifest, "r", encoding="utf-8") as handle:
            rows = (json.load(handle) or {}).get("images") or []
        for row in rows:
            hint = str((row or {}).get("filePath") or "")
            stem = os.path.splitext(os.path.basename(hint))[0]
            if not stem:
                continue
            for name in os.listdir(directory):
                base, ext = os.path.splitext(name)
                if base == stem and ext.lower() in IMAGE_EXTS and name not in seen:
                    ordered.append(name)
                    seen.add(name)
                    break
    except (OSError, ValueError):
        pass

    for name in sorted(os.listdir(directory), key=lambda n: n.lower()):
        if name in seen:
            continue
        if os.path.splitext(name)[1].lower() in IMAGE_EXTS:
            ordered.append(name)
            seen.add(name)

    return [(name, os.path.join(directory, name)) for name in ordered[:MAX_PREVIEW]]


def resolve_preview_file(preset_id: str, filename: str) -> Optional[Path]:
    """安全解析预览图绝对路径，防止路径穿越与非图片扩展名访问。"""
    directory = _preset_directory(preset_id)
    if directory is None:
        return None
    raw_name = str(filename or "").strip()
    if not raw_name or "/" in raw_name or "\\" in raw_name or ".." in raw_name or "\x00" in raw_name:
        return None
    base_dir = Path(directory).resolve()
    target = (base_dir / raw_name).resolve()
    if target.parent != base_dir:
        return None
    if target.suffix.lower() not in IMAGE_EXTS or not target.is_file():
        return None
    return target
