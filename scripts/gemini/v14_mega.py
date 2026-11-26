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
SAFE_PREV_TERM_RE = re.compile(r'(?:^|[\(\[\{⟨,:=>→↔∧∨=≠≤≥<>∈∉⊆\+\-\*×·\|;]|\b(?:exact|refine|apply|show|return|of|with|by|in|then|else))\s*$')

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

# Known existing macros/notations in Integral.lean (so we know whether a token needs mkIdent vs direct quotation)
existing_macros = set(re.findall(r'^(?:notation|macro|syntax|du|dt2|dt3|dt4|df1|df2|da1|da2|da3)\s+"([^"]+)"', int_txt, re.M))
existing_macros.update({'𝕄₃', '𝕄₂', '𝔾₃', 'kO', 'q_0', 'q_1'})

def build_term_macro_def(al, expr_str):
    """Build a Lean 4 macro definition for a clean term expression (either `a →+* b`, `a →ₐ[O] b`, or space-separated app)."""
    # Check arrow forms
    m_ar = re.match(r'^(\S+)\s+→\+\*\s+(\S+)$', expr_str)
    if m_ar:
        a, b = m_ar.group(1), m_ar.group(2)
        if a not in existing_macros and b not in existing_macros:
            return f'dar "{al}" {a} {b}'
        lets = []
        qa = a if a in existing_macros else '$a'
        qb = b if b in existing_macros else '$b'
        if a not in existing_macros: lets.append(f'let a := Lean.mkIdent `{a}')
        if b not in existing_macros: lets.append(f'let b := Lean.mkIdent `{b}')
        prefix = ('; '.join(lets) + '; ') if lets else ''
        return f'macro "{al}" : term => {prefix}`({qa} →+* {qb})'
    m_aa = re.match(r'^(\S+)\s+→ₐ\[O\]\s+(\S+)$', expr_str)
    if m_aa:
        a, b = m_aa.group(1), m_aa.group(2)
        if a not in existing_macros and b not in existing_macros:
            return f'daa "{al}" {a} {b}'
        lets = ['let o := Lean.mkIdent `O']
        qa = a if a in existing_macros else '$a'
        qb = b if b in existing_macros else '$b'
        if a not in existing_macros: lets.append(f'let a := Lean.mkIdent `{a}')
        if b not in existing_macros: lets.append(f'let b := Lean.mkIdent `{b}')
        return f'macro "{al}" : term => {"; ".join(lets)}; `({qa} →ₐ[$o] {qb})'
    m_am = re.match(r'^(\S+)\s+→\*\s+(\S+)$', expr_str)
    if m_am:
        a, b = m_am.group(1), m_am.group(2)
        lets = []
        qa = a if a in existing_macros else '$a'
        qb = b if b in existing_macros else '$b'
        if a not in existing_macros: lets.append(f'let a := Lean.mkIdent `{a}')
        if b not in existing_macros: lets.append(f'let b := Lean.mkIdent `{b}')
        prefix = ('; '.join(lets) + '; ') if lets else ''
        return f'macro "{al}" : term => {prefix}`({qa} →* {qb})'

    parts = expr_str.split()
    # If all parts are non-macro plain idents (not unicode symbols like 𝕄₃/𝔾₃), use dt2/dt3/dt4!
    plain = all(p not in existing_macros and re.match(r"^[A-Za-z_][A-Za-z0-9_'₀-₉]*$", p) for p in parts)
    if plain and len(parts) in (2, 3, 4):
        return f'dt{len(parts)} "{al}" {" ".join(parts)}'
    # If first part is a macro/symbol and rest are plain idents, use dm2/dm3/dm4!
    rest_plain = all(p not in existing_macros and re.match(r"^[A-Za-z_][A-Za-z0-9_'₀-₉]*$", p) for p in parts[1:])
    if rest_plain and len(parts) in (2, 3, 4):
        return f'dm{len(parts)} "{al}" {parts[0]} {" ".join(parts[1:])}'
    # General fallback: explicit 1-line macro
    lets = []
    qparts = []
    for idx, p in enumerate(parts):
        if p in existing_macros or p in ('𝕄₃', '𝔾₃', 'ℤ', 'ℕ', '2', '3'):
            qparts.append(p)
        else:
            vn = f'v{idx}'
            lets.append(f'let {vn} := Lean.mkIdent `{p}')
            qparts.append(f'${vn}')
    prefix = ('; '.join(lets) + '; ') if lets else ''
    return f'macro "{al}" : term => {prefix}`({" ".join(qparts)})'

