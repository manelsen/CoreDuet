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

def bohrium_score(T: int) -> float:
    T0 = 607551.0
    if T <= T0:
        return 100.0 - 50.0 / (1.0 + 0.5 * math.log10(T0 / T))
    return 50.0 / (1.0 + 0.5 * math.log10(T / T0))

build_src = os.path.expanduser('~/core32_build/src')
cap_dir = os.path.join(build_src, 'Development/AutomorphicArithmetic/IntegralCasts/CapelliIdentities')
mod_prefix = 'Development.AutomorphicArithmetic.IntegralCasts.CapelliIdentities'

v10_zip = '/working_dir/c_b8fc1de2b354208c/downloads/core32_proof_v10.zip'
v35_zip = '/tmp/duet/v35.zip'
with zipfile.ZipFile(v10_zip) as z10, zipfile.ZipFile(v35_zip) as z35:
    f10 = {k: z10.read(k).decode('utf-8') for k in z10.namelist() if k.endswith('.lean')}
    f35 = {k: z35.read(k).decode('utf-8') for k in z35.namelist() if k.endswith('.lean')}

# 1. Extract v35.zip cleanly into ~/core32_build/src (only write changed files to preserve .olean cache!)
written_base = 0
for zname, content in f35.items():
    assert zname.startswith('proof/')
    rel = zname[len('proof/'):]
    p = os.path.join(build_src, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p) or open(p, 'r', encoding='utf-8').read() != content:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(content)
        written_base += 1
print(f"Rebased ~/core32_build/src onto v35.zip ({written_base} files updated)")

# Confirmed 370 editable files in v35
editable_370 = {k[len('proof/'):] for k in f35 if k in f10 and f35[k] != f10[k]}
print(f"Confirmed editable files in v35: {len(editable_370)}")

# 2. Write H8.lean and H9.lean, point UnopSMul.lean -> H9
h8_content = f"""import {mod_prefix}.H7
set_option hygiene false

declare_syntax_cat qRwItem
syntax term:max : qRwItem
syntax "←" term:max : qRwItem

def expandQRwItem (stx : Lean.TSyntax `qRwItem) : Lean.MacroM (Lean.TSyntax `Lean.Parser.Tactic.rwRule) := do
  match stx with
  | `(qRwItem| ← $t:term) => `(Lean.Parser.Tactic.rwRule| ← $t:term)
  | `(qRwItem| $t:term) => `(Lean.Parser.Tactic.rwRule| $t:term)
  | _ => Lean.Macro.throwUnsupported

syntax "qR " (colGt qRwItem)+ : tactic
macro_rules | `(tactic| qR $[$xs]*) => do let rs ← xs.mapM expandQRwItem; `(tactic| rw [$rs,*])

syntax "qRm " ident (colGt qRwItem)+ : tactic
macro_rules | `(tactic| qRm $h $[$xs]*) => do let rs ← xs.mapM expandQRwItem; `(tactic| rw [$rs,*] at $h:ident)

syntax "qBR " (colGt qRwItem)+ : term
macro_rules | `(qBR $[$xs]*) => do let rs ← xs.mapM expandQRwItem; `(by rw [$rs,*])

syntax "qS " (colGt term:max)+ : tactic
macro_rules | `(tactic| qS $[$xs]*) => `(tactic| simp [$[$xs:term],*])

syntax "qSa " ident (colGt term:max)+ : tactic
macro_rules | `(tactic| qSa $h $[$xs]*) => `(tactic| simp [$[$xs:term],*] at $h:ident)

syntax "qSo " (colGt term:max)+ : tactic
macro_rules | `(tactic| qSo $[$xs]*) => `(tactic| simp only [$[$xs:term],*])

syntax "qSoa " ident (colGt term:max)+ : tactic
macro_rules | `(tactic| qSoa $h $[$xs]*) => `(tactic| simp only [$[$xs:term],*] at $h:ident)

syntax "qBS " (colGt term:max)+ : term
macro_rules | `(qBS $[$xs]*) => `(by simp [$[$xs:term],*])

syntax "qBSo " (colGt term:max)+ : term
macro_rules | `(qBSo $[$xs]*) => `(by simp only [$[$xs:term],*])

macro "qP2 " a:term:max b:term:max : term => `(⟨$a, $b⟩)
macro "qP3 " a:term:max b:term:max c:term:max : term => `(⟨$a, $b, $c⟩)
macro "qBSU " e:term : term => `(by simpa using $e)
"""

h9_content = f"""import {mod_prefix}.H8
set_option hygiene false

macro "qB " h:ident T:term "§" t:tacticSeq : tactic => `(tactic| have $h : $T := by $t)
macro "qBa " T:term "§" t:tacticSeq : tactic => `(tactic| have : $T := by $t)
macro "qHt " h:ident T:term "§" e:term : tactic => `(tactic| have $h : $T := $e)
macro "qF " x:ident e:term : term => `(fun $x => $e)
"""

for fname, txt in [('H8.lean', h8_content), ('H9.lean', h9_content), ('UnopSMul.lean', f'import {mod_prefix}.H9\n')]:
    p = os.path.join(cap_dir, fname)
    if not os.path.exists(p) or open(p, 'r', encoding='utf-8').read() != txt:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(txt)

