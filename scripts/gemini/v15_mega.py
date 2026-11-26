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
SAFE_PREV_LEAD_RE = re.compile(r'(?:^|[\(\[⟨,:=>→↔∧∨=·\|]|\b(?:exact|refine|by|return|fOF|fOL|fkF|flP))\s*$')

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
existing_macros = set(re.findall(r'^(?:notation|macro|syntax|du|dn|dt2|dt3|dt4|dm2|dm3|dm4|dar|daa|df1|df2|da1|da2|da3)\s+"([^"]+)"', int_txt, re.M))
existing_macros.update({'𝕄₃', '𝕄₂', '𝔾₃', 'kO', 'q_0', 'q_1'})

# --- PART 1: Quantifier binder prefix macros (`∀ {C₀ : ℕ} {n : ℕ},`, etc.) ---
QUANT_MACROS = [
    ('q_C0n',  '∀ {C₀ : ℕ} {n : ℕ},', 'macro:lead "q_C0n" b:term : term => let c := Lean.mkIdent `C₀; let n := Lean.mkIdent `n; `(∀ {$c : ℕ} {$n : ℕ}, $b)'),
    ('q_C0n2', '∀ {C₀ n : ℕ},',       'macro:lead "q_C0n2" b:term : term => let c := Lean.mkIdent `C₀; let n := Lean.mkIdent `n; `(∀ {$c $n : ℕ}, $b)'),
    ('q_C0',   '∀ {C₀ : ℕ},',         'macro:lead "q_C0" b:term : term => let c := Lean.mkIdent `C₀; `(∀ {$c : ℕ}, $b)'),
    ('q_nN',   '∀ {n : ℕ},',          'macro:lead "q_nN" b:term : term => let n := Lean.mkIdent `n; `(∀ {$n : ℕ}, $b)'),
    ('q_Ol',   '∀ (O : Type) [t_cO] [t_lO],', 'macro:lead "q_Ol" b:term : term => let o := Lean.mkIdent `O; `(∀ ($o : Type) [CommRing $o] [IsLocalRing $o], $b)'),
    ('q_xL',   '∀ (x : v_107) (L : v_118),',  'macro:lead "q_xL" b:term : term => let x := Lean.mkIdent `x; let l := Lean.mkIdent `L; `(∀ ($x : v_107) ($l : v_118), $b)'),
    ('q_ACG',  '∀ (A : Type) [CommGroup A] [Finite A],', 'macro:lead "q_ACG" b:term : term => let a := Lean.mkIdent `A; `(∀ ($a : Type) [CommGroup $a] [Finite $a], $b)'),
    ('q_xId',  '∀ (x : Ideal d_0) (L : d_207 x),', 'macro:lead "q_xId" b:term : term => let x := Lean.mkIdent `x; let l := Lean.mkIdent `L; `(∀ ($x : Ideal d_0) ($l : d_207 $x), $b)'),
    ('q_gij3', '∀ (g : p_7) (i j : t_f3),', 'macro:lead "q_gij3" b:term : term => let g := Lean.mkIdent `g; let i := Lean.mkIdent `i; let j := Lean.mkIdent `j; `(∀ ($g : p_7) ($i $j : t_f3), $b)'),
    ('q_ij3',  '∀ (i j : t_f3),', 'macro:lead "q_ij3" b:term : term => let i := Lean.mkIdent `i; let j := Lean.mkIdent `j; `(∀ ($i $j : t_f3), $b)'),
    ('q_ijn',  '∀ (i j : t_fn),', 'macro:lead "q_ijn" b:term : term => let i := Lean.mkIdent `i; let j := Lean.mkIdent `j; `(∀ ($i $j : t_fn), $b)'),
    ('q_in',   '∀ (i : t_fn),',   'macro:lead "q_in" b:term : term => let i := Lean.mkIdent `i; `(∀ ($i : t_fn), $b)'),
    ('q_i3',   '∀ (i : t_f3),',   'macro:lead "q_i3" b:term : term => let i := Lean.mkIdent `i; `(∀ ($i : t_f3), $b)'),
    ('q_CC',   '∀ (C : Type) [t_cC],', 'macro:lead "q_CC" b:term : term => let c := Lean.mkIdent `C; `(∀ ($c : Type) [CommRing $c], $b)'),
    ('q_CC2',  '∀ {C : Type} [t_cC],', 'macro:lead "q_CC2" b:term : term => let c := Lean.mkIdent `C; `(∀ {$c : Type} [CommRing $c], $b)'),
    ('q_CR',   '∀ (R : Type) [t_cR],', 'macro:lead "q_CR" b:term : term => let r := Lean.mkIdent `R; `(∀ ($r : Type) [CommRing $r], $b)'),
    ('q_CR2',  '∀ {R : Type} [t_cR],', 'macro:lead "q_CR2" b:term : term => let r := Lean.mkIdent `R; `(∀ {$r : Type} [CommRing $r], $b)'),
    ('q_FK',   '∀ (K : Type) [t_fK],', 'macro:lead "q_FK" b:term : term => let k := Lean.mkIdent `K; `(∀ ($k : Type) [Field $k], $b)'),
    ('q_FK2',  '∀ {K : Type} [t_fK],', 'macro:lead "q_FK2" b:term : term => let k := Lean.mkIdent `K; `(∀ {$k : Type} [Field $k], $b)'),
]
for al, _, _ in QUANT_MACROS:
    assert al not in all_ids, f"Collision on {al}"