# 1. Auto-discover ALL profitable arrow types (`X →+* Y`, `X →ₐ[O] Y`, `X →* Y`)
arrow_cnt = Counter()
ARROW_RE = re.compile(r"(?<![\w.@'₀-₉⁰-⁹ₐ-ₜ`])([A-Za-z_][A-Za-z0-9_']*\s+(?:→\+\*|→ₐ\[O\]|→\*)\s+[A-Za-z_][A-Za-z0-9_']*)(?![\w.'₀-₉⁰-⁹ₐ-ₜ])")
for p in int_paths:
    code = all_files[p]
    masked = mask_cs(code)
    spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
    for m in ARROW_RE.finditer(masked):
        ls = code.rfind('\n', 0, m.start()) + 1
        le = code.find('\n', m.start())
        if le == -1: le = len(code)
        fl = masked[ls:le].lstrip()
        if fl.startswith(SKIP_PREF): continue
        if any(a <= m.start() < b for a, b in spans): continue
        before_line = masked[ls:m.start()]
        if not SAFE_PREV_TERM_RE.search(before_line): continue
        s = re.sub(r'\s+', ' ', m.group(1))
        arrow_cnt[s] += 1

# Curated high-frequency 2/3/4-token term expressions from our v13 scan
RAW_TERMS = [
    # 4-token
    'p_0 g i j', 'p_0 g i i', 'Box F n C', 'algebraMap C K c', 'd_7 g i j', 'co_B hF hn S',
    # 3-token
    'd_1 v s', 'p_0 g i', 'p_4 v t', 'p_9 v s', 'p_4 v s', 'Frame l k', 'd_13 p_3 B',
    'algebraMap C K', 'Box F n', 'evK K u', 'Jmat K n', 'Algebra C K', "Algebra O C'",
    "IsCO O C'", 'gd S M', 'd_17 v s', 'pw a b', 'Jmat A n', 'adp K j', 'algebraMap p_27 p_49',
    'algebraMap C D', 'Tan O R', 't_amO p_6 c', 'p_9 v g', 'algebraMap A D', 'd_10 a g',
    'gm r g', 'algebraMap D R', 'p_9 v t', 'algebraMap B A',
    # 2-token
    'p_0 g', 'p_4 v', 'p_9 v', 'q_1 p', 'd_1 v', 'Algebra O', 'IsCO O', 'algebraMap C',
    "maximalIdeal C'", 'Frame l', 'Jmat K', 'p_12 C₀', '𝕄₃ R', 'q_0 P', 'Box F',
    't_rO R', 'sg R', 'PowerSeries K', 'd_13 p_3', 'p_5 g', 't_gn C', 'd_17 v', 'sg K',
    'd_21 C₀', 'p_14 g', '𝔾₃ K', 'Algebra C', "t_gn C'", 'ResidueField p_3', 'adp K',
    'd_28 v', 'p_26 v', 'evK K', 'Set G', 't_amO p_6', 'Ideal R', "CommRing C'",
    'Ideal p_2', 'CommRing Q', 'gm r', 't_gn K', 'NRep F', 'res_eq_zero_iff O', 'pw a',
    't_NRepFn K', 't_amO p_1', 'residue O', '𝔾₃ R', 'p_37 x', 'Ideal p_1',
]

# Add profitable arrows (net >= 12)
arrow_terms = []
for s, c in arrow_cnt.most_common():
    t = tok_cnt(s)
    if (t - 1) * c - 10 >= 12:
        arrow_terms.append(s)

all_exprs = list(dict.fromkeys(arrow_terms + RAW_TERMS))

# Assign fresh aliases v_0, v_1, ...
alias_map = {}
idx = 0
for s in all_exprs:
    while f"v_{idx}" in all_ids:
        idx += 1
    alias_map[s] = f"v_{idx}"
    idx += 1

# Sort longest-first so 4-grams & arrows match before 2-grams
exprs_sorted = sorted(all_exprs, key=lambda x: (-tok_cnt(x), -len(x)))
big_pat = re.compile(r"(?<![\w.@'₀-₉⁰-⁹ₐ-ₜ`])(" + '|'.join(re.escape(k) for k in exprs_sorted) + r")(?![\w.'₀-₉⁰-⁹ₐ-ₜ])")

used = Counter()
tot_file_sav = 0
changed_files = []

for p in int_paths:
    code = all_files[p]
    masked = mask_cs(code)
    spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
    out = []; last = 0; hit = 0
    for m in big_pat.finditer(masked):
        ls = code.rfind('\n', 0, m.start()) + 1
        le = code.find('\n', m.start())
        if le == -1: le = len(code)
        fl = masked[ls:le].lstrip()
        if fl.startswith(SKIP_PREF): continue
        if any(a <= m.start() < b for a, b in spans): continue
        before_line = masked[ls:m.start()]
        if fl.startswith(DECL_PREF) and not any(ch in before_line for ch in '({[:'):
            continue
        if re.search(r'\b(unfold|delta|open|namespace|end|structure|class|inductive|cases|rcases|rintro|induction|using)\b', before_line):
            continue
        if not SAFE_PREV_TERM_RE.search(before_line):
            continue
        after = masked[m.end():m.end()+60].lstrip()
        if after.startswith(':=') or re.match(r'^\([^\s:=()]+\s*:=', after):
            continue
        s = m.group(1)
        used[s] += 1
        hit += 1
        out.append(code[last:m.start()]); out.append(alias_map[s]); last = m.end()
    if hit:
        out.append(code[last:])
        nc = ''.join(out)
        sv = tok_cnt(code) - tok_cnt(nc)
        if sv > 0:
            tot_file_sav += sv
            changed_files.append((p, nc))

