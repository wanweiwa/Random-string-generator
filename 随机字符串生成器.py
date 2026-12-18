#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
熵钥 · 随机字符串生成器
=======================

一个只依赖 Python 标准库（含 tkinter）的桌面小工具：
  * 使用 secrets.SystemRandom（操作系统 CSPRNG）生成随机字符串；
  * 支持标准随机、强密码、易读口令、均衡混排四种随机模式；
  * 可选数字、大写字母、小写字母、常见符号、中文符号，长度 1–10000；
  * 最近参数保存在 <程序目录>/params/default，修改后自动保存；
  * 输出记录保存在 <程序目录>/logs/LOG.txt，只保留最近 10 条；
  * 内置黑色指令终端，支持 .cfg / .config / .help / .reset / .kill 等指令。

运行：  python 随机字符串生成器.py
"""

from __future__ import annotations

import base64
import json
import math
import os
import re
import secrets
import string
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

import tkinter as tk
from tkinter import filedialog, font as tkfont, messagebox, ttk


APP_ICON_BASE64 = (
    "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"
    "AABJRU5ErkJggg=="
)


# ===========================================================================
# 基础常量
# ===========================================================================

APP_TITLE = "熵钥 · 随机字符串生成器"
DEFAULT_PARAM_NAME = "default"
LOG_FILE_NAME = "LOG.txt"
PARAM_SCHEMA_VERSION = 1
MIN_LENGTH = 1
MAX_LENGTH = 10000
LOG_RECORD_LIMIT = 10
PARAM_NAME_MAX_LEN = 100
PARAM_AUTOSAVE_DELAY_MS = 220


def _program_dir() -> Path:
    """程序所在目录（兼容普通脚本与 PyInstaller 打包后的可执行文件）。"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


BASE_DIR = _program_dir()


# ---------------------------------------------------------------------------
# 字符集
# ---------------------------------------------------------------------------

DIGITS = string.digits
UPPERCASE = string.ascii_uppercase
LOWERCASE = string.ascii_lowercase
COMMON_SYMBOLS = string.punctuation  # !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~
CHINESE_SYMBOLS = "".join(
    dict.fromkeys("。，、；：？！“”‘’（）【】《》〈〉「」『』〔〕…—·～￥")
)

CHARSET_KEYS = ("digits", "uppercase", "lowercase", "symbols", "chinese_symbols")
CHARSET_META: dict[str, dict[str, str]] = {
    "digits": {"label": "数字", "short": "数字", "hint": "0-9", "chars": DIGITS},
    "uppercase": {"label": "大写字母", "short": "大写", "hint": "A-Z", "chars": UPPERCASE},
    "lowercase": {"label": "小写字母", "short": "小写", "hint": "a-z", "chars": LOWERCASE},
    "symbols": {"label": "常见符号", "short": "符号", "hint": "~!@#$%?.", "chars": COMMON_SYMBOLS},
    "chinese_symbols": {
        "label": "中文符号",
        "short": "中文",
        "hint": "。，；【】…",
        "chars": CHINESE_SYMBOLS,
    },
}


# ---------------------------------------------------------------------------
# 随机模式
# ---------------------------------------------------------------------------

MODE_ORDER = ("standard", "strong", "readable", "balanced")
MODE_META: dict[str, dict[str, str]] = {
    "standard": {
        "label": "标准随机",
        "tag": "UNIFORM",
        "desc": "按所选字符集等概率生成",
    },
    "strong": {
        "label": "强密码",
        "tag": "GUARANTEE",
        "desc": "长度允许时覆盖全部已启用类别",
    },
    "readable": {
        "label": "易读口令",
        "tag": "LEGIBLE",
        "desc": "剔除 0 O o 1 l I 等易混字符",
    },
    "balanced": {
        "label": "均衡混排",
        "tag": "BALANCED",
        "desc": "各字符类别数量尽可能均衡",
    },
}

AMBIGUOUS_CHARS = frozenset("0Oo1lI")

DEFAULT_PARAMS: dict[str, Any] = {
    "version": PARAM_SCHEMA_VERSION,
    "mode": "strong",
    "digits": True,
    "uppercase": True,
    "lowercase": True,
    "symbols": True,
    "chinese_symbols": False,
    "length": 24,
}


# ---------------------------------------------------------------------------
# 异常与数据类
# ---------------------------------------------------------------------------


class ParamFileError(ValueError):
    """参数文件格式或取值不合法。"""


class EmptyPoolError(ValueError):
    """没有任何可用字符。"""


@dataclass
class GenerationRecord:
    timestamp: str
    params: dict[str, Any]
    output: str


# ===========================================================================
# 纯逻辑：参数校验、随机生成、日志
# ===========================================================================


def make_default_params() -> dict[str, Any]:
    return dict(DEFAULT_PARAMS)


def validate_params(data: Any) -> dict[str, Any]:
    """校验并返回一份只含已知字段的参数副本。"""
    if not isinstance(data, dict):
        raise ParamFileError("参数必须是 JSON 对象")

    mode = data.get("mode")
    if not isinstance(mode, str) or mode not in MODE_META:
        raise ParamFileError("随机模式不合法")

    result: dict[str, Any] = {"version": PARAM_SCHEMA_VERSION, "mode": mode}
    for key in CHARSET_KEYS:
        value = data.get(key)
        if not isinstance(value, bool):
            raise ParamFileError(f"字符集开关 {key} 不合法")
        result[key] = value

    length = data.get("length")
    if isinstance(length, bool) or not isinstance(length, int):
        raise ParamFileError("总字数不合法")
    if not (MIN_LENGTH <= length <= MAX_LENGTH):
        raise ParamFileError("总字数超出范围")
    result["length"] = length
    return result


def load_params_file(path: Path) -> dict[str, Any]:
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ParamFileError("参数文件无法读取") from exc
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, ValueError) as exc:
        raise ParamFileError("参数文件不是合法 JSON") from exc
    return validate_params(data)


