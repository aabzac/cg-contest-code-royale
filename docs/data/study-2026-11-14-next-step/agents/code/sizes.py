"""Artifact character cost per shipped file and per MainBot member, mimicking FileMerger's line filter."""
import os, re, sys
ROOT = sys.argv[1]
SRC = os.path.join(ROOT, 'src/main/java')
SHIP = ['cr/core', 'cr/bot/Bot.java', 'cr/bot/current', 'cr/submit/CGRunner.java']
SKIP = {'cr/core/MapGen.java'}

def kept_lines(path):
    out = []
    for line in open(path, encoding='utf-8').read().replace('\r\n', '\n').split('\n'):
        t = line.strip()
        if not t or t.startswith('//') or t.startswith('*'):
            continue
        if t.startswith('/*'):
            end = t.find('*/')
            if end < 0 or not t[end+2:].strip():
                continue
            line = t[end+2:].strip(); t = line
        if t.startswith('package ') or t.startswith('import '):
            continue
        out.append(line)
    return out

files = []
for s in SHIP:
    p = os.path.join(SRC, s)
    if os.path.isdir(p):
        for f in sorted(os.listdir(p)):
            if f.endswith('.java') and (s + '/' + f) not in SKIP:
                files.append(s + '/' + f)
    else:
        files.append(s)
total = 0
for f in files:
    ls = kept_lines(os.path.join(SRC, f))
    c = sum(len(l) + 1 for l in ls)
    total += c
    print(f"{f:40s} {len(ls):5d} lines {c:7d} chars  {c/max(1,len(ls)):.0f}/line")
print('total kept (excl. headers/imports)', total)

# per-member split of MainBot: split at lines with 4-space indent that start a member
ls = kept_lines(os.path.join(SRC, 'cr/bot/current/MainBot.java'))
cur, acc = 'header', {}
order = []
for l in ls:
    m = re.match(r'^    (?:@Override )?(?:public |private |static |final )*[\w<>\[\]\.]+ (\w+)\(', l)
    if m:
        cur = m.group(1)
        if cur in acc: cur = cur + '#2'
        order.append(cur)
    acc[cur] = acc.get(cur, 0) + len(l) + 1
for k in ['header'] + order:
    print(f"  MainBot.{k:22s} {acc[k]:6d}")
