from pathlib import Path
import os
p = Path(os.environ['DDV_REG'])
raw = p.read_text(encoding='utf-8-sig')
nl = '\r\n' if '\r\n' in raw else '\n'
lines = raw.splitlines()
print('MODEL_REGISTRY LINES')
for i, line in enumerate(lines, 1):
    if 'MODEL_REGISTRY' in line:
        print(str(i) + ':' + line)
assigned = False
for line in lines:
    s = line.strip()
    if s.startswith('MODEL_REGISTRY') and '=' in s.split('extend')[0]:
        assigned = True
starts = []
for i, line in enumerate(lines):
    if line.startswith('MODEL_REGISTRY.extend'):
        starts.append(i)
if assigned:
    raise SystemExit('STOP: MODEL_REGISTRY is assigned. file unchanged')
if len(starts) != 1:
    raise SystemExit('STOP: module-level extend count=' + str(len(starts)) + '. file unchanged')
i = starts[0]
depth = 0
end = None
for j in range(i, len(lines)):
    depth += lines[j].count('(') + lines[j].count('[')
    depth -= lines[j].count(')') + lines[j].count(']')
    if j > i and depth <= 0:
        end = j
        break
if end is None:
    raise SystemExit('STOP: extend block has no end. file unchanged')
bak = Path(str(p) + '.bak_registry_nameerror')
if not bak.exists():
    bak.write_bytes(p.read_bytes())
kept = lines[:i] + lines[end + 1:]
p.write_text(nl.join(kept) + nl, encoding='utf-8', newline=nl)
print('REMOVED lines ' + str(i + 1) + ' through ' + str(end + 1))
print('REMAINING')
for n, line in enumerate(kept, 1):
    if 'MODEL_REGISTRY' in line:
        print(str(n) + ':' + line)
