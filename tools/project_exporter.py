#!/usr/bin/env python3
"""
project_exporter.py - AI Project Exporter
=========================================

ابزار استخراج دقیق پروژه برای هوش مصنوعی (جایگزین حرفه‌ای‌تر برای ابزارهایی مثل Repomix).

  * پیمایش کامل پروژه با IGNORE_DIRS / IGNORE_EXTS / IGNORE_FILES / .gitignore
  * درخت انتخابی با چک‌باکس کنار هر پوشه و فایل (انتخاب سه‌حالته)
  * شماره‌ی خط دقیق برای هر خط کد، قابل ارجاع به‌صورت  path:LINE
  * خروجی XML / Markdown / JSON / TXT (قابل تقسیم به چند قطعه بر اساس توکن)
  * خروجی RAG (JSONL) با chunk هوشمند (مرز تابع/کلاس) و هم‌پوشانی
  * خروجی فایل‌به‌فایل + INDEX.xml + REPO_MAP.md برای Agentهایی مثل Cline / Cursor / Aider
  * حذف خودکار اسرار (رمز، توکن، کلید خصوصی) بدون تغییر شماره‌ی خطوط

اجرا (فایل را در ریشه‌ی پروژه بگذارید):
    python project_exporter.py                    # رابط گرافیکی (نیازمند PySide6)
    python project_exporter.py --format xml --out _ai_export --max-tokens 60000
    python project_exporter.py --list             # فقط درخت و آمار
    python project_exporter.py --help

هسته‌ی برنامه فقط از کتابخانه‌ی استاندارد استفاده می‌کند؛ فقط رابط گرافیکی به PySide6 نیاز دارد.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import fnmatch
import hashlib
import json
import math
import os
import re
import sys
import tempfile
import threading
from collections.abc import Callable
from dataclasses import dataclass, field, fields
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import quoteattr

APP_NAME = "AI Project Exporter"
APP_VERSION = "1.0.0"
SCHEMA_VERSION = "1"
CONFIG_NAME = ".project_exporter.json"
SELF_RELS = {"project_exporter.py", "tools/project_exporter.py", CONFIG_NAME}
CHARS_PER_TOKEN = 3.5  # تخمین؛ برای متن فارسی/کد مختلط محافظه‌کارانه است
FILE_OVERHEAD = 520  # تخمین سربار تگ‌ها برای هر فایل (کاراکتر)
PART_OVERHEAD = 2400  # تخمین سربار هدر هر قطعه
MIN_TOKENS_PER_PART = 4000

# ----------------------------------------------------------------------------
# تنظیمات
# ----------------------------------------------------------------------------
DEFAULT_IGNORE_DIRS = [
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    "ENV",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".idea",
    ".vscode",
    ".tox",
    ".nox",
    "build",
    "dist",
    "*.egg-info",
    "htmlcov",
    ".cache",
    "logs",
    "reports",
    "_ai_export",
]
DEFAULT_IGNORE_EXTS = [
    ".pyc",
    ".pyo",
    ".pyd",
    ".so",
    ".dll",
    ".exe",
    ".o",
    ".a",
    ".lib",
    ".class",
    ".jar",
    ".db",
    ".sqlite",
    ".sqlite3",
    ".mdb",
    ".zip",
    ".rar",
    ".7z",
    ".tar",
    ".gz",
    ".bz2",
    ".xz",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".ico",
    ".webp",
    ".tif",
    ".tiff",
    ".psd",
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".ttf",
    ".otf",
    ".woff",
    ".woff2",
    ".eot",
    ".mp3",
    ".mp4",
    ".wav",
    ".avi",
    ".mov",
    ".mkv",
    ".bin",
    ".dat",
    ".pkl",
    ".pickle",
    ".npy",
    ".npz",
    ".h5",
    ".onnx",
    ".pt",
    ".log",
    ".lock",
    ".map",
    ".min.js",
    ".min.css",
]
DEFAULT_IGNORE_FILES = [
    ".env",
    ".env.*",
    "!.env.example",
    "!.env.sample",
    "*.pem",
    "*.key",
    "*.pfx",
    "*.p12",
    "id_rsa*",
    "Thumbs.db",
    ".DS_Store",
]


@dataclass
class Settings:
    ignore_dirs: list = field(default_factory=lambda: list(DEFAULT_IGNORE_DIRS))
    ignore_exts: list = field(default_factory=lambda: list(DEFAULT_IGNORE_EXTS))
    ignore_files: list = field(default_factory=lambda: list(DEFAULT_IGNORE_FILES))
    use_gitignore: bool = True
    include_hidden: bool = True
    include_empty: bool = True
    follow_symlinks: bool = False
    max_file_kb: int = 400
    line_numbers: bool = True
    redact_secrets: bool = True
    include_tree: bool = True
    include_symbols: bool = True
    include_guide: bool = True
    max_tokens_per_part: int = 60000  # 0 = بدون تقسیم (یک فایل)
    rag_chunk_lines: int = 80
    rag_overlap_lines: int = 10
    output_dir: str = ""

    @classmethod
    def load(cls, root: Path) -> Settings:
        st = cls()
        p = root / CONFIG_NAME
        if p.is_file():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                data = {}
            for f in fields(cls):
                if f.name in data:
                    cur = getattr(st, f.name)
                    val = data[f.name]
                    if (
                        isinstance(cur, bool)
                        and isinstance(val, bool)
                        or (
                            isinstance(cur, int)
                            and not isinstance(cur, bool)
                            and isinstance(val, int)
                            and not isinstance(val, bool)
                        )
                    ):
                        setattr(st, f.name, val)
                    elif isinstance(cur, list) and isinstance(val, list):
                        setattr(st, f.name, [str(x) for x in val])
                    elif isinstance(cur, str) and isinstance(val, str):
                        setattr(st, f.name, val)
        return st

    def save(self, root: Path) -> None:
        data = {f.name: getattr(self, f.name) for f in fields(self)}
        write_atomic(root / CONFIG_NAME, json.dumps(data, ensure_ascii=False, indent=2))


def split_items(text: str) -> list:
    out = []
    for part in re.split(r"[\n,;]+", text or ""):
        part = part.strip()
        if part and part not in out:
            out.append(part)
    return out


def write_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp_", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.replace(tmp, path)
    except Exception:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


# ----------------------------------------------------------------------------
# مدل داده
# ----------------------------------------------------------------------------
class CancelledError(Exception):
    pass


@dataclass
class FileRecord:
    rel: str
    abs_path: str
    size: int
    status: str = "ok"  # ok | empty | skipped
    reason: str = ""
    language: str = "text"
    lines: list = field(default_factory=list)
    encoding: str = "utf-8"
    bom: bool = False
    eol: str = "lf"
    ends_newline: bool = True
    sha256: str = ""
    sanitized: int = 0
    est_tokens: int = 0
    _sym: tuple | None = None

    @property
    def n_lines(self) -> int:
        return len(self.lines)


@dataclass
class DirNode:
    name: str
    rel: str
    dirs: list = field(default_factory=list)
    files: list = field(default_factory=list)


@dataclass
class ScanResult:
    root: Path
    tree: DirNode | None = None
    files: list = field(default_factory=list)  # FileRecord به ترتیب پیمایش
    skipped: list = field(default_factory=list)  # (rel, reason)
    ignored_dirs: list = field(default_factory=list)  # (rel, reason)
    ignored_files: int = 0

    def by_rel(self) -> dict:
        return {r.rel: r for r in self.files}


@dataclass
class ExportResult:
    folder: Path
    written: list
    parts: int
    n_files: int
    n_lines: int
    est_tokens: int
    warnings: list = field(default_factory=list)


LANG_BY_EXT = {
    ".py": "python",
    ".pyi": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".jsx": "jsx",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".json": "json",
    ".md": "markdown",
    ".toml": "toml",
    ".ini": "ini",
    ".cfg": "ini",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".qss": "css",
    ".sql": "sql",
    ".sh": "bash",
    ".bat": "batch",
    ".cmd": "batch",
    ".ps1": "powershell",
    ".xml": "xml",
    ".ui": "xml",
    ".txt": "text",
    ".mako": "mako",
    ".csv": "csv",
    ".java": "java",
    ".cs": "csharp",
    ".cpp": "cpp",
    ".c": "c",
    ".h": "c",
    ".go": "go",
    ".rs": "rust",
    ".php": "php",
    ".rb": "ruby",
    ".vue": "vue",
    ".env": "dotenv",
}


def language_of(rel: str) -> str:
    name = rel.rsplit("/", 1)[-1]
    if name.lower() in ("dockerfile",):
        return "dockerfile"
    if name.lower() == "makefile":
        return "makefile"
    ext = os.path.splitext(name)[1].lower()
    if name.lower().startswith(".env"):
        return "dotenv"
    return LANG_BY_EXT.get(ext, "text")


def est_tokens_from_chars(chars: int) -> int:
    return int(chars / CHARS_PER_TOKEN) + 1 if chars > 0 else 0


def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n} B"


# ----------------------------------------------------------------------------
# .gitignore (زیرمجموعه‌ی کاربردی از معناشناسی git)
# ----------------------------------------------------------------------------
def _gitignore_regex(pat: str, anchored: bool) -> re.Pattern[str]:
    i, n, out = 0, len(pat), []
    while i < n:
        c = pat[i]
        if c == "*":
            if pat[i : i + 2] == "**":
                prev_slash = i == 0 or pat[i - 1] == "/"
                next_slash = i + 2 == n or pat[i + 2] == "/"
                if prev_slash and next_slash:
                    if i + 2 == n:
                        out.append(".*")
                        i += 2
                    else:
                        out.append("(?:.*/)?")
                        i += 3
                    continue
                out.append("[^/]*")
                i += 2
                continue
            out.append("[^/]*")
            i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        elif c == "[":
            j = pat.find("]", i + 2)
            if j == -1:
                out.append(re.escape(c))
                i += 1
            else:
                body = pat[i + 1 : j]
                if body.startswith("!"):
                    body = "^" + body[1:]
                out.append("[" + body + "]")
                i = j + 1
        elif c == "\\" and i + 1 < n:
            out.append(re.escape(pat[i + 1]))
            i += 2
        else:
            out.append(re.escape(c))
            i += 1
    body = "".join(out)
    return re.compile("^" + (body if anchored else "(?:.*/)?" + body) + "$")


class GitIgnore:
    def __init__(self):
        self.rules = []  # (base_rel, regex, negated, dir_only)
        self._loaded = set()

    def load_dir(self, abs_dir: Path, rel_dir: str) -> None:
        if rel_dir in self._loaded:
            return
        self._loaded.add(rel_dir)
        f = abs_dir / ".gitignore"
        if not f.is_file():
            return
        try:
            text = f.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            return
        for raw in text.splitlines():
            line = re.sub(r"(?<!\\)\s+$", "", raw)
            if not line or line.startswith("#"):
                continue
            neg = False
            if line.startswith("!"):
                neg, line = True, line[1:]
            elif line.startswith("\\!") or line.startswith("\\#"):
                line = line[1:]
            dir_only = line.endswith("/")
            line = line.rstrip("/")
            anchored = "/" in line
            line = line.lstrip("/")
            if not line:
                continue
            self.rules.append((rel_dir, _gitignore_regex(line, anchored), neg, dir_only))

    def ignored(self, rel: str, is_dir: bool) -> bool:
        result = False
        for base, rx, neg, dir_only in self.rules:
            if dir_only and not is_dir:
                continue
            if base:
                if not rel.startswith(base + "/"):
                    continue
                sub = rel[len(base) + 1 :]
            else:
                sub = rel
            if rx.match(sub):
                result = not neg
        return result


# ----------------------------------------------------------------------------
# قوانین IGNORE
# ----------------------------------------------------------------------------
def _norm_ext(e: str) -> str:
    e = e.strip().lower()
    return e if e.startswith(".") else "." + e


class IgnoreRules:
    def __init__(self, st: Settings, exclude_abs=()):
        self.st = st
        self.dirs = [d.strip().lower() for d in st.ignore_dirs if d.strip()]
        self.exts = [_norm_ext(e) for e in st.ignore_exts if e.strip()]
        self.deny = [p.strip().lower() for p in st.ignore_files if p.strip() and not p.startswith("!")]
        self.allow = [p[1:].strip().lower() for p in st.ignore_files if p.startswith("!")]
        self.exclude_abs = {Path(p).resolve() for p in exclude_abs if p}

    @staticmethod
    def _match(pat: str, name_l: str, rel_l: str) -> bool:
        return fnmatch.fnmatchcase(name_l, pat) or fnmatch.fnmatchcase(rel_l, pat)

    def dir_reason(self, rel: str, name: str, abs_path: Path) -> str | None:
        if self.exclude_abs and abs_path.resolve() in self.exclude_abs:
            return "output_dir"
        name_l, rel_l = name.lower(), rel.lower()
        for pat in self.dirs:
            if self._match(pat, name_l, rel_l):
                return f"IGNORE_DIRS:{pat}"
        if not self.st.include_hidden and name.startswith("."):
            return "hidden"
        return None

    def file_reason(self, rel: str, name: str) -> str | None:
        if rel in SELF_RELS:
            return "self"
        name_l, rel_l = name.lower(), rel.lower()
        allowed = any(self._match(p, name_l, rel_l) for p in self.allow)
        if not allowed:
            for pat in self.deny:
                if self._match(pat, name_l, rel_l):
                    return f"IGNORE_FILES:{pat}"
        for ext in self.exts:
            if name_l.endswith(ext):
                return f"IGNORE_EXTS:{ext}"
        if not self.st.include_hidden and name.startswith("."):
            return "hidden"
        return None


# ----------------------------------------------------------------------------
# خواندن فایل
# ----------------------------------------------------------------------------
CTRL_RE = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def decode_bytes(raw: bytes):
    if raw.startswith(b"\xef\xbb\xbf"):
        try:
            return raw[3:].decode("utf-8"), "utf-8", True
        except UnicodeDecodeError:
            pass
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        try:
            return raw.decode("utf-16"), "utf-16", True
        except UnicodeDecodeError:
            pass
    try:
        return raw.decode("utf-8"), "utf-8", False
    except UnicodeDecodeError:
        pass
    try:
        return raw.decode("cp1256"), "cp1256", False
    except UnicodeDecodeError:
        return raw.decode("latin-1"), "latin-1", False


def load_record(path: Path, rel: str, st: Settings) -> FileRecord:
    try:
        size = path.stat().st_size
    except OSError as e:
        return FileRecord(rel, str(path), 0, status="skipped", reason=f"unreadable:{e.__class__.__name__}")
    rec = FileRecord(rel=rel, abs_path=str(path), size=size, language=language_of(rel))
    if size > st.max_file_kb * 1024:
        rec.status, rec.reason = "skipped", f"too_large:{human_size(size)}>{st.max_file_kb}KB"
        return rec
    try:
        raw = path.read_bytes()
    except OSError as e:
        rec.status, rec.reason = "skipped", f"unreadable:{e.__class__.__name__}"
        return rec
    rec.sha256 = hashlib.sha256(raw).hexdigest()
    if not raw:
        rec.status = "empty"
        return rec
    if b"\x00" in raw[:8192] and not raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        rec.status, rec.reason = "skipped", "binary"
        return rec
    text, enc, bom = decode_bytes(raw)
    rec.encoding, rec.bom = enc, bom
    crlf = text.count("\r\n")
    t2 = text.replace("\r\n", "\n")
    lf, cr = t2.count("\n"), t2.count("\r")
    kinds = [k for k, c in (("crlf", crlf), ("lf", lf), ("cr", cr)) if c]
    rec.eol = kinds[0] if len(kinds) == 1 else ("mixed" if kinds else "none")
    t3 = t2.replace("\r", "\n")
    t3, rec.sanitized = CTRL_RE.subn("\ufffd", t3)
    parts = t3.split("\n")
    rec.ends_newline = t3.endswith("\n")
    if rec.ends_newline:
        parts.pop()
    rec.lines = parts
    chars = sum(len(x) for x in parts) + len(parts) * (len(str(len(parts))) + 3)
    rec.est_tokens = est_tokens_from_chars(chars)
    return rec


def scan_project(
    root: Path, st: Settings, progress: Callable | None = None, cancel: threading.Event | None = None
) -> ScanResult:
    root = Path(root).resolve()
    exclude = []
    if st.output_dir:
        exclude.append(st.output_dir)
    rules = IgnoreRules(st, exclude)
    gi = GitIgnore() if st.use_gitignore else None
    res = ScanResult(root=root)
    counter = [0]

    def walk(abs_dir: Path, rel_dir: str) -> DirNode:
        node = DirNode(name=root.name if not rel_dir else abs_dir.name, rel=rel_dir)
        if gi:
            gi.load_dir(abs_dir, rel_dir)
        try:
            entries = sorted(os.scandir(abs_dir), key=lambda e: (not e.is_dir(follow_symlinks=False), e.name.lower()))
        except OSError:
            res.skipped.append((rel_dir or ".", "permission_denied"))
            return node
        for e in entries:
            if cancel is not None and cancel.is_set():
                raise CancelledError()
            rel = f"{rel_dir}/{e.name}" if rel_dir else e.name
            try:
                is_symlink = e.is_symlink()
                is_dir = e.is_dir(follow_symlinks=st.follow_symlinks)
            except OSError:
                continue
            if is_symlink and not st.follow_symlinks:
                res.ignored_files += 1
                continue
            if is_dir:
                reason = rules.dir_reason(rel, e.name, Path(e.path))
                if not reason and gi and gi.ignored(rel, True):
                    reason = "gitignore"
                if reason:
                    res.ignored_dirs.append((rel, reason))
                    continue
                sub = walk(Path(e.path), rel)
                if sub.dirs or sub.files:
                    node.dirs.append(sub)
            else:
                reason = rules.file_reason(rel, e.name)
                if not reason and gi and gi.ignored(rel, False):
                    reason = "gitignore"
                if reason:
                    res.ignored_files += 1
                    continue
                rec = load_record(Path(e.path), rel, st)
                if rec.status == "empty" and not st.include_empty:
                    res.ignored_files += 1
                    continue
                if rec.status == "skipped":
                    res.skipped.append((rel, rec.reason))
                    continue
                node.files.append(rec)
                res.files.append(rec)
                counter[0] += 1
                if progress and counter[0] % 20 == 0:
                    progress(counter[0], 0, rel)
        return node

    res.tree = walk(root, "")
    if progress:
        progress(len(res.files), len(res.files), "scan complete")
    return res


# ----------------------------------------------------------------------------
# حذف اسرار (بدون تغییر شماره‌ی خطوط)
# ----------------------------------------------------------------------------
REDACTED = "***REDACTED***"
ENV_LIKE_EXT = {".env", ".ini", ".cfg", ".conf", ".properties", ".toml", ".yaml", ".yml"}
SECRET_KEY_RE = re.compile(
    r"(PASSWORD|PASSWD|PWD|SECRET|TOKEN|API[_-]?KEY|PRIVATE[_-]?KEY|ACCESS[_-]?KEY|CREDENTIAL)", re.I
)
ENV_ASSIGN_RE = re.compile(r"^(\s*(?:export\s+)?)([A-Za-z0-9_.\-]+)(\s*[=:]\s*)(.*?)(\s*)$")
PLACEHOLDER_RE = re.compile(
    r"""^["']?(\*+|<.*>|change[-_ ]?me.*|your[-_ ]?.*|x{3,}|example.*|placeholder|none|null|false|true)?["']?$""", re.I
)
URL_CRED_RE = re.compile(r"(\b[A-Za-z][A-Za-z0-9+.\-]*://[^\s:/@\"']+:)([^\s/@\"']+)(@)")
TOKEN_RES = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
]
PEM_BEGIN = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
PEM_END = re.compile(r"-----END [A-Z ]*PRIVATE KEY-----")


