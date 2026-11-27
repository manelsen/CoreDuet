import os, re, sys
from collections import Counter

TOKEN_RE = re.compile(
    r'"(?:\\.|[^"\\])*"'
    r"|'(?:\\.|[^'\\])'"
    r"|[0-9]+(?:\.[0-9]+)?"
    r"|(?:<;>|:=|=>|->|\.\.\.|\.\.|::|<=|>=|!=|&&|\|\||[→↔≤≥≠⊢⟨⟩∀∃λ↦∧∨¬∈∉⊆∪∩∑∏∫‖⁻¹])"
    r"|[A-Za-z_\u00c0-\u024f\u0370-\u03ff\u1d00-\u1fff\u2100-\u214f\U0001d400-\U0001d7ff]"
    r"[A-Za-z0-9_'₀-₉⁰-⁹\u00c0-\u024f\u0370-\u03ff\u1d00-\u1fff\u2100-\u214f\U0001d400-\U0001d7ff]*"
    r"|[^\s]"
)
def strip_ci(code):
    out = []; i = 0; n = len(code); depth = 0; in_str = False
    while i < n:
        c = code[i]
        if depth == 0:
            if c == '"' and (i == 0 or code[i-1] != '\\'): in_str = not in_str; out.append(c); i += 1
            elif not in_str and code[i:i+2] == '/-': depth += 1; i += 2
            elif not in_str and code[i:i+2] == '--':
                j = code.find('\n', i)
                if j == -1: break
                out.append('\n'); i = j + 1
            else: out.append(c); i += 1
        else:
            if code[i:i+2] == '/-': depth += 1; i += 2
            elif code[i:i+2] == '-/': depth -= 1; i += 2
            else:
                if c == '\n': out.append('\n')
                i += 1
    return '\n'.join(l for l in ''.join(out).splitlines() if not l.lstrip().startswith('import ') and l.strip())
def tok_cnt(s): return len(TOKEN_RE.findall(strip_ci(s)))

def mask_cs(code):
    out = list(code); i = 0; n = len(code); depth = 0; in_str = False
    while i < n:
        c = code[i]
        if depth == 0:
            if c == '"' and (i == 0 or code[i-1] != '\\'): in_str = not in_str; out[i] = ' '; i += 1
            elif in_str:
                if c != '\n': out[i] = ' '
                i += 1
            elif code[i:i+2] == '/-': depth += 1; out[i] = ' '; out[i+1] = ' '; i += 2
            elif code[i:i+2] == '--':
                j = code.find('\n', i)
                if j == -1: j = n
                for k in range(i, j): out[k] = ' '
                i = j
            else: i += 1
        else:
            if code[i:i+2] == '/-': depth += 1; out[i] = ' '; out[i+1] = ' '; i += 2
            elif code[i:i+2] == '-/': depth -= 1; out[i] = ' '; out[i+1] = ' '; i += 2
            else:
                if c != '\n': out[i] = ' '
                i += 1
    return ''.join(out)

SKIP_PREF = (
    'import ', 'open ', 'namespace ', 'end ', 'scoped ', 'notation ', 'macro ', 'macro_rules',
    'syntax ', 'set_option ', 'structure ', 'class ', 'inductive ', 'attribute ', 'local ',
    '| ', 'match ', 'deriving ', 'export ', 'section', '#'
)
DECL_PREF = ('theorem ', 'lemma ', 'def ', 'abbrev ', 'private ', 'protected ', 'noncomputable ', 'instance ', 'variable ')
TAC_SPAN_RE = re.compile(r'\b(?:simp_all|simp_rw|simp|simpa|dsimp|rw|rwa|erw)\b[^\[\n]*\[[^\]]*\]', re.S)

# Strict low-precedence boundaries for binary expressions (`a op b`) so precedence NEVER changes!
SAFE_PREV_BIN_RE = re.compile(r'(?:^|[\(\[⟨,:=>→↔∧∨·\|;¬]|\b(?:if|then|else|exact|refine|show|by))\s*$')
SAFE_NEXT_BIN_RE = re.compile(r'^\s*(?:$|[\)\]⟩,→↔∧∨;]|:=|=>|\b(?:then|else)\b)')
WORD_CH = re.compile(r"[A-Za-z0-9_'₀-₉]")

apply_mode = ('--apply' in sys.argv)
src_dir = os.path.expanduser('~/core32_build/src')
v10_dir = os.path.expanduser('~/core32_v10/proof')
v10_set = set()
for root, _, files in os.walk(v10_dir):
    for f in files:
        if f.endswith('.lean'):
            v10_set.add(os.path.relpath(os.path.join(root, f), v10_dir))

