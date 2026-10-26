from datetime import datetime, timezone
from sqlalchemy import inspect
from src.infrastructure.database.engine import get_engine
from src.infrastructure.database.registry import register_models, Base

EXPECTED_DB_ONLY = {
    ("public", "alembic_version"),
}

def run_parity_audit():
    register_models()

    engine = get_engine()
    inspector = inspect(engine)

    default_schema = inspector.default_schema_name

    schemas = sorted({default_schema} | {t.schema or default_schema for t in Base.metadata.tables.values()})

    live = {(s, n) for s in schemas for n in inspector.get_table_names(schema=s)}
    models = {(t.schema or default_schema, t.name) for t in Base.metadata.tables.values()}

    matched = live & models
    db_only = live - models
    models_only = models - live

    db_only_expected = sorted(db_only & EXPECTED_DB_ONLY)
    db_only_unexpected = sorted(db_only - EXPECTED_DB_ONLY)

    report_lines = [
        "# PHASE 3: MODELS & SCHEMA PARITY AUDIT REPORT",
        f"**Audit Timestamp (UTC):** {datetime.now(timezone.utc).isoformat()}",
        f"**Database:** {engine.url.database}",
        f"**Default schema:** `{default_schema}`",
        f"**Checked schemas:** {', '.join(f'`{s}`' for s in schemas)}",
        "",
        "## Summary Metrics",
        f"- **Live DB tables (checked schemas):** {len(live)}",
        f"- **Registered model tables:** {len(models)}",
        f"- **Matched (schema+table):** {len(matched)}",
        f"- **DB only:** {len(db_only)} (expected: {len(db_only_expected)} | unexpected: {len(db_only_unexpected)})",
        f"- **Models only:** {len(models_only)}",
        "",
        "## Matched Tables",
    ]
    for s, n in sorted(matched):
        report_lines.append(f"- [x] `{s}.{n}`")

    report_lines.extend(["", "## DB Only Tables (Expected)"])
    if db_only_expected:
        for s, n in db_only_expected:
            report_lines.append(f"- [x] `{s}.{n}` (alembic control table)")
    else:
        report_lines.append("- (none)")

    report_lines.extend(["", "## DB Only Tables (Unexpected)"])
    if db_only_unexpected:
        for s, n in db_only_unexpected:
            report_lines.append(f"- [ ] `{s}.{n}`")
    else:
        report_lines.append("- (none)")

    report_lines.extend(["", "## Model Tables Missing in Live DB"])
    if models_only:
        for s, n in sorted(models_only):
            report_lines.append(f"- [ ] `{s}.{n}`")
    else:
        report_lines.append("- (none)")

    out_path = "audit/phase3/PHASE3_PARITY_REPORT.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    ok = (len(models_only) == 0 and len(db_only_unexpected) == 0)
    print(f"PHASE3_PARITY_OK={ok} | live={len(live)} models={len(models)} matched={len(matched)} db_only_unexpected={len(db_only_unexpected)} models_only={len(models_only)}")
    print(f"Report updated at: {out_path}")

if __name__ == "__main__":
    run_parity_audit()
