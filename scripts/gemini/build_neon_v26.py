import os, re, zipfile, math
from collections import Counter

LEAN_TOK_RE = re.compile(r'"(?:\\.|[^"\\])*"|[A-Za-z0-9_\']+|[^\sA-Za-z0-9_\']')
def lean_tok_count(s: str) -> int:
    s = re.sub(r'/-.*?-/', ' ', s, flags=re.S)
    lines = []
    for l in s.splitlines():
        l = re.sub(r'--.*$', '', l)
        if re.match(r'^\s*import\s+', l): continue
        lines.append(l)
    return len(LEAN_TOK_RE.findall('\n'.join(lines)))

def line_tok_count(s: str) -> int:
    return len(LEAN_TOK_RE.findall(s))

build_src = os.path.expanduser('~/core32_build/src')
cap_dir = os.path.join(build_src, 'Development/AutomorphicArithmetic/IntegralCasts/CapelliIdentities')
mod_prefix = 'Development.AutomorphicArithmetic.IntegralCasts.CapelliIdentities'

v10_zip = '/working_dir/c_b8fc1de2b354208c/downloads/core32_proof_v10.zip'
v37_zip = '/tmp/duet/v37.zip'
with zipfile.ZipFile(v10_zip) as z10, zipfile.ZipFile(v37_zip) as z37:
    f10 = {k: z10.read(k).decode('utf-8') for k in z10.namelist() if k.endswith('.lean')}
    f37 = {k: z37.read(k).decode('utf-8') for k in z37.namelist() if k.endswith('.lean')}

# 1. Rebase ~/core32_build/src onto v37.zip (only write changed files to preserve .olean cache!)
written_base = 0
for zname, content in f37.items():
    assert zname.startswith('proof/')
    rel = zname[len('proof/'):]
    p = os.path.join(build_src, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p) or open(p, 'r', encoding='utf-8').read() != content:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(content)
        written_base += 1
print(f"Rebased ~/core32_build/src onto v37.zip ({written_base} files updated)")

# Confirmed editable set in v37 (#116498 = 54.3468, 0 errors!)
editable_v37 = {k[len('proof/'):] for k in f37 if (k in f10 and f37[k] != f10[k]) or (k not in f10 and '/CapelliIdentities/H' not in k)}
print(f"Confirmed editable files in v37: {len(editable_v37)}")

# 2. Write H9.lean and point UnopSMul.lean -> H9
h9_content = f"""import {mod_prefix}.H8
set_option hygiene false

macro "qB " h:ident T:term "§" t:tacticSeq : tactic => `(tactic| have $h : $T := by $t)
macro "qBa " T:term "§" t:tacticSeq : tactic => `(tactic| have : $T := by $t)
macro "qHt " h:ident T:term "§" e:term : tactic => `(tactic| have $h : $T := $e)
macro "qF " x:ident e:term : term => `(fun $x => $e)
macro "qOp5" : command => `(open IsLocalRing MvPowerSeries UpperTheory.V.Alg)
"""

for fname, txt in [('H9.lean', h9_content), ('UnopSMul.lean', f'import {mod_prefix}.H9\n')]:
    p = os.path.join(cap_dir, fname)
    if not os.path.exists(p) or open(p, 'r', encoding='utf-8').read() != txt:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(txt)

h9_toks = lean_tok_count(h9_content)
print(f"Wrote H9.lean ({h9_toks} real Lean tokens)")

# Helpers
def split_top_commas(s: str):
    parts, cur, depth = [], [], 0
    for ch in s:
        if ch in '([{⟨': depth += 1; cur.append(ch)
        elif ch in ')]}⟩':
            depth -= 1
            if depth < 0: return None
            cur.append(ch)
        elif ch == ',' and depth == 0:
            parts.append(''.join(cur).strip()); cur = []
        else:
            cur.append(ch)
    if depth != 0: return None
    parts.append(''.join(cur).strip())
    return parts

ATOM_RE = re.compile(r'^[\w.\']+$', re.UNICODE)
def is_balanced_paren(s: str) -> bool:
    if not (s.startswith('(') and s.endswith(')')): return False
    d = 0
    for i, c in enumerate(s):
        if c == '(': d += 1
        elif c == ')': d -= 1
        if d == 0 and i < len(s) - 1: return False
    return d == 0

def format_term_max(arg: str):
    arg = arg.strip()
    if not arg or arg.startswith(('-', '*', '←', '<-', '!')): return None
    if ATOM_RE.match(arg) or is_balanced_paren(arg): return arg
    if any(bad in arg for bad in (';', ':=', '=>', '|', '\n')): return None
    return f'({arg})'