all_files = {p: open(os.path.join(src_dir, p), encoding='utf-8').read() for p in v10_set}
all_mods = {p[:-5].replace('/', '.'): p for p in all_files}
imp_map = {m: re.findall(r'^\s*import\s+([A-Za-z0-9_.]+)', all_files[p], re.M) for m, p in all_mods.items()}
integral_mod = 'Development.AutomorphicArithmetic.AutomorphicVarieties.FrobeniusSmoothVectors.Integral'
integral_path = all_mods[integral_mod]
def imports_integral(m):
    v = set(); st = [m]
    while st:
        cur = st.pop()
        for imp in imp_map.get(cur, []):
            if imp == integral_mod: return True
            if imp not in v and imp in all_mods:
                v.add(imp); st.append(imp)
    return False
cd_paths = sorted(p for p in v10_set if (
    p.startswith('Development/AutomorphicArithmetic/AutomorphicVarieties/CurveDVRSpecialization/') or
    p.startswith('Development/AutomorphicArithmetic/AutomorphicVarieties/FrobeniusSmoothVectors/')
) and 'SecondThirdPrimeConditionTransferAlt' not in p)
int_paths = [p for p in cd_paths if p != integral_path and imports_integral(p[:-5].replace('/', '.'))]

all_ids = set()
for c in all_files.values():
    all_ids.update(re.findall(r"[A-Za-z_][A-Za-z0-9_']*", c))

int_txt = all_files[integral_path]
int_tok_before = tok_cnt(int_txt)

# --- PART 1: Prune unused v_N / w_N in Integral.lean ---
vw_defs = re.findall(r'^((?:dt[234]|dm[234]|dar|daa|macro)\s+"((?:v|w)_\d+)".*)$', int_txt, re.M)
vw_usage = Counter()
for p in int_paths:
    for m in re.finditer(r"(?<![\w'])((?:v|w)_\d+)(?![\w'])", all_files[p]):
        vw_usage[m.group(1)] += 1
unused_vw = {al for _, al in vw_defs if vw_usage[al] == 0}

# --- PART 2: Curated parenthesized + binary expression macros ---
# (alias, exact_text, macro_def, is_paren_wrapped)
# Note: for `(X)` forms, we match BOTH `(X)` (saving parens too!) and bare `X` in safe binary context!
PAREN_EXPRS = [
    ('e_BbarO', '(B.bar O)', 'macro "e_BbarO" : term => let b := Lean.mkIdent `B; let o := Lean.mkIdent `O; `(($b).bar $o)'),
    ('e_n23p',  '(n = 2 ∨ n = 3)', 'macro "e_n23p" : term => let n := Lean.mkIdent `n; `($n = 2 ∨ $n = 3)'),
    ('e_Np1p',  '(N + 1)', 'macro "e_Np1p" : term => let n := Lean.mkIdent `N; `($n + 1)'),
    ('e_inrr',  '(Or.inr rfl)', 'notation "e_inrr" => Or.inr rfl'),
    ('e_inlr',  '(Or.inl rfl)', 'notation "e_inlr" => Or.inl rfl'),
    ('e_wnijp', '(t_wni - t_wnj)', 'macro "e_wnijp" : term => `(t_wni - t_wnj)'),
    ('e_Srpsi', '(S.ρ.ψ v i g : p_8)', 'macro "e_Srpsi" : term => let s := Lean.mkIdent `S; let v := Lean.mkIdent `v; let i := Lean.mkIdent `i; let g := Lean.mkIdent `g; `(($s).ρ.ψ $v $i $g : p_8)'),
    ('e_Srr',   '(S.ρ.r g i j)', 'macro "e_Srr" : term => let s := Lean.mkIdent `S; let g := Lean.mkIdent `g; let i := Lean.mkIdent `i; let j := Lean.mkIdent `j; `(($s).ρ.r $g $i $j)'),
    ('e_f3z2',  '(t_f3 → t_z2)', 'macro "e_f3z2" : term => `(t_f3 → t_z2)'),
]

