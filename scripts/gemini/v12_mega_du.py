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

# Dotted chain pattern (at least 1 dot, valid Lean identifier segments, not preceded/followed by . @ ')
DOTTED_RE = re.compile(r"(?<![\w.@'₀-₉⁰-⁹ₐ-ₜ`])([A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)+)(?![\w.'₀-₉⁰-⁹ₐ-ₜ])")

def is_safe_match(code, masked, m):
    ls = code.rfind('\n', 0, m.start()) + 1
    le = code.find('\n', m.start())
    if le == -1: le = len(code)
    fl = masked[ls:le].lstrip()
    if fl.startswith(SKIP_PREF): return False
    # Skip if inside a match arm line containing '=>' before or after on same line with '|'
    if '=>' in fl and ('|' in fl or 'match ' in fl or 'rcases ' in fl or 'rintro ' in fl):
        return False
    # Skip if preceded by 'unfold ', 'dsimp ', 'delta ', 'simp_rw ' or 'open '
    before_line = masked[ls:m.start()]
    if fl.startswith(DECL_PREF):
        # Only allow after first binder/colon so we never touch the declaration name
        if not any(ch in before_line for ch in '({[:'):
            return False
    if re.search(r'\b(unfold|delta|open|namespace|end|structure|class|inductive|cases|rcases|rintro|induction)\b', before_line):
        return False
    # Skip if followed by named argument `(foo :=` or `:=` (field assignment in structure literal `{ a.b := ... }`)
    after = masked[m.end():m.end()+60].lstrip()
    if after.startswith(':=') or re.match(r'^\([^\s:=()]+\s*:=', after):
        return False
    # Skip if preceded by `←`? No, we tested `← u_add` works! Wait: what about `←` without space `←Foo.bar`?
    # Check character right before m.start()
    if m.start() > 0 and masked[m.start()-1] in '.@`«\\':
        return False
    # Skip if inside `{ ... := ... }` structure update before `with`? Handled by `:=` check.
    # Skip if string has `Lean.` (meta) or `Nat.succ`? No, those are fine, just skip `Or.inl`/`Or.inr` in case of pattern match
    s = m.group(1)
    if s in ('Or.inl', 'Or.inr', 'Prod.mk', 'Sigma.mk', 'Subtype.mk', 'Option.some', 'Option.none', 'List.cons', 'List.nil', 'Sum.inl', 'Sum.inr'):
        return False
    return True

apply_mode = ('--apply' in sys.argv)
build_dir = os.path.expanduser('~/core32_build')
src_dir = os.path.join(build_dir, 'src')
v10_dir = os.path.expanduser('~/core32_v10/proof')

# Load all 482 files from src_dir (which already has our verified Pass 1+2 inlining!)
all_482 = {}
for root, _, files in os.walk(src_dir):
    for f in files:
        if f.endswith('.lean'):
            rel = os.path.relpath(os.path.join(root, f), src_dir)
            all_482[rel] = open(os.path.join(root, f), encoding='utf-8').read()

v10_set = set()
for root, _, files in os.walk(v10_dir):
    for f in files:
        if f.endswith('.lean'):
            v10_set.add(os.path.relpath(os.path.join(root, f), v10_dir))

all_mods = {p[:-5].replace('/', '.'): p for p in all_482}
imp_map = {m: re.findall(r'^\s*import\s+([A-Za-z0-9_.]+)', all_482[p], re.M) for m, p in all_mods.items()}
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

# 1. Compress existing p_0..p_65 in Integral.lean using `du`
int_txt = all_482[integral_path]
int_tok_before = tok_cnt(int_txt)

p_pat = re.compile(
    r'^syntax "(p_\d+)" : term\n'
    r"macro_rules \| `\(\1\) => let v := Lean\.mkIdent `([A-Za-z_][A-Za-z0-9_']*); `\(\(\$v\)\.([A-Za-z0-9_.']+)\)$",
    re.M
)
p_matches = list(p_pat.finditer(int_txt))
new_int_txt = p_pat.sub(lambda m: f'du "{m.group(1)}" {m.group(2)}.{m.group(3)}', int_txt)
du_def = (
    '\nlocal macro "du " s:str n:ident : command => do\n'
    '  let vn := Lean.quote n.getId\n'
    '  `(macro $s:str : term => pure (Lean.mkIdent $vn))\n'
)
# Insert du_def right before the first `du "p_`
first_du = new_int_txt.find('du "p_')
assert first_du != -1, "Could not find p_0..p_65 macros in Integral.lean"
new_int_txt = new_int_txt[:first_du] + du_def + new_int_txt[first_du:]
int_compress_save = int_tok_before - tok_cnt(new_int_txt)
print(f"Compressed {len(p_matches)} existing p_N macros in Integral.lean -> -{int_compress_save:,} tokens")

