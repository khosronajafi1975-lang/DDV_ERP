from pathlib import Path
import subprocess
import sys

root = Path(r'D:\DDV_ERP')
sys.path.insert(0, str(root))

from alembic.config import Config
from alembic.script import ScriptDirectory
from src.infrastructure.database.base import Base
from src.infrastructure.database.registry import register_models
from tools.generate_migration import generate

register_models(verify_migrations=False)
wanted = [
    'md_equipment_categories',
    'md_equipment_types',
    'md_equipment_edi_codes',
]
keys = []
for name in wanted:
    matches = [key for key in Base.metadata.tables if key == name or key.endswith('.' + name)]
    if len(matches) != 1:
        print('STOP table lookup', name, matches)
        raise SystemExit(2)
    keys.append(matches[0])
print('TABLES', ', '.join(keys))

cfg = Config(str(root / 'alembic.ini'))
heads = ScriptDirectory.from_config(cfg).get_heads()
print('HEADS', ', '.join(heads))
if len(heads) != 1:
    print('STOP: alembic heads is not exactly one. nothing written')
    raise SystemExit(2)
down = heads[0]
revision = '20261121_create_md_equipment'
target = root / 'alembic' / 'versions' / (revision + '_generated.py')
if target.exists():
    print('STOP: already exists', target)
    raise SystemExit(2)

text = generate(revision, down, keys)
kept = [line for line in text.splitlines() if 'DROP SCHEMA' not in line]
target.write_text('\n'.join(kept) + '\n', encoding='utf-8', newline='\n')
print('WRITTEN', target)

upgrade = subprocess.run(
    [sys.executable, '-m', 'alembic', 'upgrade', 'head'],
    cwd=str(root),
)
print('UPGRADE_EXIT', upgrade.returncode)
raise SystemExit(upgrade.returncode)