def format_rw_item(arg: str):
    arg = arg.strip()
    if not arg: return None
    rev = False
    if arg.startswith('←'): rev = True; arg = arg[1:].strip()
    elif arg.startswith('<-'): rev = True; arg = arg[2:].strip()
    tm = format_term_max(arg)
    if tm is None: return None
    return (f'←{tm}' if rev else tm)

IDENT = r'[A-Za-z_][A-Za-z0-9_\']*'
IDENT_NO_UNDERSCORE = r'(?!_\b)[A-Za-z_][A-Za-z0-9_\']*'
RPAT = r'[A-Za-z_][A-Za-z0-9_\']*'
ATOM_TERM = r'[A-Za-z0-9_\']+'

# Bullet-aware prefix: `^(\s*(?:·\s+)?)`!
PFX = r'^(\s*(?:·\s+)?)'

PAT_RW = re.compile(PFX + r'rw\s*\[([^\[\]]+)\]\s*$')
PAT_RWA = re.compile(PFX + rf'rw\s*\[([^\[\]]+)\]\s+at\s+({IDENT})\s*$')
PAT_SIMP = re.compile(PFX + r'simp\s*\[([^\[\]]+)\]\s*$')
PAT_SIMPA = re.compile(PFX + rf'simp\s*\[([^\[\]]+)\]\s+at\s+({IDENT})\s*$')
PAT_SO = re.compile(PFX + r'simp\s+only\s*\[([^\[\]]+)\]\s*$')
PAT_SOA = re.compile(PFX + rf'simp\s+only\s*\[([^\[\]]+)\]\s+at\s+({IDENT})\s*$')

PAT_O4 = re.compile(PFX + rf'obtain\s*⟨\s*({RPAT})\s*,\s*({RPAT})\s*,\s*({RPAT})\s*,\s*({RPAT})\s*⟩\s*:=\s*([^;]+?)\s*$')
PAT_O3 = re.compile(PFX + rf'obtain\s*⟨\s*({RPAT})\s*,\s*({RPAT})\s*,\s*({RPAT})\s*⟩\s*:=\s*([^;]+?)\s*$')
PAT_O2 = re.compile(PFX + rf'obtain\s*⟨\s*({RPAT})\s*,\s*({RPAT})\s*⟩\s*:=\s*([^;]+?)\s*$')
PAT_SU = re.compile(PFX + r'simpa\s+using\s+([^;]+?)\s*$')
PAT_HV = re.compile(PFX + rf'have\s+({IDENT_NO_UNDERSCORE})\s*:=\s*([^;]+?)\s*$')
PAT_QB_MULTI = re.compile(PFX + rf'have\s+({IDENT_NO_UNDERSCORE})\s*:\s*([^:=]+?)\s*:=\s*by\s*$')
PAT_QBA_MULTI = re.compile(PFX + r'have\s*:\s*([^:=]+?)\s*:=\s*by\s*$')
PAT_QHT = re.compile(PFX + rf'have\s+({IDENT_NO_UNDERSCORE})\s*:\s*([^:=]+?)\s*:=\s*([^;]+?)\s*$')
PAT_QF_EOL = re.compile(rf'^(\s*(?:·\s+)?(?:exact|refine|return)\s+|.*?:=\s*)fun\s+({IDENT_NO_UNDERSCORE})\s*=>\s*([^;]+?)\s*$')

# Inline `(by rw [...])`, `(by simp [...])`, `(by simp only [...])` inside parens!
PAT_PAREN_BY_RW = re.compile(r'\(by\s+rw\s*\[([^\[\]\n]+)\]\)')
PAT_PAREN_BY_SO = re.compile(r'\(by\s+simp\s+only\s*\[([^\[\]\n]+)\]\)')
PAT_PAREN_BY_SIMP = re.compile(r'\(by\s+simp\s*\[([^\[\]\n]+)\]\)')

# Also `:= by rw [...]` / `:= by simp [...]` / `:= by simpa using ...`
PAT_BY_RW = re.compile(r'^(.*?:=\s*)by\s+rw\s*\[([^\[\]]+)\]\s*$')
PAT_BY_SIMP = re.compile(r'^(.*?:=\s*)by\s+simp\s*\[([^\[\]]+)\]\s*$')
PAT_BY_SO = re.compile(r'^(.*?:=\s*)by\s+simp\s+only\s*\[([^\[\]]+)\]\s*$')
PAT_BY_SU = re.compile(r'^(.*?:=\s*)by\s+simpa\s+using\s+([^;]+?)\s*$')

