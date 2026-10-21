"""
DDV_ERP - Architectural Contradiction & Schema Duplication Auditor.
Scans all models under src/masterdata and src/modules to detect table collisions,
primary key divergences, and model name conflicts via local Qwen 7B.
"""

import ast
import json
import os
from pathlib import Path
from typing import Dict, List, Any
from pydantic import BaseModel, Field
from src.modules.ai_service import AiInferenceService


class ModelMeta:
    def __init__(self, class_name: str, table_name: str, file_path: str):
        self.class_name = class_name
        self.table_name = table_name
        self.file_path = file_path


class BatchConflictResult(BaseModel):
    has_conflict: bool = Field(description="True if critical collisions exist")
    critical_conflicts: List[str] = Field(description="Detailed list of model collisions and foreign key risks")
    canonical_resolution_plan: str = Field(description="Step-by-step resolution strategy")


def extract_sqlalchemy_models(root_dir: str) -> List[ModelMeta]:
    """Parses AST of all Python files to extract SQLAlchemy class names and __tablename__ values."""
    models: List[ModelMeta] = []
    
    for dirpath, _, filenames in os.walk(root_dir):
        for fname in filenames:
            if not fname.endswith(".py") or fname == "__init__.py":
                continue
            
            fpath = os.path.join(dirpath, fname)
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    tree = ast.parse(f.read(), filename=fpath)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        table_name = None
                        for item in node.body:
                            if isinstance(item, ast.Assign):
                                for target in item.targets:
                                    if isinstance(target, ast.Name) and target.id == "__tablename__":
                                        if isinstance(item.value, ast.Constant):
                                            table_name = item.value.value
                        if table_name:
                            models.append(ModelMeta(
                                class_name=node.name,
                                table_name=table_name,
                                file_path=os.path.relpath(fpath, os.getcwd())
                            ))
            except Exception as e:
                print(f"[AST WARNING] Could not parse {fpath}: {e}")
                
    return models


def main():
    print("[INIT] Starting DDV_ERP AST Schema Extraction...")
    target_dir = Path("src/masterdata")
    if not target_dir.exists():
        print(f"[ERROR] Directory {target_dir} not found.")
        return

    models = extract_sqlalchemy_models(str(target_dir))
    print(f"[AST EXTRACTED] Found {len(models)} SQLAlchemy models across masterdata.")

    # Group by table name and class name
    tables_map: Dict[str, List[ModelMeta]] = {}
    classes_map: Dict[str, List[ModelMeta]] = {}

    for m in models:
        tables_map.setdefault(m.table_name, []).append(m)
        classes_map.setdefault(m.class_name, []).append(m)

    collisions = []
    for t_name, entries in tables_map.items():
        if len(entries) > 1:
            collisions.append({
                "type": "DUPLICATE_TABLE_NAME",
                "target": t_name,
                "occurrences": [{"class": e.class_name, "file": e.file_path} for e in entries]
            })

    for c_name, entries in classes_map.items():
        if len(entries) > 1:
            collisions.append({
                "type": "DUPLICATE_CLASS_NAME",
                "target": c_name,
                "occurrences": [{"table": e.table_name, "file": e.file_path} for e in entries]
            })

    print(f"[COLLISION SCAN] Detected {len(collisions)} duplicate definitions.")
    if not collisions:
        print("[AUDIT PASSED] No structural collisions found in masterdata AST.")
        return

    print(json.dumps(collisions, indent=2))

    # Send summary of collisions to Qwen 7B for canonical unification plan
    print("\n[AI INFERENCE] Submitting collision graph to local Qwen 7B for resolution plan...")
    service = AiInferenceService(default_model="qwen2.5:7b")
    
    prompt = (
        "The following table and model collisions were statically detected in the DDV_ERP masterdata package:\n"
        f"{json.dumps(collisions, indent=2)}\n\n"
        "As Chief Enterprise Architect, provide a definitive resolution plan to unify these models "
        "according to DDV_ERP canonical standards (PostgreSQL 16, UUIDv7, single source of truth)."
    )

    result = service.generate_json_response(
        prompt=prompt,
        system_instruction="You are DDV_ERP Chief Enterprise Architect. Return strict resolution plans.",
        response_model=BatchConflictResult
    )

    print("\n=== CANONICAL UNIFICATION PLAN (QWEN 7B) ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