# 2. Count safe dotted chains across int_paths
cnt = Counter()
for p in int_paths:
    code = all_482[p]
    masked = mask_cs(code)
    for m in DOTTED_RE.finditer(masked):
        if is_safe_match(code, masked, m):
            cnt[m.group(1)] += 1

# Collect all existing identifiers across all 482 files to avoid collisions
all_ids = set()
for c in all_482.values():
    all_ids.update(re.findall(r"[A-Za-z_][A-Za-z0-9_']*", c))

# Select profitable dotted chains (net savings >= 8 tokens)
# Cost of `du "d_N" X.Y` = 2 + (2*dots + 1) = 3 + 2*dots tokens
# Savings per occurrence = 2*dots tokens
selected = []
for s, c in cnt.items():
    dots = s.count('.')
    cost = 3 + 2 * dots
    gross = 2 * dots * c
    net = gross - cost
    if net >= 3:
        selected.append((net, c, dots, s))
selected.sort(reverse=True)

print(f"Selected {len(selected)} new `du` macros (net >= 8): est gross -{sum(2*d*c for _,c,d,_ in selected):,}, cost +{sum(3+2*d for _,_,d,_ in selected):,}, NET -{sum(x[0] for x in selected):,} tokens")
for net, c, d, s in selected[:25]:
    print(f"  net -{net:4d} (c={c:3d}, dots={d}) | {s}")

if apply_mode:
    # Assign fresh aliases d_0, d_1, ...
    alias_map = {}
    du_lines = []
    idx = 0
    for net, c, d, s in selected:
        while f"d_{idx}" in all_ids:
            idx += 1
        al = f"d_{idx}"
        idx += 1
        alias_map[s] = al
        du_lines.append(f'du "{al}" {s}')

    # Apply replacements to int_paths (longest first)
    keys_sorted = sorted(alias_map.keys(), key=lambda x: -len(x))
    big_pat = re.compile(r"(?<![\w.@'₀-₉⁰-⁹ₐ-ₜ`])(" + '|'.join(re.escape(k) for k in keys_sorted) + r")(?![\w.'₀-₉⁰-⁹ₐ-ₜ])")

    used = Counter()
    tot_file_save = 0
    changed_files = []
    for p in int_paths:
        code = all_482[p]
        masked = mask_cs(code)
        matches = [m for m in big_pat.finditer(masked) if is_safe_match(code, masked, m)]
        if not matches: continue
        out = []; last = 0
        for m in matches:
            s = m.group(1)
            used[s] += 1
            out.append(code[last:m.start()])
            out.append(alias_map[s])
            last = m.end()
        out.append(code[last:])
        nc = ''.join(out)
        sv = tok_cnt(code) - tok_cnt(nc)
        if sv > 0:
            open(os.path.join(src_dir, p), 'w', encoding='utf-8').write(nc)
            tot_file_save += sv
            changed_files.append(p)

    # Append only actually-used du lines to Integral.lean
    final_du_lines = [f'du "{alias_map[s]}" {s}' for _, _, _, s in selected if used[s] > 0]
    new_int_txt = new_int_txt.rstrip() + '\n' + '\n'.join(final_du_lines) + '\n'
    open(os.path.join(src_dir, integral_path), 'w', encoding='utf-8').write(new_int_txt)
    final_int_delta = tok_cnt(new_int_txt) - int_tok_before
    print(f"\nAPPLIED to {len(changed_files)} files + Integral.lean!")
    print(f"  File savings:     -{tot_file_save:,} tokens")
    print(f"  Integral.lean Δ:  {final_int_delta:+,} tokens (includes -{int_compress_save:,} from p_N compression)")
    print(f"  TOTAL NET SAVING: -{tot_file_save - final_int_delta:,} tokens")
    with open('/tmp/v12_du_changed.txt', 'w') as fp:
        fp.write('\n'.join(changed_files) + '\n')
