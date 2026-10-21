"""ممیزی تناقض‌های کدبیس — دروازهٔ کیفیت CI.

نسخهٔ قبلی این اسکریپت سه ایراد بنیادی داشت:

1. **دامنهٔ اشتباه:** فقط ``src/masterdata`` را اسکن می‌کرد، در حالی که
   تکراری‌های واقعی در ``src/domains`` و ``src/infrastructure`` بودند.
2. **سیگنال‌های ضعیف:** فقط ``__tablename__`` تکراری و نام کلاس تکراری را
   می‌دید؛ هیچ مقایسه‌ای بین ORM و migration انجام نمی‌داد.
3. **وابستگی به LLM:** در زمان import، ``AiInferenceService`` را بارگذاری
   می‌کرد؛ در نتیجه اسکریپت با ``TypeError`` می‌مرد و هرگز به مرحلهٔ اصلی
   نمی‌رسید.

نسخهٔ فعلی کاملاً بدون وابستگی خارجی است، کل ``src/`` را پویش می‌کند و در
صورت یافتن تناقض با کد خروج ``1`` برمی‌گردد (تا در CI شکست پروژه را بدهد).

بررسی‌های انجام‌شده
-------------------
* ``D1`` تعریف تکراری جدول (``__tablename__``) در دو فایل مختلف
* ``D2`` نام کلاس تکراری در سطح ماژول‌های ``src``
* ``D3`` ناسازگاری ستون‌های ORM با migrationها (ستون جاافتاده یا اضافه)
* ``D4`` جدول ORM بدون migration
* ``D5`` تعریف تکراری enum
* ``D6`` فایل ``.py`` صفر بایتی
* ``D7`` پوشهٔ پکیج بدون ``__init__.py``
* ``D8`` استفاده از ``datetime.utcnow`` (deprecated و naive)
* ``D9`` متغیر محیطی/رمز/مسیر مطلق هاردکدشده
"""

from __future__ import annotations

import ast
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

__all__ = ["Finding", "audit", "main"]

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = REPO_ROOT / "src"
ALEMBIC_VERSIONS = REPO_ROOT / "alembic" / "versions"

#: پوشه‌هایی که اسکن نمی‌شوند (خارج از کد محصول).
EXCLUDED_PARTS = {"__pycache__", "venv", ".venv", "tests", "tools", "scripts"}

#: الگوی تعریف enum در AST.
_ENUM_BASES = {"Enum", "IntEnum", "StrEnum", "Flag", "IntFlag"}

#: الگوی ستون‌های ORM که در migration باید وجود داشته باشند.
_COLUMN_HINT = re.compile(r"^\s*(\w+)\s*:\s*Mapped\[", re.MULTILINE)

#: الگوهایی که نشانهٔ کد مشکل‌دار هستند.
_HARDCODED_SECRET = re.compile(r"(?i)(secret_key|password|api_key|token)\s*[:=]\s*[\"'][^\"']{8,}[\"']")
_ABSOLUTE_PATH = re.compile(r"[\"']([A-Za-z]:\\\\|[A-Za-z]:\\|/home/|/Users/)")
_UTC_NOW = re.compile(r"\bdatetime\.utcnow\b")


@dataclass
class Finding:
    """یک تناقض یا ایراد کشف‌شده."""

    code: str
    severity: str
    path: str
    message: str

    def __str__(self) -> str:  # pragma: no cover - فقط برای نمایش
        return f"[{self.severity}] {self.code} {self.path}: {self.message}"


@dataclass
class _TableModel:
    """اطلاعات یک جدول ORM."""

    table_name: str
    file: str
    class_name: str
    columns: set[str] = field(default_factory=set)
    schema: str | None = None


# ---------------------------------------------------------------------------
# ابزارهای AST
# ---------------------------------------------------------------------------
def _iter_python_files(root: Path) -> Iterable[Path]:
    """همهٔ فایل‌های پایتون زیر یک ریشه (بدون پوشه‌های حذف‌شده)."""
    for path in root.rglob("*.py"):
        if any(part in EXCLUDED_PARTS for part in path.parts):
            continue
        yield path


def _parse(path: Path) -> ast.Module | None:
    """parse امن یک فایل؛ در صورت خطا ``None`` برمی‌گرداند."""
    try:
        return ast.parse(path.read_text(encoding="utf-8-sig"))
    except (OSError, SyntaxError):
        return None