def redact_lines(rel: str, lines: list):
    name = rel.rsplit("/", 1)[-1].lower()
    envlike = name.startswith(".env") or os.path.splitext(name)[1] in ENV_LIKE_EXT
    out, hits, in_pem = [], [], False
    for i, line in enumerate(lines, 1):
        new = line
        if in_pem:
            new = REDACTED if not PEM_END.search(line) else line
            if PEM_END.search(line):
                in_pem = False
        elif PEM_BEGIN.search(line):
            in_pem = True
        else:
            if envlike:
                m = ENV_ASSIGN_RE.match(new)
                if m and SECRET_KEY_RE.search(m.group(2)):
                    val = m.group(4)
                    if val and not PLACEHOLDER_RE.match(val.strip()):
                        new = f"{m.group(1)}{m.group(2)}{m.group(3)}{REDACTED}{m.group(5)}"
            new = URL_CRED_RE.sub(lambda m: m.group(1) + REDACTED + m.group(3), new)
            for rx in TOKEN_RES:
                new = rx.sub(REDACTED, new)
        if new != line:
            hits.append(i)
        out.append(new)
    return out, hits


# ----------------------------------------------------------------------------
# نمادها (Python AST) - برای نقشه‌ی مخزن و chunk هوشمند RAG
# ----------------------------------------------------------------------------
def python_symbols(lines: list):
    try:
        tree = ast.parse("\n".join(lines))
    except (SyntaxError, ValueError, RecursionError):
        return [], []
    symbols, imports = [], set()

    def walk(body, prefix, in_class):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                start = min([n.lineno] + [d.lineno for d in n.decorator_list])
                if isinstance(n, ast.ClassDef):
                    kind = "class"
                elif in_class:
                    kind = "method"
                else:
                    kind = "async_function" if isinstance(n, ast.AsyncFunctionDef) else "function"
                symbols.append({"kind": kind, "name": prefix + n.name, "start": start, "end": n.end_lineno or n.lineno})
                if isinstance(n, ast.ClassDef):
                    walk(n.body, prefix + n.name + ".", True)

    walk(tree.body, "", False)
    for n in tree.body:
        if isinstance(n, ast.Import):
            for a in n.names:
                imports.add(a.name)
        elif isinstance(n, ast.ImportFrom):
            imports.add(("." * n.level) + (n.module or ""))
    return symbols, sorted(imports)