BIN_EXPRS = [
    ('e_n23p',  'n = 2 ∨ n = 3', None), # reuses e_n23p!
    ('e_Np1p',  'N + 1', None),         # reuses e_Np1p!
    ('e_wnijp', 't_wni - t_wnj', None), # reuses e_wnijp!
    ('e_f3z2',  't_f3 → t_z2', None),   # reuses e_f3z2!
    ('e_n3',    'n = 3', 'macro "e_n3" : term => let n := Lean.mkIdent `n; `($n = 3)'),
    ('e_n2',    'n = 2', 'macro "e_n2" : term => let n := Lean.mkIdent `n; `($n = 2)'),
    ('e_j0',    'j = 0', 'macro "e_j0" : term => let j := Lean.mkIdent `j; `($j = 0)'),
    ('e_inej',  'i ≠ j', 'macro "e_inej" : term => let i := Lean.mkIdent `i; let j := Lean.mkIdent `j; `($i ≠ $j)'),
    ('e_ieqj',  'i = j', 'macro "e_ieqj" : term => let i := Lean.mkIdent `i; let j := Lean.mkIdent `j; `($i = $j)'),
    ('e_iltj',  'i < j', 'macro "e_iltj" : term => let i := Lean.mkIdent `i; let j := Lean.mkIdent `j; `($i < $j)'),
    ('e_jlti',  'j < i', 'macro "e_jlti" : term => let j := Lean.mkIdent `j; let i := Lean.mkIdent `i; `($j < $i)'),
    ('e_b0',    'b = 0', 'macro "e_b0" : term => let b := Lean.mkIdent `b; `($b = 0)'),
    ('e_y0',    'y = 0', 'macro "e_y0" : term => let y := Lean.mkIdent `y; `($y = 0)'),
    ('e_a0',    'a = 0', 'macro "e_a0" : term => let a := Lean.mkIdent `a; `($a = 0)'),
    ('e_i0',    'i = 0', 'macro "e_i0" : term => let i := Lean.mkIdent `i; `($i = 0)'),
    ('e_g0',    'g = 0', 'macro "e_g0" : term => let g := Lean.mkIdent `g; `($g = 0)'),
    ('e_g1',    'g = 1', 'macro "e_g1" : term => let g := Lean.mkIdent `g; `($g = 1)'),
    ('e_h1',    'h = 1', 'macro "e_h1" : term => let h := Lean.mkIdent `h; `($h = 1)'),
    ('e_x0',    'x = 0', 'macro "e_x0" : term => let x := Lean.mkIdent `x; `($x = 0)'),
    ('e_i1',    'i = 1', 'macro "e_i1" : term => let i := Lean.mkIdent `i; `($i = 1)'),
    ('e_f0',    'f = 0', 'macro "e_f0" : term => let f := Lean.mkIdent `f; `($f = 0)'),
    ('e_gp1',   'g + 1', 'macro "e_gp1" : term => let g := Lean.mkIdent `g; `($g + 1)'),
    ('e_st',    's * t', 'macro "e_st" : term => let s := Lean.mkIdent `s; let t := Lean.mkIdent `t; `($s * $t)'),
    ('e_ab',    'a * b', 'macro "e_ab" : term => let a := Lean.mkIdent `a; let b := Lean.mkIdent `b; `($a * $b)'),
    ('e_gh',    'g * h', 'macro "e_gh" : term => let g := Lean.mkIdent `g; let h := Lean.mkIdent `h; `($g * $h)'),
    ('e_xy',    'x * y', 'macro "e_xy" : term => let x := Lean.mkIdent `x; let y := Lean.mkIdent `y; `($x * $y)'),
    ('e_vW',    'v ∈ W', 'macro "e_vW" : term => let v := Lean.mkIdent `v; let w := Lean.mkIdent `W; `($v ∈ $w)'),
    ('e_sL',    's ∈ L', 'macro "e_sL" : term => let s := Lean.mkIdent `s; let l := Lean.mkIdent `L; `($s ∈ $l)'),
    ('e_qm1',   'q - 1', 'macro "e_qm1" : term => let q := Lean.mkIdent `q; `($q - 1)'),
    ('e_gm1',   'g - 1', 'macro "e_gm1" : term => let g := Lean.mkIdent `g; `($g - 1)'),
    ('e_Xp51',  'X * p_51', 'macro "e_Xp51" : term => let x := Lean.mkIdent `X; `($x * p_51)'),
]

# Also define a tiny 1-line helper `de0` / `de2` in Integral.lean so `e_n3`, `e_inej`, etc. cost ONLY 4-5 tokens each instead of 18!
# Check collisions
all_new_als = {al for al, _, _ in PAREN_EXPRS + BIN_EXPRS}
for al in all_new_als:
    assert al not in all_ids, f"Collision on {al}"

