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

# Preceding context safe for a multi-token term expression (guarantees no `f a b` -> `f (a b)` mis-association!)
SAFE_PREV_TERM_RE = re.compile(r'(?:^|[\(\[\{⟨,:=>→↔∧∨=≠≤≥<>∈∉⊆\+\-\*×·\|;]|\b(?:exact|refine|apply|show|return|of|with|by|in|then|else))\s*$')
# Preceding context safe for :lead prefix macro (`fun x =>`, `∀ x,`)
SAFE_PREV_LEAD_RE = re.compile(r'(?:^|[\(\[⟨,:=>→↔∧∨=·\|]|\b(?:exact|refine|by|return))\s*$')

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

# Collect all existing identifiers across all files
all_ids = set()
for c in all_files.values():
    all_ids.update(re.findall(r"[A-Za-z_][A-Za-z0-9_']*", c))

# --- PART 1: Prune unused/net-negative `du "d_N"` in Integral.lean ---
int_txt = all_files[integral_path]
int_tok_before = tok_cnt(int_txt)

du_defs = re.findall(r'^(du "(d_\d+)" ([A-Za-z0-9_.\']+))$', int_txt, re.M)
d_usage = Counter()
for p in int_paths:
    for m in re.finditer(r"(?<![\w'])(d_\d+)(?![\w'])", all_files[p]):
        d_usage[m.group(1)] += 1

prune_map = {}
for line, al, orig in du_defs:
    dots = orig.count('.')
    c = d_usage[al]
    cost = tok_cnt(line)
    if 2 * dots * c <= cost:
        prune_map[al] = orig

# --- PART 2: Define new `v13` term idioms & `fun`/`∀` prefix macros ---
# (alias, exact_pattern_text, macro_definition_line)
# Check that none of our aliases collide with all_ids!
TERM_IDIOMS = [
    # Already defined in Integral.lean! Zero cost!
    ('kO', 'ResidueField O', None),
    # 3-token & special-head term macros
    ('t_mnK', '𝕄 n K', 'macro "t_mnK" : term => let n := Lean.mkIdent `n; let K := Lean.mkIdent `K; `(𝕄 $n $K)'),
    ('t_mnC', '𝕄 n C', 'macro "t_mnC" : term => let n := Lean.mkIdent `n; let C := Lean.mkIdent `C; `(𝕄 $n $C)'),
    ('t_mnCp', "𝕄 n C'", 'macro "t_mnCp" : term => let n := Lean.mkIdent `n; let C := Lean.mkIdent `C\'; `(𝕄 $n $C)'),
    ('t_m3K', '𝕄₃ K', 'macro "t_m3K" : term => let K := Lean.mkIdent `K; `(𝕄₃ $K)'),
    ('t_mn', '𝕄 n', 'macro "t_mn" : term => let n := Lean.mkIdent `n; `(𝕄 $n)'),
    ('t_gn', '𝔾 n', 'macro "t_gn" : term => let n := Lean.mkIdent `n; `(𝔾 $n)'),
    ('t_z2', 'ZMod 2', 'notation "t_z2" => ZMod 2'),
    ('t_f3', 'Fin 3', 'notation "t_f3" => Fin 3'),
    ('t_f2', 'Fin 2', 'notation "t_f2" => Fin 2'),
    ('t_amKZ', 'AddMonoidAlgebra K ℤ', 'macro "t_amKZ" : term => let K := Lean.mkIdent `K; `(AddMonoidAlgebra $K ℤ)'),
    # dt3 macros (clean 3-ident terms)
    ('t_SpOFn', 'Space O F n', 'dt4 "t_SpOFn" Space O F n'),
    ('t_SpOF', 'Space O F', 'dt3 "t_SpOF" Space O F'),
    ('t_NRepFn', 'NRep F n', 'dt3 "t_NRepFn" NRep F n'),
    ('t_aOR', 'Algebra O R', 'dt3 "t_aOR" Algebra O R'),
    ('t_aOC', 'Algebra O C', 'dt3 "t_aOC" Algebra O C'),
    ('t_aOK', 'Algebra O K', 'dt3 "t_aOK" Algebra O K'),
    ('t_aOA', 'Algebra O A', 'dt3 "t_aOA" Algebra O A'),
    ('t_iOC', 'IsCO O C', 'dt3 "t_iOC" IsCO O C'),
    ('t_iOR', 'IsCO O R', 'dt3 "t_iOR" IsCO O R'),
    ('t_iOA', 'IsCO O A', 'dt3 "t_iOA" IsCO O A'),
    ('t_rOC', 'res O C', 'dt3 "t_rOC" res O C'),
    ('t_wni', 'w n i', 'dt3 "t_wni" w n i'),
    ('t_wnj', 'w n j', 'dt3 "t_wnj" w n j'),
    # dt2 macros (clean 2-ident terms)
    ('t_fn', 'Fin n', 'dt2 "t_fn" Fin n'),
    ('t_amO', 'algebraMap O', 'dt2 "t_amO" algebraMap O'),
    ('t_rO', 'res O', 'dt2 "t_rO" res O'),
    ('t_cO', 'CommRing O', 'dt2 "t_cO" CommRing O'),
    ('t_cR', 'CommRing R', 'dt2 "t_cR" CommRing R'),
    ('t_cC', 'CommRing C', 'dt2 "t_cC" CommRing C'),
    ('t_cK', 'CommRing K', 'dt2 "t_cK" CommRing K'),
    ('t_cA', 'CommRing A', 'dt2 "t_cA" CommRing A'),
    ('t_lO', 'IsLocalRing O', 'dt2 "t_lO" IsLocalRing O'),
    ('t_lR', 'IsLocalRing R', 'dt2 "t_lR" IsLocalRing R'),
    ('t_lC', 'IsLocalRing C', 'dt2 "t_lC" IsLocalRing C'),
    ('t_fK', 'Field K', 'dt2 "t_fK" Field K'),
    ('t_fk', 'Field k', 'dt2 "t_fk" Field k'),
    ('t_gG', 'Group G', 'dt2 "t_gG" Group G'),
    ('t_dO', 'IsDomain O', 'dt2 "t_dO" IsDomain O'),
    ('t_dvrO', 'IsDiscreteValuationRing O', 'dt2 "t_dvrO" IsDiscreteValuationRing O'),
    ('t_mO', 'maximalIdeal O', 'dt2 "t_mO" maximalIdeal O'),
    ('t_mR', 'maximalIdeal R', 'dt2 "t_mR" maximalIdeal R'),
    ('t_mC', 'maximalIdeal C', 'dt2 "t_mC" maximalIdeal C'),
    ('t_mA', 'maximalIdeal A', 'dt2 "t_mA" maximalIdeal A'),
    ('t_fd5', 'Fact d_5', 'macro "t_fd5" : term => `(Fact d_5)'),
    ('t_wn', 'w n', 'dt2 "t_wn" w n'),
]

