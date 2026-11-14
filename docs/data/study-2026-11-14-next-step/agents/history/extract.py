import sys, re, os, glob
sys_ = __import__("sys"); sys_.stdout.reconfigure(encoding="utf-8")
root = sys.argv[1]
pat = re.compile(sys.argv[2], re.I)
dirs = sys.argv[3:]
for d in dirs:
    p = os.path.join(root, d, 'README.md')
    if not os.path.exists(p): continue
    lines = open(p, encoding='utf-8').read().split('\n')
    out = []
    keep = False; lvl = 0
    for ln in lines:
        m = re.match(r'^(#+)\s+(.*)', ln)
        if m:
            l = len(m.group(1))
            if keep and l <= lvl: keep = False
            if not keep and pat.search(m.group(2)) and l >= 2:
                keep = True; lvl = l
        if keep: out.append(ln)
    print('=' * 20, d)
    print('\n'.join(out))