@dataclass
class Prepared:
    lines: list
    redacted: list
    symbols: list
    imports: list


def prepare(rec: FileRecord, st: Settings, need_symbols: bool) -> Prepared:
    lines, red = (rec.lines, [])
    if st.redact_secrets and rec.lines:
        lines, red = redact_lines(rec.rel, rec.lines)
    sym, imps = [], []
    if need_symbols and rec.language == "python" and rec.lines:
        if rec._sym is None:
            rec._sym = python_symbols(rec.lines)
        sym, imps = rec._sym
    return Prepared(lines, red, sym, imps)


# ----------------------------------------------------------------------------
# متن‌سازی مشترک
# ----------------------------------------------------------------------------
def number_lines(lines: list, start: int, total: int, on: bool = True) -> str:
    if not on:
        return "\n".join(lines)
    w = len(str(max(total, 1)))
    return "\n".join((f"{n:>{w}}| {line}" if line else f"{n:>{w}}|") for n, line in enumerate(lines, start))


def cdata(s: str) -> str:
    return "<![CDATA[" + s.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def A(**kw) -> str:
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        if isinstance(v, bool):
            v = "true" if v else "false"
        out.append(f" {k}={quoteattr(str(v))}")
    return "".join(out)


def render_tree(root_name: str, records: list) -> str:
    tree: dict = {}
    for r in records:
        cur = tree
        parts = r.rel.split("/")
        for p in parts[:-1]:
            cur = cur.setdefault(p + "/", {})
        cur[parts[-1]] = r
    lines = [root_name + "/"]

    def rec(node, prefix):
        items = list(node.items())
        for i, (name, val) in enumerate(items):
            last = i == len(items) - 1
            branch = "└── " if last else "├── "
            if isinstance(val, dict):
                lines.append(prefix + branch + name)
                rec(val, prefix + ("    " if last else "│   "))
            else:
                lines.append(f"{prefix}{branch}{name}  ({val.n_lines} lines)")

    rec(tree, "")
    return "\n".join(lines)


GUIDE_TEXT = """READING GUIDE (for AI assistants)
1. Every source line is prefixed with its 1-based line number:  <number>| <original line>
   Text after the first "| " is the exact original line (leading/trailing spaces preserved).
   A line that is only "<number>|" is an EMPTY line. Parse with: ^\\s*(\\d+)\\|(?: (.*))?$
2. Cite code ONLY as  path:LINE  or  path:START-END  using the printed numbers. Never count lines yourself.
3. <file lines="N"> is the total line count of the full file. When a file is split across parts,
   part_lines="A-B" is the range contained here; the next part continues at B+1.
4. Normalisations: line endings -> LF (original in eol=), BOM removed, XML-invalid control characters
   replaced by U+FFFD (sanitized=). Content is otherwise byte-faithful. sha256 is of the ORIGINAL file bytes.
5. Secrets are masked as ***REDACTED*** without changing line numbers (see redacted_lines=).
6. <symbols> lists Python classes/functions/methods with start-end lines (use it to navigate).
7. Files that are NOT included are listed under <skipped_files> and in INDEX.xml (binary, too large, ignored).
   Never guess unseen content: ask for the file (and part) by path.
8. If this export has several parts, INDEX.xml maps every file to its part number(s)."""


# ----------------------------------------------------------------------------
# بسته‌بندی قطعات
# ----------------------------------------------------------------------------
@dataclass
class Segment:
    rec: FileRecord
    start: int
    end: int


@dataclass
class Ctx:
    scan: ScanResult
    st: Settings
    records: list
    prep: dict
    stamp: str
    tree_text: str
    totals: dict


def pack_segments(ctx: Ctx, budget_chars: float, first_extra: int) -> list:
    if budget_chars <= 0:
        segs = []
        for r in ctx.records:
            n = len(ctx.prep[r.rel].lines)
            segs.append(Segment(r, 1, n))
        return [segs]
    budget_chars = max(budget_chars, (PART_OVERHEAD + first_extra) * 1.5 + 8000)
    parts, cur, cost = [], [], PART_OVERHEAD + first_extra

    def close():
        nonlocal cur, cost
        parts.append(cur)
        cur, cost = [], PART_OVERHEAD

    for r in ctx.records:
        lines = ctx.prep[r.rel].lines
        n = len(lines)
        if n == 0:
            if cost + FILE_OVERHEAD > budget_chars and cur:
                close()
            cur.append(Segment(r, 1, 0))
            cost += FILE_OVERHEAD
            continue
        w = len(str(n))
        i = 0
        while i < n:
            remaining = budget_chars - cost - FILE_OVERHEAD
            j, used = i, 0
            while j < n:
                c = len(lines[j]) + w + 3
                if used + c > remaining:
                    break
                used += c
                j += 1
            if j == i:
                if cur:
                    close()
                    continue
                j, used = i + 1, len(lines[i]) + w + 3
            cur.append(Segment(r, i + 1, j))
            cost += used + FILE_OVERHEAD
            i = j
            if i < n:
                close()
    if cur:
        parts.append(cur)
    return parts


# ----------------------------------------------------------------------------
# رندر قالب‌ها
# ----------------------------------------------------------------------------
def meta_dict(ctx: Ctx, idx: int, total: int) -> dict:
    return {
        "project": ctx.scan.root.name,
        "generated_at": ctx.stamp,
        "part": idx,
        "parts": total,
        "totals": ctx.totals,
        "generator": f"{APP_NAME} {APP_VERSION}",
    }


