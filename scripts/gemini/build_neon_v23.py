import os, re, zipfile

TOKEN_RE = re.compile(r'[A-Za-z0-9_]+|[^\sA-Za-z0-9_]')
def count_tokens(s: str) -> int:
    return len(TOKEN_RE.findall(s))

build_src = os.path.expanduser('~/core32_build/src')
cap_dir = os.path.join(build_src, 'Development/AutomorphicArithmetic/IntegralCasts/CapelliIdentities')
mod_prefix = 'Development.AutomorphicArithmetic.IntegralCasts.CapelliIdentities'

# Load v10 & v27 to enforce strict editable-file set (310 files)
v10_zip = '/working_dir/c_b8fc1de2b354208c/downloads/core32_proof_v10.zip'
v27_zip = '/tmp/duet/v27.zip'
with zipfile.ZipFile(v10_zip) as z10, zipfile.ZipFile(v27_zip) as z27:
    f10 = {k: z10.read(k).decode('utf-8') for k in z10.namelist() if k.endswith('.lean')}
    f27 = {k: z27.read(k).decode('utf-8') for k in z27.namelist() if k.endswith('.lean')}
editable_310 = {k[len('proof/'):] for k in f27 if f27[k] != f10.get(k)}

# Find repeated `open ...` lines across editable_310 that import UnopSMul
from collections import Counter
open_counts = Counter()
unop_importers = []
for rel in sorted(editable_310):
    p = os.path.join(build_src, rel)
    with open(p, 'r', encoding='utf-8') as f:
        txt = f.read()
    if f'import {mod_prefix}.UnopSMul' in txt:
        unop_importers.append(rel)
        for line in txt.splitlines():
            ls = line.strip()
            if ls.startswith('open ') and len(TOKEN_RE.findall(ls)) >= 5 and ' in' not in ls:
                open_counts[ls] += 1

top_opens = []
for ls, c in open_counts.most_common(12):
    nt = len(TOKEN_RE.findall(ls))
    sav = c * (nt - 1) - (nt + 8)
    if sav > 30:
        top_opens.append((ls, c, sav))
print(f"Found {len(unop_importers)} direct UnopSMul importers; {len(top_opens)} high-ROI open commands")

# Collect all qD macro names from H1..H6 that are safe to deparen (body is already parenthesized or single token)
safe_deparen_kz = set()
for i in range(1, 7):
    with open(os.path.join(cap_dir, f'H{i}.lean'), 'r', encoding='utf-8') as f:
        for line in f:
            m = re.match(r'^qD\s+(kZ[A-Za-z0-9_]+)\s+(.+)$', line.strip())
            if m:
                name, body = m.group(1), m.group(2).strip()
                # Check if body is balanced (...) or single token
                if len(TOKEN_RE.findall(body)) == 1:
                    safe_deparen_kz.add(name)
                elif body.startswith('(') and body.endswith(')'):
                    # Verify outer parens match each other
                    depth = 0
                    ok = True
                    for idx, ch in enumerate(body):
                        if ch == '(': depth += 1
                        elif ch == ')': depth -= 1
                        if depth == 0 and idx < len(body) - 1:
                            ok = False
                            break
                    if ok and depth == 0:
                        safe_deparen_kz.add(name)
print(f"Safe-to-deparen qD macros: {len(safe_deparen_kz)}")