LEAD_MACROS = [
    ('f_g',  r'fun\s+g\s*=>',      'df1 "f_g" g'),
    ('f_s',  r'fun\s+s\s*=>',      'df1 "f_s" s'),
    ('f_x',  r'fun\s+x\s*=>',      'df1 "f_x" x'),
    ('f_i',  r'fun\s+i\s*=>',      'df1 "f_i" i'),
    ('f_ij', r'fun\s+i\s+j\s*=>',  'df2 "f_ij" i j'),
    ('f_v',  r'fun\s+v\s*=>',      'df1 "f_v" v'),
    ('f_vi', r'fun\s+v\s+i\s*=>',  'df2 "f_vi" v i'),
    ('f_a',  r'fun\s+a\s*=>',      'df1 "f_a" a'),
    ('f_u',  r'fun\s+_\s*=>',      'macro:lead "f_u" b:term : term => `(fun _ => $b)'),
    ('f_t',  r'fun\s+t\s*=>',      'df1 "f_t" t'),
    ('f_b',  r'fun\s+b\s*=>',      'df1 "f_b" b'),
    ('f_c',  r'fun\s+c\s*=>',      'df1 "f_c" c'),
    ('f_y',  r'fun\s+y\s*=>',      'df1 "f_y" y'),
    ('f_j',  r'fun\s+j\s*=>',      'df1 "f_j" j'),
    ('f_k',  r'fun\s+k\s*=>',      'df1 "f_k" k'),
    ('f_r',  r'fun\s+r\s*=>',      'df1 "f_r" r'),
    ('f_m',  r'fun\s+m\s*=>',      'df1 "f_m" m'),
    ('f_p',  r'fun\s+p\s*=>',      'df1 "f_p" p'),
    ('f_h',  r'fun\s+h\s*=>',      'df1 "f_h" h'),
    ('a_gij',r'∀\s+g\s+i\s+j\s*,', 'da3 "a_gij" g i j'),
    ('a_ij', r'∀\s+i\s+j\s*,',     'da2 "a_ij" i j'),
    ('a_vi', r'∀\s+v\s+i\s*,',     'da2 "a_vi" v i'),
    ('a_g',  r'∀\s+g\s*,',         'da1 "a_g" g'),
    ('a_s',  r'∀\s+s\s*,',         'da1 "a_s" s'),
    ('a_x',  r'∀\s+x\s*,',         'da1 "a_x" x'),
    ('a_i',  r'∀\s+i\s*,',         'da1 "a_i" i'),
    ('a_v',  r'∀\s+v\s*,',         'da1 "a_v" v'),
    ('a_a',  r'∀\s+a\s*,',         'da1 "a_a" a'),
    ('a_n',  r'∀\s+n\s*,',         'da1 "a_n" n'),
    ('a_t',  r'∀\s+t\s*,',         'da1 "a_t" t'),
    ('a_b',  r'∀\s+b\s*,',         'da1 "a_b" b'),
    ('a_c',  r'∀\s+c\s*,',         'da1 "a_c" c'),
    ('a_y',  r'∀\s+y\s*,',         'da1 "a_y" y'),
    ('a_j',  r'∀\s+j\s*,',         'da1 "a_j" j'),
    ('a_k',  r'∀\s+k\s*,',         'da1 "a_k" k'),
    ('a_r',  r'∀\s+r\s*,',         'da1 "a_r" r'),
    ('a_m',  r'∀\s+m\s*,',         'da1 "a_m" m'),
    ('a_p',  r'∀\s+p\s*,',         'da1 "a_p" p'),
    ('a_h',  r'∀\s+h\s*,',         'da1 "a_h" h'),
]

