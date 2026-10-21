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
* ``D9`` استفاده از ``except: pass`` و رمز/مسیر مطلق هاردکدشده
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

#: الگوهایی که نشانهٔ کد مشکل‌دار هستند.
_HARDCODED_SECRET = re.compile(r"(?i)(secret_key|password|api_key|token)\s*[:=]\s*[\"'][^\"']{8,}[\"']")
_ABSOLUTE_PATH = re.compile(r"[\"']([A-Za-z]:\\\\|[A-Za-z]:\\|/home/|/Users/)")
_UTC_NOW = re.compile(r"\bdatetime\.utcnow\b")
_EXCEPT_PASS = re.compile(r"except[^\n:]*:\s*\n\s*pass\b")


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

    @property
    def qualified_name(self) -> str:
        """نام کامل جدول همراه با اسکیما."""
        return f"{self.schema}.{self.table_name}" if self.schema else self.table_name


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
        for key, value in zip(table_args.keys, table_args.values, strict=False):
            if _literal(key) == "schema":
                return _literal(value)
    return None


def _assigned_name(item: ast.stmt) -> str | None:
    """نام attribute انتساب‌یافته در کلاس."""
    if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
        return item.target.id
    if isinstance(item, ast.Assign):
        for target in item.targets:
            if isinstance(target, ast.Name):
                return target.id
    return None


def _is_column_call(value: ast.AST | None) -> bool:
    """آیا value یک فراخوانی سازندهٔ ستون است؟

    ``relationship(...)`` عمداً شمرده نمی‌شود؛ رابطه‌ها ستون نیستند.
    """
    if not (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)):
        return False
    return value.func.attr in {"Column", "mapped_column"}


# ---------------------------------------------------------------------------
# جمع‌آوری اطلاعات
# ---------------------------------------------------------------------------
def _collect_models_from_metadata() -> list[_TableModel] | None:
    """جداول ORM را از metadata واقعی SQLAlchemy می‌خواند.

    استفاده از metadata به‌جای تحلیل AST دقیق‌تر است: relationshipها، ستون‌های
    ارث‌بری‌شده از mixinها و ستون‌های implicit را به‌صورت خودکار تفکیک می‌کند.
    اگر import ناموفق باشد، ``None`` برمی‌گرداند و تحلیل AST جایگزین می‌شود.
    """
    try:
        from src.infrastructure.database.base import Base
        from src.infrastructure.database.registry import register_models

        register_models()
    except Exception:  # noqa: BLE001 - نبود ORM نباید ممیزی را متوقف کند
        return None

    models: list[_TableModel] = []
    for mapper in Base.registry.mappers:
        cls = mapper.class_
        table = mapper.local_table
        if table is None:
            continue
        models.append(
            _TableModel(
                table_name=table.name,
                file=(getattr(cls, "__module__", "<unknown>") or "<unknown>").replace(".", "/") + ".py",
                class_name=cls.__name__,
                columns={column.name for column in table.columns},
                schema=table.schema,
            )
        )
    return models


def _collect_models_from_ast(
    files: list[Path],
) -> tuple[list[_TableModel], dict[str, list[tuple[str, str]]]]:
    """جداول ORM و نام‌های کلاس تکراری را از AST جمع می‌کند."""
    models: list[_TableModel] = []
    class_names: dict[str, list[tuple[str, str]]] = {}

    for path in files:
        tree = _parse(path)
        if tree is None:
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()

        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue

            class_names.setdefault(node.name, []).append((rel, node.name))

            table_name = None
            schema = None
            columns: set[str] = set()
            for item in node.body:
                if isinstance(item, ast.Assign):
                    for target in item.targets:
                        if isinstance(target, ast.Name) and target.id == "__tablename__":
                            table_name = _literal(item.value)
                        elif isinstance(target, ast.Name) and target.id == "__table_args__":
                            schema = _schema_of(item.value)
                elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    if item.target.id == "__tablename__":
                        table_name = _literal(item.value)
                    elif item.target.id == "__table_args__":
                        schema = _schema_of(item.value)

                name = _assigned_name(item)
                if name and _is_column_call(item.value):
                    columns.add(name)

            if table_name:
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


def _collect_class_names(files: list[Path]) -> dict[str, list[tuple[str, str]]]:
    """نام کلاس‌های تعریف‌شده و فایل هر کدام."""
    class_names: dict[str, list[tuple[str, str]]] = {}
    for path in files:
        tree = _parse(path)
        if tree is None:
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                class_names.setdefault(node.name, []).append((rel, node.name))
    return class_names