def file_attrs(ctx: Ctx, seg: Segment) -> dict:
    r, p = seg.rec, ctx.prep[seg.rec.rel]
    n = len(p.lines)
    d = {
        "path": r.rel,
        "language": r.language,
        "lines": n,
        "bytes": r.size,
        "sha256": r.sha256,
        "encoding": r.encoding,
        "eol": r.eol,
        "bom": r.bom,
        "ends_with_newline": r.ends_newline if n else None,
        "sanitized": r.sanitized or None,
        "redacted_lines": (",".join(map(str, p.redacted[:200])) if p.redacted else None),
    }
    if n and (seg.start != 1 or seg.end != n):
        d["part_lines"] = f"{seg.start}-{seg.end}"
    if n == 0:
        d["empty"] = True
    return d


def render_xml_part(ctx: Ctx, idx: int, total: int, segs: list) -> str:
    st, t = ctx.st, ctx.totals
    o = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f"<project_export{A(schema_version=SCHEMA_VERSION, generator=f'{APP_NAME} {APP_VERSION}')}>",
        "  <metadata>",
        f"    <project_name>{ctx.scan.root.name.replace('&', '&amp;').replace('<', '&lt;')}</project_name>",
        f"    <generated_at>{ctx.stamp}</generated_at>",
        f"    <part{A(index=idx, total=total)}/>",
        f"    <totals{A(files=t['files'], lines=t['lines'], bytes=t['bytes'], est_tokens=t['est_tokens'])}/>",
        f"    <options{A(line_numbers=st.line_numbers, redact_secrets=st.redact_secrets, max_tokens_per_part=st.max_tokens_per_part)}/>",
        "  </metadata>",
    ]
    if st.include_guide:
        o.append("  <reading_guide>" + cdata(GUIDE_TEXT) + "</reading_guide>")
    if idx == 1 and st.include_tree:
        o.append("  <directory_structure>" + cdata(ctx.tree_text) + "</directory_structure>")
    if idx == 1 and ctx.scan.skipped:
        o.append("  <skipped_files>")
        for rel, why in ctx.scan.skipped[:500]:
            o.append(f"    <skipped{A(path=rel, reason=why)}/>")
        o.append("  </skipped_files>")
    o.append("  <part_contents>")
    for s in segs:
        n = len(ctx.prep[s.rec.rel].lines)
        o.append(f"    <entry{A(path=s.rec.rel, lines=f'{s.start}-{s.end}' if n else '0', of=n)}/>")
    o.append("  </part_contents>")
    o.append("  <files>")
    for s in segs:
        p = ctx.prep[s.rec.rel]
        a = file_attrs(ctx, s)
        if not p.lines:
            o.append(f"    <file{A(**a)}/>")
            continue
        o.append(f"    <file{A(**a)}>")
        if st.include_symbols and p.symbols:
            inr = [x for x in p.symbols if x["end"] >= s.start and x["start"] <= s.end]
            if inr:
                o.append("      <symbols>")
                for x in inr:
                    rng = str(x["start"]) + "-" + str(x["end"])
                    o.append(f"        <symbol{A(kind=x['kind'], name=x['name'], lines=rng)}/>")
                o.append("      </symbols>")
        if st.include_symbols and p.imports and s.start == 1:
            o.append(f"      <imports>{','.join(p.imports).replace('&', '&amp;').replace('<', '&lt;')}</imports>")
        body = number_lines(p.lines[s.start - 1 : s.end], s.start, len(p.lines), st.line_numbers)
        o.append(f"      <content{A(line_numbers=st.line_numbers)}>" + cdata(body) + "</content>")
        o.append("    </file>")
    o += ["  </files>", "</project_export>", ""]
    return "\n".join(o)


def _fence(body: str) -> str:
    runs = re.findall(r"`+", body)
    return "`" * max(3, (max(map(len, runs)) + 1) if runs else 3)


def render_md_part(ctx: Ctx, idx: int, total: int, segs: list) -> str:
    st, t = ctx.st, ctx.totals
    o = [
        f"# Project Export: {ctx.scan.root.name}  (part {idx}/{total})",
        "",
        f"- generated: {ctx.stamp}  | files: {t['files']}  | lines: {t['lines']}  | est. tokens: {t['est_tokens']}",
        "",
    ]
    if st.include_guide:
        o += ["## Reading guide", "", "```text", GUIDE_TEXT, "```", ""]
    if idx == 1 and st.include_tree:
        o += ["## Directory structure", "", "```text", ctx.tree_text, "```", ""]
    if idx == 1 and ctx.scan.skipped:
        o += ["## Skipped files", ""] + [f"- `{r}` - {w}" for r, w in ctx.scan.skipped[:500]] + [""]
    o += ["## Files", ""]
    for s in segs:
        p = ctx.prep[s.rec.rel]
        a = file_attrs(ctx, s)
        rng = f" (lines {s.start}-{s.end} of {a['lines']})" if "part_lines" in a else ""
        o.append(f"### `{s.rec.rel}`{rng}")
        o.append("")
        o.append(
            f"- language: {a['language']} | lines: {a['lines']} | bytes: {a['bytes']} | eol: {a['eol']} | "
            f"encoding: {a['encoding']} | sha256: `{a['sha256'][:16]}…`"
        )
        if p.redacted:
            o.append(f"- redacted lines: {a['redacted_lines']}")
        if st.include_symbols and p.symbols:
            o.append(
                "- symbols: "
                + "; ".join(
                    f"{x['kind']} `{x['name']}` L{x['start']}-{x['end']}"
                    for x in p.symbols
                    if x["end"] >= s.start and x["start"] <= s.end
                )[:3000]
            )
        o.append("")
        if not p.lines:
            o += ["_(empty file)_", ""]
            continue
        body = number_lines(p.lines[s.start - 1 : s.end], s.start, len(p.lines), st.line_numbers)
        fence = _fence(body)
        o += [f"{fence}{s.rec.language}", body, fence, ""]
    return "\n".join(o)


def render_txt_part(ctx: Ctx, idx: int, total: int, segs: list) -> str:
    st, t = ctx.st, ctx.totals
    o = [
        f"PROJECT EXPORT: {ctx.scan.root.name} | part {idx}/{total} | generated {ctx.stamp}",
        f"files={t['files']} lines={t['lines']} est_tokens={t['est_tokens']}",
        "",
    ]
    if st.include_guide:
        o += [GUIDE_TEXT, ""]
    if idx == 1 and st.include_tree:
        o += ["=== DIRECTORY STRUCTURE ===", ctx.tree_text, ""]
    for s in segs:
        p = ctx.prep[s.rec.rel]
        a = file_attrs(ctx, s)
        rng = a.get("part_lines", f"1-{a['lines']}" if a["lines"] else "empty")
        o.append(
            f"################ FILE: {s.rec.rel} | lines {rng} of {a['lines']} | {a['language']} | "
            f"eol={a['eol']} | sha256={a['sha256'][:16]} ################"
        )
        if p.lines:
            o.append(number_lines(p.lines[s.start - 1 : s.end], s.start, len(p.lines), st.line_numbers))
        o.append(f"################ END FILE: {s.rec.rel} ################")
        o.append("")
    return "\n".join(o)


def render_json_part(ctx: Ctx, idx: int, total: int, segs: list) -> str:
    files = []
    for s in segs:
        p = ctx.prep[s.rec.rel]
        a = file_attrs(ctx, s)
        item = {
            "path": s.rec.rel,
            "language": a["language"],
            "total_lines": a["lines"],
            "bytes": a["bytes"],
            "sha256": a["sha256"],
            "encoding": a["encoding"],
            "eol": a["eol"],
            "bom": a["bom"],
            "start_line": s.start if p.lines else 0,
            "end_line": s.end,
            "redacted_lines": p.redacted,
            "symbols": [x for x in p.symbols if x["end"] >= s.start and x["start"] <= s.end]
            if ctx.st.include_symbols
            else [],
            "imports": p.imports if ctx.st.include_symbols and s.start == 1 else [],
            "content": p.lines[s.start - 1 : s.end],
        }
        files.append(item)
    doc = {
        "schema_version": SCHEMA_VERSION,
        "meta": meta_dict(ctx, idx, total),
        "note": "content[i] is line number start_line+i of the file (1-based).",
        "files": files,
    }
    if idx == 1:
        doc["directory_structure"] = ctx.tree_text if ctx.st.include_tree else None
        doc["skipped_files"] = [{"path": r, "reason": w} for r, w in ctx.scan.skipped[:500]]
    return json.dumps(doc, ensure_ascii=False, indent=1) + "\n"


RENDERERS = {
    "xml": (render_xml_part, "xml"),
    "md": (render_md_part, "md"),
    "txt": (render_txt_part, "txt"),
    "json": (render_json_part, "json"),
}