def _literal(node: ast.AST | None) -> str | None:
    """مقدار یک رشتهٔ literal در AST."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _schema_of(table_args: ast.AST | None) -> str | None:
    """اسکیمای یک ``__table_args__``."""
    if isinstance(table_args, ast.Dict):
        for key, value in zip(table_args.keys, table_args.values):
            if _literal(key) == "schema":
                return _literal(value)
    return None


# ---------------------------------------------------------------------------
# جمع‌آوری اطلاعات
# ---------------------------------------------------------------------------
def _collect_models(files: list[Path]) -> tuple[list[_TableModel], dict[str, list[tuple[str, str]]]]:
    """جداول ORM و نام‌های کلاس تکراری را جمع می‌کند."""
    models: list[_TableModel] = []
    class_names: dict[str, list[tuple[str, str]]] = {}

    for path in files:
        tree = _parse(path)
        if tree is None:
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        source = path.read_text(encoding="utf-8-sig", errors="replace")

        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue

            class_names.setdefault(node.name, []).append((rel, node.name))

            table_name = None
            schema = None
            columns: set[str] = set()
            for item in node.body:
                if not isinstance(item, ast.Assign):
                    continue
                for target in item.targets:
                    if isinstance(target, ast.Name) and target.id == "__tablename__":
                        table_name = _literal(item.value)
                    elif isinstance(target, ast.Name) and target.id == "__table_args__":
                        schema = _schema_of(item.value)
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    if item.target.id == "__tablename__":
                        table_name = _literal(item.value)

            if table_name:
                block = _class_block(source, node)
                columns = set(_COLUMN_HINT.findall(block))
                models.append(
                    _TableModel(
                        table_name=table_name,
                        file=rel,
                        class_name=node.name,
                        columns=columns,
                        schema=schema,
                    )
                )

    return models, class_names


def _class_block(source: str, node: ast.ClassDef) -> str:
    """قطعهٔ متن سورس مربوط به یک کلاس."""
    lines = source.splitlines()
    start = node.lineno - 1
    end = node.end_lineno or node.lineno
    return "\n".join(lines[start:end])


def _collect_migration_tables() -> dict[str, set[str]]:
    """نگاشت «نام جدول ← ستون‌ها» از migrationهای Alembic."""
    tables: dict[str, set[str]] = {}
    if not ALEMBIC_VERSIONS.exists():
        return tables

    for path in ALEMBIC_VERSIONS.glob("*.py"):
        tree = _parse(path)
        if tree is None:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if not (isinstance(func, ast.Attribute) and func.attr == "create_table"):
                continue
            table_name = _literal(node.args[0]) if node.args else None
            if not table_name:
                continue
            columns: set[str] = set()
            for arg in node.args[1:]:
                if not (isinstance(arg, ast.Call) and isinstance(arg.func, ast.Attribute)):
                    continue
                if arg.func.attr != "Column":
                    continue
                if arg.args:
                    column_name = _literal(arg.args[0])
                    if column_name:
                        columns.add(column_name)
            tables.setdefault(table_name, set()).update(columns)

    return tables


def _collect_enums(files: list[Path]) -> dict[str, list[str]]:
    """نام enumهای تعریف‌شده و فایل هر کدام."""
    enums: dict[str, list[str]] = {}
    for path in files:
        tree = _parse(path)
        if tree is None:
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            bases = {base.id if isinstance(base, ast.Name) else ast.unparse(base) for base in node.bases}
            if bases & _ENUM_BASES:
                enums.setdefault(node.name, []).append(rel)
    return enums


# ---------------------------------------------------------------------------
# بررسی‌ها
# ---------------------------------------------------------------------------
def audit() -> list[Finding]:
    """تمام تناقض‌های کدبیس را بررسی می‌کند."""
    findings: list[Finding] = []
    files = sorted(_iter_python_files(SRC_ROOT))

    models, class_names = _collect_models(files)
    migration_tables = _collect_migration_tables()
    enums = _collect_enums(files)

    # D1 — تعریف تکراری جدول
    by_table: dict[str, list[_TableModel]] = {}
    for model in models:
        by_table.setdefault(model.table_name, []).append(model)
    for table, items in by_table.items():
        if len(items) > 1:
            locations = " | ".join(f"{item.file}:{item.class_name}" for item in items)
            findings.append(
                Finding(
                    "D1",
                    "ERROR",
                    items[0].file,
                    f"جدول {table!r} در {len(items)} فایل تعریف شده است: {locations}",
                )
            )

    # D2 — نام کلاس تکراری
    for name, locations in class_names.items():
        unique_files = {rel for rel, _ in locations}
        if len(unique_files) > 1 and not name.startswith("_"):
            findings.append(
                Finding(
                    "D2",
                    "ERROR",
                    sorted(unique_files)[0],
                    f"نام کلاس {name!r} در {len(unique_files)} فایل تکرار شده است: " + " | ".join(sorted(unique_files)),
                )
            )

    # D3/D4 — ناسازگاری ORM با migration
    for model in models:
        if model.table_name not in migration_tables:
            findings.append(
                Finding(
                    "D4",
                    "ERROR",
                    model.file,
                    f"جدول {model.table_name!r} (کلاس {model.class_name}) هیچ migrationای ندارد.",
                )
            )
            continue
        migration_columns = migration_tables[model.table_name]
        missing = model.columns - migration_columns
        extra = migration_columns - model.columns
        if missing:
            findings.append(
                Finding(
                    "D3",
                    "ERROR",
                    model.file,
                    f"ستون‌های {sorted(missing)} در جدول {model.table_name!r} در migration وجود ندارند.",
                )
            )
        if extra:
            findings.append(
                Finding(
                    "D3",
                    "WARNING",
                    model.file,
                    f"ستون‌های {sorted(extra)} در جدول {model.table_name!r} "
                    f"در ORM تعریف نشده‌اند ولی در migration وجود دارند.",
                )
            )

    # D5 — enum تکراری
    for name, locations in enums.items():
        if len(locations) > 1:
            findings.append(
                Finding(
                    "D5",
                    "ERROR",
                    locations[0],
                    f"enum {name!r} در {len(locations)} فایل تعریف شده است: " + " | ".join(sorted(locations)),
                )
            )

    # D6 — فایل صفر بایتی
    for path in files:
        if path.stat().st_size == 0:
            findings.append(
                Finding(
                    "D6",
                    "ERROR",
                    path.relative_to(REPO_ROOT).as_posix(),
                    "فایل پایتون خالی است.",
                )
            )

    # D7 — پوشهٔ پکیج بدون __init__.py
    for path in files:
        if path.name == "__init__.py":
            continue
        parent = path.parent
        if not (parent / "__init__.py").exists():
            findings.append(
                Finding(
                    "D7",
                    "ERROR",
                    path.relative_to(REPO_ROOT).as_posix(),
                    f"پوشهٔ {parent.relative_to(REPO_ROOT).as_posix()} "
                    f"__init__.py ندارد و به‌صورت namespace package بارگذاری می‌شود.",
                )
            )

    # D8 — datetime.utcnow
    for path in files:
        source = path.read_text(encoding="utf-8-sig", errors="replace")
        for index, line in enumerate(source.splitlines(), start=1):
            if _UTC_NOW.search(line):
                findings.append(
                    Finding(
                        "D8",
                        "ERROR",
                        f"{path.relative_to(REPO_ROOT).as_posix()}:{index}",
                        "استفاده از datetime.utcnow (deprecated و naive). از datetime.now(timezone.utc) استفاده کنید.",
                    )
                )

    # D9 — رمز/مسیر مطلق هاردکدشده
    for path in files:
        source = path.read_text(encoding="utf-8-sig", errors="replace")
        for index, line in enumerate(source.splitlines(), start=1):
            if _ABSOLUTE_PATH.search(line):
                findings.append(
                    Finding(
                        "D9",
                        "ERROR",
                        f"{path.relative_to(REPO_ROOT).as_posix()}:{index}",
                        f"مسیر مطلق هاردکدشده: {line.strip()[:100]}",
                    )
                )
            if _HARDCODED_SECRET.search(line) and "config/" not in path.as_posix():
                findings.append(
                    Finding(
                        "D9",
                        "WARNING",
                        f"{path.relative_to(REPO_ROOT).as_posix()}:{index}",
                        "احتمالاً مقدار محرمانهٔ هاردکدشده: " + line.strip()[:100],
                    )
                )

    return findings


def main() -> int:
    """نقطهٔ ورود اسکریپت. کد خروج ۱ در صورت یافتن خطای ERROR."""
    findings = audit()
    errors = [f for f in findings if f.severity == "ERROR"]
    warnings = [f for f in findings if f.severity == "WARNING"]

    print("=" * 78)
    print("DDV_ERP — ممیزی تناقض‌های کدبیس")
    print("=" * 78)

    for finding in findings:
        print(finding)

    print("-" * 78)
    print(f"خطاها: {len(errors)} | هشدارها: {len(warnings)}")
    if not findings:
        print("[AUDIT PASSED] هیچ تناقضی یافت نشد.")
    else:
        print("[AUDIT FAILED] تناقض‌هایی یافت شد که باید رفع شوند.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
