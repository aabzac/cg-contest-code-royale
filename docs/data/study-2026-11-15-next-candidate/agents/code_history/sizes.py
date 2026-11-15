"""Characters each method of MainBot.java / RoutePlanner.java / Params.java contributes to the artifact, approximated: comment
lines (starting with //, /*, * or */ after indentation) and blank lines dropped, LF line ends counted (as the submit task does).
Usage: python -B -I sizes.py <repo root>"""
import re, sys, os

root = sys.argv[1]


def stripped(lines):
    out = []
    for ln in lines:
        s = ln.strip()
        if not s: continue
        if s.startswith('//') or s.startswith('/*') or s.startswith('*'): continue
        out.append(ln.rstrip('\r\n'))
    return out


def methods(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    keep = stripped(lines)
    total = sum(len(l) + 1 for l in keep)
    # method starts: 4-space indented declarations ending with '{'
    res = []
    cur = None
    for l in keep:
        m = re.match(r'^    (?:@Override )?(?:public |private |static |final )+[\w<>\[\], .]+ (\w+)\(.*\{\s*$', l) or re.match(r'^    (?:public |private |static )*(\w+)\(.*\{\s*$', l)
        if m and not l.startswith('     '):
            cur = [m.group(1), 0]
            res.append(cur)
        if cur is not None and l.startswith('    ') and not (l.startswith('    private ') and l.rstrip().endswith(';')) and not (l.startswith('    static final') and l.rstrip().endswith(';')):
            cur[1] += len(l) + 1
        elif l.startswith('    ') and l.rstrip().endswith(';'):
            res.append(['<field> ' + l.strip()[:50], len(l) + 1])
            cur = None
    return total, res


for rel in ('src/main/java/cr/bot/current/MainBot.java', 'src/main/java/cr/bot/current/RoutePlanner.java', 'src/main/java/cr/bot/current/Params.java',
            'src/main/java/cr/core/Rules.java', 'src/main/java/cr/core/Physics.java', 'src/main/java/cr/core/GameState.java'):
    total, res = methods(os.path.join(root, rel))
    print('== %s: %d chars without comment and blank lines' % (rel, total))
    if 'MainBot' in rel:
        agg = {}
        for name, c in res:
            if name.startswith('<field>'): name = '<fields>'
            agg[name] = agg.get(name, 0) + c
        for name, c in sorted(agg.items(), key=lambda x: -x[1]):
            print('   %-22s %6d' % (name, c))