# ----------------------------------------------------------------------------
# RAG
# ----------------------------------------------------------------------------
def rag_chunks(n: int, symbols: list, target: int, overlap: int) -> list:
    if n == 0:
        return []
    target = max(10, target)
    overlap = min(max(0, overlap), target // 2)
    cuts = [1] + sorted({s["start"] for s in symbols if "." not in s["name"] and s["start"] > 1}) + [n + 1]
    segs = [(a, b - 1) for a, b in zip(cuts, cuts[1:], strict=False) if b - 1 >= a]
    merged, cur = [], None
    for a, b in segs:
        if cur is None:
            cur = [a, b]
        elif (cur[1] - cur[0] + 1) + (b - a + 1) <= target:
            cur[1] = b
        else:
            merged.append(tuple(cur))
            cur = [a, b]
    if cur:
        merged.append(tuple(cur))
    final = []
    for a, b in merged:
        if b - a + 1 <= int(target * 1.5):
            final.append((a, b))
        else:
            step, s = max(1, target - overlap), a
            while s <= b:
                e = min(b, s + target - 1)
                final.append((s, e))
                if e == b:
                    break
                s += step
    return final


def build_rag(ctx: Ctx) -> tuple:
    st = ctx.st
    rows, per_file = [], {}
    for r in ctx.records:
        p = ctx.prep[r.rel]
        n = len(p.lines)
        chunks = rag_chunks(n, p.symbols, st.rag_chunk_lines, st.rag_overlap_lines)
        per_file[r.rel] = len(chunks)
        for a, b in chunks:
            seg = p.lines[a - 1 : b]
            text = "\n".join(seg)
            names = [x["name"] for x in p.symbols if x["end"] >= a and x["start"] <= b][:12]
            rows.append(
                {
                    "id": f"{r.rel}#L{a}-L{b}",
                    "path": r.rel,
                    "start_line": a,
                    "end_line": b,
                    "total_lines": n,
                    "language": r.language,
                    "symbols": names,
                    "context": f"{r.rel} (lines {a}-{b} of {n})",
                    "text": text,
                    "text_numbered": number_lines(seg, a, n, True),
                    "tokens_est": est_tokens_from_chars(len(text)),
                    "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "file_sha256": r.sha256,
                    "redacted": bool(p.redacted),
                }
            )
    return rows, per_file


# ----------------------------------------------------------------------------
# فایل‌های همراه (INDEX / REPO_MAP / README)
# ----------------------------------------------------------------------------
def build_index_xml(ctx: Ctx, mapping: dict) -> str:
    t = ctx.totals
    o = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f"<project_index{A(schema_version=SCHEMA_VERSION, project=ctx.scan.root.name, generated_at=ctx.stamp)}>",
        f"  <totals{A(files=t['files'], lines=t['lines'], bytes=t['bytes'], est_tokens=t['est_tokens'])}/>",
        "  <files>",
    ]
    for r in ctx.records:
        p = ctx.prep[r.rel]
        o.append(
            f"    <file{A(path=r.rel, language=r.language, lines=len(p.lines), bytes=r.size, sha256=r.sha256, eol=r.eol, encoding=r.encoding, symbols=len(p.symbols) if ctx.st.include_symbols else None, redacted_lines=len(p.redacted) or None, location=mapping.get(r.rel))}/>"
        )
    o.append("  </files>")
    o.append("  <skipped_files>")
    for rel, why in ctx.scan.skipped:
        o.append(f"    <skipped{A(path=rel, reason=why)}/>")
    o.append("  </skipped_files>")
    o.append(f"  <ignored{A(directories=len(ctx.scan.ignored_dirs), files=ctx.scan.ignored_files)}/>")
    o.append("</project_index>")
    return "\n".join(o) + "\n"


def build_repo_map(ctx: Ctx) -> str:
    o = [
        f"# REPO MAP - {ctx.scan.root.name}",
        "",
        f"Generated {ctx.stamp}. Files: {ctx.totals['files']} | Lines: {ctx.totals['lines']}",
        "",
        "## Tree",
        "",
        "```text",
        ctx.tree_text,
        "```",
        "",
        "## Files and symbols",
        "",
    ]
    for r in ctx.records:
        p = ctx.prep[r.rel]
        o.append(f"- `{r.rel}` ({len(p.lines)} lines, {r.language})")
        for x in p.symbols:
            o.append(f"  - {x['kind']} `{x['name']}`  L{x['start']}-{x['end']}")
    return "\n".join(o) + "\n"


def build_readme(ctx: Ctx, fmt: str, parts: int) -> str:
    return f"""# AI READ-ME  ({ctx.scan.root.name})

This folder is an AI-readable export of the project, generated by {APP_NAME} {APP_VERSION} at {ctx.stamp}.
Format: **{fmt}**   |   parts: **{parts}**   |   files: {ctx.totals["files"]}   |   lines: {ctx.totals["lines"]}

## How to read
{GUIDE_TEXT}

## Files in this folder
- `INDEX.xml`  - machine-readable manifest (path, lines, sha256, location of every file).
- `REPO_MAP.md` - tree + symbols with line ranges (best entry point for agents).
- `tree.txt`   - plain directory structure.

## Using it with tools
- **Chat AI (ChatGPT/Claude/Gemini):** attach `INDEX.xml` + `REPO_MAP.md` first, then the part files you need.
  Prompt: "Read every part completely. Answer citing path:LINE. If a part is missing, ask for it."
- **Cline / Cursor / Aider:** keep the real project open; give the agent `REPO_MAP.md` + `INDEX.xml` as context
  and let it open the live files. Line numbers in this export match the live files exactly (LF-normalised).
- **RAG:** use `chunks.jsonl` (one JSON object per chunk with id/path/start_line/end_line/text/text_numbered/sha256).
  Embed `context + "\\n" + text`; show `text_numbered` to the LLM so it can cite lines.
"""


# ----------------------------------------------------------------------------
# خروجی نهایی
# ----------------------------------------------------------------------------
def make_ctx(scan: ScanResult, selected: set, st: Settings) -> Ctx:
    recs = [r for r in scan.files if r.rel in selected]
    if not recs:
        raise ValueError("هیچ فایلی انتخاب نشده است.")
    prep = {r.rel: prepare(r, st, True) for r in recs}
    tl = sum(len(p.lines) for p in prep.values())
    tb = sum(r.size for r in recs)
    tt = sum(r.est_tokens for r in recs)
    totals = {"files": len(recs), "lines": tl, "bytes": tb, "est_tokens": tt}
    tree = render_tree(scan.root.name, recs)
    return Ctx(scan, st, recs, prep, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), tree, totals)


def export_bundle(
    scan: ScanResult,
    selected: set,
    st: Settings,
    fmt: str,
    out_root: Path,
    progress: Callable | None = None,
    cancel: threading.Event | None = None,
) -> ExportResult:
    if fmt not in RENDERERS and fmt not in ("rag", "files"):
        raise ValueError(f"فرمت نامعتبر: {fmt}")
    ctx = make_ctx(scan, selected, st)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = Path(out_root) / f"{scan.root.name}_{fmt}_{stamp}"
    folder.mkdir(parents=True, exist_ok=True)
    written, warnings, mapping, nparts = [], [], {}, 1

    def tick(i, total, msg):
        if cancel is not None and cancel.is_set():
            raise CancelledError()
        if progress:
            progress(i, total, msg)

    if fmt in RENDERERS:
        render, ext = RENDERERS[fmt]
        budget = st.max_tokens_per_part * CHARS_PER_TOKEN if st.max_tokens_per_part > 0 else 0
        if 0 < st.max_tokens_per_part < MIN_TOKENS_PER_PART:
            warnings.append(f"max_tokens_per_part خیلی کم بود؛ حداقل {MIN_TOKENS_PER_PART} اعمال شد.")
            budget = MIN_TOKENS_PER_PART * CHARS_PER_TOKEN
        first_extra = (len(ctx.tree_text) + len(GUIDE_TEXT)) if budget else 0
        parts = pack_segments(ctx, budget, first_extra)
        nparts = len(parts)
        for i, segs in enumerate(parts, 1):
            tick(i, nparts, f"part {i}/{nparts}")
            name = f"export.{ext}" if nparts == 1 else f"part_{i:03d}_of_{nparts:03d}.{ext}"
            write_atomic(folder / name, render(ctx, i, nparts, segs))
            written.append(name)
            for s in segs:
                mapping.setdefault(s.rec.rel, [])
                if name not in mapping[s.rec.rel]:
                    mapping[s.rec.rel].append(name)
        mapping = {k: ",".join(v) for k, v in mapping.items()}
    elif fmt == "rag":
        rows, per_file = build_rag(ctx)
        tick(1, 1, "chunks.jsonl")
        write_atomic(folder / "chunks.jsonl", "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n")
        write_atomic(
            folder / "rag_manifest.json",
            json.dumps(
                {
                    "schema_version": SCHEMA_VERSION,
                    "project": scan.root.name,
                    "generated_at": ctx.stamp,
                    "chunks": len(rows),
                    "target_lines": st.rag_chunk_lines,
                    "overlap_lines": st.rag_overlap_lines,
                    "chunks_per_file": per_file,
                },
                ensure_ascii=False,
                indent=1,
            ),
        )
        written += ["chunks.jsonl", "rag_manifest.json"]
        mapping = {k: f"chunks.jsonl ({v} chunks)" for k, v in per_file.items()}
    else:  # files
        budget = st.max_tokens_per_part * CHARS_PER_TOKEN if st.max_tokens_per_part > 0 else 0
        total = len(ctx.records)
        for i, r in enumerate(ctx.records, 1):
            tick(i, total, r.rel)
            sub = Ctx(scan, st, [r], ctx.prep, ctx.stamp, ctx.tree_text, ctx.totals)
            segs_parts = pack_segments(sub, budget, 0)
            p = ctx.prep[r.rel]
            for k, segs in enumerate(segs_parts, 1):
                s = segs[0]
                suffix = "" if len(segs_parts) == 1 else f".part{k:02d}of{len(segs_parts):02d}"
                out = f"files/{r.rel}{suffix}.txt"
                head = [
                    f"# FILE: {r.rel}",
                    f"# lines: {s.start}-{s.end} of {len(p.lines)} | language: {r.language} | "
                    f"eol: {r.eol} | encoding: {r.encoding} | sha256: {r.sha256}",
                    '# line format: "<n>| <text>" ; empty line = "<n>|"',
                ]
                if p.redacted:
                    head.append(f"# redacted lines: {','.join(map(str, p.redacted[:200]))}")
                body = (
                    number_lines(p.lines[s.start - 1 : s.end], s.start, len(p.lines), st.line_numbers)
                    if p.lines
                    else ""
                )
                write_atomic(folder / out, "\n".join(head) + "\n---\n" + body + "\n")
                written.append(out)
                mapping.setdefault(r.rel, out)
        nparts = len(ctx.records)
    write_atomic(folder / "INDEX.xml", build_index_xml(ctx, mapping))
    write_atomic(folder / "REPO_MAP.md", build_repo_map(ctx))
    write_atomic(folder / "README_FOR_AI.md", build_readme(ctx, fmt, nparts))
    write_atomic(folder / "tree.txt", ctx.tree_text + "\n")
    written += ["INDEX.xml", "REPO_MAP.md", "README_FOR_AI.md", "tree.txt"]
    return ExportResult(
        folder, written, nparts, ctx.totals["files"], ctx.totals["lines"], ctx.totals["est_tokens"], warnings
    )


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def selection_from_args(scan: ScanResult, select: list, exclude: list) -> set:
    def hit(rel, pats):
        return any(rel == p.strip("/") or rel.startswith(p.strip("/") + "/") for p in pats)

    rels = {r.rel for r in scan.files}
    if select:
        rels = {r for r in rels if hit(r, select)}
    if exclude:
        rels = {r for r in rels if not hit(r, exclude)}
    return rels


