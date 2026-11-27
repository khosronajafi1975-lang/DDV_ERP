from pathlib import Path
import os
root = Path(os.environ['DDV_ROOT'])
out = root / '_audit' / 'dg_style_hits.txt'
mods = [
    root / 'src' / 'modules' / 'dg02_customer_management',
    root / 'src' / 'modules' / 'dg02_crm',
    root / 'src' / 'modules' / 'dg05_cargo_goods',
    root / 'src' / 'modules' / 'dg06_fleet_management',
    root / 'src' / 'modules' / 'dg07_driver_management',
    root / 'src' / 'presentation' / 'styles',
]
keys = ('setStyleSheet', 'theme', 'palette', 'resolve_ui_font', 'design_tokens', 'QColor', 'stylesheet', '.qss')
buf = []
def add(s=''):
    buf.append(s)
for mod in mods:
    add('=' * 60)
    add(str(mod))
    if not mod.exists():
        add('MISSING')
        continue
    for path in sorted(mod.rglob('*.py')):
        if '__pycache__' in path.parts:
            continue
        rel = str(path.relative_to(root))
        if 'presentation' not in path.parts and 'styles' not in path.parts:
            continue
        rows = path.read_text(encoding='utf-8', errors='replace').splitlines()
        hits = []
        for n, line in enumerate(rows, 1):
            if any(k in line for k in keys):
                hits.append(str(n) + ':' + line[:240])
        if not hits and not path.name.endswith('dashboard_view.py'):
            continue
        add('')
        add('FILE ' + rel)
        add('IMPORTS')
        for n, line in enumerate(rows[:50], 1):
            if line.startswith('import ') or line.startswith('from ') or line.startswith('class '):
                add(str(n) + ':' + line[:240])
        add('HITS ' + str(len(hits)))
        buf.extend(hits[:80])
out.write_text('\n'.join(buf) + '\n', encoding='utf-8', newline='\n')
print(out)
print(out.stat().st_size)