# Compact definitions using helpers:
# de1 "e_n3" n = 3  -> no, `=` is an operator; use `db_eq`, `db_ne`, `db_lt`, `db_add`, `db_sub`, `db_mul`, `db_mem`!
COMPACT_DEFS = {
    'e_BbarO': 'macro "e_BbarO" : term => let b := Lean.mkIdent `B; let o := Lean.mkIdent `O; `(($b).bar $o)',
    'e_n23p':  'macro "e_n23p" : term => let n := Lean.mkIdent `n; `($n = 2 ∨ $n = 3)',
    'e_Np1p':  'macro "e_Np1p" : term => let n := Lean.mkIdent `N; `($n + 1)',
    'e_inrr':  'dn "e_inrr" Or.inr rfl',
    'e_inlr':  'dn "e_inlr" Or.inl rfl',
    'e_wnijp': 'macro "e_wnijp" : term => `(t_wni - t_wnj)',
    'e_Srpsi': 'macro "e_Srpsi" : term => let s := Lean.mkIdent `S; let v := Lean.mkIdent `v; let i := Lean.mkIdent `i; let g := Lean.mkIdent `g; `(($s).ρ.ψ $v $i $g : p_8)',
    'e_Srr':   'macro "e_Srr" : term => let s := Lean.mkIdent `S; let g := Lean.mkIdent `g; let i := Lean.mkIdent `i; let j := Lean.mkIdent `j; `(($s).ρ.r $g $i $j)',
    'e_f3z2':  'macro "e_f3z2" : term => `(t_f3 → t_z2)',
    'e_n3':    'deq "e_n3" n 3',
    'e_n2':    'deq "e_n2" n 2',
    'e_j0':    'deq "e_j0" j 0',
    'e_b0':    'deq "e_b0" b 0',
    'e_y0':    'deq "e_y0" y 0',
    'e_a0':    'deq "e_a0" a 0',
    'e_i0':    'deq "e_i0" i 0',
    'e_g0':    'deq "e_g0" g 0',
    'e_g1':    'deq "e_g1" g 1',
    'e_h1':    'deq "e_h1" h 1',
    'e_x0':    'deq "e_x0" x 0',
    'e_i1':    'deq "e_i1" i 1',
    'e_f0':    'deq "e_f0" f 0',
    'e_inej':  'dne "e_inej" i j',
    'e_ieqj':  'deq2 "e_ieqj" i j',
    'e_iltj':  'dlt "e_iltj" i j',
    'e_jlti':  'dlt "e_jlti" j i',
    'e_gp1':   'macro "e_gp1" : term => let g := Lean.mkIdent `g; `($g + 1)',
    'e_st':    'dmul "e_st" s t',
    'e_ab':    'dmul "e_ab" a b',
    'e_gh':    'dmul "e_gh" g h',
    'e_xy':    'dmul "e_xy" x y',
    'e_vW':    'dmem "e_vW" v W',
    'e_sL':    'dmem "e_sL" s L',
    'e_qm1':   'macro "e_qm1" : term => let q := Lean.mkIdent `q; `($q - 1)',
    'e_gm1':   'macro "e_gm1" : term => let g := Lean.mkIdent `g; `($g - 1)',
    'e_Xp51':  'macro "e_Xp51" : term => let x := Lean.mkIdent `X; `($x * p_51)',
}

paren_sorted = sorted(PAREN_EXPRS, key=lambda x: -len(x[1]))
paren_pat = re.compile('(' + '|'.join(re.escape(x[1]) for x in paren_sorted) + r')(?!\.)')
paren_map = {x[1]: x[0] for x in paren_sorted}

bin_sorted = sorted(BIN_EXPRS, key=lambda x: (-tok_cnt(x[1]), -len(x[1])))
bin_pat = re.compile(r"(?<![\w.@'₀-₉⁰-⁹ₐ-ₜ`])(" + '|'.join(re.escape(x[1]) for x in bin_sorted) + r")(?![\w.'₀-₉⁰-⁹ₐ-ₜ])")
bin_map = {x[1]: x[0] for x in bin_sorted}

used = Counter()
tot_file_sav = 0
changed_files = []