def run_cli(root: Path, args) -> int:
    st = Settings.load(root)
    st.ignore_dirs += [x for x in (args.ignore_dir or []) if x not in st.ignore_dirs]
    st.ignore_exts += [x for x in (args.ignore_ext or []) if x not in st.ignore_exts]
    st.ignore_files += [x for x in (args.ignore_file or []) if x not in st.ignore_files]
    if args.max_tokens is not None:
        st.max_tokens_per_part = args.max_tokens
    if args.no_line_numbers:
        st.line_numbers = False
    if args.no_redact:
        st.redact_secrets = False
    if args.no_symbols:
        st.include_symbols = False
    if args.no_tree:
        st.include_tree = False
    if args.no_gitignore:
        st.use_gitignore = False
    out = Path(args.out) if args.out else (Path(st.output_dir) if st.output_dir else root / "_ai_export")
    if not out.is_absolute():
        out = root / out
    st.output_dir = str(out)
    scan = scan_project(root, st, lambda _a, _b, _c: None)
    selected = selection_from_args(scan, args.select or [], args.exclude or [])
    print(f"{APP_NAME} {APP_VERSION} | ریشه: {root}")
    print(
        f"فایل‌های قابل خروجی: {len(scan.files)} | انتخاب‌شده: {len(selected)} | "
        f"رد‌شده: {len(scan.skipped)} | پوشه‌های نادیده: {len(scan.ignored_dirs)}"
    )
    if args.list:
        print(render_tree(root.name, [r for r in scan.files if r.rel in selected]))
        for rel, why in scan.skipped:
            print(f"  [skipped] {rel}: {why}")
        return 0
    res = export_bundle(scan, selected, st, args.format, out, lambda _a, _b, _c: None)
    for w in res.warnings:
        print("هشدار:", w)
    print(
        f"خروجی: {res.folder}\n  قطعه/فایل خروجی: {res.parts} | فایل‌ها: {res.n_files} | "
        f"خطوط: {res.n_lines} | توکن تخمینی: {res.est_tokens}"
    )
    return 0