def _upgrade_nodes(tree: ast.Module) -> list[ast.AST]:
    """گره‌های داخل بدنهٔ تابع ``upgrade`` یک migration.

    فقط بدنهٔ ``upgrade`` بررسی می‌شود: توابع ``downgrade`` شامل
    ``op.drop_table`` هستند و اگر کل ماژول پیمایش شود، جدول‌های حذف‌شده
    به اشتباه به‌عنوان بخشی از تاریخچهٔ رو‌به‌جلو تلقی می‌شوند.
    """
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "upgrade":
            return list(ast.walk(node))
    return list(ast.walk(tree))


def _collect_migration_tables() -> dict[str, set[str]]:
    """نگاشت «نام جدول ← ستون‌ها» از migrationهای Alembic."""
    tables: dict[str, set[str]] = {}
    if not ALEMBIC_VERSIONS.exists():
        return tables

    for path in ALEMBIC_VERSIONS.glob("*.py"):
        tree = _parse(path)
        if tree is None:
            continue
        for node in _upgrade_nodes(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if not (isinstance(func, ast.Attribute) and func.attr == "create_table"):
                continue
            table_name = _literal(node.args[0]) if node.args else None
            if not table_name:
                continue
            schema = None
            for keyword in node.keywords:
                if keyword.arg == "schema":
                    schema = _literal(keyword.value)
            key = f"{schema}.{table_name}" if schema else table_name
            columns: set[str] = set()
            for arg in node.args[1:]:
                if not (isinstance(arg, ast.Call) and isinstance(arg.func, ast.Attribute)):
                    continue
                if arg.func.attr != "Column":
                    continue
                column_name = None
                if arg.args:
                    column_name = _literal(arg.args[0])
                if column_name is None:
                    # نام ستون می‌تواند به‌صورت keyword (``name=``) بیاید.
                    for keyword in arg.keywords:
                        if keyword.arg == "name":
                            column_name = _literal(keyword.value)
                if column_name:
                    columns.add(column_name)
            tables.setdefault(key, set()).update(columns)
            tables.setdefault(table_name, set()).update(columns)

    return tables


def _ordered_revision_files() -> list[Path]:
    """فایل‌های migration به ترتیب زمانی اجرا.

    ترتیب الفبایی ``glob`` با ترتیب زنجیرهٔ Alembic یکی نیست (مثلاً
    ``873e...`` پس از ``2026...`` می‌آید). برای اینکه وضعیت نهایی هر جدول
    درست محاسبه شود، از خود Alembic برای پیمایش زنجیره استفاده می‌کنی.
    """
    try:
        from alembic.config import Config
        from alembic.script import ScriptDirectory

        config = Config()
        config.set_main_option("script_location", str(REPO_ROOT / "alembic"))
        script = ScriptDirectory.from_config(config)
        return [Path(rev.path) for rev in script.walk_revisions()]
    except Exception:  # noqa: BLE001 - نبود Alembic نباید ممیزی را متوقف کند
        return sorted(ALEMBIC_VERSIONS.glob("*.py"))


def _collect_migration_primary_keys() -> dict[str, bool]:
    """نگاشت «نام جدول ← آیا در وضعیت نهایی کلید اصلی دارد؟».

    نبودِ کلید اصلی در PostgreSQL باعث می‌شود dialect ستون ``Integer`` را
    ``SERIAL`` نکند؛ در نتیجه ستون ``id`` بدون default و بدون sequence ساخته
    می‌شود و هر INSERT با ``NotNullViolation`` می‌شکند. این نوع ایراد DDL
    توسط ``alembic check`` قابل کشف نیست (آن فقط مجموعهٔ ستون‌ها را مقایسه
    می‌کند)؛ بنابراین اینجا بررسی می‌شود.
    """
    primary_keys: dict[str, bool] = {}

    for path in _ordered_revision_files():
        tree = _parse(path)
        if tree is None:
            continue
        for node in _upgrade_nodes(tree):
            if not (
                isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "create_table"
            ):
                continue
            table_name = _literal(node.args[0]) if node.args else None
            if not table_name:
                continue
            schema = None
            for keyword in node.keywords:
                if keyword.arg == "schema":
                    schema = _literal(keyword.value)
            key = f"{schema}.{table_name}" if schema else table_name

            has_primary_key = False
            for arg in node.args[1:]:
                if isinstance(arg, ast.Call) and isinstance(arg.func, ast.Attribute):
                    if arg.func.attr == "PrimaryKeyConstraint":
                        has_primary_key = True
                    elif arg.func.attr == "Column":
                        # ``primary_key=True`` روی ستون نیز کلید اصلی معتبر است
                        # و در PostgreSQL به SERIAL تبدیل می‌شود.
                        for keyword in arg.keywords:
                            if (
                                keyword.arg == "primary_key"
                                and isinstance(keyword.value, ast.Constant)
                                and keyword.value.value
                            ):
                                has_primary_key = True
            primary_keys[key] = primary_keys.get(key, False) or has_primary_key
            primary_keys.setdefault(table_name, primary_keys[key])

        # عملیات بعدی می‌توانند کلید اصلی را اضافه یا کل جدول را حذف کنند؛
        # وضعیت نهایی مهم است، نه وضعیت لحظهٔ ایجاد جدول.
        for node in _upgrade_nodes(tree):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in {"create_primary_key", "drop_table"}
            ):
                continue
            schema = None
            for keyword in node.keywords:
                if keyword.arg == "schema":
                    schema = _literal(keyword.value)

            if node.func.attr == "create_primary_key":
                if len(node.args) < 2:
                    continue
                target = _literal(node.args[1])
                if not target:
                    continue
                key = f"{schema}.{target}" if schema else target
                primary_keys[key] = True
                primary_keys.setdefault(target, True)
            else:  # drop_table
                if not node.args:
                    continue
                target = _literal(node.args[0])
                if not target:
                    continue
                key = f"{schema}.{target}" if schema else target
                primary_keys.pop(key, None)
                primary_keys.pop(target, None)

    return primary_keys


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

    metadata_models = _collect_models_from_metadata()
    if metadata_models is not None:
        models = metadata_models
    else:
        models, _ = _collect_models_from_ast(files)

    class_names = _collect_class_names(files)
    migration_tables = _collect_migration_tables()
    migration_primary_keys = _collect_migration_primary_keys()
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
        migration_columns = migration_tables.get(model.qualified_name)
        if migration_columns is None:
            migration_columns = migration_tables.get(model.table_name)
        if migration_columns is None:
            findings.append(
                Finding(
                    "D4",
                    "ERROR",
                    model.file,
                    f"جدول {model.qualified_name!r} (کلاس {model.class_name}) هیچ migrationای ندارد.",
                )
            )
            continue
        missing = model.columns - migration_columns
        extra = migration_columns - model.columns
        if missing:
            findings.append(
                Finding(
                    "D3",
                    "ERROR",
                    model.file,
                    f"ستون‌های {sorted(missing)} در جدول {model.qualified_name!r} در migration وجود ندارند.",
                )
            )
        if extra:
            findings.append(
                Finding(
                    "D3",
                    "WARNING",
                    model.file,
                    f"ستون‌های {sorted(extra)} در جدول {model.qualified_name!r} "
                    f"در ORM تعریف نشده‌اند ولی در migration وجود دارند.",
                )
            )

    # D10 — جدول بدون کلید اصلی (ایراد DDL که alembic check نمی‌بیند)
    for table, has_primary_key in sorted(migration_primary_keys.items()):
        if has_primary_key:
            continue
        findings.append(
            Finding(
                "D10",
                "ERROR",
                "alembic/versions",
                f"جدول {table!r} بدون PrimaryKeyConstraint ساخته می‌شود؛ در "
                f"PostgreSQL ستون id بدون sequence ساخته می‌شود و هر INSERT "
                f"با NotNullViolation شکست می‌خورد.",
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

    # D8/D9 — الگوهای متنی مشکل‌دار
    for path in files:
        rel = path.relative_to(REPO_ROOT).as_posix()
        source = path.read_text(encoding="utf-8-sig", errors="replace")
        for index, line in enumerate(source.splitlines(), start=1):
            if _UTC_NOW.search(line):
                findings.append(
                    Finding(
                        "D8",
                        "ERROR",
                        f"{rel}:{index}",
                        "استفاده از datetime.utcnow (deprecated و naive). از datetime.now(timezone.utc) استفاده کنید.",
                    )
                )
            if _ABSOLUTE_PATH.search(line):
                findings.append(
                    Finding(
                        "D9",
                        "ERROR",
                        f"{rel}:{index}",
                        f"مسیر مطلق هاردکدشده: {line.strip()[:100]}",
                    )
                )
            if _HARDCODED_SECRET.search(line) and "config/" not in path.as_posix():
                findings.append(
                    Finding(
                        "D9",
                        "WARNING",
                        f"{rel}:{index}",
                        "احتمالاً مقدار محرمانهٔ هاردکدشده: " + line.strip()[:100],
                    )
                )
        for match in _EXCEPT_PASS.finditer(source):
            line_number = source[: match.start()].count("\n") + 1
            findings.append(
                Finding(
                    "D9",
                    "ERROR",
                    f"{rel}:{line_number}",
                    "بلعیدن خطا با 'except: pass' — خطا باید ثبت یا بازپخش شود.",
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