# Write H7.lean
h7_lines = [
    f'import {mod_prefix}.H6',
    'set_option hygiene false',
    'macro "qO2 " a:rcasesPat b:rcasesPat e:term : tactic => `(tactic| obtain ⟨$a, $b⟩ := $e)',
    'macro "qO3 " a:rcasesPat b:rcasesPat c:rcasesPat e:term : tactic => `(tactic| obtain ⟨$a, $b, $c⟩ := $e)',
    'macro "qO4 " a:rcasesPat b:rcasesPat c:rcasesPat d:rcasesPat e:term : tactic => `(tactic| obtain ⟨$a, $b, $c, $d⟩ := $e)',
    'macro "qR1 " a:term : tactic => `(tactic| rw [$a:term])',
    'macro "qRb " a:term : tactic => `(tactic| rw [← $a:term])',
    'macro "qR2 " a:term:max b:term:max : tactic => `(tactic| rw [$a:term, $b:term])',
    'macro "qR3 " a:term:max b:term:max c:term:max : tactic => `(tactic| rw [$a:term, $b:term, $c:term])',
    'macro "qRa " a:term:max h:ident : tactic => `(tactic| rw [$a:term] at $h:ident)',
    'macro "qS1 " a:term : tactic => `(tactic| simp [$a:term])',
    'macro "qS2 " a:term:max b:term:max : tactic => `(tactic| simp [$a:term, $b:term])',
    'macro "qSo1 " a:term : tactic => `(tactic| simp only [$a:term])',
    'macro "qSo2 " a:term:max b:term:max : tactic => `(tactic| simp only [$a:term, $b:term])',
    'macro "qSo3 " a:term:max b:term:max c:term:max : tactic => `(tactic| simp only [$a:term, $b:term, $c:term])',
    'macro "qSU " e:term : tactic => `(tactic| simpa using $e)',
    'macro "qHv " h:ident e:term : tactic => `(tactic| have $h := $e)',
    'macro "qLt " h:ident e:term : tactic => `(tactic| let $h := $e)',
]
open_map = {}
for idx, (ls, c, sav) in enumerate(top_opens, 1):
    mname = f'qOp{idx}'
    open_map[ls] = mname
    h7_lines.append(f'macro "{mname}" : command => `({ls})')

h7_path = os.path.join(cap_dir, 'H7.lean')
with open(h7_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(h7_lines) + '\n')

# Update UnopSMul.lean to import H7
with open(os.path.join(cap_dir, 'UnopSMul.lean'), 'w', encoding='utf-8') as f:
    f.write(f'import {mod_prefix}.H7\n')

h7_toks = count_tokens('\n'.join(h7_lines))
print(f"Wrote H7.lean ({len(h7_lines)} lines, {h7_toks} tokens)")

# Line-level transformation rules (strictly end-of-line, no trailing ';' or '<;>' or '--')
IDENT = r'[A-Za-z_][A-Za-z0-9_\']*'
DIDENT = r'[A-Za-z_][A-Za-z0-9_.\']*'

rules = [
    ('qO4', re.compile(rf'^(\s*)obtain\s*⟨\s*({IDENT})\s*,\s*({IDENT})\s*,\s*({IDENT})\s*,\s*({IDENT})\s*⟩\s*:=\s*([^;]+?)\s*$'), r'\1qO4 \2 \3 \4 \5 \6'),
    ('qO3', re.compile(rf'^(\s*)obtain\s*⟨\s*({IDENT})\s*,\s*({IDENT})\s*,\s*({IDENT})\s*⟩\s*:=\s*([^;]+?)\s*$'), r'\1qO3 \2 \3 \4 \5'),
    ('qO2', re.compile(rf'^(\s*)obtain\s*⟨\s*({IDENT})\s*,\s*({IDENT})\s*⟩\s*:=\s*([^;]+?)\s*$'), r'\1qO2 \2 \3 \4'),
    ('qR3', re.compile(rf'^(\s*)rw\s*\[\s*({DIDENT})\s*,\s*({DIDENT})\s*,\s*({DIDENT})\s*\]\s*$'), r'\1qR3 \2 \3 \4'),
    ('qR2', re.compile(rf'^(\s*)rw\s*\[\s*({DIDENT})\s*,\s*({DIDENT})\s*\]\s*$'), r'\1qR2 \2 \3'),
    ('qRa', re.compile(rf'^(\s*)rw\s*\[\s*({DIDENT})\s*\]\s+at\s+({IDENT})\s*$'), r'\1qRa \2 \3'),
    ('qRb', re.compile(rf'^(\s*)rw\s*\[\s*←\s*({DIDENT})\s*\]\s*$'), r'\1qRb \2'),
    ('qR1', re.compile(rf'^(\s*)rw\s*\[\s*({DIDENT})\s*\]\s*$'), r'\1qR1 \2'),
    ('qSo3', re.compile(rf'^(\s*)simp\s+only\s*\[\s*({DIDENT})\s*,\s*({DIDENT})\s*,\s*({DIDENT})\s*\]\s*$'), r'\1qSo3 \2 \3 \4'),
    ('qSo2', re.compile(rf'^(\s*)simp\s+only\s*\[\s*({DIDENT})\s*,\s*({DIDENT})\s*\]\s*$'), r'\1qSo2 \2 \3'),
    ('qSo1', re.compile(rf'^(\s*)simp\s+only\s*\[\s*({DIDENT})\s*\]\s*$'), r'\1qSo1 \2'),
    ('qS2', re.compile(rf'^(\s*)simp\s*\[\s*({DIDENT})\s*,\s*({DIDENT})\s*\]\s*$'), r'\1qS2 \2 \3'),
    ('qS1', re.compile(rf'^(\s*)simp\s*\[\s*({DIDENT})\s*\]\s*$'), r'\1qS1 \2'),
    ('qSU', re.compile(rf'^(\s*)simpa\s+using\s+([^;]+?)\s*$'), r'\1qSU \2'),
    ('qHv', re.compile(rf'^(\s*)have\s+({IDENT})\s*:=\s*([^;]+?)\s*$'), r'\1qHv \2 \3'),
    ('qLt', re.compile(rf'^(\s*)let\s+({IDENT})\s*:=\s*([^;]+?)\s*$'), r'\1qLt \2 \3'),
]