# ----------------------------------------------------------------------------
# رابط گرافیکی (PySide6)
# ----------------------------------------------------------------------------
def run_gui(root: Path) -> int:
    try:
        from PySide6.QtCore import Qt, QThread, QTimer, QUrl, Signal
        from PySide6.QtGui import QDesktopServices, QFont
        from PySide6.QtWidgets import (
            QApplication,
            QCheckBox,
            QFileDialog,
            QFormLayout,
            QGroupBox,
            QHBoxLayout,
            QHeaderView,
            QLabel,
            QLineEdit,
            QMainWindow,
            QMessageBox,
            QPlainTextEdit,
            QProgressBar,
            QPushButton,
            QSpinBox,
            QSplitter,
            QStyle,
            QTabWidget,
            QTreeWidget,
            QTreeWidgetItem,
            QVBoxLayout,
            QWidget,
        )
    except ImportError:
        print(
            "PySide6 نصب نیست. نصب: pip install PySide6\nیا از حالت خط فرمان استفاده کنید: "
            "python project_exporter.py --format xml"
        )
        return 2

    ROLE_REL = int(Qt.ItemDataRole.UserRole)
    ROLE_KIND = ROLE_REL + 1
    CHECKED, UNCHECKED, PARTIAL = Qt.CheckState.Checked, Qt.CheckState.Unchecked, Qt.CheckState.PartiallyChecked

    class Worker(QThread):
        progress = Signal(int, int, str)
        done = Signal(object)
        failed = Signal(str)

        def __init__(self, fn, parent=None):
            super().__init__(parent)
            self.fn = fn
            self.cancel_event = threading.Event()

        def run(self):
            try:
                res = self.fn(lambda a, b, c: self.progress.emit(int(a), int(b), str(c)), self.cancel_event)
            except Exception:
                import traceback

                self.failed.emit(traceback.format_exc())
                return
            self.done.emit(res)

    class MainWindow(QMainWindow):
        def __init__(self, root_path: Path):
            super().__init__()
            self.root = Path(root_path).resolve()
            self.st = Settings.load(self.root)
            self.scan: ScanResult | None = None
            self.rec_by_rel = {}
            self.items = {}
            self.memory = {}
            self.worker = None
            self.last_export: Path | None = None
            self.setWindowTitle(f"{APP_NAME} - {self.root.name}")
            self.resize(1320, 820)
            self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            self._build_ui()
            self._apply_settings()
            self.stats_timer = QTimer(self)
            self.stats_timer.setSingleShot(True)
            self.stats_timer.timeout.connect(self._update_stats)
            QTimer.singleShot(150, self.refresh)

        # ---------- UI ----------
        def _btn(self, text, slot, tip=""):
            b = QPushButton(text)
            b.setToolTip(tip)
            b.clicked.connect(slot)
            return b

        def _build_ui(self):
            central = QWidget()
            self.setCentralWidget(central)
            lay = QVBoxLayout(central)

            row1 = QHBoxLayout()
            self.root_label = QLabel(f"پروژه: {self.root}")
            self.root_label.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            self.root_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.btn_refresh = self._btn("🔄 بروزرسانی (F5)", self.refresh, "اسکن مجدد پروژه با تنظیمات فعلی")
            self.btn_refresh.setShortcut("F5")
            row1.addWidget(self.root_label, 1)
            row1.addWidget(self._btn("تغییر پوشه پروژه…", self.choose_root))
            row1.addWidget(self.btn_refresh)
            lay.addLayout(row1)

            row2 = QHBoxLayout()
            row2.addWidget(QLabel("پوشه‌ی خروجی:"))
            self.out_edit = QLineEdit()
            self.out_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            self.out_edit.setPlaceholderText("محل ذخیره‌ی خروجی‌ها (مثلاً D:\\DDV_ERP\\_ai_export)")
            row2.addWidget(self.out_edit, 1)
            row2.addWidget(self._btn("انتخاب…", self.choose_out))
            self.btn_open = self._btn("باز کردن پوشه‌ی آخرین خروجی", self.open_last)
            self.btn_open.setEnabled(False)
            row2.addWidget(self.btn_open)
            lay.addLayout(row2)

            row3 = QHBoxLayout()
            row3.addWidget(QLabel("ذخیره‌ی خروجی:"))
            for text, fmt, tip in (
                ("XML", "xml", "ساختار XML با CDATA و شماره‌ی خط (قطعه‌بندی‌شده)"),
                ("Markdown", "md", "Markdown با بلوک کد شماره‌دار"),
                ("JSON", "json", "JSON دقیق (آرایه‌ی خطوط + start_line)"),
                ("TXT", "txt", "متن ساده با جداکننده‌ی فایل"),
                ("RAG (JSONL)", "rag", "chunk هوشمند برای RAG/Embedding"),
                ("فایل‌به‌فایل", "files", "یک فایل شماره‌دار برای هر فایل + INDEX/REPO_MAP برای Agentها"),
            ):
                b = self._btn(text, (lambda _=False, f=fmt: self.export(f)), tip)
                b.setStyleSheet(
                    "QPushButton{background:#1f6feb;color:white;padding:6px 14px;border-radius:4px;}"
                    "QPushButton:disabled{background:#8a9bb5;}"
                )
                row3.addWidget(b)
            row3.addStretch(1)
            lay.addLayout(row3)

            split = QSplitter(Qt.Orientation.Horizontal)
            # --- چپ: درخت
            left = QWidget()
            ll = QVBoxLayout(left)
            frow = QHBoxLayout()
            self.filter_edit = QLineEdit()
            self.filter_edit.setPlaceholderText("فیلتر نام فایل/پوشه…")
            self.filter_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            self.filter_edit.textChanged.connect(self._apply_filter)
            frow.addWidget(self.filter_edit, 1)
            for text, slot in (
                ("انتخاب همه", lambda: self._set_all(CHECKED)),
                ("هیچ", lambda: self._set_all(UNCHECKED)),
                ("معکوس", self._invert),
                ("باز", lambda: self.tree.expandAll()),
                ("بسته", lambda: self.tree.collapseAll()),
            ):
                frow.addWidget(self._btn(text, slot))
            ll.addLayout(frow)
            self.tree = QTreeWidget()
            self.tree.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            self.tree.setHeaderLabels(["نام", "خط", "حجم", "توکن~"])
            self.tree.setAlternatingRowColors(True)
            self.tree.setUniformRowHeights(True)
            hdr = self.tree.header()
            hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            for c in (1, 2, 3):
                hdr.setSectionResizeMode(c, QHeaderView.ResizeMode.ResizeToContents)
            self.tree.itemChanged.connect(lambda *_: self.stats_timer.start(60))
            self.tree.currentItemChanged.connect(self._on_current)
            ll.addWidget(self.tree, 1)
            split.addWidget(left)

            # --- راست: تب‌ها
            tabs = QTabWidget()
            tabs.addTab(self._build_settings_tab(), "تنظیمات")
            self.preview = QPlainTextEdit()
            self.preview.setReadOnly(True)
            self.preview.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            self.preview.setFont(QFont("Consolas", 10))
            self.preview.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            tabs.addTab(self.preview, "پیش‌نمایش")
            self.log = QPlainTextEdit()
            self.log.setReadOnly(True)
            self.log.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            tabs.addTab(self.log, "گزارش")
            split.addWidget(tabs)
            split.setStretchFactor(0, 3)
            split.setStretchFactor(1, 2)
            lay.addWidget(split, 1)

            bottom = QHBoxLayout()
            self.stats_label = QLabel("—")
            self.progress = QProgressBar()
            self.progress.setMaximumWidth(260)
            self.progress.setTextVisible(False)
            bottom.addWidget(self.stats_label, 1)
            bottom.addWidget(self.progress)
            lay.addLayout(bottom)

            style = self.style()
            self.icon_dir = style.standardIcon(QStyle.StandardPixmap.SP_DirIcon)
            self.icon_file = style.standardIcon(QStyle.StandardPixmap.SP_FileIcon)

        def _build_settings_tab(self):
            w = QWidget()
            lay = QVBoxLayout(w)
            box = QGroupBox("قوانین نادیده‌گرفتن (هر خط یک مورد، الگوی glob مجاز؛ !الگو = استثنا)")
            fl = QFormLayout(box)
            self.ed_dirs, self.ed_exts, self.ed_files = QPlainTextEdit(), QPlainTextEdit(), QPlainTextEdit()
            for e in (self.ed_dirs, self.ed_exts, self.ed_files):
                e.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
                e.setMaximumHeight(110)
            fl.addRow("IGNORE_DIRS", self.ed_dirs)
            fl.addRow("IGNORE_EXTS", self.ed_exts)
            fl.addRow("IGNORE_FILES", self.ed_files)
            lay.addWidget(box)

            box2 = QGroupBox("گزینه‌ها")
            g = QVBoxLayout(box2)
            self.cb = {}
            for key, text in (
                ("use_gitignore", "اعمال .gitignore"),
                ("include_hidden", "شامل فایل‌های مخفی (مثل .gitignore)"),
                ("include_empty", "شامل فایل‌های خالی (۰ بایت)"),
                ("line_numbers", "شماره‌گذاری خطوط در خروجی"),
                ("redact_secrets", "حذف خودکار اسرار (رمز/توکن/کلید خصوصی)"),
                ("include_tree", "درج ساختار درختی"),
                ("include_symbols", "درج نمادها (کلاس/تابع با شماره‌ی خط)"),
                ("include_guide", "درج راهنمای خواندن برای AI"),
            ):
                c = QCheckBox(text)
                self.cb[key] = c
                g.addWidget(c)
            lay.addWidget(box2)

            box3 = QGroupBox("اندازه و تقسیم‌بندی")
            f3 = QFormLayout(box3)
            self.sp_size = QSpinBox()
            self.sp_size.setRange(1, 102400)
            self.sp_size.setSuffix(" KB")
            self.sp_tokens = QSpinBox()
            self.sp_tokens.setRange(0, 5_000_000)
            self.sp_tokens.setSingleStep(5000)
            self.sp_tokens.setSpecialValueText("بدون تقسیم (یک فایل)")
            self.sp_chunk = QSpinBox()
            self.sp_chunk.setRange(10, 2000)
            self.sp_overlap = QSpinBox()
            self.sp_overlap.setRange(0, 500)
            f3.addRow("حداکثر حجم هر فایل منبع", self.sp_size)
            f3.addRow("حداکثر توکن هر قطعه (تخمینی)", self.sp_tokens)
            f3.addRow("RAG: خطوط هر chunk", self.sp_chunk)
            f3.addRow("RAG: هم‌پوشانی خطوط", self.sp_overlap)
            lay.addWidget(box3)
            note = QLabel("تغییر قوانین پس از «بروزرسانی» اعمال می‌شود. تنظیمات در .project_exporter.json ذخیره می‌شود.")
            note.setWordWrap(True)
            lay.addWidget(note)
            lay.addStretch(1)
            return w

        # ---------- تنظیمات ----------
        def _apply_settings(self):
            st = self.st
            self.ed_dirs.setPlainText("\n".join(st.ignore_dirs))
            self.ed_exts.setPlainText("\n".join(st.ignore_exts))
            self.ed_files.setPlainText("\n".join(st.ignore_files))
            for k, c in self.cb.items():
                c.setChecked(bool(getattr(st, k)))
            self.sp_size.setValue(st.max_file_kb)
            self.sp_tokens.setValue(st.max_tokens_per_part)
            self.sp_chunk.setValue(st.rag_chunk_lines)
            self.sp_overlap.setValue(st.rag_overlap_lines)
            self.out_edit.setText(st.output_dir or str(self.root / "_ai_export"))

        def _read_settings(self) -> Settings:
            st = Settings.load(self.root)
            st.ignore_dirs = split_items(self.ed_dirs.toPlainText())
            st.ignore_exts = split_items(self.ed_exts.toPlainText())
            st.ignore_files = split_items(self.ed_files.toPlainText())
            for k, c in self.cb.items():
                setattr(st, k, c.isChecked())
            st.max_file_kb = self.sp_size.value()
            st.max_tokens_per_part = self.sp_tokens.value()
            st.rag_chunk_lines = self.sp_chunk.value()
            st.rag_overlap_lines = self.sp_overlap.value()
            st.output_dir = self.out_edit.text().strip()
            return st

        # ---------- لاگ / وضعیت ----------
        def _log(self, msg):
            self.log.appendPlainText(msg)

        def _busy(self, on, msg=""):
            self.btn_refresh.setEnabled(not on)
            if on:
                self.progress.setRange(0, 0)
            else:
                self.progress.setRange(0, 1)
                self.progress.setValue(1)
            if msg:
                self.stats_label.setText(msg)

        def _on_progress(self, cur, total, msg):
            if total > 0:
                self.progress.setRange(0, total)
                self.progress.setValue(cur)
            self.stats_label.setText(msg[-90:])

        def _on_failed(self, tb):
            self._busy(False, "خطا")
            self._log(tb)
            QMessageBox.critical(self, APP_NAME, "عملیات با خطا مواجه شد. جزئیات در تب «گزارش».")

        # ---------- اسکن ----------
        def refresh(self):
            if self.worker is not None and self.worker.isRunning():
                return
            self.st = self._read_settings()
            self.st.save(self.root)
            self._remember()
            self._busy(True, "در حال اسکن پروژه…")
            st, root_ = self.st, self.root
            self.worker = Worker(lambda prog, cancel: scan_project(root_, st, prog, cancel), self)
            self.worker.progress.connect(self._on_progress)
            self.worker.done.connect(self._on_scan_done)
            self.worker.failed.connect(self._on_failed)
            self.worker.start()

        def _remember(self):
            for rel, it in self.items.items():
                self.memory[rel] = it.checkState(0) == CHECKED

        def _on_scan_done(self, scan):
            self.scan = scan
            self.rec_by_rel = scan.by_rel()
            self._populate()
            self._busy(False)
            self._log(
                f"اسکن کامل: {len(scan.files)} فایل | رد‌شده: {len(scan.skipped)} | "
                f"پوشه‌های نادیده: {len(scan.ignored_dirs)} | فایل‌های نادیده: {scan.ignored_files}"
            )
            for rel, why in scan.skipped[:200]:
                self._log(f"  [رد شد] {rel}: {why}")
            self._update_stats()

        def _populate(self):
            self.tree.blockSignals(True)
            self.tree.clear()
            self.items = {}
            self._add_dir(None, self.scan.tree)
            self.tree.blockSignals(False)
            top = self.tree.topLevelItem(0)
            if top is not None:
                self._sync_state(top)
                top.setExpanded(True)
                for i in range(top.childCount()):
                    top.child(i).setExpanded(False)

        def _add_dir(self, parent, node):
            item = QTreeWidgetItem(parent if parent is not None else self.tree)
            item.setText(0, node.name + ("  (سرشاخه)" if parent is None else ""))
            item.setIcon(0, self.icon_dir)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsAutoTristate)
            item.setData(0, ROLE_REL, node.rel)
            item.setData(0, ROLE_KIND, "dir")
            item.setCheckState(0, CHECKED)
            tl = ts = tt = 0
            for d in node.dirs:
                dir_lines, dir_size, dir_tokens = self._add_dir(item, d)
                tl = tl + dir_lines
                ts = ts + dir_size
                tt = tt + dir_tokens
            for rec in node.files:
                fi = QTreeWidgetItem(item)
                fi.setText(0, rec.rel.rsplit("/", 1)[-1])
                fi.setIcon(0, self.icon_file)
                fi.setFlags(fi.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                fi.setData(0, ROLE_REL, rec.rel)
                fi.setData(0, ROLE_KIND, "file")
                fi.setCheckState(0, CHECKED if self.memory.get(rec.rel, True) else UNCHECKED)
                self._cols(fi, rec.n_lines, rec.size, rec.est_tokens)
                self.items[rec.rel] = fi
                tl, ts, tt = tl + rec.n_lines, ts + rec.size, tt + rec.est_tokens
            self._cols(item, tl, ts, tt)
            return tl, ts, tt

        def _cols(self, item, lines, size, toks):
            for col, txt in ((1, f"{lines:,}"), (2, human_size(size)), (3, f"{toks:,}")):
                item.setText(col, txt)
                item.setTextAlignment(col, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        def _sync_state(self, item):
            n = item.childCount()
            if n == 0:
                return item.checkState(0)
            states = [self._sync_state(item.child(i)) for i in range(n)]
            if all(s == CHECKED for s in states):
                item.setCheckState(0, CHECKED)
            elif all(s == UNCHECKED for s in states):
                item.setCheckState(0, UNCHECKED)
            else:
                item.setCheckState(0, PARTIAL)
            return item.checkState(0)

        # ---------- انتخاب / فیلتر ----------
        def _set_all(self, state):
            self.tree.blockSignals(True)
            for it in self.items.values():
                it.setCheckState(0, state)
            top = self.tree.topLevelItem(0)
            if top is not None:
                self._sync_state(top)
            self.tree.blockSignals(False)
            self._update_stats()

        def _invert(self):
            self.tree.blockSignals(True)
            for it in self.items.values():
                it.setCheckState(0, UNCHECKED if it.checkState(0) == CHECKED else CHECKED)
            top = self.tree.topLevelItem(0)
            if top is not None:
                self._sync_state(top)
            self.tree.blockSignals(False)
            self._update_stats()

        def _apply_filter(self, text):
            needle = text.strip().lower()

            def visit(item):
                name = item.text(0).lower()
                if item.childCount() == 0:
                    vis = (not needle) or needle in name or needle in (item.data(0, ROLE_REL) or "").lower()
                else:
                    vis = any(visit(item.child(i)) for i in range(item.childCount())) or (not needle)
                item.setHidden(not vis)
                if needle and vis and item.childCount():
                    item.setExpanded(True)
                return vis

            top = self.tree.topLevelItem(0)
            if top is not None:
                visit(top)

        def selected_rels(self):
            return [rel for rel, it in self.items.items() if it.checkState(0) == CHECKED]

        def _update_stats(self):
            sel = self.selected_rels()
            lines = sum(self.rec_by_rel[r].n_lines for r in sel)
            size = sum(self.rec_by_rel[r].size for r in sel)
            toks = sum(self.rec_by_rel[r].est_tokens for r in sel)
            mt = self.sp_tokens.value()
            parts = f" | قطعه‌ها: ~{max(1, math.ceil(toks / mt))}" if mt else ""
            self.stats_label.setText(
                f"انتخاب‌شده: {len(sel):,} از {len(self.items):,} فایل | {lines:,} خط | "
                f"{human_size(size)} | ~{toks:,} توکن{parts}"
            )

        def _on_current(self, cur, _prev):
            if cur is None or cur.data(0, ROLE_KIND) != "file":
                return
            rec = self.rec_by_rel.get(cur.data(0, ROLE_REL))
            if rec is None:
                return
            lines = rec.lines[:4000]
            txt = number_lines(lines, 1, rec.n_lines, True)
            if rec.n_lines > 4000:
                txt += f"\n… ({rec.n_lines - 4000} خط دیگر)"
            self.preview.setPlainText(txt if rec.lines else "(فایل خالی)")

        # ---------- مسیرها ----------
        def choose_root(self):
            d = QFileDialog.getExistingDirectory(self, "پوشه‌ی ریشه‌ی پروژه", str(self.root))
            if d:
                self.root = Path(d).resolve()
                self.st = Settings.load(self.root)
                self.memory.clear()
                self.root_label.setText(f"پروژه: {self.root}")
                self.setWindowTitle(f"{APP_NAME} - {self.root.name}")
                self._apply_settings()
                self.refresh()

        def choose_out(self):
            d = QFileDialog.getExistingDirectory(self, "پوشه‌ی ذخیره‌ی خروجی", self.out_edit.text() or str(self.root))
            if d:
                self.out_edit.setText(d)

        def open_last(self):
            if self.last_export:
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.last_export)))

        # ---------- خروجی ----------
        def export(self, fmt):
            if self.scan is None or (self.worker is not None and self.worker.isRunning()):
                QMessageBox.information(self, APP_NAME, "ابتدا «بروزرسانی» را بزنید و تا پایان اسکن صبر کنید.")
                return
            sel = self.selected_rels()
            if not sel:
                QMessageBox.warning(self, APP_NAME, "هیچ فایلی انتخاب نشده است.")
                return
            out = self.out_edit.text().strip()
            if not out:
                out = QFileDialog.getExistingDirectory(self, "پوشه‌ی ذخیره‌ی خروجی", str(self.root))
                if not out:
                    return
                self.out_edit.setText(out)
            st = self._read_settings()
            st.save(self.root)
            scan, selected, out_path = self.scan, set(sel), Path(out)
            self._busy(True, f"در حال ساخت خروجی {fmt}…")
            self.worker = Worker(
                lambda prog, cancel: export_bundle(scan, selected, st, fmt, out_path, prog, cancel), self
            )
            self.worker.progress.connect(self._on_progress)
            self.worker.done.connect(self._on_export_done)
            self.worker.failed.connect(self._on_failed)
            self.worker.start()

        def _on_export_done(self, res):
            self._busy(False)
            self.last_export = res.folder
            self.btn_open.setEnabled(True)
            self._log(f"خروجی ساخته شد: {res.folder}")
            self._log(
                f"  قطعه/فایل: {res.parts} | فایل‌ها: {res.n_files} | خطوط: {res.n_lines} | توکن~: {res.est_tokens}"
            )
            for w in res.warnings:
                self._log("  هشدار: " + w)
            for name in res.written[:60]:
                self._log("  - " + name)
            self._update_stats()
            QMessageBox.information(self, APP_NAME, f"خروجی ذخیره شد:\n{res.folder}\n\nقطعه/فایل: {res.parts}")

        def closeEvent(self, ev):
            with contextlib.suppress(Exception):
                self._read_settings().save(self.root)
            super().closeEvent(ev)

    app = QApplication.instance() or QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    win = MainWindow(root)
    win.show()
    return app.exec()