# --- PART 2: Auto-discover top safe 2-gram and 3-gram term applications ---
SAFE_PREV_SET = {'(', '[', '{', '⟨', ',', ':', ':=', '=>', '→', '↔', '∧', '∨', '=', '≠', '≤', '≥', '<', '>', '∈', '∉', '⊆', '+', '-', '*', '×', '·', '|', ';', 'exact', 'refine', 'apply', 'show', 'by'}
ID_RE = re.compile(r"^[A-Za-z_𝕄𝔾][A-Za-z0-9_'₀-₉⁰-⁹]*$")
STOP_KW = {'by', 'in', 'at', 'of', 'do', 'if', 'then', 'else', 'let', 'have', 'haveI', 'letI',
           'exact', 'apply', 'refine', 'rw', 'simp', 'simpa', 'dsimp', 'obtain', 'rcases', 'rintro',
           'intro', 'fun', 'show', 'from', 'where', 'with', 'match', 'cases', 'induction', 'use',
           'constructor', 'ext', 'ring', 'omega', 'decide', 'rfl', 'calc', 'theorem', 'lemma',
           'def', 'private', 'noncomputable', 'variable', 'open', 'namespace', 'end', 'section',
           'only', 'using', 'all_goals', 'try', 'first', 'convert', 'change', 'clear', 'subst',
           'push_neg', 'contrapose', 'by_cases', 'by_contra', 'aesop', 'linarith', 'norm_num',
           'specialize', 'generalize', 'revert', 'rename_i', 'set', 'abbrev', 'instance', 'structure',
           'fin_cases', 'congr', 'ac_rfl', 'tauto', 'trivial', 'assumption', 'contradiction',
           'exfalso', 'left', 'right', 'split', 'swap', 'rotate_left', 'norm_cast', 'push_cast',
           'field_simp', 'positivity', 'nlinarith', 'gcongr', 'abel', 'group', 'module', 'linear_combination',
           'fOF', 'fOL', 'fkF', 'flP', '_'}
STOP_KW.update(re.findall(r'"((?:f|a|q)_[a-zA-Z0-9]+)"', int_txt))
# Avoid bare two-variable pairs that are almost never standalone applications (`i j`, `a b`, `O R`, `g i`, `v i`, `x y`, `s t`, `n m`, `C K`, `R S`, `h1 h2`, etc.)
BAD_HEADS = {'i', 'j', 'k', 'l', 'm', 'n', 'g', 's', 't', 'x', 'y', 'z', 'u', 'v', 'w', 'a', 'b', 'c', 'd', 'e', 'h',
             'O', 'R', 'C', 'K', 'A', 'B', 'D', 'F', 'G', 'H', 'L', 'M', 'N', 'P', 'Q', 'S', 'T', 'V', 'W', 'X', 'Y', 'Z',
             'hn', 'hF', 'hx', 'hy', 'hg', 'hs', 'hi', 'hj', 'hp', 'hq', 'hr', 'h1', 'h2', 'h0', 'mem', 'of',
             'C₀', "C'", "A'", "R'", "K'", "O'", "B'", "T'", "S'", 'ρ', 'φ', 'σ', 'π', 'κ', 'ξ', 'μ', 'τ', 'ψ'}