h8_toks = lean_tok_count(h8_content)
h9_toks = lean_tok_count(h9_content)
print(f"H8.lean = {h8_toks} tok, H9.lean = {h9_toks} tok (total new shard overhead = +{h8_toks + h9_toks})")

# Helper parsers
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
DIDENT = r'[A-Za-z_][A-Za-z0-9_.\']*'
ATOM_TERM = r'[A-Za-z0-9_\']+'

# Read open_map from H7.lean
open_map = {}
with open(os.path.join(cap_dir, 'H7.lean'), 'r', encoding='utf-8') as f:
    for line in f:
        m = re.match(r'^macro\s+"(qOp\d+)"\s*:\s*command\s*=>\s*`\((.+)\)\s*$', line.strip())
        if m:
            open_map[m.group(2).strip()] = m.group(1)

# H7 rules (for files that haven't had H7 applied, especially the 60 new Group 1 files!)
h7_rules = [
    ('qO4', re.compile(rf'^(\s*)obtain\s*⟨\s*({IDENT})\s*,\s*({IDENT})\s*,\s*({IDENT})\s*,\s*({IDENT})\s*⟩\s*:=\s*([^;]+?)\s*$'), r'\1qO4 \2 \3 \4 \5 \6'),
    ('qO3', re.compile(rf'^(\s*)obtain\s*⟨\s*({IDENT})\s*,\s*({IDENT})\s*,\s*({IDENT})\s*⟩\s*:=\s*([^;]+?)\s*$'), r'\1qO3 \2 \3 \4 \5'),
    ('qO2', re.compile(rf'^(\s*)obtain\s*⟨\s*({IDENT})\s*,\s*({IDENT})\s*⟩\s*:=\s*([^;]+?)\s*$'), r'\1qO2 \2 \3 \4'),
    ('qSU', re.compile(rf'^(\s*)simpa\s+using\s+([^;]+?)\s*$'), r'\1qSU \2'),
    ('qHv', re.compile(rf'^(\s*)have\s+({IDENT})\s*:=\s*([^;]+?)\s*$'), r'\1qHv \2 \3'),
    ('qLt', re.compile(rf'^(\s*)let\s+({IDENT})\s*:=\s*([^;]+?)\s*$'), r'\1qLt \2 \3'),
]

# H8 patterns
PAT_RW = re.compile(r'^(\s*)rw\s*\[([^\[\]]+)\]\s*$')
PAT_RWA = re.compile(rf'^(\s*)rw\s*\[([^\[\]]+)\]\s+at\s+({IDENT})\s*$')
PAT_SIMP = re.compile(r'^(\s*)simp\s*\[([^\[\]]+)\]\s*$')
PAT_SIMPA = re.compile(rf'^(\s*)simp\s*\[([^\[\]]+)\]\s+at\s+({IDENT})\s*$')
PAT_SO = re.compile(r'^(\s*)simp\s+only\s*\[([^\[\]]+)\]\s*$')
PAT_SOA = re.compile(rf'^(\s*)simp\s+only\s*\[([^\[\]]+)\]\s+at\s+({IDENT})\s*$')
PAT_BY_RW = re.compile(r'^(.*?:=\s*)by\s+rw\s*\[([^\[\]]+)\]\s*$')
PAT_BY_SIMP = re.compile(r'^(.*?:=\s*)by\s+simp\s*\[([^\[\]]+)\]\s*$')
PAT_BY_SO = re.compile(r'^(.*?:=\s*)by\s+simp\s+only\s*\[([^\[\]]+)\]\s*$')
PAT_BY_SU = re.compile(r'^(.*?:=\s*)by\s+simpa\s+using\s+([^;]+?)\s*$')
PAT_P2 = re.compile(rf'^(\s*(?:exact|refine|return)\s+|.*?:=\s*)⟨\s*({ATOM_TERM})\s*,\s*({ATOM_TERM})\s*⟩\s*$')
PAT_P3 = re.compile(rf'^(\s*(?:exact|refine|return)\s+|.*?:=\s*)⟨\s*({ATOM_TERM})\s*,\s*({ATOM_TERM})\s*,\s*({ATOM_TERM})\s*⟩\s*$')

# H9 patterns
PAT_QB_MULTI = re.compile(rf'^(\s+)have\s+({IDENT})\s*:\s*([^:=]+?)\s*:=\s*by\s*$')
PAT_QBA_MULTI = re.compile(r'^(\s+)have\s*:\s*([^:=]+?)\s*:=\s*by\s*$')
PAT_QHT = re.compile(rf'^(\s+)have\s+({IDENT})\s*:\s*([^:=]+?)\s*:=\s*([^;]+?)\s*$')
# Safe `fun x => e` at end of line after `:= ` or `exact ` or `refine ` or `return `
PAT_QF_EOL = re.compile(rf'^(\s*(?:exact|refine|return)\s+|.*?:=\s*)fun\s+({IDENT})\s*=>\s*([^;]+?)\s*$')

hits = Counter()
tot_before = 0
tot_after = 0
changed_files = 0

