from pathlib import Path
import os, re
p = Path(os.environ['DDV_REG'])
text = p.read_text(encoding='utf-8')
if re.search(r'(?m)^MODEL_REGISTRY\s*(?::[^\n=]+)?\s*=', text):
    print('KEEP: MODEL_REGISTRY assigned')
else:
    bak = Path(str(p) + '.bak_registry_nameerror')
    if not bak.exists():
        bak.write_bytes(p.read_bytes())
    pat = r'\nfrom src\.masterdata\.logistics\.equipment import \(\n(?:.*\n)*?\)\n+MODEL_REGISTRY\.extend\(\[\n(?:.*\n)*?\]\)\n?'
    new, n = re.subn(pat, '\n', text, count=1)
    if n == 0:
        new, n = re.subn(r'\nMODEL_REGISTRY\.extend\(\[\n(?:.*\n)*?\]\)\n?', '\n', text, count=1)
    if n != 1 or 'MODEL_REGISTRY' in new:
        raise SystemExit('STOP: extend block not removed cleanly. file unchanged')
    p.write_text(new, encoding='utf-8', newline='\n')
    print('REMOVED module-level MODEL_REGISTRY.extend')
