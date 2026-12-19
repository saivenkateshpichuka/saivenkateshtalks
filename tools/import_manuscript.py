#!/usr/bin/env python3
"""Import a Telugu manuscript .txt into content/chapters.json.
Usage: python3 tools/import_manuscript.py path/to/manuscript.txt
Re-running merges: chapters found in the file replace the same chapter numbers in chapters.json.
Chapter headings look like:  అధ్యాయం 12 — Title
"""
import re, sys, json, os
TOTAL_PLANNED = 25
src = sys.argv[1]
L = open(src, encoding='utf-8').read().splitlines()
H = re.compile(r'^అధ్యాయం\s+(\d+)\s*[—-]\s*(.+?)\s*$')
heads = [(i, int(m.group(1)), m.group(2)) for i, l in enumerate(L) if (m := H.match(l.strip()))]
SAY = re.compile(r'^([^\s:“"]{1,18}):\s*(["“].*)$')
def blocks_for(lines):
    out, buf = [], []
    def flush():
        nonlocal buf
        if len(buf) >= 2: out.append({'t': 'verse', 'lines': buf})
        else:
            for b in buf: out.append({'t': 'p', 'x': b})
        buf = []
    for raw in lines:
        s = raw.strip()
        if not s: continue
        if re.fullmatch(r'\*\s*\*\s*\*|\*\*\*', s): flush(); out.append({'t': 'break'}); continue
        if re.match(r'^—\s*అధ్యాయం.*ముగింపు\s*—$', s): flush(); continue
        if s.startswith('[అధ్యాయం'): continue
        m = SAY.match(s)
        if m: flush(); out.append({'t': 'say', 'who': m.group(1), 'x': m.group(2)}); continue
        if len(s) <= 62 and not s.endswith(('”', '"')): buf.append(s); continue
        flush(); out.append({'t': 'p', 'x': s})
    flush()
    return out
path = 'content/chapters.json'
data = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'planned': TOTAL_PLANNED, 'chapters': {}}
bounds = [h[0] for h in heads] + [len(L)]
for k, (i, n, title) in enumerate(heads):
    data['chapters'][str(n)] = {'n': n, 'title': title, 'blocks': blocks_for(L[i+1:bounds[k+1]])}
json.dump(data, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
print('chapters:', sorted(int(k) for k in data['chapters']))