for rel in sorted(editable_370):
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
        if ls in open_map:
            new_lines.append(line[:cur_indent] + open_map[ls])
            hits['qOp'] += 1
            continue

        out = line
        # 1. Multiline `have h : T := by` -> `qB h T §` (must have indented tactic block on next line!)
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

        # 2. Single-line rules
        if not is_multiline and '--' not in line and '<;>' not in line and ';' not in line and '§' not in line:
            cand = None
            tag = None

            # H8 variadic rules first
            m = PAT_RW.match(line)
            if m:
                parts = split_top_commas(m.group(2))
                if parts:
                    items = [format_rw_item(x) for x in parts]
                    if all(items): cand, tag = f'{m.group(1)}qR ' + ' '.join(items), 'qR'
            if cand is None:
                m = PAT_RWA.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_rw_item(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qRm {m.group(3)} ' + ' '.join(items), 'qRm'
            if cand is None:
                m = PAT_SO.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qSo ' + ' '.join(items), 'qSo'
            if cand is None:
                m = PAT_SOA.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qSoa {m.group(3)} ' + ' '.join(items), 'qSoa'
            if cand is None:
                m = PAT_SIMP.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qS ' + ' '.join(items), 'qS'
            if cand is None:
                m = PAT_SIMPA.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qSa {m.group(3)} ' + ' '.join(items), 'qSa'
            if cand is None:
                m = PAT_BY_RW.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_rw_item(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qBR ' + ' '.join(items), 'qBR'
            if cand is None:
                m = PAT_BY_SO.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qBSo ' + ' '.join(items), 'qBSo'
            if cand is None:
                m = PAT_BY_SIMP.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items): cand, tag = f'{m.group(1)}qBS ' + ' '.join(items), 'qBS'
            if cand is None:
                m = PAT_BY_SU.match(line)
                if m:
                    rhs = m.group(2).strip()
                    if rhs and not rhs.endswith(('by', 'do', 'with', '=>', ',')):
                        cand, tag = f'{m.group(1)}qBSU {rhs}', 'qBSU'
            if cand is None:
                m = PAT_P3.match(line)
                if m and 'obtain' not in m.group(1) and 'rcases' not in m.group(1):
                    cand, tag = f'{m.group(1)}qP3 {m.group(2)} {m.group(3)} {m.group(4)}', 'qP3'
            if cand is None:
                m = PAT_P2.match(line)
                if m and 'obtain' not in m.group(1) and 'rcases' not in m.group(1):
                    cand, tag = f'{m.group(1)}qP2 {m.group(2)} {m.group(3)}', 'qP2'

            # H7 rules (catches all new Group 1 files!)
            if cand is None:
                for rname, pat, repl in h7_rules:
                    m = pat.match(line)
                    if m:
                        rhs = m.group(m.lastindex).strip()
                        if (not rhs or rhs.endswith(('by', 'do', 'with', '=>', 'where', ','))
                            or rhs.startswith(('by ', 'fun ', 'match ', 'if '))
                            or ':=' in rhs):
                            continue
                        if rname in ('qHv', 'qLt') and cur_indent < 2:
                            continue
                        cand, tag = pat.sub(repl, line), rname
                        break

            # H9 single-line `have h : T := e` -> `qHt h T § e`
            if cand is None and cur_indent >= 2:
                m = PAT_QHT.match(line)
                if m:
                    T, e = m.group(3).strip(), m.group(4).strip()
                    if (T and e and not e.startswith(('by ', 'by\t', 'fun ', 'match ', 'if '))
                        and e != 'by' and not e.endswith(('by', 'do', 'with', '=>', ','))
                        and ':=' not in e):
                        cand, tag = f'{m.group(1)}qHt {m.group(2)} {T} § {e}', 'qHt'

            # H9 single-line `... := fun x => e` -> `... := qF x e`
            if cand is None:
                m = PAT_QF_EOL.match(line)
                if m:
                    rhs = m.group(3).strip()
                    if rhs and not rhs.endswith(('by', 'do', 'with', '=>', ',')) and ':=' not in rhs:
                        cand, tag = f'{m.group(1)}qF {m.group(2)} {rhs}', 'qF'

            if cand is not None and line_tok_count(cand) < line_tok_count(line):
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

net_delta = tot_after - tot_before + h8_toks + h9_toks
# Official Duet T on v35 was ~401,096 (let's compute exact total across all 479 files minus Solution.lean)
base_sum = sum(lean_tok_count(v) for k, v in f35.items() if k != 'proof/Solution.lean')
new_sum = base_sum + net_delta
T_est = new_sum - 205941
print(f"\nChanged {changed_files} files (strictly inside 370 confirmed editable files)")
for k, v in hits.most_common():
    print(f"  {k:8s}: {v:5,d} hits")
print(f"File real token delta: {tot_after - tot_before:+,} (H8+H9 overhead: +{h8_toks + h9_toks})")
print(f"NET Neon-v25 REAL token delta vs v35: {net_delta:+,} tokens!")
print(f"Estimated official T (v35 base ~401k -> Neon-v25): {T_est:,} (delta vs v35: {net_delta:+,})")