for p in int_paths:
    code = all_files[p]
    cur = code

    # 1. Replace parenthesized exact expressions (never followed by `.`)
    masked = mask_cs(cur)
    spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
    out = []; last = 0; hit = 0
    for m in paren_pat.finditer(masked):
        ls = cur.rfind('\n', 0, m.start()) + 1
        le = cur.find('\n', m.start())
        if le == -1: le = len(cur)
        fl = masked[ls:le].lstrip()
        if fl.startswith(SKIP_PREF): continue
        if any(a <= m.start() < b for a, b in spans): continue
        prev_ch = cur[m.start()-1] if m.start() > 0 else ' '
        next_ch = cur[m.end()] if m.end() < len(cur) else ' '
        if prev_ch in '.@`': continue
        al = paren_map[m.group(1)]
        rep = (' ' if WORD_CH.match(prev_ch) else '') + al + (' ' if WORD_CH.match(next_ch) else '')
        used[al] += 1; hit += 1
        out.append(cur[last:m.start()]); out.append(rep); last = m.end()
    if hit:
        out.append(cur[last:])
        cur = ''.join(out)

    # 2. Replace bare binary expressions ONLY in strict low-precedence boundaries
    masked = mask_cs(cur)
    spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
    out = []; last = 0; hit = 0
    for m in bin_pat.finditer(masked):
        ls = cur.rfind('\n', 0, m.start()) + 1
        le = cur.find('\n', m.start())
        if le == -1: le = len(cur)
        fl = masked[ls:le].lstrip()
        if fl.startswith(SKIP_PREF): continue
        if any(a <= m.start() < b for a, b in spans): continue
        before_line = masked[ls:m.start()]
        after_line = masked[m.end():le]
        if fl.startswith(DECL_PREF) and not any(ch in before_line for ch in '({[:'): continue
        if re.search(r'\b(unfold|delta|open|namespace|end|structure|class|inductive|cases|rcases|rintro|induction|using|obtain|intro)\b', before_line): continue
        if not SAFE_PREV_BIN_RE.search(before_line) or not SAFE_NEXT_BIN_RE.search(after_line):
            continue
        al = bin_map[m.group(1)]
        used[al] += 1; hit += 1
        out.append(cur[last:m.start()]); out.append(al); last = m.end()
    if hit:
        out.append(cur[last:])
        cur = ''.join(out)

    if cur != code:
        sv = tok_cnt(code) - tok_cnt(cur)
        if sv > 0:
            tot_file_sav += sv
            changed_files.append((p, cur))

# Build updated Integral.lean (pruning unused v_N/w_N + adding compact helpers + used macros)
new_int_lines = []
pruned = 0
for line in int_txt.splitlines():
    m = re.match(r'^(?:dt[234]|dm[234]|dar|daa|macro)\s+"((?:v|w)_\d+)"', line)
    if m and m.group(1) in unused_vw:
        pruned += 1
        continue
    new_int_lines.append(line)

helpers_v17 = [
    '',
    'local macro "deq " s:str a:ident n:num : command => do',
    '  let an := Lean.quote a.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; `($$(x) = $n))',
    'local macro "deq2 " s:str a:ident b:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; `($$(x) = $$(y)))',
    'local macro "dne " s:str a:ident b:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; `($$(x) ≠ $$(y)))',
    'local macro "dlt " s:str a:ident b:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; `($$(x) < $$(y)))',
    'local macro "dmul " s:str a:ident b:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; `($$(x) * $$(y)))',
    'local macro "dmem " s:str a:ident b:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; `($$(x) ∈ $$(y)))',
]

added_v17 = [COMPACT_DEFS[al] for al in COMPACT_DEFS if used[al] > 0]
new_int = '\n'.join(new_int_lines + helpers_v17 + added_v17) + '\n'
int_delta = tok_cnt(new_int) - int_tok_before
net_v17 = tot_file_sav - int_delta

print(f"Pruned {pruned} unused v_N/w_N lines from Integral.lean")
print(f"Applied {len(added_v17)} v17 paren/binary macros ({sum(used.values())} replacements) -> -{tot_file_sav:,} tok in {len(changed_files)} files")
print(f"Integral.lean Δ: {int_delta:+,} tok")
print(f"=== TOTAL NET v17 vs v16: -{net_v17:,} tokens ===")
print(f"Projected v17 score: ~{51.340 + (net_v17/1000.0)*0.01887:.4f}!")
for al, c in used.most_common(15):
    print(f"  {al:10s}: c={c:3d} | {COMPACT_DEFS[al]}")

if apply_mode:
    for p, nc in changed_files:
        open(os.path.join(src_dir, p), 'w', encoding='utf-8').write(nc)
    open(os.path.join(src_dir, integral_path), 'w', encoding='utf-8').write(new_int)
    print("APPLIED v17 changes to ~/core32_build/src/!")