for al, _, defl in TERM_IDIOMS:
    if defl is not None:
        assert al not in all_ids, f"Collision on {al}"
for al, _, _ in LEAD_MACROS:
    assert al not in all_ids, f"Collision on {al}"

# Sort TERM_IDIOMS longest-first so `𝕄 n K` matches before `𝕄 n`
term_sorted = sorted(TERM_IDIOMS, key=lambda x: -len(x[1]))
term_pat = re.compile(r"(?<![\w.@'₀-₉⁰-⁹ₐ-ₜ`])(" + '|'.join(re.escape(x[1]) for x in term_sorted) + r")(?![\w.'₀-₉⁰-⁹ₐ-ₜ])")
term_map = {x[1]: x[0] for x in term_sorted}

lead_sorted = sorted(LEAD_MACROS, key=lambda x: -len(x[1]))
lead_pats = [(al, re.compile(r"(?<![\w'])" + rx), defl) for al, rx, defl in lead_sorted]

prune_pat = re.compile(r"(?<![\w'])(" + '|'.join(re.escape(k) for k in prune_map) + r")(?![\w'])") if prune_map else None

used_term = Counter()
used_lead = Counter()
tot_term_sav = 0
tot_lead_sav = 0
tot_prune_cost = 0
changed_files = []

for p in int_paths:
    code = all_files[p]
    orig_toks = tok_cnt(code)
    cur = code

    # 1. Restore pruned d_N in file
    if prune_pat:
        t0 = tok_cnt(cur)
        cur = prune_pat.sub(lambda m: prune_map[m.group(1)], cur)
        tot_prune_cost += (tok_cnt(cur) - t0)

    # 2. Apply TERM_IDIOMS safely
    masked = mask_cs(cur)
    spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
    out = []; last = 0
    for m in term_pat.finditer(masked):
        ls = cur.rfind('\n', 0, m.start()) + 1
        le = cur.find('\n', m.start())
        if le == -1: le = len(cur)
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
        # Never replace `ResidueField O` with `kO` if `kO` is already there (can't happen) or if `O` not in scope? O is always the arg!
        used_term[term_map[s]] += 1
        out.append(cur[last:m.start()]); out.append(term_map[s]); last = m.end()
    out.append(cur[last:])
    cur_t = ''.join(out)
    tot_term_sav += (tok_cnt(cur) - tok_cnt(cur_t))
    cur = cur_t

    # 3. Apply LEAD_MACROS safely
    for al, lpat, _ in lead_pats:
        masked = mask_cs(cur)
        spans = [(m.start(), m.end()) for m in TAC_SPAN_RE.finditer(masked)]
        out = []; last = 0; hit = 0
        for m in lpat.finditer(masked):
            ls = cur.rfind('\n', 0, m.start()) + 1
            le = cur.find('\n', m.start())
            if le == -1: le = len(cur)
            fl = masked[ls:le].lstrip()
            if fl.startswith(SKIP_PREF): continue
            if any(a <= m.start() < b for a, b in spans): continue
            before_line = masked[ls:m.start()]
            if not SAFE_PREV_LEAD_RE.search(before_line):
                continue
            # Also skip if immediately followed by another `fun` or `|` (pattern matching lambda `fun g => | ...`)
            after = masked[m.end():m.end()+20].lstrip()
            if not after or after.startswith(('|', ')')):
                continue
            used_lead[al] += 1
            hit += 1
            out.append(cur[last:m.start()]); out.append(al); last = m.end()
        if hit:
            out.append(cur[last:])
            cur_l = ''.join(out)
            tot_lead_sav += (tok_cnt(cur) - tok_cnt(cur_l))
            cur = cur_l

    if cur != code:
        changed_files.append((p, cur))