def atomic_write_text(path: Path, text: str) -> None:
    """先写临时文件再替换，避免程序中断时留下半个文件。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix=".tmp-", suffix=".tmp", dir=str(path.parent)
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    except BaseException:
        try:
            if temp_path.exists():
                temp_path.unlink()
        except OSError:
            pass
        raise


def save_params_file(path: Path, params: dict[str, Any]) -> None:
    validated = validate_params(params)
    text = json.dumps(validated, ensure_ascii=False, indent=2) + "\n"
    atomic_write_text(Path(path), text)


# ---------------------------------------------------------------------------
# 参数名字（无后缀）
# ---------------------------------------------------------------------------

_INVALID_NAME_CHARS = set('<>:"/\\|?*')
_WINDOWS_RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *{f"COM{i}" for i in range(1, 10)},
    *{f"LPT{i}" for i in range(1, 10)},
}


def is_valid_param_name(name: Any) -> bool:
    """参数名必须是不带后缀的安全文件名（允许中文与内部空格）。"""
    if not isinstance(name, str):
        return False
    if not name or name != name.strip():
        return False
    if len(name) > PARAM_NAME_MAX_LEN:
        return False
    if any(ord(ch) < 32 or ch == "\x7f" for ch in name):
        return False
    if any(ch in _INVALID_NAME_CHARS for ch in name):
        return False
    if "." in name:
        return False
    if name.endswith(" "):
        return False
    if name.upper() in _WINDOWS_RESERVED_NAMES:
        return False
    return True


def extensionless_param_path(path: Path) -> Path:
    """文件对话框返回的名字若带后缀，则截掉后缀（参数文件要求无后缀）。"""
    path = Path(path)
    original = path.name
    stem = original.split(".", 1)[0].strip().rstrip(" .")
    if not stem:
        stem = original.lstrip(".").strip().rstrip(" .")
    if not stem:
        stem = DEFAULT_PARAM_NAME
    if stem.upper() in _WINDOWS_RESERVED_NAMES:
        stem = f"{stem}_param"
    if "." in stem:
        stem = stem.split(".", 1)[0].strip() or DEFAULT_PARAM_NAME
    return path.with_name(stem)


# ---------------------------------------------------------------------------
# 字符集 / 随机数
# ---------------------------------------------------------------------------


def charset_groups(params: dict[str, Any]) -> list[str]:
    """返回启用的字符类别，每类一个字符串（按固定顺序）。"""
    groups: list[str] = []
    readable = params.get("mode") == "readable"
    for key in CHARSET_KEYS:
        if not params.get(key):
            continue
        chars = CHARSET_META[key]["chars"]
        if readable:
            chars = "".join(ch for ch in chars if ch not in AMBIGUOUS_CHARS)
        if chars:
            groups.append(chars)
    return groups


def available_pool(params: dict[str, Any]) -> str:
    return "".join(charset_groups(params))


def entropy_upper_bound_bits(params: dict[str, Any]) -> float:
    """理论上限估算：总字数 × log2(字符池大小)。"""
    pool_size = len(available_pool(params))
    if pool_size <= 1:
        return 0.0
    length = int(params.get("length", 0))
    if length <= 0:
        return 0.0
    return float(length) * math.log2(pool_size)


def generate_string(params: dict[str, Any]) -> str:
    """使用 secrets.SystemRandom（操作系统 CSPRNG）生成字符串。"""
    validated = validate_params(params)
    groups = charset_groups(validated)
    if not groups:
        raise EmptyPoolError("没有可用字符")
    pool = "".join(groups)
    length = validated["length"]
    mode = validated["mode"]
    rng = secrets.SystemRandom()

    if mode in ("standard", "readable"):
        # 每个字符独立、等概率地从字符池抽取；secrets / SystemRandom 使用 os.urandom。
        return "".join(rng.choice(pool) for _ in range(length))

    if mode == "strong":
        # 每个已启用类别先抽一个字符；长度不足时随机挑选尽量多的类别。
        take = min(length, len(groups))
        chosen_groups = rng.sample(groups, take)
        chars = [rng.choice(group) for group in chosen_groups]
        if len(chars) < length:
            chars.extend(rng.choice(pool) for _ in range(length - len(chars)))
        rng.shuffle(chars)
        return "".join(chars)

    if mode == "balanced":
        # 每类数量差不超过 1，再整体安全洗牌。
        count_groups = len(groups)
        base, remainder = divmod(length, count_groups)
        counts = [base] * count_groups
        for index in rng.sample(range(count_groups), remainder):
            counts[index] += 1
        chars: list[str] = []
        for group, count in zip(groups, counts):
            chars.extend(rng.choice(group) for _ in range(count))
        rng.shuffle(chars)
        return "".join(chars)

    # validate_params 已限制 mode，这里只是防御。
    raise ParamFileError("未知随机模式")


# ---------------------------------------------------------------------------
# 日志格式与解析
# ---------------------------------------------------------------------------


def _bool_text(value: bool) -> str:
    return "开" if value else "关"


def _params_log_lines(params: dict[str, Any]) -> list[str]:
    mode = params["mode"]
    lines = [f"随机模式: {MODE_META[mode]['label']} [{mode}]"]
    for key in CHARSET_KEYS:
        lines.append(f"{CHARSET_META[key]['label']}: {_bool_text(bool(params[key]))}")
    lines.append(f"总字数: {params['length']}")
    lines.append(f"字符池大小: {len(available_pool(params))} 个字符")
    lines.append(f"理论熵上限: {entropy_upper_bound_bits(params):.1f} bit")
    return lines


def format_log(params: dict[str, Any], records: list[GenerationRecord]) -> str:
    records = list(records)[:LOG_RECORD_LIMIT]
    lines = [
        "随机字符串生成器 · LOG",
        "随机源: 操作系统 CSPRNG（secrets.SystemRandom / os.urandom）",
        f"说明: 仅保留最近 {LOG_RECORD_LIMIT} 条输出记录，最新记录在最前。",
        "=" * 60,
        "[当前参数]",
        *_params_log_lines(params),
        "=" * 60,
        "",
    ]
    if not records:
        lines.extend(["（暂无输出记录）", ""])
    for index, record in enumerate(records, start=1):
        newest = "  （最新）" if index == 1 else ""
        lines.extend(
            [
                f"[记录 {index}]{newest}",
                f"时间: {record.timestamp}",
                *_params_log_lines(record.params),
                "输出:",
                record.output,
                "-" * 60,
            ]
        )
        if index != len(records):
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


_RECORD_HEADER_RE = re.compile(r"^\[记录\s+(\d+)\](?:\s+（最新）)?\s*$")
_MODE_LOG_RE = re.compile(r"\[(standard|strong|readable|balanced)\]\s*$")


def parse_log_records(text: str) -> list[GenerationRecord]:
    lines = text.splitlines()
    total = len(lines)
    records: list[GenerationRecord] = []
    toggle_labels = {CHARSET_META[key]["label"]: key for key in CHARSET_KEYS}
    i = 0

    while i < total:
        if not _RECORD_HEADER_RE.match(lines[i]):
            i += 1
            continue
        i += 1
        timestamp: str | None = None
        mode: str | None = None
        toggles: dict[str, bool] = {}
        length: int | None = None
        output: str | None = None

        while i < total:
            line = lines[i]
            if _RECORD_HEADER_RE.match(line):
                break
            if line.startswith("时间: "):
                timestamp = line[len("时间: "):].strip()
            elif line.startswith("随机模式: "):
                match = _MODE_LOG_RE.search(line)
                if match:
                    mode = match.group(1)
            elif line.startswith("总字数: "):
                try:
                    length = int(line.split(":", 1)[1].strip())
                except ValueError:
                    length = None
            elif line.startswith("输出:"):
                # 输出不含换行；"输出:" 的下一行固定是一条完整输出。
                if i + 1 < total:
                    output = lines[i + 1]
                    i += 2
                else:
                    i += 1
                break
            else:
                for label, key in toggle_labels.items():
                    if line == f"{label}: 开":
                        toggles[key] = True
                    elif line == f"{label}: 关":
                        toggles[key] = False
            i += 1

        if (
            timestamp
            and mode
            and output is not None
            and length is not None
            and all(key in toggles for key in CHARSET_KEYS)
        ):
            params = {
                "version": PARAM_SCHEMA_VERSION,
                "mode": mode,
                **{key: toggles[key] for key in CHARSET_KEYS},
                "length": length,
            }
            try:
                record = GenerationRecord(timestamp, validate_params(params), output)
            except ParamFileError:
                record = None
            if record is not None:
                records.append(record)

    return records[:LOG_RECORD_LIMIT]


def write_log_file(path: Path, params: dict[str, Any], records: list[GenerationRecord]) -> None:
    atomic_write_text(Path(path), format_log(params, records))


def load_log_records(path: Path) -> list[GenerationRecord]:
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return []
    return parse_log_records(text)


# ===========================================================================
# 界面主题与自定义控件
# ===========================================================================

BG = "#050a13"
BG_TOP = "#070f1b"
PANEL = "#0b182a"
PANEL_ALT = "#0e2137"
PANEL_HOVER = "#122b47"
INSET = "#040911"
BORDER = "#1a3554"
BORDER_SOFT = "#12263e"
TEXT = "#e7f1ff"
TEXT_SOFT = "#a8bdd8"
MUTED = "#7289a8"
FAINT = "#486584"
CYAN = "#22d3ee"
CYAN_BRIGHT = "#67e8f9"
CYAN_DIM = "#0e7a90"
GREEN = "#34d399"
GREEN_BRIGHT = "#6ee7b7"
RED = "#f87171"
AMBER = "#fbbf24"
WHITE = "#f8fbff"
TRACK = "#16304b"


def _first_available(families: set[str], candidates: list[str], fallback: str) -> str:
    for name in candidates:
        if name in families:
            return name
    return fallback


class FontBook:
    def __init__(self, root: tk.Misc) -> None:
        families = set(tkfont.families(root))
        self.ui = _first_available(
            families,
            [
                "Microsoft YaHei UI",
                "Microsoft YaHei",
                "PingFang SC",
                "Noto Sans CJK SC",
                "Segoe UI",
                "DejaVu Sans",
            ],
            "Helvetica",
        )
        self.mono = _first_available(
            families,
            [
                "Cascadia Mono",
                "Cascadia Code",
                "JetBrains Mono",
                "Consolas",
                "Courier New",
                "DejaVu Sans Mono",
            ],
            "Courier",
        )

    def ui_font(self, size: int, weight: str = "normal") -> tuple[str, int, str]:
        return (self.ui, size, weight)

    def mono_font(self, size: int, weight: str = "normal") -> tuple[str, int, str]:
        return (self.mono, size, weight)


def round_rect(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    radius: float,
    **kwargs: Any,
) -> int:
    """在 Canvas 上画圆角矩形（使用平滑多边形近似）。"""
    r = max(0.0, min(radius, (x2 - x1) / 2.0, (y2 - y1) / 2.0))
    points = [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1,
        x2, y1, x2, y1 + r, x2, y1 + r, x2, y2 - r,
        x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2,
        x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r,
        x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(
        points, smooth=True, splinesteps=24, **kwargs
    )


class CanvasButton(tk.Canvas):
    """圆角、可悬停、可键盘操作的按钮。"""

    _STYLES: dict[str, dict[str, str | None]] = {
        "primary": {
            "fill": CYAN,
            "hover": CYAN_BRIGHT,
            "press": "#06b6d4",
            "fg": "#03141f",
            "border": CYAN_BRIGHT,
            "focus": WHITE,
        },
        "secondary": {
            "fill": PANEL_ALT,
            "hover": "#153452",
            "press": "#0a1b2e",
            "fg": TEXT,
            "border": "#214062",
            "focus": CYAN,
        },
        "ghost": {
            "fill": None,
            "hover": "#0d2035",
            "press": "#081727",
            "fg": TEXT_SOFT,
            "border": None,
            "focus": CYAN,
        },
        "terminal": {
            "fill": "#071521",
            "hover": "#0d2637",
            "press": "#040e17",
            "fg": GREEN_BRIGHT,
            "border": "#1d4c58",
            "focus": GREEN,
        },
    }

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        command: Callable[[], None],
        *,
        style: str = "secondary",
        width: int | None = None,
        height: int = 42,
        font: tuple[str, int, str] | None = None,
        padx: int = 20,
        radius: int = 10,
        bg: str | None = None,
    ) -> None:
        self._parent_bg = bg if bg is not None else str(parent.cget("bg"))
        self._font_spec = font or ("Helvetica", 10, "normal")
        self._style = self._STYLES.get(style, self._STYLES["secondary"])
        self._radius = radius
        self._text = text
        self._command = command
        self._height = int(height)
        self._hover = False
        self._pressed = False
        self._focused = False
        font_object = tkfont.Font(font=self._font_spec)
        requested_width = (
            int(width) if width is not None
            else max(80, int(font_object.measure(text) + 2 * padx))
        )
        super().__init__(
            parent,
            width=requested_width,
            height=self._height,
            bg=self._parent_bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            takefocus=1,
        )
        self.bind("<Configure>", self._on_configure)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)
        self.bind("<Return>", self._on_key)
        self.bind("<space>", self._on_key)
        self._draw()

    # ---- 绘制 ---------------------------------------------------------
    def _dimensions(self) -> tuple[int, int]:
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 1:
            width = int(float(self.cget("width")))
        if height <= 1:
            height = int(float(self.cget("height")))
        return width, height

    def _draw(self) -> None:
        width, height = self._dimensions()
        if width <= 1 or height <= 1:
            return
        self.delete("all")
        style = self._style
        fill = style["fill"]
        if fill is None:
            fill = self._parent_bg
        border = style["border"]
        if self._pressed:
            fill = style["press"] or fill
        elif self._hover:
            fill = style["hover"] or fill
        if self._focused:
            border = style["focus"]
        if border:
            round_rect(
                self, 1, 1, width - 1, height - 1, self._radius,
                fill=fill, outline=border, width=1,
            )
        else:
            round_rect(
                self, 1, 1, width - 1, height - 1, self._radius,
                fill=fill, outline="",
            )
        self.create_text(
            width / 2.0,
            height / 2.0,
            text=self._text,
            font=self._font_spec,
            fill=str(style["fg"]),
        )

    # ---- 事件 ---------------------------------------------------------
    def _on_configure(self, _event: tk.Event) -> None:
        self._draw()

    def _on_enter(self, _event: tk.Event) -> None:
        self._hover = True
        self._draw()

    def _on_leave(self, _event: tk.Event) -> None:
        self._hover = False
        self._pressed = False
        self._draw()

    def _on_press(self, _event: tk.Event) -> None:
        self._pressed = True
        self.focus_set()
        self._draw()

    def _on_release(self, event: tk.Event) -> None:
        was_pressed = self._pressed
        self._pressed = False
        self._draw()
        inside = 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height()
        if was_pressed and inside:
            self._command()

    def _on_focus_in(self, _event: tk.Event) -> None:
        self._focused = True
        self._draw()

    def _on_focus_out(self, _event: tk.Event) -> None:
        self._focused = False
        self._draw()

    def _on_key(self, _event: tk.Event) -> str:
        self._command()
        return "break"

    def set_text(self, text: str) -> None:
        if text != self._text:
            self._text = text
            self._draw()


class ToggleSwitch(tk.Canvas):
    def __init__(
        self,
        parent: tk.Misc,
        value: bool,
        command: Callable[[bool], None] | None = None,
        *,
        bg: str = PANEL,
    ) -> None:
        self._value = bool(value)
        self._command = command
        self._bg = bg
        self._hover = False
        self._focused = False
        super().__init__(
            parent,
            width=48,
            height=28,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            takefocus=1,
        )
        self.bind("<Button-1>", self._on_click)
        self.bind("<Return>", self._on_key)
        self.bind("<space>", self._on_key)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)
        self.bind("<Configure>", lambda _e: self._draw())
        self._draw()

    def _draw(self) -> None:
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 1:
            width = 48
        if height <= 1:
            height = 28
        self.delete("all")
        if self._focused:
            round_rect(
                self, 1, 1, width - 1, height - 1, 13,
                fill="", outline=CYAN, width=1,
            )
        track_fill = CYAN if self._value else "#1b314b"
        border = CYAN_BRIGHT if self._value else "#304c6b"
        if self._hover:
            border = CYAN_BRIGHT
            if not self._value:
                track_fill = "#213d5e"
        round_rect(
            self, 3, 4, width - 3, height - 4, 10,
            fill=track_fill, outline=border, width=1,
        )
        knob_x = 35.0 if self._value else 13.0
        cy = height / 2.0
        self.create_oval(
            knob_x - 8, cy - 8, knob_x + 8, cy + 8,
            fill=WHITE, outline="",
        )

    def _on_click(self, _event: tk.Event) -> None:
        self.focus_set()
        self.toggle()

    def _on_key(self, _event: tk.Event) -> str:
        self.toggle()
        return "break"

    def _on_enter(self, _event: tk.Event) -> None:
        self._hover = True
        self._draw()

    def _on_leave(self, _event: tk.Event) -> None:
        self._hover = False
        self._draw()

    def _on_focus_in(self, _event: tk.Event) -> None:
        self._focused = True
        self._draw()

    def _on_focus_out(self, _event: tk.Event) -> None:
        self._focused = False
        self._draw()

    def toggle(self) -> None:
        self.set(not self._value, notify=True)

    def set(self, value: bool, notify: bool = False) -> None:
        value = bool(value)
        if value == self._value:
            return
        self._value = value
        self._draw()
        if notify and self._command is not None:
            self._command(self._value)


class ModeCard(tk.Canvas):
    def __init__(
        self,
        parent: tk.Misc,
        mode: str,
        command: Callable[[str], None],
        fonts: FontBook,
        *,
        bg: str = BG,
        height: int = 74,
        width: int = 380,
    ) -> None:
        self._mode = mode
        self._command = command
        self._fonts = fonts
        self._parent_bg = bg
        self._selected = False
        self._hover = False
        self._focused = False
        self._height_px = height
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            takefocus=1,
        )
        self.bind("<Button-1>", self._on_click)
        self.bind("<Return>", self._on_key)
        self.bind("<space>", self._on_key)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)
        self.bind("<Configure>", lambda _e: self._draw())
        self._draw()

    def _draw(self) -> None:
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 1:
            width = int(float(self.cget("width")))
        if height <= 1:
            height = int(float(self.cget("height")))
        if width <= 1 or height <= 1:
            return
        self.delete("all")
        meta = MODE_META[self._mode]
        fill = "#0d2c42" if self._selected else "#0b1a2d"
        border = CYAN if self._selected else BORDER
        if self._hover:
            fill = "#103249" if self._selected else "#0f2439"
            border = CYAN_BRIGHT if self._selected else "#2a4f78"
        if self._focused:
            border = CYAN_BRIGHT
        round_rect(
            self, 1, 1, width - 1, height - 1, 12,
            fill=fill, outline=border, width=1,
        )

        # 单选圆点
        cx = 24
        cy = height / 2.0
        self.create_oval(
            cx - 8, cy - 8, cx + 8, cy + 8,
            outline=CYAN if self._selected else "#3d5e83", width=2,
        )
        if self._selected:
            self.create_oval(
                cx - 3.5, cy - 3.5, cx + 3.5, cy + 3.5,
                fill=CYAN, outline="",
            )

        title_color = CYAN_BRIGHT if self._selected else TEXT
        desc_color = "#9dbbd6" if self._selected else MUTED
        self.create_text(
            46, height * 0.32,
            text=meta["label"], anchor="w",
            font=self._fonts.ui_font(11, "bold"), fill=title_color,
        )
        self.create_text(
            46, height * 0.69,
            text=meta["desc"], anchor="w",
            font=self._fonts.ui_font(9), fill=desc_color,
        )
        self.create_text(
            width - 16, height * 0.32,
            text=meta["tag"], anchor="e",
            font=self._fonts.mono_font(7, "bold"),
            fill=CYAN_DIM if self._selected else FAINT,
        )

    def _on_click(self, _event: tk.Event) -> None:
        self.focus_set()
        self._command(self._mode)

    def _on_key(self, _event: tk.Event) -> str:
        self._command(self._mode)
        return "break"

    def _on_enter(self, _event: tk.Event) -> None:
        self._hover = True
        self._draw()

    def _on_leave(self, _event: tk.Event) -> None:
        self._hover = False
        self._draw()

    def _on_focus_in(self, _event: tk.Event) -> None:
        self._focused = True
        self._draw()

    def _on_focus_out(self, _event: tk.Event) -> None:
        self._focused = False
        self._draw()

    def set_selected(self, selected: bool) -> None:
        selected = bool(selected)
        if selected == self._selected:
            return
        self._selected = selected
        self._draw()


class NeonSlider(tk.Canvas):
    def __init__(
        self,
        parent: tk.Misc,
        *,
        minimum: int,
        maximum: int,
        value: int,
        command: Callable[[int], None],
        bg: str = PANEL,
        width: int = 420,
        height: int = 40,
    ) -> None:
        self.minimum = int(minimum)
        self.maximum = int(maximum)
        self._value = int(value)
        self._command = command
        self._bg = bg
        self._dragging = False
        self._hover = False
        self._focused = False
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            takefocus=1,
        )
        self.bind("<Configure>", lambda _e: self._draw())
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)
        self.bind("<MouseWheel>", self._on_mousewheel)
        self.bind("<Left>", lambda _e: self._step(-1))
        self.bind("<Right>", lambda _e: self._step(1))
        self.bind("<Prior>", lambda _e: self._step(-100))
        self.bind("<Next>", lambda _e: self._step(100))
        self.bind("<Home>", lambda _e: self._set_value(self.minimum, notify=True, redraw=True) or "break")
        self.bind("<End>", lambda _e: self._set_value(self.maximum, notify=True, redraw=True) or "break")
        self._draw()

    def _bounds(self) -> tuple[int, int]:
        width = self.winfo_width()
        if width <= 1:
            width = int(float(self.cget("width")))
        x1 = 12
        x2 = max(x1 + 1, width - 12)
        return x1, x2

    def _value_to_x(self, value: int) -> float:
        x1, x2 = self._bounds()
        span = self.maximum - self.minimum
        if span <= 0:
            return float(x1)
        ratio = (value - self.minimum) / span
        return x1 + max(0.0, min(1.0, ratio)) * (x2 - x1)

    def _x_to_value(self, x: float) -> int:
        x1, x2 = self._bounds()
        if x2 <= x1:
            return self.minimum
        ratio = (x - x1) / (x2 - x1)
        ratio = max(0.0, min(1.0, ratio))
        value = self.minimum + ratio * (self.maximum - self.minimum)
        return int(round(value))

    def _draw(self) -> None:
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 1:
            width = int(float(self.cget("width")))
        if height <= 1:
            height = 40
        if width <= 1 or height <= 1:
            return
        self.delete("all")
        x1, x2 = self._bounds()
        cy = height / 2.0 - 1.0

        # 四分之一刻度，增加“仪表”感。
        for fraction in (0.0, 0.25, 0.5, 0.75, 1.0):
            tx = x1 + (x2 - x1) * fraction
            self.create_line(
                tx, cy + 10, tx, cy + 14,
                fill="#223f61", width=1,
            )

        self.create_line(
            x1, cy, x2, cy,
            fill=TRACK, width=5, capstyle=tk.ROUND,
        )
        thumb_x = self._value_to_x(self._value)
        if thumb_x > x1 + 0.5:
            self.create_line(
                x1, cy, thumb_x, cy,
                fill=CYAN, width=5, capstyle=tk.ROUND,
            )
        outer_color = CYAN_BRIGHT if (self._hover or self._focused) else CYAN
        self.create_oval(
            thumb_x - 9, cy - 9, thumb_x + 9, cy + 9,
            fill="#0a2437", outline=outer_color, width=2,
        )
        self.create_oval(
            thumb_x - 4, cy - 4, thumb_x + 4, cy + 4,
            fill=outer_color, outline="",
        )

    def _set_from_x(self, x: float) -> None:
        value = self._x_to_value(x)
        self._set_value(value, notify=True, redraw=self._value != value)

    def _set_value(self, value: int, *, notify: bool, redraw: bool) -> str:
        value = int(max(self.minimum, min(self.maximum, int(value))))
        changed = value != self._value
        if changed:
            self._value = value
        if redraw or changed:
            self._draw()
        if notify and changed and self._command is not None:
            self._command(self._value)
        return "break"

    def set_value(self, value: int, notify: bool = False) -> None:
        self._set_value(value, notify=notify, redraw=True)

    def _step(self, delta: int) -> str:
        if self._focused:
            self._set_value(self._value + delta, notify=True, redraw=True)
        else:
            self._set_value(self._value + delta, notify=True, redraw=True)
        return "break"

    def _on_press(self, event: tk.Event) -> None:
        self.focus_set()
        self._dragging = True
        self._set_from_x(event.x)

    def _on_drag(self, event: tk.Event) -> None:
        if self._dragging:
            self._set_from_x(event.x)

    def _on_release(self, _event: tk.Event) -> None:
        self._dragging = False

    def _on_mousewheel(self, event: tk.Event) -> str:
        if not event.delta:
            return "break"
        step = 10 if (event.state & 0x0001) else 1
        direction = 1 if event.delta > 0 else -1
        self._set_value(self._value + step * direction, notify=True, redraw=True)
        return "break"

    def _on_enter(self, _event: tk.Event) -> None:
        self._hover = True
        self._draw()

    def _on_leave(self, _event: tk.Event) -> None:
        self._hover = False
        self._draw()

    def _on_focus_in(self, _event: tk.Event) -> None:
        self._focused = True
        self._draw()

    def _on_focus_out(self, _event: tk.Event) -> None:
        self._focused = False
        self._draw()


# ===========================================================================
# 指令终端
# ===========================================================================


class CommandConsole(tk.Toplevel):
    """黑色 cmd 风格指令窗口。"""

    HELP_LINES = [
        ".help                             显示全部指令",
        ".cfg load <参数名字>              读取参数",
        ".config load <参数名字>           读取参数（同上）",
        ".cfg save <参数名字>              保存当前参数",
        ".config save <参数名字>           保存当前参数（同上）",
        ".reset                            重置所有参数与日志",
        ".zisha                            快速关闭程序",
        ".zs                               快速关闭程序",
        ".kill                             快速关闭程序",
        ".crash                            快速关闭程序",
    ]

    def __init__(self, app: "RandomStringApp") -> None:
        super().__init__(app.root)
        self.app = app
        self.title("指令终端")
        self.configure(bg="#000000")
        self._history: list[str] = []
        self._history_index = 0
        self._closed = False
        self._focus_job: str | None = None
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda _e: self.close())
        self.bind("<Return>", self._on_return)
        self.bind("<KP_Enter>", self._on_return)

        width, height = 760, 470
        self.update_idletasks()
        self.minsize(540, 320)
        root = app.root
        root.update_idletasks()
        x = root.winfo_rootx() + max(0, (root.winfo_width() - width) // 2)
        y = root.winfo_rooty() + max(0, (root.winfo_height() - height) // 2)
        x = max(0, min(x, self.winfo_screenwidth() - width))
        y = max(0, min(y, self.winfo_screenheight() - height - 60))
        self.geometry(f"{width}x{height}+{x}+{y}")
        self._focus_job = self.after(60, self.focus_input)

    def _build_ui(self) -> None:
        fonts = self.app.fonts
        frame = tk.Frame(self, bg="#000000")
        frame.pack(fill="both", expand=True)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        output_frame = tk.Frame(frame, bg="#000000")
        output_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 0))
        output_frame.grid_rowconfigure(0, weight=1)
        output_frame.grid_columnconfigure(0, weight=1)

        self.output = tk.Text(
            output_frame,
            bg="#000000",
            fg="#e5e7eb",
            insertbackground=GREEN,
            selectbackground="#155e75",
            selectforeground=WHITE,
            bd=0,
            highlightthickness=0,
            wrap="word",
            height=1,  # 让输出区随窗口伸缩，不能把底部输入行挤出可见区域。
            font=fonts.mono_font(11),
            padx=12,
            pady=10,
            state="disabled",
        )
        self.output.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            output_frame,
            orient="vertical",
            command=self.output.yview,
            style="Console.Vertical.TScrollbar",
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.output.configure(yscrollcommand=scrollbar.set)

        self.output.tag_configure("prompt", foreground=CYAN)
        self.output.tag_configure("ok", foreground=GREEN)
        self.output.tag_configure("error", foreground="#ff5757")
        self.output.tag_configure("muted", foreground="#8b98a8")
        self.output.tag_configure("help", foreground="#e5e7eb")
        self.output.tag_configure("banner", foreground="#6b7b8d")
        self.output.bind("<ButtonRelease-1>", self._focus_entry_after_click)

        # 固定底部输入行：有可见边框，避免黑底黑字导致“输入框消失”。
        input_frame = tk.Frame(
            frame, bg="#07111c",
            highlightbackground="#1c4058", highlightthickness=1,
        )
        input_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(8, 10))
        input_frame.grid_columnconfigure(1, weight=1)
        tk.Label(
            input_frame, text="> ", bg="#07111c", fg=GREEN,
            font=fonts.mono_font(11, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=(10, 0), pady=5)
        self.entry = tk.Entry(
            input_frame,
            bg="#07111c",
            fg="#f3f4f6",
            insertbackground=GREEN,
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=fonts.mono_font(11),
        )
        self.entry.grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=5, ipady=4)
        tk.Label(
            input_frame, text="Enter 执行", bg="#07111c", fg=FAINT,
            font=fonts.mono_font(8),
        ).grid(row=0, column=2, sticky="e", padx=(0, 10))
        self.entry.bind("<Return>", self._on_return)
        self.entry.bind("<KP_Enter>", self._on_return)
        self.entry.bind("<Up>", self._on_history_up)
        self.entry.bind("<Down>", self._on_history_down)

        self._write(
            "随机字符串生成器 · 指令终端\n"
            "输入 .help 查看全部指令（指令不区分大小写）\n",
            "banner",
        )

    def _focus_entry_after_click(self, _event: tk.Event) -> None:
        """点击黑色输出区后也能直接继续输入指令。"""
        try:
            self.entry.focus_set()
        except tk.TclError:
            pass

    def focus_input(self) -> None:
        if self._focus_job is not None:
            try:
                self.after_cancel(self._focus_job)
            except tk.TclError:
                pass
            self._focus_job = None
        if self._closed:
            return
        try:
            self.deiconify()
            self.lift()
            # 先激活顶层窗口，再激活输入框；Windows 上仅 focus_force Entry 偶尔不够。
            self.focus_force()
            self.entry.focus_set()
        except tk.TclError:
            pass
        if not self._closed:
            # 窗口刚映射时再补一次焦点，避免首次打开后直接打字没有反应。
            self._focus_job = self.after(160, self._ensure_entry_focus)

    def _ensure_entry_focus(self) -> None:
        self._focus_job = None
        if self._closed:
            return
        try:
            if self.focus_get() is not self.entry:
                self.lift()
                self.focus_force()
                self.entry.focus_set()
        except tk.TclError:
            pass

    def cancel_focus_job(self) -> None:
        if self._focus_job is not None:
            try:
                self.after_cancel(self._focus_job)
            except tk.TclError:
                pass
            self._focus_job = None

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self.cancel_focus_job()
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.app._console_closed(self)
        try:
            self.destroy()
        except tk.TclError:
            pass

    def _write(self, text: str, tag: str | None = None) -> None:
        if self._closed:
            return
        if not text.endswith("\n"):
            text += "\n"
        try:
            self.output.configure(state="normal")
            self.output.insert("end", text, (tag,) if tag else ())
            self.output.see("end")
            self.output.configure(state="disabled")
        except tk.TclError:
            pass

    def _echo(self, raw: str) -> None:
        self._write(f"> {raw}", "prompt")

    def _error(self) -> None:
        self._write("ERROR", "error")

    def _ok(self) -> None:
        self._write("Successful", "ok")

    def _on_return(self, _event: tk.Event) -> str:
        raw = self.entry.get()
        self.entry.delete(0, "end")
        self.execute_command(raw)
        return "break"

    def execute_command(self, raw: str) -> None:
        """执行一行指令（独立方法，便于测试）。"""
        raw = raw.strip()
        if not raw:
            return
        if self._closed:
            return
        self._remember(raw)
        self._echo(raw)

        lower = raw.lower()
        parts = lower.split()
        if not raw.startswith("."):
            self._error()
            return

        command = parts[0]

        if command == ".help":
            if len(parts) != 1:
                self._error()
                return
            self._write("可用指令（不区分大小写）:", "help")
            for line in self.HELP_LINES:
                self._write("  " + line, "help")
            return

        if command in (".cfg", ".config"):
            if len(parts) < 3:
                self._error()
                return
            sub = parts[1]
            if sub not in ("load", "save"):
                self._error()
                return
            # 保留参数名字的原始大小写与内部空格。
            name_parts = raw.split(None, 2)
            if len(name_parts) < 3:
                self._error()
                return
            name = name_parts[2].strip()
            if not is_valid_param_name(name):
                self._error()
                return
            if sub == "load":
                self._command_load(name)
            else:
                self._command_save(name)
            return

        if command == ".reset":
            if len(parts) != 1:
                self._error()
                return
            if self.app.reset_all():
                self._ok()
            else:
                self._error()
            return

        if command in (".zisha", ".zs", ".kill", ".crash"):
            if len(parts) != 1:
                self._error()
                return
            self.app.close_app()
            return

        self._error()

    def _command_load(self, name: str) -> None:
        path = self.app.params_dir / name
        try:
            params = load_params_file(path)
        except ParamFileError:
            self._error()
            return
        if self.app.apply_params(params):
            self._ok()
        else:
            self._error()

    def _command_save(self, name: str) -> None:
        path = self.app.params_dir / name
        try:
            save_params_file(path, self.app.params)
        except (OSError, ParamFileError):
            self._error()
            return
        self._ok()

    def _remember(self, raw: str) -> None:
        if not self._history or self._history[-1] != raw:
            self._history.append(raw)
        self._history_index = len(self._history)

    def _on_history_up(self, _event: tk.Event) -> str:
        if not self._history:
            return "break"
        self._history_index = max(0, self._history_index - 1)
        self._show_history()
        return "break"

    def _on_history_down(self, _event: tk.Event) -> str:
        if not self._history:
            return "break"
        self._history_index = min(len(self._history), self._history_index + 1)
        self._show_history()
        return "break"

    def _show_history(self) -> None:
        self.entry.delete(0, "end")
        if self._history_index < len(self._history):
            self.entry.insert(0, self._history[self._history_index])


# ===========================================================================
# 主程序界面
# ===========================================================================


class RandomStringApp:
    def __init__(self, root: tk.Tk, base_dir: Path | None = None) -> None:
        self.root = root
        self.base_dir = Path(base_dir) if base_dir is not None else BASE_DIR
        self.params_dir = self.base_dir / "params"
        self.logs_dir = self.base_dir / "logs"
        self.params_path = self.params_dir / DEFAULT_PARAM_NAME
        self.log_path = self.logs_dir / LOG_FILE_NAME

        self.params: dict[str, Any] = make_default_params()
        self.records: list[GenerationRecord] = []
        self.last_output = ""
        self.startup_warning: str | None = None

        self.current_page: str | None = None
        self._closing = False
        self._suppress_change = False
        self._autosave_job: str | None = None
        self._autosave_failed = False
        self._feedback_job: str | None = None
        self._copy_job: str | None = None
        self._output_focus_job: str | None = None
        self._length_dialog: LengthDialog | None = None
        self._console: CommandConsole | None = None

        self.fonts = FontBook(root)
        self._setup_window()
        self._setup_styles()
        self._load_or_initialize_storage()

        self.pages: dict[str, tk.Frame] = {}
        self.mode_cards: dict[str, ModeCard] = {}
        self.switches: dict[str, ToggleSwitch] = {}
        self.start_chips: dict[str, tk.Label] = {}
        self._output_meta_labels: dict[str, tk.Label] = {}

        self._build_ui()
        self._sync_options_from_state()
        self.show_page("start")

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)
        self.root.bind("<Escape>", self._handle_escape)

        if self.startup_warning:
            self._start_feedback(self.startup_warning, AMBER, 8000)

    # ------------------------------------------------------------------
    # 窗口与存储初始化
    # ------------------------------------------------------------------
    def _setup_window(self) -> None:
        self.root.title(APP_TITLE)
        self.root.configure(bg=BG)
        # 内嵌 64×64 PNG 图标，避免依赖额外的 .ico 文件。
        try:
            self._window_icon = tk.PhotoImage(data=APP_ICON_BASE64)
            self.root.iconphoto(True, self._window_icon)
        except tk.TclError:
            self._window_icon = None
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = min(1040, max(900, screen_w - 80))
        height = min(720, max(640, screen_h - 120))
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(900, 640)

    def _setup_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Dark.Vertical.TScrollbar",
            background=PANEL_ALT,
            troughcolor=INSET,
            bordercolor=INSET,
            arrowcolor=CYAN_DIM,
            lightcolor=PANEL_ALT,
            darkcolor=PANEL_ALT,
            relief="flat",
        )
        style.map(
            "Dark.Vertical.TScrollbar",
            background=[("active", BORDER), ("pressed", CYAN_DIM)],
        )
        style.configure(
            "Console.Vertical.TScrollbar",
            background="#172433",
            troughcolor="#000000",
            bordercolor="#000000",
            arrowcolor="#4b647d",
            lightcolor="#172433",
            darkcolor="#172433",
            relief="flat",
        )
        style.map(
            "Console.Vertical.TScrollbar",
            background=[("active", "#24384f"), ("pressed", "#2d4a66")],
        )

    def _load_or_initialize_storage(self) -> None:
        try:
            self.params_dir.mkdir(parents=True, exist_ok=True)
            self.logs_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise RuntimeError("无法创建 params / logs 文件夹") from exc

        defaults = make_default_params()
        if self.params_path.exists():
            try:
                self.params = load_params_file(self.params_path)
            except ParamFileError:
                self.params = defaults
                self.startup_warning = "最近参数文件损坏，已回退为默认参数"
        else:
            self.params = defaults
            try:
                save_params_file(self.params_path, self.params)
            except (OSError, ParamFileError) as exc:
                raise RuntimeError("无法创建最近参数文件") from exc

        self.records = load_log_records(self.log_path)
        try:
            write_log_file(self.log_path, self.params, self.records)
        except OSError as exc:
            raise RuntimeError("无法写入日志文件") from exc

    # ------------------------------------------------------------------
    # 顶层结构
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self._build_topbar()
        separator = tk.Frame(self.root, bg=BORDER_SOFT, height=1)
        separator.grid(row=1, column=0, sticky="ew")

        self.page_container = tk.Frame(self.root, bg=BG)
        self.page_container.grid(row=2, column=0, sticky="nsew")
        self.page_container.grid_rowconfigure(0, weight=1)
        self.page_container.grid_columnconfigure(0, weight=1)

        self._build_start_page()
        self._build_options_page()
        self._build_output_page()

    def _build_topbar(self) -> None:
        bar = tk.Frame(self.root, bg=BG_TOP, height=58)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)

        inner = tk.Frame(bar, bg=BG_TOP)
        inner.pack(fill="both", expand=True, padx=44)

        brand = tk.Frame(inner, bg=BG_TOP)
        brand.pack(side="left", pady=11)
        icon = tk.Canvas(
            brand, width=34, height=34, bg=BG_TOP,
            highlightthickness=0, bd=0,
        )
        icon.pack(side="left")
        # 锁形标志：圆角底座 + 锁环 + 锁体 + 锁孔。
        round_rect(
            icon, 1, 1, 33, 33, 9,
            fill="#0b2233", outline="#1f566b", width=1,
        )
        icon.create_arc(
            11, 7, 23, 21, start=0, extent=180,
            style=tk.ARC, outline=CYAN, width=2,
        )
        icon.create_line(11, 14, 11, 17, fill=CYAN, width=2)
        icon.create_line(23, 14, 23, 17, fill=CYAN, width=2)
        round_rect(
            icon, 9, 16, 25, 27, 4,
            fill=CYAN, outline=CYAN, width=1,
        )
        icon.create_oval(15, 19, 19, 23, fill=BG_TOP, outline="")
        icon.create_line(17, 22, 17, 25, fill=BG_TOP, width=2)

        tk.Label(
            brand, text="熵钥", bg=BG_TOP, fg=TEXT,
            font=self.fonts.ui_font(14, "bold"),
        ).pack(side="left", padx=(10, 0))
        tk.Label(
            brand, text="·", bg=BG_TOP, fg=FAINT,
            font=self.fonts.ui_font(10),
        ).pack(side="left", padx=8)
        tk.Label(
            brand, text="随机字符串生成器", bg=BG_TOP, fg=MUTED,
            font=self.fonts.ui_font(9),
        ).pack(side="left")

        badge = tk.Frame(
            inner, bg="#0a1b29",
            highlightbackground="#1b4653", highlightthickness=1,
        )
        badge.pack(side="right", pady=16)
        dot = tk.Canvas(
            badge, width=8, height=8, bg="#0a1b29",
            highlightthickness=0, bd=0,
        )
        dot.pack(side="left", padx=(9, 6), pady=5)
        dot.create_oval(1, 1, 7, 7, fill=GREEN, outline="")
        tk.Label(
            badge, text="CSPRNG · secrets", bg="#0a1b29", fg=CYAN_BRIGHT,
            font=self.fonts.mono_font(8, "bold"),
        ).pack(side="left", padx=(0, 9), pady=4)

    # ------------------------------------------------------------------
    # 开始页
    # ------------------------------------------------------------------
    def _build_start_page(self) -> None:
        page = tk.Frame(self.page_container, bg=BG)
        page.grid(row=0, column=0, sticky="nsew")
        self.pages["start"] = page

        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(0, weight=1)
        page.grid_rowconfigure(2, weight=1)

        body = tk.Frame(page, bg=BG)
        body.grid(row=1, column=0, sticky="ew", padx=48)
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, minsize=336, weight=0)

        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="nw", padx=(0, 28))

        tk.Label(
            left, text="CRYPTOGRAPHIC RANDOM STRING GENERATOR",
            bg=BG, fg=CYAN, font=self.fonts.mono_font(8, "bold"),
        ).pack(anchor="w")
        tk.Label(
            left, text="随机字符串生成器",
            bg=BG, fg=TEXT, font=self.fonts.ui_font(32, "bold"),
        ).pack(anchor="w", pady=(8, 2))
        tk.Label(
            left, text="密码学安全  ·  系统熵源  ·  不可预测",
            bg=BG, fg=TEXT_SOFT, font=self.fonts.ui_font(10),
        ).pack(anchor="w")
        tk.Label(
            left,
            text="使用 Python secrets 与操作系统 CSPRNG 生成口令、密钥、令牌和测试字符串。每次输出都由系统熵源驱动。",
            bg=BG, fg=MUTED, font=self.fonts.ui_font(9),
            justify="left", wraplength=400,
        ).pack(anchor="w", pady=(12, 0))

        start_row = tk.Frame(left, bg=BG)
        start_row.pack(anchor="w", pady=(20, 0))
        start_button = CanvasButton(
            start_row, "开始  →", self._go_to_options,
            style="primary", width=214, height=54,
            font=self.fonts.ui_font(12, "bold"), radius=13,
        )
        start_button.pack(side="left")
        tk.Label(
            start_row, text="进入后设置随机模式、\n字符集与总字数",
            bg=BG, fg=MUTED, font=self.fonts.ui_font(8),
            justify="left",
        ).pack(side="left", padx=(14, 0))

        tk.Label(
            left, text="参数与终端", bg=BG, fg=TEXT_SOFT,
            font=self.fonts.ui_font(9, "bold"),
        ).pack(anchor="w", pady=(18, 7))

        tools = tk.Frame(
            left, bg=PANEL, highlightbackground=BORDER, highlightthickness=1,
        )
        tools.pack(anchor="w", fill="x")
        tools_row = tk.Frame(tools, bg=PANEL)
        tools_row.pack(fill="x", padx=14, pady=(12, 6))
        CanvasButton(
            tools_row, "导入参数", self._prompt_import,
            height=40, padx=16, font=self.fonts.ui_font(9, "bold"),
        ).pack(side="left", padx=(0, 8))
        CanvasButton(
            tools_row, "导出参数", lambda: self._prompt_export(save_as=False),
            height=40, padx=16, font=self.fonts.ui_font(9, "bold"),
        ).pack(side="left", padx=(0, 8))
        CanvasButton(
            tools_row, "另存参数", lambda: self._prompt_export(save_as=True),
            height=40, padx=16, font=self.fonts.ui_font(9, "bold"),
        ).pack(side="left")

        tools_row2 = tk.Frame(tools, bg=PANEL)
        tools_row2.pack(fill="x", padx=14, pady=(0, 12))
        CanvasButton(
            tools_row2, ">_  指令", self._open_console,
            style="terminal", height=40, padx=16,
            font=self.fonts.mono_font(9, "bold"),
        ).pack(side="left", padx=(0, 8))
        CanvasButton(
            tools_row2, "退出", self.close_app,
            style="ghost", height=40, padx=14,
            font=self.fonts.ui_font(9),
        ).pack(side="left")

        self.start_feedback = tk.Label(
            left, text="就绪 · 参数修改后自动保存", bg=BG, fg=MUTED,
            font=self.fonts.ui_font(8), justify="left", wraplength=430,
        )
        self.start_feedback.pack(anchor="w", pady=(9, 0))

        tk.Label(
            left,
            text="参数与日志自动保存在本程序目录的 params/ 与 logs/ 文件夹；"
                 "日志只保留最近 10 条输出记录。",
            bg=BG, fg=FAINT, font=self.fonts.ui_font(8),
            justify="left", wraplength=430,
        ).pack(anchor="w", pady=(5, 0))

        # 右侧：当前参数摘要卡片
        card = tk.Frame(
            body, bg=PANEL, highlightbackground=BORDER, highlightthickness=1,
        )
        card.grid(row=0, column=1, sticky="new")
        card_inner = tk.Frame(card, bg=PANEL)
        card_inner.pack(fill="both", expand=True, padx=18, pady=16)

        card_header = tk.Frame(card_inner, bg=PANEL)
        card_header.pack(fill="x")
        tk.Label(
            card_header, text="当前参数", bg=PANEL, fg=TEXT,
            font=self.fonts.ui_font(10, "bold"),
        ).pack(side="left")
        tk.Label(
            card_header, text="ACTIVE PROFILE", bg=PANEL, fg=CYAN_DIM,
            font=self.fonts.mono_font(7, "bold"),
        ).pack(side="right")

        self.start_mode_label = tk.Label(
            card_inner, text="强密码", bg=PANEL, fg=CYAN_BRIGHT,
            font=self.fonts.ui_font(20, "bold"),
        )
        self.start_mode_label.pack(anchor="w", pady=(10, 8))

        chips = tk.Frame(card_inner, bg=PANEL)
        chips.pack(anchor="w")
        for key in CHARSET_KEYS:
            chip = tk.Label(
                chips, text=CHARSET_META[key]["short"],
                bg="#0a1627", fg=FAINT,
                font=self.fonts.ui_font(8, "bold"),
                padx=7, pady=3, highlightthickness=1,
                highlightbackground=BORDER_SOFT,
            )
            chip.pack(side="left", padx=(0, 5))
            self.start_chips[key] = chip

        tk.Frame(card_inner, bg=BORDER_SOFT, height=1).pack(fill="x", pady=13)

        stats = tk.Frame(card_inner, bg=PANEL)
        stats.pack(fill="x")
        stats.grid_columnconfigure(1, weight=1)
        stat_rows = [
            ("总字数", "start_len_label"),
            ("字符池", "start_pool_label"),
            ("理论熵上限", "start_entropy_label"),
        ]
        for row, (caption, attr) in enumerate(stat_rows):
            tk.Label(
                stats, text=caption, bg=PANEL, fg=MUTED,
                font=self.fonts.ui_font(8),
            ).grid(row=row, column=0, sticky="w", pady=3)
            value = tk.Label(
                stats, text="—", bg=PANEL, fg=TEXT,
                font=self.fonts.mono_font(9, "bold"),
            )
            value.grid(row=row, column=1, sticky="e", pady=3)
            setattr(self, attr, value)

        tk.Frame(card_inner, bg=BORDER_SOFT, height=1).pack(fill="x", pady=13)

        info = tk.Frame(card_inner, bg=PANEL)
        info.pack(fill="x")
        info.grid_columnconfigure(1, weight=1)
        info_rows = [
            ("最近参数", "start_params_label"),
            ("日志", "start_log_label"),
            ("最近输出", "start_last_output_label"),
            ("自动保存", "start_autosave_label"),
        ]
        for row, (caption, attr) in enumerate(info_rows):
            tk.Label(
                info, text=caption, bg=PANEL, fg=MUTED,
                font=self.fonts.ui_font(8),
            ).grid(row=row, column=0, sticky="w", pady=3)
            value = tk.Label(
                info, text="—", bg=PANEL, fg=TEXT_SOFT,
                font=self.fonts.mono_font(8),
            )
            value.grid(row=row, column=1, sticky="e", pady=3)
            setattr(self, attr, value)

    # ------------------------------------------------------------------
    # 选项页
    # ------------------------------------------------------------------
    def _section_title(self, parent: tk.Misc, title: str, kicker: str) -> tk.Frame:
        frame = tk.Frame(parent, bg=BG)
        bar = tk.Frame(frame, bg=CYAN, width=3, height=16)
        bar.pack(side="left", padx=(0, 8))
        bar.pack_propagate(False)
        tk.Label(
            frame, text=title, bg=BG, fg=TEXT,
            font=self.fonts.ui_font(12, "bold"),
        ).pack(side="left")
        tk.Label(
            frame, text=kicker, bg=BG, fg=CYAN_DIM,
            font=self.fonts.mono_font(7, "bold"),
        ).pack(side="right")
        return frame

    def _build_options_page(self) -> None:
        page = tk.Frame(self.page_container, bg=BG)
        page.grid(row=0, column=0, sticky="nsew")
        self.pages["options"] = page
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(0, weight=1)
        page.grid_rowconfigure(2, weight=1)

        wrap = tk.Frame(page, bg=BG)
        wrap.grid(row=1, column=0, sticky="ew", padx=40)

        header = tk.Frame(wrap, bg=BG)
        header.pack(fill="x")
        CanvasButton(
            header, "← 返回", self._go_to_start,
            style="ghost", height=34, padx=10,
            font=self.fonts.ui_font(9),
        ).pack(side="left")
        title_box = tk.Frame(header, bg=BG)
        title_box.pack(side="left", padx=(14, 0))
        tk.Label(
            title_box, text="生成设置", bg=BG, fg=TEXT,
            font=self.fonts.ui_font(18, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header, text="STEP 2 / 3", bg=BG, fg=FAINT,
            font=self.fonts.mono_font(8, "bold"),
        ).pack(side="right", pady=(8, 0))

        body = tk.Frame(wrap, bg=BG)
        body.pack(fill="x", pady=(8, 0))
        body.grid_columnconfigure(0, weight=5)
        body.grid_columnconfigure(1, weight=6)

        # 左列：随机模式（列内置顶，同时横向铺满所在列）
        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="new", padx=(0, 24))
        self._section_title(left, "随机模式", "MODE").pack(fill="x", pady=(0, 8))
        for mode in MODE_ORDER:
            card = ModeCard(
                left, mode, self._on_mode_selected, self.fonts,
                bg=BG, height=74, width=330,
            )
            card.pack(fill="x", pady=4)
            self.mode_cards[mode] = card

        # 右列：字符集 + 总字数
        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="new")
        self._section_title(right, "字符集", "CHARSET").pack(fill="x", pady=(0, 8))

        switch_panel = tk.Frame(
            right, bg=PANEL, highlightbackground=BORDER, highlightthickness=1,
        )
        switch_panel.pack(fill="x")
        switch_grid = tk.Frame(switch_panel, bg=PANEL)
        switch_grid.pack(fill="x", padx=14, pady=(10, 12))
        for column in range(3):
            switch_grid.grid_columnconfigure(column, weight=1)
        for index, key in enumerate(CHARSET_KEYS):
            row, column = divmod(index, 3)
            item = tk.Frame(switch_grid, bg=PANEL)
            item.grid(row=row, column=column, sticky="w", pady=5)
            switch = ToggleSwitch(
                item, bool(self.params[key]),
                command=lambda value, k=key: self._on_charset_toggled(k, value),
                bg=PANEL,
            )
            switch.pack(side="left")
            text_box = tk.Frame(item, bg=PANEL)
            text_box.pack(side="left", padx=(5, 0))
            label = tk.Label(
                text_box, text=CHARSET_META[key]["label"],
                bg=PANEL, fg=TEXT, font=self.fonts.ui_font(9, "bold"),
                cursor="hand2",
            )
            label.pack(anchor="w")
            hint_font = (
                self.fonts.ui_font(8)
                if key == "chinese_symbols"  # Consolas 不含部分中文标点字形，需用中文字体。
                else self.fonts.mono_font(8)
            )
            hint = tk.Label(
                text_box, text=CHARSET_META[key]["hint"],
                bg=PANEL, fg=MUTED, font=hint_font,
                cursor="hand2",
            )
            hint.pack(anchor="w")
            label.bind("<Button-1>", lambda _e, s=switch: self._label_toggle(s))
            hint.bind("<Button-1>", lambda _e, s=switch: self._label_toggle(s))
            self.switches[key] = switch

        self._section_title(right, "总字数", "LENGTH").pack(fill="x", pady=(16, 8))
        length_panel = tk.Frame(
            right, bg=PANEL, highlightbackground=BORDER, highlightthickness=1,
        )
        length_panel.pack(fill="x")
        length_inner = tk.Frame(length_panel, bg=PANEL)
        length_inner.pack(fill="x", padx=16, pady=(10, 8))

        length_top = tk.Frame(length_inner, bg=PANEL)
        length_top.pack(fill="x")
        self.length_value_label = tk.Label(
            length_top, text=str(self.params["length"]),
            bg=PANEL, fg=CYAN,
            font=self.fonts.mono_font(26, "bold"),
        )
        self.length_value_label.pack(side="left")
        tk.Label(
            length_top, text="字符", bg=PANEL, fg=TEXT_SOFT,
            font=self.fonts.ui_font(9),
        ).pack(side="left", anchor="s", pady=(0, 7), padx=(6, 0))
        CanvasButton(
            length_top, "更改", self._open_length_dialog,
            style="secondary", height=32, padx=14,
            font=self.fonts.ui_font(9, "bold"),
        ).pack(side="right", pady=(2, 0))

        self.length_slider = NeonSlider(
            length_inner, minimum=MIN_LENGTH, maximum=MAX_LENGTH,
            value=int(self.params["length"]),
            command=self._on_slider_changed, bg=PANEL,
            width=240, height=40,
        )
        self.length_slider.pack(fill="x", pady=(0, 0))

        endpoints = tk.Frame(length_inner, bg=PANEL)
        endpoints.pack(fill="x", padx=2)
        tk.Label(
            endpoints, text=str(MIN_LENGTH), bg=PANEL, fg=MUTED,
            font=self.fonts.mono_font(8),
        ).pack(side="left")
        tk.Label(
            endpoints, text="拖动滑块 · 滚轮微调", bg=PANEL, fg=FAINT,
            font=self.fonts.ui_font(8),
        ).pack(side="left", expand=True)
        tk.Label(
            endpoints, text=str(MAX_LENGTH), bg=PANEL, fg=MUTED,
            font=self.fonts.mono_font(8),
        ).pack(side="right")

        footer = tk.Frame(wrap, bg=BG)
        footer.pack(fill="x", pady=(14, 0))
        footer.grid_columnconfigure(0, weight=1)

        summary_box = tk.Frame(footer, bg=BG)
        summary_box.grid(row=0, column=0, sticky="w")
        self.options_summary = tk.Label(
            summary_box, text="", bg=BG, fg=CYAN,
            font=self.fonts.mono_font(9, "bold"),
        )
        self.options_summary.pack(anchor="w")
        self.options_subsummary = tk.Label(
            summary_box, text="", bg=BG, fg=MUTED,
            font=self.fonts.ui_font(8),
        )
        self.options_subsummary.pack(anchor="w", pady=(3, 0))
        CanvasButton(
            footer, "输出  →", self._generate_to_output,
            style="primary", width=190, height=48,
            font=self.fonts.ui_font(12, "bold"), radius=12,
        ).grid(row=0, column=1, sticky="e")

    # ------------------------------------------------------------------
    # 输出页
    # ------------------------------------------------------------------
    def _build_output_page(self) -> None:
        page = tk.Frame(self.page_container, bg=BG)
        page.grid(row=0, column=0, sticky="nsew")
        self.pages["output"] = page
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)

        header = tk.Frame(page, bg=BG)
        header.grid(row=0, column=0, sticky="ew", padx=40, pady=(14, 8))
        CanvasButton(
            header, "← 返回设置", lambda: self.show_page("options"),
            style="ghost", height=34, padx=10,
            font=self.fonts.ui_font(9),
        ).pack(side="left")
        title_box = tk.Frame(header, bg=BG)
        title_box.pack(side="left", padx=(14, 0))
        tk.Label(
            title_box, text="生成结果", bg=BG, fg=TEXT,
            font=self.fonts.ui_font(18, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header, text="STEP 3 / 3", bg=BG, fg=FAINT,
            font=self.fonts.mono_font(8, "bold"),
        ).pack(side="right", pady=(8, 0))

        main = tk.Frame(page, bg=BG)
        main.grid(row=1, column=0, sticky="nsew", padx=40, pady=(0, 16))
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        meta = tk.Frame(main, bg=BG)
        meta.grid(row=0, column=0, sticky="w", pady=(0, 10))
        meta_specs = [
            ("mode", "MODE"),
            ("length", "LENGTH"),
            ("pool", "POOL"),
            ("entropy", "ENTROPY"),
            ("time", "TIME"),
        ]
        for key, title in meta_specs:
            chip = tk.Frame(
                meta, bg=PANEL, highlightbackground=BORDER_SOFT, highlightthickness=1,
            )
            chip.pack(side="left", padx=(0, 8))
            tk.Label(
                chip, text=title, bg=PANEL, fg=CYAN_DIM,
                font=self.fonts.mono_font(7, "bold"),
            ).pack(side="left", padx=(8, 6), pady=4)
            value = tk.Label(
                chip, text="—", bg=PANEL, fg=TEXT,
                font=self.fonts.ui_font(9, "bold"),
            )
            value.pack(side="left", padx=(0, 8), pady=4)
            self._output_meta_labels[key] = value

        result_shell = tk.Frame(
            main, bg=PANEL, highlightbackground=BORDER, highlightthickness=1,
        )
        result_shell.grid(row=1, column=0, sticky="nsew")
        result_shell.grid_rowconfigure(1, weight=1)
        result_shell.grid_columnconfigure(0, weight=1)

        result_header = tk.Frame(result_shell, bg=PANEL)
        result_header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=(10, 6))
        tk.Label(
            result_header, text="OUTPUT", bg=PANEL, fg=CYAN,
            font=self.fonts.mono_font(8, "bold"),
        ).pack(side="left")
        tk.Label(
            result_header, text="生成结果 · 可手动选择复制", bg=PANEL, fg=MUTED,
            font=self.fonts.ui_font(8),
        ).pack(side="left", padx=(10, 0))
        self.result_char_count = tk.Label(
            result_header, text="0 字符", bg=PANEL, fg=FAINT,
            font=self.fonts.mono_font(8),
        )
        self.result_char_count.pack(side="right")

        text_shell = tk.Frame(result_shell, bg=INSET)
        text_shell.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 14))
        text_shell.grid_rowconfigure(0, weight=1)
        text_shell.grid_columnconfigure(0, weight=1)
        self.output_text = tk.Text(
            text_shell,
            bg=INSET,
            fg="#d8f8ea",
            insertbackground=CYAN,
            selectbackground="#155e75",
            selectforeground=WHITE,
            relief="flat",
            bd=0,
            highlightthickness=0,
            wrap="char",
            font=self.fonts.mono_font(13),
            padx=20,
            pady=18,
            height=1,
            spacing1=1,
            spacing3=5,
        )
        self.output_text.grid(row=0, column=0, sticky="nsew")
        output_scroll = ttk.Scrollbar(
            text_shell, orient="vertical", command=self.output_text.yview,
            style="Dark.Vertical.TScrollbar",
        )
        output_scroll.grid(row=0, column=1, sticky="ns")
        self.output_text.configure(yscrollcommand=output_scroll.set)
        self.output_text.bind("<Key>", self._on_output_key)
        self.output_text.bind("<<Paste>>", lambda _e: "break")
        self.output_text.bind("<<Cut>>", lambda _e: "break")
        self.output_text.bind("<<Clear>>", lambda _e: "break")
        self.output_text.bind("<Button-3>", self._show_output_menu)

        self.output_menu = tk.Menu(
            self.root, tearoff=0, bg=PANEL, fg=TEXT,
            activebackground=CYAN, activeforeground="#03141f",
            bd=0,
        )
        self.output_menu.add_command(label="复制选中", command=self._copy_selection_to_clipboard)
        self.output_menu.add_command(label="复制全部", command=self._copy_output_clicked)
        self.output_menu.add_command(label="全选", command=self._select_all_output)

        footer = tk.Frame(main, bg=BG)
        footer.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        footer.grid_columnconfigure(0, weight=1)
        tk.Label(
            footer,
            text="手动复制：拖动选中文本后按 Ctrl+C，或右键打开菜单。",
            bg=BG, fg=MUTED, font=self.fonts.ui_font(8),
        ).grid(row=0, column=0, sticky="w")
        actions = tk.Frame(footer, bg=BG)
        actions.grid(row=0, column=1, sticky="e")
        self.copy_button = CanvasButton(
            actions, "复制结果", self._copy_output_clicked,
            style="primary", width=134, height=42,
            font=self.fonts.ui_font(10, "bold"), radius=11,
        )
        self.copy_button.pack(side="left", padx=(0, 8))
        CanvasButton(
            actions, "重新生成", self._generate_to_output,
            style="secondary", width=120, height=42,
            font=self.fonts.ui_font(10), radius=11,
        ).pack(side="left", padx=(0, 8))
        CanvasButton(
            actions, "返回首页", self._go_to_start,
            style="ghost", height=42, padx=10,
            font=self.fonts.ui_font(9),
        ).pack(side="left")

    # ------------------------------------------------------------------
    # 输出文本只读交互
    # ------------------------------------------------------------------
    def _on_output_key(self, event: tk.Event) -> str | None:
        key = event.keysym
        ctrl = bool(event.state & 0x0004)
        shift = bool(event.state & 0x0001)
        alt = bool(event.state & 0x0008)

        if ctrl and not alt and key.lower() == "c":
            self._copy_selection_to_clipboard()
            return "break"
        if ctrl and not alt and key.lower() == "a":
            self._select_all_output()
            return "break"
        if key == "Tab":
            target = self.output_text.tk_focusPrev() if shift else self.output_text.tk_focusNext()
            if target is not None:
                target.focus_set()
            return "break"
        if key in ("Left", "Right", "Up", "Down", "Home", "End", "Prior", "Next") and not alt:
            return None
        if ctrl and not alt and key in ("Left", "Right", "Home", "End"):
            return None
        return "break"

    def _copy_selection_to_clipboard(self) -> None:
        try:
            text = self.output_text.get("sel.first", "sel.last")
        except tk.TclError:
            return
        if not text:
            return
        self._set_clipboard(text)

    def _set_clipboard(self, text: str) -> None:
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.root.update_idletasks()
        except tk.TclError:
            pass

    def _select_all_output(self) -> None:
        try:
            self.output_text.tag_add("sel", "1.0", "end-1c")
            self.output_text.mark_set("insert", "1.0")
            self.output_text.see("1.0")
            self.output_text.focus_set()
        except tk.TclError:
            pass

    def _show_output_menu(self, event: tk.Event) -> str:
        try:
            self.output_menu.tk_popup(event.x_root, event.y_root)
        finally:
            try:
                self.output_menu.grab_release()
            except tk.TclError:
                pass
        return "break"

    def _copy_output_clicked(self) -> None:
        if not self.last_output:
            return
        self._set_clipboard(self.last_output)
        self.copy_button.set_text("已复制")
        if self._copy_job is not None:
            try:
                self.root.after_cancel(self._copy_job)
            except tk.TclError:
                pass
        self._copy_job = self.root.after(1400, self._reset_copy_button)

    def _reset_copy_button(self) -> None:
        self._copy_job = None
        try:
            self.copy_button.set_text("复制结果")
        except tk.TclError:
            pass

    def _focus_output_text(self) -> None:
        self._output_focus_job = None
        if self.current_page != "output":
            return
        try:
            self.output_text.focus_set()
        except tk.TclError:
            pass

    # ------------------------------------------------------------------
    # 页面切换与反馈
    # ------------------------------------------------------------------
    def show_page(self, name: str) -> None:
        if name not in self.pages:
            return
        if self._autosave_job is not None:
            self._flush_autosave()
        self.pages[name].tkraise()
        self.current_page = name
        if name == "start":
            self.refresh_start_view()
            if self._autosave_failed:
                self._start_feedback(
                    "自动保存失败：无法写入 params/ 或 logs/ 文件夹", RED, 0,
                )
            else:
                # 若后台自动保存已恢复，清掉此前隐藏在开始页的失败提示。
                try:
                    if str(self.start_feedback.cget("text")).startswith("自动保存失败"):
                        self._cancel_feedback_job()
                        self._clear_feedback()
                except tk.TclError:
                    pass
        elif name == "options":
            self._update_options_summary()
        elif name == "output":
            if self._output_focus_job is not None:
                try:
                    self.root.after_cancel(self._output_focus_job)
                except tk.TclError:
                    pass
            self._output_focus_job = self.root.after(80, self._focus_output_text)

    def _handle_escape(self, _event: tk.Event) -> str | None:
        if self.current_page == "options":
            self.show_page("start")
            return "break"
        if self.current_page == "output":
            self.show_page("options")
            return "break"
        return None

    def _go_to_start(self) -> None:
        self.show_page("start")

    def _go_to_options(self) -> None:
        self.show_page("options")

    def _start_feedback(self, message: str, color: str = MUTED, timeout: int = 4200) -> None:
        if self._feedback_job is not None:
            try:
                self.root.after_cancel(self._feedback_job)
            except tk.TclError:
                pass
            self._feedback_job = None
        try:
            self.start_feedback.configure(text=message, fg=color)
        except tk.TclError:
            return
        if timeout > 0:
            self._feedback_job = self.root.after(timeout, self._clear_feedback)

    def _clear_feedback(self) -> None:
        self._feedback_job = None
        try:
            self.start_feedback.configure(text="就绪 · 参数修改后自动保存", fg=MUTED)
        except tk.TclError:
            pass

    def _cancel_feedback_job(self) -> None:
        if self._feedback_job is not None:
            try:
                self.root.after_cancel(self._feedback_job)
            except tk.TclError:
                pass
            self._feedback_job = None

    # ------------------------------------------------------------------
    # 读写状态
    # ------------------------------------------------------------------
    def _write_state_files(
        self, params: dict[str, Any], records: list[GenerationRecord],
    ) -> bool:
        try:
            save_params_file(self.params_path, params)
            write_log_file(self.log_path, params, records)
        except (OSError, ParamFileError, UnicodeError):
            return False
        return True

    def _cancel_autosave_job(self) -> None:
        if self._autosave_job is not None:
            try:
                self.root.after_cancel(self._autosave_job)
            except tk.TclError:
                pass
            self._autosave_job = None

    def _schedule_autosave(self) -> None:
        if self._suppress_change or self._closing:
            return
        self._cancel_autosave_job()
        self._autosave_job = self.root.after(PARAM_AUTOSAVE_DELAY_MS, self._do_autosave)

    def _do_autosave(self) -> bool:
        self._autosave_job = None
        if self._closing:
            return False
        if self._write_state_files(self.params, self.records):
            if self._autosave_failed:
                self._autosave_failed = False
                if self.current_page == "start":
                    self._clear_feedback()
                self._update_options_summary()
            if self.current_page == "start":
                self.refresh_start_view()
            return True
        self._note_storage_failure()
        return False

    def _flush_autosave(self) -> bool:
        self._cancel_autosave_job()
        if self._closing:
            return False
        return self._do_autosave()

    def _note_storage_failure(self) -> None:
        self._autosave_failed = True
        self._update_options_summary()
        self.refresh_start_view()
        self._start_feedback(
            "自动保存失败：无法写入 params/ 或 logs/ 文件夹", RED, 0,
        )

    def apply_params(self, params: dict[str, Any]) -> bool:
        """应用一组参数并立即保存最近参数与日志头。失败时不改变界面状态。"""
        try:
            validated = validate_params(params)
        except ParamFileError:
            return False
        if not self._write_state_files(validated, self.records):
            self._note_storage_failure()
            return False
        self._cancel_autosave_job()
        self.params = validated
        self._autosave_failed = False
        self._sync_options_from_state()
        self.refresh_start_view()
        return True

    def reset_all(self) -> bool:
        """重置当前参数与全部日志记录（保留已另存的参数文件）。"""
        defaults = make_default_params()
        if not self._write_state_files(defaults, []):
            self._note_storage_failure()
            return False
        self._cancel_autosave_job()
        self.params = defaults
        self.records = []
        self._autosave_failed = False
        self._sync_options_from_state()
        self.refresh_start_view()
        self._cancel_feedback_job()
        self._clear_feedback()
        return True

    def close_app(self) -> None:
        if self._closing:
            return
        # 关闭前一定要落盘；此时不能先设置 _closing，否则 _flush_autosave 会拒绝写入。
        self._cancel_autosave_job()
        try:
            self._write_state_files(self.params, self.records)
        except Exception:
            pass
        self._closing = True
        for job in (self._feedback_job, self._copy_job, self._output_focus_job):
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except tk.TclError:
                    pass
        if self._console is not None:
            try:
                self._console.cancel_focus_job()
            except tk.TclError:
                pass
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    # ------------------------------------------------------------------
    # 参数变更回调
    # ------------------------------------------------------------------
    def _after_params_changed(self) -> None:
        self._update_options_summary()
        self.refresh_start_view()
        self._schedule_autosave()

    def _on_mode_selected(self, mode: str) -> None:
        if self._suppress_change or mode == self.params["mode"]:
            return
        self.params["mode"] = mode
        for key, card in self.mode_cards.items():
            card.set_selected(key == mode)
        self._after_params_changed()

    def _label_toggle(self, switch: ToggleSwitch) -> None:
        switch.toggle()

    def _on_charset_toggled(self, key: str, value: bool) -> None:
        if self._suppress_change:
            return
        self.params[key] = bool(value)
        self._after_params_changed()

    def _on_slider_changed(self, value: int) -> None:
        if self._suppress_change:
            return
        self._commit_length(int(value), from_slider=True)

    def _commit_length(self, value: int, *, from_slider: bool = False) -> None:
        if self._suppress_change:
            return
        value = int(value)
        if not (MIN_LENGTH <= value <= MAX_LENGTH):
            return
        if value == self.params["length"]:
            self.length_value_label.configure(text=str(value))
            if not from_slider:
                self.length_slider.set_value(value)
            return
        self.params["length"] = value
        self.length_value_label.configure(text=str(value))
        if not from_slider:
            self.length_slider.set_value(value)
        self._after_params_changed()

    def _sync_mode_cards(self) -> None:
        for key, card in self.mode_cards.items():
            card.set_selected(key == self.params["mode"])

    def _sync_options_from_state(self) -> None:
        """把 self.params 同步到所有控件，不触发回调。"""
        previous = self._suppress_change
        self._suppress_change = True
        try:
            self._sync_mode_cards()
            for key, switch in self.switches.items():
                switch.set(bool(self.params[key]))
            self.length_slider.set_value(int(self.params["length"]))
            self.length_value_label.configure(text=str(self.params["length"]))
        finally:
            self._suppress_change = previous
        self._update_options_summary()

    def _update_options_summary(self) -> None:
        if not hasattr(self, "options_summary"):
            return
        groups = charset_groups(self.params)
        pool_size = sum(len(group) for group in groups)
        if pool_size == 0:
            self.options_summary.configure(text="未选择任何可用字符集", fg=AMBER)
            self.options_subsummary.configure(
                text="请至少开启一个字符集开关后再输出", fg=AMBER,
            )
            return
        self.options_summary.configure(
            text=f"字符池 {pool_size} 字符  ·  理论熵上限 {entropy_upper_bound_bits(self.params):.1f} bit",
            fg=CYAN,
        )
        if self._autosave_failed:
            self.options_subsummary.configure(
                text="自动保存失败：无法写入 params/ 或 logs/ 文件夹", fg=RED,
            )
            return
        hint = "随机源 CSPRNG（secrets） · 输出自动记录至 logs/LOG.txt"
        color = MUTED
        mode = self.params["mode"]
        if mode in ("strong", "balanced") and self.params["length"] < len(groups):
            if mode == "strong":
                hint = f"强密码模式：当前长度小于已启用类别数（{len(groups)}），将只覆盖部分类别"
            else:
                hint = f"均衡混排：当前长度小于已启用类别数（{len(groups)}），将只出现部分类别"
            color = AMBER
        self.options_subsummary.configure(text=hint, fg=color)

    def refresh_start_view(self) -> None:
        if not hasattr(self, "start_mode_label"):
            return
        self.start_mode_label.configure(text=MODE_META[self.params["mode"]]["label"])
        for key, chip in self.start_chips.items():
            active = bool(self.params[key])
            if active:
                chip.configure(
                    bg="#0e3347", fg=CYAN_BRIGHT, highlightbackground="#1c5d70",
                )
            else:
                chip.configure(
                    bg="#0a1627", fg=FAINT, highlightbackground=BORDER_SOFT,
                )
        groups = charset_groups(self.params)
        pool_size = sum(len(group) for group in groups)
        self.start_len_label.configure(text=str(self.params["length"]))
        self.start_pool_label.configure(text=f"{pool_size} 字符")
        if pool_size:
            self.start_entropy_label.configure(
                text=f"{entropy_upper_bound_bits(self.params):.1f} bit",
            )
        else:
            self.start_entropy_label.configure(text="—")
        self.start_params_label.configure(text=self._describe_path(self.params_path))
        self.start_log_label.configure(
            text=f"{self._describe_path(self.log_path)} · {len(self.records)} 条",
        )
        if self.records:
            self.start_last_output_label.configure(text=self.records[0].timestamp)
        else:
            self.start_last_output_label.configure(text="暂无输出")
        if self._autosave_failed:
            self.start_autosave_label.configure(text="失败", fg=RED)
        else:
            self.start_autosave_label.configure(text="已开启", fg=GREEN)

    def _describe_path(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.base_dir.resolve()).as_posix()
        except (ValueError, OSError):
            return path.name

    # ------------------------------------------------------------------
    # 长度输入弹窗
    # ------------------------------------------------------------------
    def _open_length_dialog(self) -> None:
        if self._length_dialog is not None:
            try:
                if self._length_dialog.winfo_exists():
                    self._length_dialog.lift()
                    self._length_dialog.focus_force()
                    self._length_dialog.entry.focus_set()
                    return
            except tk.TclError:
                pass
        self._length_dialog = LengthDialog(self)

    def _set_length_from_dialog(self, value: int) -> None:
        self._commit_length(value, from_slider=False)

    # ------------------------------------------------------------------
    # 指令终端
    # ------------------------------------------------------------------
    def _open_console(self) -> None:
        if self._console is not None:
            try:
                if self._console.winfo_exists():
                    self._console.focus_input()
                    return
            except tk.TclError:
                pass
        self._console = CommandConsole(self)

    def _console_closed(self, console: CommandConsole) -> None:
        if self._console is console:
            self._console = None

    # ------------------------------------------------------------------
    # 文件操作
    # ------------------------------------------------------------------
    def _prompt_import(self) -> None:
        chosen = filedialog.askopenfilename(
            parent=self.root,
            title="导入参数",
            initialdir=str(self.params_dir),
            filetypes=[("参数文件（无后缀）", "*"), ("所有文件", "*.*")],
        )
        if not chosen:
            return
        path = Path(chosen)
        try:
            params = load_params_file(path)
        except ParamFileError:
            messagebox.showerror("ERROR", "参数文件无效或无法读取。", parent=self.root)
            return
        if not self.apply_params(params):
            messagebox.showerror("ERROR", "无法保存参数或日志。", parent=self.root)
            return
        self._start_feedback(f"已导入参数：{self._display_name(path)}", GREEN)

    def _prompt_export(self, *, save_as: bool) -> None:
        title = "另存参数" if save_as else "导出参数"
        initial_dir = self.params_dir if save_as else self.base_dir
        chosen = filedialog.asksaveasfilename(
            parent=self.root,
            title=title,
            initialdir=str(initial_dir),
            initialfile=DEFAULT_PARAM_NAME,
            defaultextension="",
            filetypes=[("参数文件（无后缀）", "*"), ("所有文件", "*.*")],
            confirmoverwrite=True,
        )
        if not chosen:
            return
        original = Path(chosen)
        target = extensionless_param_path(original)
        if target != original and target.exists():
            overwrite = messagebox.askyesno(
                "覆盖确认",
                f"参数文件名不带后缀，将保存为：\n{target.name}\n\n目标文件已存在，是否覆盖？",
                parent=self.root,
            )
            if not overwrite:
                return
        try:
            save_params_file(target, self.params)
        except (OSError, ParamFileError):
            messagebox.showerror("ERROR", "参数文件保存失败。", parent=self.root)
            return
        action = "另存" if save_as else "导出"
        self._start_feedback(f"已{action}参数：{self._display_name(target)}", GREEN)

    def _display_name(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.base_dir.resolve()).as_posix()
        except (ValueError, OSError):
            return path.name

    # ------------------------------------------------------------------
    # 生成与显示输出
    # ------------------------------------------------------------------
    def _generate_to_output(self) -> None:
        if self._closing:
            return
        try:
            snapshot = validate_params(self.params)
        except ParamFileError:
            snapshot = None
        if snapshot is None:
            messagebox.showerror("ERROR", "当前参数不合法。", parent=self.root)
            return
        try:
            output = generate_string(snapshot)
        except EmptyPoolError:
            messagebox.showerror("ERROR", "请至少选择一种可用的字符集。", parent=self.root)
            return
        except ParamFileError:
            messagebox.showerror("ERROR", "当前参数不合法。", parent=self.root)
            return

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        record = GenerationRecord(timestamp=timestamp, params=snapshot, output=output)
        new_records = ([record] + self.records)[:LOG_RECORD_LIMIT]

        try:
            save_params_file(self.params_path, snapshot)
            write_log_file(self.log_path, snapshot, new_records)
        except (OSError, ParamFileError, UnicodeError):
            self._autosave_failed = True
            self._update_options_summary()
            self.refresh_start_view()
            messagebox.showerror(
                "ERROR", "无法写入参数或日志文件，本次输出未保存。", parent=self.root,
            )
            return

        self._cancel_autosave_job()
        self._autosave_failed = False
        self.records = new_records
        self.refresh_start_view()
        self._display_output(record)

    def _display_output(self, record: GenerationRecord) -> None:
        params = record.params
        self.last_output = record.output
        try:
            # Consolas 缺少部分中文标点字形；启用中文符号时改用中文字体，避免方框。
            output_font = (
                self.fonts.ui_font(13)
                if params.get("chinese_symbols")
                else self.fonts.mono_font(13)
            )
            self.output_text.configure(font=output_font)
            self.output_text.delete("1.0", "end")
            self.output_text.insert("1.0", record.output)
            self.output_text.edit_reset()
            self.output_text.mark_set("insert", "1.0")
            self.output_text.yview_moveto(0.0)
        except tk.TclError:
            pass

        groups = charset_groups(params)
        pool_size = sum(len(group) for group in groups)
        self._output_meta_labels["mode"].configure(
            text=MODE_META[params["mode"]]["label"],
        )
        self._output_meta_labels["length"].configure(text=f"{params['length']} 字符")
        self._output_meta_labels["pool"].configure(text=f"{pool_size} 字符")
        self._output_meta_labels["entropy"].configure(
            text=f"{entropy_upper_bound_bits(params):.1f} bit",
        )
        self._output_meta_labels["time"].configure(text=record.timestamp)
        self.result_char_count.configure(text=f"{len(record.output)} 字符")
        self.copy_button.set_text("复制结果")
        if self._copy_job is not None:
            try:
                self.root.after_cancel(self._copy_job)
            except tk.TclError:
                pass
            self._copy_job = None
        self.show_page("output")


# ===========================================================================
# 总字数输入弹窗
# ===========================================================================


class LengthDialog(tk.Toplevel):
    def __init__(self, app: RandomStringApp) -> None:
        super().__init__(app.root)
        self.app = app
        self.title("更改总字数")
        self.configure(bg=PANEL)
        self.resizable(False, False)
        self.transient(app.root)
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.bind("<Return>", lambda _e: self._submit())
        self.bind("<KP_Enter>", lambda _e: self._submit())
        self.bind("<Escape>", lambda _e: self._cancel())

        fonts = app.fonts
        container = tk.Frame(self, bg=PANEL)
        container.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(
            container, text="更改总字数", bg=PANEL, fg=TEXT,
            font=fonts.ui_font(14, "bold"),
        ).pack(anchor="w")
        tk.Label(
            container, text="请输入 1 到 10000 之间的整数", bg=PANEL, fg=MUTED,
            font=fonts.ui_font(9),
        ).pack(anchor="w", pady=(4, 12))

        self.entry = tk.Entry(
            container,
            bg=INSET,
            fg=TEXT,
            insertbackground=CYAN,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=CYAN,
            font=fonts.mono_font(16, "bold"),
            justify="center",
            width=12,
        )
        self.entry.pack(anchor="w", ipady=8)
        self.entry.insert(0, str(app.params["length"]))

        tk.Label(
            container, text="非法字符将提示 ERROR:非法字符", bg=PANEL, fg=FAINT,
            font=fonts.ui_font(8),
        ).pack(anchor="w", pady=(6, 14))

        buttons = tk.Frame(container, bg=PANEL)
        buttons.pack(fill="x")
        CanvasButton(
            buttons, "取消", self._cancel,
            style="secondary", height=36, padx=16,
            font=fonts.ui_font(9), bg=PANEL,
        ).pack(side="right", padx=(8, 0))
        CanvasButton(
            buttons, "确定", self._submit,
            style="primary", height=36, padx=18,
            font=fonts.ui_font(9, "bold"), bg=PANEL,
        ).pack(side="right")

        self.update_idletasks()
        width = self.winfo_reqwidth()
        height = self.winfo_reqheight()
        root = app.root
        root.update_idletasks()
        x = root.winfo_rootx() + max(0, (root.winfo_width() - width) // 2)
        y = root.winfo_rooty() + max(0, (root.winfo_height() - height) // 2)
        x = max(0, min(x, self.winfo_screenwidth() - width))
        y = max(0, min(y, self.winfo_screenheight() - height - 60))
        self.geometry(f"+{x}+{y}")
        self.grab_set()
        self.entry.focus_set()
        self.entry.select_range(0, "end")
        self.entry.icursor("end")

    def _error(self, message: str) -> None:
        messagebox.showerror("ERROR", message, parent=self)
        try:
            self.entry.focus_set()
            self.entry.select_range(0, "end")
        except tk.TclError:
            pass

    def _submit(self) -> None:
        if not self.winfo_exists():
            return
        text = self.entry.get().strip()
        if re.fullmatch(r"[0-9]+", text) is None:
            self._error("ERROR:非法字符")
            return
        digits = text.lstrip("0")
        if not digits or len(digits) > 5:
            self._error("ERROR:范围应为 1-10000")
            return
        value = int(digits)
        if value < MIN_LENGTH or value > MAX_LENGTH:
            self._error("ERROR:范围应为 1-10000")
            return
        self.app._set_length_from_dialog(value)
        self._close()

    def _cancel(self) -> None:
        self._close()

    def _close(self) -> None:
        try:
            self.grab_release()
        except tk.TclError:
            pass
        try:
            self.destroy()
        except tk.TclError:
            pass


# ===========================================================================
# 程序入口
# ===========================================================================


def main() -> None:
    root = tk.Tk()
    try:
        RandomStringApp(root)
    except Exception as exc:  # 启动阶段给出友好提示，而不是静默退出。
        try:
            root.withdraw()
            messagebox.showerror(
                "启动失败",
                f"程序启动失败：\n{exc}\n\n请确认程序所在目录可以创建 params 与 logs 文件夹并写入文件。",
                parent=root,
            )
        except tk.TclError:
            pass
        try:
            root.destroy()
        except tk.TclError:
            pass
        return
    root.mainloop()


if __name__ == "__main__":
    main()