g2 = Counter(); g3 = Counter()
for p in int_paths:
    code = all_files[p]
    masked = mask_cs(code)
    spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
    for line in strip_ci(code).splitlines():
        fl = line.lstrip()
        if fl.startswith(SKIP_PREF): continue
        if re.search(r'\b(?:simp_all|simp_rw|simp|simpa|dsimp|rw|rwa|erw|cases|rcases|rintro|induction|using|obtain|intro)\b', fl):
            continue
        toks = TOKEN_RE.findall(line)
        for i, t in enumerate(toks):
            if i > 0 and toks[i-1] not in SAFE_PREV_SET: continue
            if not ID_RE.match(t) or t in STOP_KW or t in BAD_HEADS: continue
            if i+1 < len(toks) and ID_RE.match(toks[i+1]) and toks[i+1] not in STOP_KW:
                if i+2 >= len(toks) or toks[i+2] != '.':
                    g2[(t, toks[i+1])] += 1
                if i+2 < len(toks) and ID_RE.match(toks[i+2]) and toks[i+2] not in STOP_KW:
                    if i+3 >= len(toks) or toks[i+3] != '.':
                        g3[(t, toks[i+1], toks[i+2])] += 1

# Filter profitable 2-grams (net >= 6) and 3-grams (net >= 6)
cands = []
for (a, b, d), c in g3.items():
    if 2*c - 6 >= 3:
        cands.append((2*c - 6, f"{a} {b} {d}"))
for (a, b), c in g2.items():
    if c - 5 >= 3:
        cands.append((c - 5, f"{a} {b}"))
cands.sort(reverse=True)
cand_exprs = [s for _, s in cands]

def build_def(al, expr_str):
    parts = expr_str.split()
    plain = all(p not in existing_macros and re.match(r"^[A-Za-z_][A-Za-z0-9_'₀-₉]*$", p) for p in parts)
    if plain and len(parts) in (2, 3):
        return f'dt{len(parts)} "{al}" {" ".join(parts)}'
    rest_plain = all(p not in existing_macros and re.match(r"^[A-Za-z_][A-Za-z0-9_'₀-₉]*$", p) for p in parts[1:])
    if rest_plain and len(parts) in (2, 3):
        return f'dm{len(parts)} "{al}" {parts[0]} {" ".join(parts[1:])}'
    lets = []; qparts = []
    for idx, p in enumerate(parts):
        if p in existing_macros or p in ('𝕄₃', '𝔾₃', 'ℤ', 'ℕ', '2', '3'):
            qparts.append(p)
        else:
            vn = f'v{idx}'
            lets.append(f'let {vn} := Lean.mkIdent `{p}')
            qparts.append(f'${vn}')
    prefix = ('; '.join(lets) + '; ') if lets else ''
    return f'macro "{al}" : term => {prefix}`({" ".join(qparts)})'

# Assign fresh aliases w_0, w_1, ...
alias_map = {}
idx = 0
for s in cand_exprs:
    while f"w_{idx}" in all_ids:
        idx += 1
    alias_map[s] = f"w_{idx}"
    idx += 1