# Build updated Integral.lean
new_int_lines = []
pruned_lines = 0
for line in int_txt.splitlines():
    m = re.match(r'^du "(d_\d+)" ([A-Za-z0-9_.\']+)$', line)
    if m and m.group(1) in prune_map:
        pruned_lines += 1
        continue
    new_int_lines.append(line)

helper_defs = [
    '',
    'local macro "dt2 " s:str f:ident a:ident : command => do',
    '  let fn := Lean.quote f.getId; let an := Lean.quote a.getId',
    '  `(macro $s:str : term => let f := Lean.mkIdent $fn; let x := Lean.mkIdent $an; `($$(f) $$(x)))',
    'local macro "dt3 " s:str f:ident a:ident b:ident : command => do',
    '  let fn := Lean.quote f.getId; let an := Lean.quote a.getId; let bn := Lean.quote b.getId',
    '  `(macro $s:str : term => let f := Lean.mkIdent $fn; let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; `($$(f) $$(x) $$(y)))',
    'local macro "dt4 " s:str f:ident a:ident b:ident c:ident : command => do',
    '  let fn := Lean.quote f.getId; let an := Lean.quote a.getId; let bn := Lean.quote b.getId; let cn := Lean.quote c.getId',
    '  `(macro $s:str : term => let f := Lean.mkIdent $fn; let x := Lean.mkIdent $an; let y := Lean.mkIdent $bn; let z := Lean.mkIdent $cn; `($$(f) $$(x) $$(y) $$(z)))',
    'local macro "df1 " s:str v:ident : command => do',
    '  let vn := Lean.quote v.getId',
    '  `(macro:lead $s:str b:term : term => let x := Lean.mkIdent $vn; `(fun $$(x) => $$(b)))',
    'local macro "df2 " s:str u:ident v:ident : command => do',
    '  let un := Lean.quote u.getId; let vn := Lean.quote v.getId',
    '  `(macro:lead $s:str b:term : term => let x := Lean.mkIdent $un; let y := Lean.mkIdent $vn; `(fun $$(x) $$(y) => $$(b)))',
    'local macro "da1 " s:str v:ident : command => do',
    '  let vn := Lean.quote v.getId',
    '  `(macro:lead $s:str b:term : term => let x := Lean.mkIdent $vn; `(∀ $$(x), $$(b)))',
    'local macro "da2 " s:str u:ident v:ident : command => do',
    '  let un := Lean.quote u.getId; let vn := Lean.quote v.getId',
    '  `(macro:lead $s:str b:term : term => let x := Lean.mkIdent $un; let y := Lean.mkIdent $vn; `(∀ $$(x), ∀ $$(y), $$(b)))',
    'local macro "da3 " s:str u:ident v:ident w:ident : command => do',
    '  let un := Lean.quote u.getId; let vn := Lean.quote v.getId; let wn := Lean.quote w.getId',
    '  `(macro:lead $s:str b:term : term => let x := Lean.mkIdent $un; let y := Lean.mkIdent $vn; let z := Lean.mkIdent $wn; `(∀ $$(x), ∀ $$(y), ∀ $$(z), $$(b)))',
]

added_defs = []
for al, txt, defl in TERM_IDIOMS:
    if defl is not None and used_term[al] > 0:
        added_defs.append(defl)
for al, _, defl in LEAD_MACROS:
    if used_lead[al] > 0:
        added_defs.append(defl)

new_int_txt = '\n'.join(new_int_lines + helper_defs + added_defs) + '\n'
int_delta = tok_cnt(new_int_txt) - int_tok_before
net_total = (tot_term_sav + tot_lead_sav - tot_prune_cost) - int_delta

print(f"Pruned {pruned_lines} unused/net-negative `du` lines from Integral.lean (restored +{tot_prune_cost} tok in files)")
print(f"Term idioms: {sum(used_term.values())} replacements -> -{tot_term_sav:,} tok")
print(f"Lead fun/∀:  {sum(used_lead.values())} replacements -> -{tot_lead_sav:,} tok")
print(f"Integral.lean Δ: {int_delta:+,} tok (includes pruning -{pruned_lines} du defs + {len(added_defs)} new macros)")
print(f"=== TOTAL NET v13 vs v12: -{net_total:,} tokens across {len(changed_files)} files + Integral.lean ===")

if apply_mode:
    for p, nc in changed_files:
        open(os.path.join(src_dir, p), 'w', encoding='utf-8').write(nc)
    open(os.path.join(src_dir, integral_path), 'w', encoding='utf-8').write(new_int_txt)
    print("APPLIED v13 changes to ~/core32_build/src/!")
    with open('/tmp/v13_changed.txt', 'w') as fp:
        fp.write('\n'.join(p for p, _ in changed_files) + '\n')