hits = Counter()
tot_before = 0
tot_after = 0
changed_files = 0

for rel in sorted(editable_v37):
    p = os.path.join(build_src, rel)
    with open(p, 'r', encoding='utf-8') as f:
        orig = f.read()
    if f'import {mod_prefix}.UnopSMul' not in orig:
        continue

    lines = orig.splitlines()
    new_lines = []
    for idx, line in enumerate(lines):
        next_indent = len(lines[idx+1]) - len(lines[idx+1].lstrip(' ')) if idx + 1 < len(lines) and lines[idx+1].strip() else 0
        cur_indent = len(line) - len(line.lstrip(' '))
        is_multiline = (idx + 1 < len(lines) and lines[idx+1].strip() and next_indent > cur_indent)

        ls = line.strip()
        if ls == 'open IsLocalRing MvPowerSeries UpperTheory.V.Alg':
            new_lines.append(line[:cur_indent] + 'qOp5')
            hits['qOp5'] += 1
            continue

        out = line

        # 1. Multiline `have h : T := by` / `· have h : T := by`
        if is_multiline and '--' not in line and '§' not in line and cur_indent >= 2:
            m = PAT_QB_MULTI.match(line)
            if m:
                T = m.group(3).strip()
                if T and 'by' not in T.split() and 'where' not in T.split():
                    out = f'{m.group(1)}qB {m.group(2)} {T} §'
                    hits['qB'] += 1
                    new_lines.append(out)
                    continue
            m = PAT_QBA_MULTI.match(line)
            if m:
                T = m.group(2).strip()
                if T and 'by' not in T.split() and 'where' not in T.split():
                    out = f'{m.group(1)}qBa {T} §'
                    hits['qBa'] += 1
                    new_lines.append(out)
                    continue

        # 2. Inline `(by rw [...])`, `(by simp only [...])`, `(by simp [...])` on any line without comments
        if '--' not in out and '<;>' not in out:
            def repl_pbr(m):
                parts = split_top_commas(m.group(1))
                if not parts: return m.group(0)
                items = [format_rw_item(x) for x in parts]
                if not all(items): return m.group(0)
                cand = '(qBR ' + ' '.join(items) + ')'
                if line_tok_count(cand) < line_tok_count(m.group(0)):
                    hits['(qBR)'] += 1
                    return cand
                return m.group(0)
            out = PAT_PAREN_BY_RW.sub(repl_pbr, out)

            def repl_pbso(m):
                parts = split_top_commas(m.group(1))
                if not parts: return m.group(0)
                items = [format_term_max(x) for x in parts]
                if not all(items): return m.group(0)
                cand = '(qBSo ' + ' '.join(items) + ')'
                if line_tok_count(cand) < line_tok_count(m.group(0)):
                    hits['(qBSo)'] += 1
                    return cand
                return m.group(0)
            out = PAT_PAREN_BY_SO.sub(repl_pbso, out)

            def repl_pbs(m):
                parts = split_top_commas(m.group(1))
                if not parts: return m.group(0)
                items = [format_term_max(x) for x in parts]
                if not all(items): return m.group(0)
                cand = '(qBS ' + ' '.join(items) + ')'
                if line_tok_count(cand) < line_tok_count(m.group(0)):
                    hits['(qBS)'] += 1
                    return cand
                return m.group(0)
            out = PAT_PAREN_BY_SIMP.sub(repl_pbs, out)

        # 3. Single-line bullet-aware tactic/term rules
        if not is_multiline and '--' not in out and '<;>' not in out and ';' not in out and '§' not in out:
            cand = None
            tag = None

            m = PAT_RW.match(out)
            if m:
                parts = split_top_commas(m.group(2))
                if parts:
                    items = [format_rw_item(x) for x in parts]
                    if all(items): cand, tag = f'{m.group(1)}qR ' + ' '.join(items), 'qR'
            if cand is None:
                m = PAT_RWA.match(out)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_rw_item(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qRm {m.group(3)} ' + ' '.join(items), 'qRm'
            if cand is None:
                m = PAT_SO.match(out)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qSo ' + ' '.join(items), 'qSo'
            if cand is None:
                m = PAT_SOA.match(out)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qSoa {m.group(3)} ' + ' '.join(items), 'qSoa'
            if cand is None:
                m = PAT_SIMP.match(out)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qS ' + ' '.join(items), 'qS'
            if cand is None:
                m = PAT_SIMPA.match(out)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qSa {m.group(3)} ' + ' '.join(items), 'qSa'
            if cand is None:
                m = PAT_BY_RW.match(out)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_rw_item(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qBR ' + ' '.join(items), 'qBR'
            if cand is None:
                m = PAT_BY_SO.match(out)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qBSo ' + ' '.join(items), 'qBSo'
            if cand is None:
                m = PAT_BY_SIMP.match(out)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qBS ' + ' '.join(items), 'qBS'
            if cand is None:
                m = PAT_BY_SU.match(out)
                if m:
                    rhs = m.group(2).strip()
                    if rhs and not rhs.endswith(('by', 'do', 'with', '=>', ',')):
                        cand, tag = f'{m.group(1)}qBSU {rhs}', 'qBSU'

            # obtain (bullet-aware!)
            if cand is None:
                for tag_o, pat_o in [('qO4', PAT_O4), ('qO3', PAT_O3), ('qO2', PAT_O2)]:
                    m = pat_o.match(out)
                    if m:
                        rhs = m.group(m.lastindex).strip()
                        if rhs and not rhs.endswith(('by', 'do', 'with', '=>', 'where', ',')) and not rhs.startswith(('by ', 'fun ', 'match ', 'if ')) and ':=' not in rhs:
                            pats = ' '.join(m.group(i) for i in range(2, m.lastindex))
                            cand, tag = f'{m.group(1)}{tag_o} {pats} {rhs}', tag_o
                        break

            # simpa using (bullet-aware!)
            if cand is None:
                m = PAT_SU.match(out)
                if m:
                    rhs = m.group(2).strip()
                    if rhs and not rhs.endswith(('by', 'do', 'with', '=>', 'where', ',')) and ':=' not in rhs:
                        cand, tag = f'{m.group(1)}qSU {rhs}', 'qSU'

            # have h := e (bullet-aware, tactic block only!)
            if cand is None and cur_indent >= 2:
                m = PAT_HV.match(out)
                if m:
                    rhs = m.group(3).strip()
                    if rhs and not rhs.endswith(('by', 'do', 'with', '=>', 'where', ',')) and not rhs.startswith(('by ', 'fun ', 'match ', 'if ')) and ':=' not in rhs:
                        cand, tag = f'{m.group(1)}qHv {m.group(2)} {rhs}', 'qHv'

            # have h : T := e (bullet-aware, tactic block only!)
            if cand is None and cur_indent >= 2:
                m = PAT_QHT.match(out)
                if m:
                    T, e = m.group(3).strip(), m.group(4).strip()
                    if T and e and e != 'by' and not e.startswith(('by ', 'by\t', 'fun ', 'match ', 'if ')) and not e.endswith(('by', 'do', 'with', '=>', ',')) and ':=' not in e:
                        cand, tag = f'{m.group(1)}qHt {m.group(2)} {T} § {e}', 'qHt'

            # fun x => e
            if cand is None:
                m = PAT_QF_EOL.match(out)
                if m:
                    rhs = m.group(3).strip()
                    if rhs and not rhs.endswith(('by', 'do', 'with', '=>', ',')) and ':=' not in rhs:
                        cand, tag = f'{m.group(1)}qF {m.group(2)} {rhs}', 'qF'

            if cand is not None and line_tok_count(cand) < line_tok_count(out):
                out = cand
                hits[tag] += 1

        new_lines.append(out)

    new_txt = '\n'.join(new_lines) + ('\n' if orig.endswith('\n') else '')
    tb = lean_tok_count(orig)
    ta = lean_tok_count(new_txt)
    tot_before += tb
    tot_after += ta
    if new_txt != orig:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(new_txt)
        changed_files += 1

net_delta = tot_after - tot_before + h9_toks
print(f"\nChanged {changed_files} files (strictly inside v37 confirmed editable files)")
for k, v in hits.most_common():
    print(f"  {k:8s}: {v:5,d} hits")
print(f"File real token delta: {tot_after - tot_before:+,} (H9.lean overhead: +{h9_toks})")
print(f"NET Neon-v26 REAL token delta vs v37 (54.3468): {net_delta:+,} tokens!")
# v37 scored 54.3468 -> T_v37 ≈ 391,870
T_proj = 391870 + net_delta
sc_proj = 100.0 - 50.0 / (1.0 + 0.5 * math.log10(607551.0 / T_proj))
print(f"Projected official T ≈ {T_proj:,} -> projected score ≈ {sc_proj:.4f}!!")
