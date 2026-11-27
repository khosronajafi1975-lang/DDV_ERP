from pathlib import Path
import os
root = Path(os.environ['DDV_ROOT'])
out = root / '_audit' / 'dg_style_report.txt'
mods = [
    root / 'src' / 'modules' / 'dg02_customer_management',
    root / 'src' / 'modules' / 'dg02_crm',
    root / 'src' / 'modules' / 'dg05_cargo_goods',
    root / 'src' / 'modules' / 'dg06_fleet_management',
    root / 'src' / 'modules' / 'dg07_driver_management',
    root / 'src' / 'presentation' / 'styles',
]
lines = []
def add(s=''):
    lines.append(s)
for mod in mods:
    add('=' * 80)
    add('TREE ' + str(mod))
    if not mod.exists():
        add('MISSING')
        continue
    for path in sorted(mod.rglob('*')):
        if path.is_file() and '__pycache__' not in path.parts and path.suffix.lower() in {'.py', '.qss', '.css'}:
            add(str(path.relative_to(root)) + '  ' + str(path.stat().st_size))
add('')
add('=' * 80)
add('FULL FILES')
for mod in mods:
    if not mod.exists():
        continue
    for path in sorted(mod.rglob('*')):
        if not path.is_file() or path.suffix.lower() != '.py' or '__pycache__' in path.parts:
            continue
        rel = str(path.relative_to(root)).replace('\\', '/')
        keep = (
            'presentation/styles' in rel
            or path.name.endswith(('dashboard_view.py', '_view.py', '_form.py', '_dialog.py'))
            or 'presentation' in path.parts
        )
        if not keep:
            continue
        data = path.read_text(encoding='utf-8', errors='replace')
        add('')
        add('#' * 80)
        add('FILE ' + rel + ' bytes=' + str(path.stat().st_size))
        add('#' * 80)
        add(data)
reg = Path(os.environ['DDV_REG'])
add('')
add('#' * 80)
add('FILE ' + str(reg))
add('#' * 80)
add(reg.read_text(encoding='utf-8', errors='replace') if reg.exists() else 'MISSING')
out.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
print(out)
print(out.stat().st_size)