# Track per-rule counts and token delta
rule_hits = Counter()
total_before = 0
total_after = 0
changed_files = 0

deparen_pat = re.compile(r'\((kZ[A-Za-z0-9_]+)\)(?!\.)')

for rel in unop_importers:
    p = os.path.join(build_src, rel)
    with open(p, 'r', encoding='utf-8') as f:
        orig = f.read()
    lines = orig.splitlines()
    new_lines = []
    for idx, line in enumerate(lines):
        # Skip if next line is more indented (continuation of multiline term!)
        next_indent = len(lines[idx+1]) - len(lines[idx+1].lstrip(' ')) if idx + 1 < len(lines) and lines[idx+1].strip() else 0
        cur_indent = len(line) - len(line.lstrip(' '))
        is_multiline = (idx + 1 < len(lines) and lines[idx+1].strip() and next_indent > cur_indent)

        ls = line.strip()
        if ls in open_map:
            new_lines.append(line[:cur_indent] + open_map[ls])
            rule_hits['qOp'] += 1
            continue

        # Apply tactic rules only on single-line statements without comments or `by` or `where` or `:=` inside RHS for qHv/qLt
        out = line
        if not is_multiline and '--' not in line and '<;>' not in line:
            for rname, pat, repl in rules:
                if rname in ('qHv', 'qLt', 'qO2', 'qO3', 'qO4', 'qSU'):
                    # Avoid transforming if RHS ends with `by` or `fun` or `match` or `do` or `with` or contains `:=`
                    m = pat.match(out)
                    if m:
                        rhs = m.group(m.lastindex).strip()
                        if (not rhs or rhs.endswith(('by', 'do', 'with', '=>', 'where', ','))
                            or rhs.startswith(('by ', 'fun ', 'match ', 'if '))
                            or ':=' in rhs):
                            continue
                        # For qHv/qLt, make sure it's inside a tactic block (indented >= 2)
                        if rname in ('qHv', 'qLt') and cur_indent < 2:
                            continue
                        out = pat.sub(repl, out)
                        rule_hits[rname] += 1
                        break
                else:
                    if pat.match(out):
                        out = pat.sub(repl, out)
                        rule_hits[rname] += 1
                        break

        # Strip safe `(kZ...)` parens
        def deparen_repl(m):
            name = m.group(1)
            if name in safe_deparen_kz:
                rule_hits['deparen'] += 1
                return name
            return m.group(0)
        out = deparen_pat.sub(deparen_repl, out)
        new_lines.append(out)

    new_txt = '\n'.join(new_lines) + ('\n' if orig.endswith('\n') else '')
    tb = count_tokens(orig)
    ta = count_tokens(new_txt)
    total_before += tb
    total_after += ta
    if new_txt != orig:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(new_txt)
        changed_files += 1

print(f"\nChanged {changed_files} files (all inside 310 confirmed editable files)")
for k, v in rule_hits.most_common():
    print(f"  {k:10s}: {v:5,d} hits")
print(f"File tokens delta: {total_after - total_before:+,} (H7.lean overhead: +{h7_toks})")
print(f"NET Neon-v23 delta vs Neon-v22: {total_after - total_before + h7_toks:+,} tokens!")