def apply_all(exprs_list, do_quant=True):
    exprs_sorted = sorted(exprs_list, key=lambda x: (-tok_cnt(x), -len(x)))
    big_pat = re.compile(r"(?<![\w.@'₀-₉⁰-⁹ₐ-ₜ`])(" + '|'.join(re.escape(k) for k in exprs_sorted) + r")(?![\w.'₀-₉⁰-⁹ₐ-ₜ])") if exprs_sorted else None
    q_sorted = sorted(QUANT_MACROS, key=lambda x: -len(x[1]))

    used_q = Counter()
    used_t = Counter()
    tot_q_sav = 0
    tot_t_sav = 0
    changed = []

    for p in int_paths:
        code = all_files[p]
        cur = code

        # 1. Quantifier prefix macros
        if do_quant:
            for al, qtxt, _ in q_sorted:
                masked = mask_cs(cur)
                spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
                out = []; last = 0; hit = 0
                for m in re.finditer(re.escape(qtxt), masked):
                    ls = cur.rfind('\n', 0, m.start()) + 1
                    le = cur.find('\n', m.start())
                    if le == -1: le = len(cur)
                    fl = masked[ls:le].lstrip()
                    if fl.startswith(SKIP_PREF): continue
                    if any(a <= m.start() < b for a, b in spans): continue
                    before_line = masked[ls:m.start()]
                    if not SAFE_PREV_LEAD_RE.search(before_line): continue
                    used_q[al] += 1; hit += 1
                    out.append(cur[last:m.start()]); out.append(al); last = m.end()
                if hit:
                    out.append(cur[last:])
                    nc = ''.join(out)
                    tot_q_sav += (tok_cnt(cur) - tok_cnt(nc))
                    cur = nc

        # 2. Term 2/3-gram macros
        if big_pat is not None:
            masked = mask_cs(cur)
            spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
            out = []; last = 0; hit = 0
            for m in big_pat.finditer(masked):
                ls = cur.rfind('\n', 0, m.start()) + 1
                le = cur.find('\n', m.start())
                if le == -1: le = len(cur)
                fl = masked[ls:le].lstrip()
                if fl.startswith(SKIP_PREF): continue
                if any(a <= m.start() < b for a, b in spans): continue
                before_line = masked[ls:m.start()]
                if fl.startswith(DECL_PREF) and not any(ch in before_line for ch in '({[:'): continue
                if re.search(r'\b(unfold|delta|open|namespace|end|structure|class|inductive|cases|rcases|rintro|induction|using|obtain|intro)\b', before_line): continue
                if not SAFE_PREV_TERM_RE.search(before_line): continue
                after = masked[m.end():m.end()+60].lstrip()
                if after.startswith(':=') or re.match(r'^\([^\s:=()]+\s*:=', after): continue
                s = m.group(1)
                used_t[s] += 1; hit += 1
                out.append(cur[last:m.start()]); out.append(alias_map[s]); last = m.end()
            if hit:
                out.append(cur[last:])
                nc = ''.join(out)
                tot_t_sav += (tok_cnt(cur) - tok_cnt(nc))
                cur = nc

        if cur != code:
            changed.append((p, cur))
    return used_q, used_t, tot_q_sav, tot_t_sav, changed

# Pass 1: measure actual usage, keep only net-positive macros!
used_q, used_t, _, _, _ = apply_all(cand_exprs)
kept_exprs = []
for s in cand_exprs:
    c = used_t[s]
    if c == 0: continue
    defn = build_def(alias_map[s], s)
    if (tok_cnt(s) - 1) * c > tok_cnt(defn) + 1:
        kept_exprs.append(s)

# Pass 2: clean apply with only kept_exprs
used_q, used_t, tot_q_sav, tot_t_sav, changed_files = apply_all(kept_exprs)

added_lines = []
for al, qtxt, defl in QUANT_MACROS:
    if used_q[al] > 0:
        added_lines.append(defl)
for s in kept_exprs:
    if used_t[s] > 0:
        added_lines.append(build_def(alias_map[s], s))

new_int = int_txt.rstrip() + '\n' + '\n'.join(added_lines) + '\n'
int_delta = tok_cnt(new_int) - int_tok_before
net_v15 = (tot_q_sav + tot_t_sav) - int_delta

print(f"Quantifier macros: {sum(used_q.values())} replacements -> -{tot_q_sav:,} tok")
print(f"Term 2/3-gram macros: {len([s for s in kept_exprs if used_t[s]>0])} defs ({sum(used_t.values())} replacements) -> -{tot_t_sav:,} tok")
print(f"Integral.lean Δ: {int_delta:+,} tok")
print(f"=== TOTAL NET v15 vs v14: -{net_v15:,} tokens across {len(changed_files)} files + Integral.lean ===")
print(f"Projected v15 score: ~{51.2301 + (net_v15/1000.0)*0.01887:.4f} (Top 3 = 51.30!)")

if apply_mode:
    for p, nc in changed_files:
        open(os.path.join(src_dir, p), 'w', encoding='utf-8').write(nc)
    open(os.path.join(src_dir, integral_path), 'w', encoding='utf-8').write(new_int)
    print("APPLIED v15 changes to ~/core32_build/src/!")