# ----------------------------------------------------------------------------
def main(argv=None) -> int:
    with contextlib.suppress(Exception):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=f"{APP_NAME} {APP_VERSION}")
    ap.add_argument("--root", help="ریشه‌ی پروژه (پیش‌فرض: ریشه‌ی مخزن)")
    ap.add_argument("--format", choices=["xml", "md", "json", "txt", "rag", "files"], help="اجرای بدون GUI با این فرمت")
    ap.add_argument("--out", help="پوشه‌ی خروجی")
    ap.add_argument("--max-tokens", type=int, help="سقف توکن هر قطعه (0 = بدون تقسیم)")
    ap.add_argument("--select", action="append", help="فقط این فایل/پوشه (تکرارپذیر)")
    ap.add_argument("--exclude", action="append", help="این فایل/پوشه حذف شود (تکرارپذیر)")
    ap.add_argument("--ignore-dir", action="append")
    ap.add_argument("--ignore-ext", action="append")
    ap.add_argument("--ignore-file", action="append")
    ap.add_argument("--no-gitignore", action="store_true")
    ap.add_argument("--no-line-numbers", action="store_true")
    ap.add_argument("--no-redact", action="store_true")
    ap.add_argument("--no-symbols", action="store_true")
    ap.add_argument("--no-tree", action="store_true")
    ap.add_argument("--list", action="store_true", help="فقط درخت و آمار را چاپ کن")
    ap.add_argument("--cli", action="store_true", help="اجبار حالت خط فرمان")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    if args.format or args.list or args.cli:
        if not args.format and not args.list:
            args.format = "xml"
        return run_cli(root, args)
    return run_gui(root)


if __name__ == "__main__":
    sys.exit(main())