# Keep only net-positive macros!
kept = []
for s in all_exprs:
    c = used[s]
    if c == 0: continue
    defn = build_term_macro_def(alias_map[s], s)
    cost = tok_cnt(defn)
    sav = (tok_cnt(s) - 1) * c
    if sav > cost:
        kept.append((sav - cost, c, s, defn))
kept.sort(reverse=True)
kept_set = {x[2] for x in kept}

# Re-run cleanly with ONLY kept_set so zero net-negative macros are emitted!
exprs_final = sorted(kept_set, key=lambda x: (-tok_cnt(x), -len(x)))
big_pat_final = re.compile(r"(?<![\w.@'₀-₉⁰-⁹ₐ-ₜ`])(" + '|'.join(re.escape(k) for k in exprs_final) + r")(?![\w.'₀-₉⁰-⁹ₐ-ₜ])")
used_final = Counter()
tot_file_sav = 0
changed_files = []
for p in int_paths:
    code = all_files[p]
    masked = mask_cs(code)
    spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
    out = []; last = 0; hit = 0
    for m in big_pat_final.finditer(masked):
        ls = code.rfind('\n', 0, m.start()) + 1
        le = code.find('\n', m.start())
        if le == -1: le = len(code)
        fl = masked[ls:le].lstrip()
        if fl.startswith(SKIP_PREF): continue
        if any(a <= m.start() < b for a, b in spans): continue
        before_line = masked[ls:m.start()]
        if fl.startswith(DECL_PREF) and not any(ch in before_line for ch in '({[:'): continue
        if re.search(r'\b(unfold|delta|open|namespace|end|structure|class|inductive|cases|rcases|rintro|induction|using)\b', before_line): continue
        if not SAFE_PREV_TERM_RE.search(before_line): continue
        after = masked[m.end():m.end()+60].lstrip()
        if after.startswith(':=') or re.match(r'^\([^\s:=()]+\s*:=', after): continue
        s = m.group(1)
        used_final[s] += 1; hit += 1
        out.append(code[last:m.start()]); out.append(alias_map[s]); last = m.end()
    if hit:
        out.append(code[last:])
        nc = ''.join(out)
        sv = tok_cnt(code) - tok_cnt(nc)
        if sv > 0:
            tot_file_sav += sv
            changed_files.append((p, nc))

# Also compress `notation "q_N" => X` in Integral.lean using `dn`
dn_def = 'local macro "dn " s:str t:term : command => `(notation $s:str => $t)\n'
not_pat = re.compile(r'^notation\s+"(q_\d+)"\s*=>\s*(.+)$', re.M)
n_not_comp = len(not_pat.findall(int_txt))
first_not = int_txt.find('notation "q_')
new_int = int_txt[:first_not] + dn_def + not_pat.sub(r'dn "\1" \2', int_txt[first_not:])

helpers_v14 = [
    '',
    'local macro "dm2 " s:str f:term a:ident : command => do',
    '  let an := Lean.quote a.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; `($f $$(x)))',
    'local macro "dm3 " s:str f:term a:ident b:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; `($f $$(x) $$(y)))',
    'local macro "dm4 " s:str f:term a:ident b:ident c:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId; let cn := Lean.quote c.getId',
    '  `(macro $s:str : term => let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; let z := Lean.mkIdent $cn; `($f $$(x) $$(y) $$(z)))',
    'local macro "dar " s:str a:ident b:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let a := Lean.mkIdent $an; let b := Lean.mkIdent $bn; `($$(a) →+* $$(b)))',
    'local macro "daa " s:str a:ident b:ident : command => do',
    '  let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let a := Lean.mkIdent $an; let b := Lean.mkIdent $bn; let o := Lean.mkIdent `O; `($$(a) →ₐ[$$(o)] $$(b)))',
]

added_v14 = [defn for _, _, s, defn in kept if used_final[s] > 0]
new_int = new_int.rstrip() + '\n' + '\n'.join(helpers_v14 + added_v14) + '\n'
int_delta = tok_cnt(new_int) - int_tok_before
net_v14 = tot_file_sav - int_delta

print(f"Compressed {n_not_comp} `notation q_N` lines in Integral.lean via `dn`")
print(f"Selected {len(added_v14)} new v14 macros ({sum(used_final.values())} replacements) -> -{tot_file_sav:,} tok in {len(changed_files)} files")
print(f"Integral.lean Δ: {int_delta:+,} tok")
print(f"=== TOTAL NET v14 vs v13: -{net_v14:,} tokens ===")
for net, c, s, defn in kept[:20]:
    print(f"  net -{net:4d} (c={c:3d}) | {s:25s} | {defn}")

if apply_mode:
    for p, nc in changed_files:
        open(os.path.join(src_dir, p), 'w', encoding='utf-8').write(nc)
    open(os.path.join(src_dir, integral_path), 'w', encoding='utf-8').write(new_int)
    print("APPLIED v14 changes to ~/core32_build/src/!")
