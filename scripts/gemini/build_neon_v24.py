import os, re, zipfile
from collections import Counter

LEAN_TOK_RE = re.compile(r'"(?:\\.|[^"\\])*"|[A-Za-z0-9_\']+|[^\sA-Za-z0-9_\']')
def lean_tok_count(s: str) -> int:
    s = re.sub(r'/-.*?-/', ' ', s, flags=re.S)
    lines = []
    for l in s.splitlines():
        l = re.sub(r'--.*$', '', l)
        if re.match(r'^\s*import\s+', l):
            continue
        lines.append(l)
    return len(LEAN_TOK_RE.findall('\n'.join(lines)))

def line_tok_count(s: str) -> int:
    return len(LEAN_TOK_RE.findall(s))

build_src = os.path.expanduser('~/core32_build/src')
cap_dir = os.path.join(build_src, 'Development/AutomorphicArithmetic/IntegralCasts/CapelliIdentities')
mod_prefix = 'Development.AutomorphicArithmetic.IntegralCasts.CapelliIdentities'

# Enforce strict 310 editable set
v10_zip = '/working_dir/c_b8fc1de2b354208c/downloads/core32_proof_v10.zip'
v27_zip = '/tmp/duet/v27.zip'
with zipfile.ZipFile(v10_zip) as z10, zipfile.ZipFile(v27_zip) as z27:
    f10 = {k: z10.read(k).decode('utf-8') for k in z10.namelist() if k.endswith('.lean')}
    f27 = {k: z27.read(k).decode('utf-8') for k in z27.namelist() if k.endswith('.lean')}
editable_310 = {k[len('proof/'):] for k in f27 if f27[k] != f10.get(k)}

# Write H8.lean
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

with open(os.path.join(cap_dir, 'H8.lean'), 'w', encoding='utf-8') as f:
    f.write(h8_content)
with open(os.path.join(cap_dir, 'UnopSMul.lean'), 'w', encoding='utf-8') as f:
    f.write(f'import {mod_prefix}.H8\n')

h8_toks = lean_tok_count(h8_content)
print(f"Wrote H8.lean ({h8_toks} Lean tokens)")

# Helper to split top-level comma-separated list inside [...]
def split_top_commas(s: str):
    parts = []
    cur = []
    depth = 0
    for ch in s:
        if ch in '([{⟨':
            depth += 1
            cur.append(ch)
        elif ch in ')]}⟩':
            depth -= 1
            if depth < 0: return None
            cur.append(ch)
        elif ch == ',' and depth == 0:
            parts.append(''.join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if depth != 0:
        return None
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
    if not arg or arg.startswith(('-', '*', '←', '<-', '!')):
        return None
    if ATOM_RE.match(arg) or is_balanced_paren(arg):
        return arg
    # Allow wrapping simple applications in parens if no `:=` or `;` or `=>`
    if any(bad in arg for bad in (';', ':=', '=>', '|', '\n')):
        return None
    return f'({arg})'

def format_rw_item(arg: str):
    arg = arg.strip()
    if not arg: return None
    rev = False
    if arg.startswith('←'):
        rev = True
        arg = arg[1:].strip()
    elif arg.startswith('<-'):
        rev = True
        arg = arg[2:].strip()
    tm = format_term_max(arg)
    if tm is None: return None
    return (f'←{tm}' if rev else tm)

IDENT = r'[A-Za-z_][A-Za-z0-9_\']*'
# Match end-of-line bracketed rw / simp / simp only (both standalone and `at h` and `by ...`)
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

# Also safe `⟨a, b⟩` and `⟨a, b, c⟩` in strict expression positions (after `exact `, `refine `, `:= `)
ATOM_TERM = r'[A-Za-z0-9_\']+'
PAT_P2 = re.compile(rf'^(\s*(?:exact|refine|return)\s+|.*?:=\s*)⟨\s*({ATOM_TERM})\s*,\s*({ATOM_TERM})\s*⟩\s*$')
PAT_P3 = re.compile(rf'^(\s*(?:exact|refine|return)\s+|.*?:=\s*)⟨\s*({ATOM_TERM})\s*,\s*({ATOM_TERM})\s*,\s*({ATOM_TERM})\s*⟩\s*$')

hits = Counter()
tot_before = 0
tot_after = 0
changed_files = 0

for rel in sorted(editable_310):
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

        out = line
        if not is_multiline and '--' not in line and '<;>' not in line and ';' not in line:
            cand = None
            tag = None
            m = PAT_RW.match(line)
            if m:
                parts = split_top_commas(m.group(2))
                if parts:
                    items = [format_rw_item(x) for x in parts]
                    if all(items):
                        cand = f'{m.group(1)}qR ' + ' '.join(items)
                        tag = 'qR'
            if cand is None:
                m = PAT_RWA.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_rw_item(x) for x in parts]
                        if all(items):
                            cand = f'{m.group(1)}qRm {m.group(3)} ' + ' '.join(items)
                            tag = 'qRm'
            if cand is None:
                m = PAT_SO.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items):
                            cand = f'{m.group(1)}qSo ' + ' '.join(items)
                            tag = 'qSo'
            if cand is None:
                m = PAT_SOA.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items):
                            cand = f'{m.group(1)}qSoa {m.group(3)} ' + ' '.join(items)
                            tag = 'qSoa'
            if cand is None:
                m = PAT_SIMP.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items):
                            cand = f'{m.group(1)}qS ' + ' '.join(items)
                            tag = 'qS'
            if cand is None:
                m = PAT_SIMPA.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items):
                            cand = f'{m.group(1)}qSa {m.group(3)} ' + ' '.join(items)
                            tag = 'qSa'
            if cand is None:
                m = PAT_BY_RW.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_rw_item(x) for x in parts]
                        if all(items):
                            cand = f'{m.group(1)}qBR ' + ' '.join(items)
                            tag = 'qBR'
            if cand is None:
                m = PAT_BY_SO.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items):
                            cand = f'{m.group(1)}qBSo ' + ' '.join(items)
                            tag = 'qBSo'
            if cand is None:
                m = PAT_BY_SIMP.match(line)
                if m:
                    parts = split_top_commas(m.group(2))
                    if parts:
                        items = [format_term_max(x) for x in parts]
                        if all(items):
                            cand = f'{m.group(1)}qBS ' + ' '.join(items)
                            tag = 'qBS'
            if cand is None:
                m = PAT_BY_SU.match(line)
                if m:
                    rhs = m.group(2).strip()
                    if rhs and not rhs.endswith(('by', 'do', 'with', '=>', ',')):
                        cand = f'{m.group(1)}qBSU {rhs}'
                        tag = 'qBSU'
            if cand is None:
                m = PAT_P3.match(line)
                if m and 'obtain' not in m.group(1) and 'rcases' not in m.group(1):
                    cand = f'{m.group(1)}qP3 {m.group(2)} {m.group(3)} {m.group(4)}'
                    tag = 'qP3'
            if cand is None:
                m = PAT_P2.match(line)
                if m and 'obtain' not in m.group(1) and 'rcases' not in m.group(1):
                    cand = f'{m.group(1)}qP2 {m.group(2)} {m.group(3)}'
                    tag = 'qP2'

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

print(f"\nChanged {changed_files} files (all inside 310 confirmed editable files)")
for k, v in hits.most_common():
    print(f"  {k:8s}: {v:5,d} hits")
print(f"Lean-lexer REAL file token delta: {tot_after - tot_before:+,} (H8.lean overhead: +{h8_toks})")
print(f"NET Neon-v24 REAL token delta vs Neon-v23: {tot_after - tot_before + h8_toks:+,} tokens!")
