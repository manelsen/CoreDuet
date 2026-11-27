import os, re, zipfile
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

src_dir = os.path.expanduser('~/core32_build/src')
z20b = zipfile.ZipFile('/tmp/duet/v20b.zip')
z21 = zipfile.ZipFile('/tmp/duet/v21.zip')

v20b_data = {n[6:]: z20b.read(n).decode('utf-8') for n in z20b.namelist() if n.endswith('.lean')}
v21_data  = {n[6:]: z21.read(n).decode('utf-8') for n in z21.namelist() if n.endswith('.lean')}

# Build import graph on v20b to find all editable files in CurveDVRSpecialization/ + FrobeniusSmoothVectors/ that transitively import Integral.lean
all_mods = {p[:-5].replace('/', '.'): p for p in v20b_data}
imp_map = {m: re.findall(r'^\s*import\s+([A-Za-z0-9_.]+)', v20b_data[p], re.M) for m, p in all_mods.items()}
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

cd_paths = sorted(p for p in v20b_data if (
    p.startswith('Development/AutomorphicArithmetic/AutomorphicVarieties/CurveDVRSpecialization/') or
    p.startswith('Development/AutomorphicArithmetic/AutomorphicVarieties/FrobeniusSmoothVectors/')
) and 'SecondThirdPrimeConditionTransferAlt' not in p)
int_paths = [p for p in cd_paths if p != integral_path and imports_integral(p[:-5].replace('/', '.'))]

# Parse Tk.lean definitions
tk_txt = v21_data['Development/AutomorphicArithmetic/AutomorphicVarieties/Tk.lean']
tk_lines = tk_txt.splitlines()
tk_header = []
tk_defs = {}  # alias -> (line, body_toks)
for l in tk_lines:
    m_dm = re.match(r'^dm\s+"([^"]+)"\s+(.+)$', l)
    m_mac = re.match(r'^macro\s+"([^"]+)"\s*:\s*tactic\s*=>\s*`\(tactic\|\s*(.+)\)$', l)
    if m_dm:
        tk_defs[m_dm.group(1)] = (l, m_dm.group(2).strip(), 'dm')
    elif m_mac:
        tk_defs[m_mac.group(1)] = (l, m_mac.group(2).strip(), 'tac')
    elif l.startswith(('set_option', 'open ', 'local macro')):
        tk_header.append(l)

print(f"Parsed {len(tk_defs)} macro definitions from Tk.lean")

# Check usage of Tk macros inside ONLY int_paths (181 files)
tk_pat = re.compile(r"(?<![\w'])(" + '|'.join(re.escape(k) for k in sorted(tk_defs, key=lambda x: -len(x))) + r")(?![\w'])")
tk_usage = Counter()
for p in int_paths:
    c21 = v21_data[p]
    for m in tk_pat.finditer(c21):
        tk_usage[m.group(1)] += 1

# Keep ONLY macros that are used in int_paths AND net-positive!
# If a macro is used in int_paths but NOT net-positive (cost >= savings), expand it back to its body in int_paths!
keep_macros = set()
revert_macros = {}
for al, (line, body, kind) in tk_defs.items():
    c = tk_usage[al]
    if c == 0: continue
    cost = tok_cnt(line)
    # Approximate savings per use: tok_cnt(body) - 1
    sav = (tok_cnt(body) - 1) * c
    if sav > cost:
        keep_macros.add(al)
    else:
        revert_macros[al] = body

print(f"Used in 181 int_paths: {len(keep_macros) + len(revert_macros)} | Keeping {len(keep_macros)} net-positive, reverting {len(revert_macros)} net-negative")

rev_pat = re.compile(r"(?<![\w'])(" + '|'.join(re.escape(k) for k in sorted(revert_macros, key=lambda x: -len(x))) + r")(?![\w'])") if revert_macros else None

# Write rebased v20b files first (all 470), then overwrite int_paths with cleaned v21 + update Integral.lean!
for p, code in v20b_data.items():
    open(os.path.join(src_dir, p), 'w', encoding='utf-8').write(code)

tot_file_sav = 0
updated_cnt = 0
for p in int_paths:
    c20 = v20b_data[p]
    c21 = v21_data[p]
    # Remove `import Development.AutomorphicArithmetic.AutomorphicVarieties.Tk`
    c21 = re.sub(r'^import Development\.AutomorphicArithmetic\.AutomorphicVarieties\.Tk\n', '', c21, flags=re.M)
    # Revert any net-negative macros back to original text
    if rev_pat:
        c21 = rev_pat.sub(lambda m: revert_macros[m.group(1)], c21)
    sv = tok_cnt(c20) - tok_cnt(c21)
    if sv > 0:
        open(os.path.join(src_dir, p), 'w', encoding='utf-8').write(c21)
        tot_file_sav += sv
        updated_cnt += 1

# Append Tk header + kept macros to Integral.lean
int_c20 = v20b_data[integral_path]
int_tok_before = tok_cnt(int_c20)
kept_lines = [l for l in tk_lines if any(l.startswith(f'dm "{al}" ') or l.startswith(f'macro "{al}" ') for al in keep_macros)]
# Wait: faster O(N) filter!
kept_lines = []
for l in tk_lines:
    m = re.match(r'^(?:dm|macro)\s+"([^"]+)"', l)
    if m and m.group(1) in keep_macros:
        kept_lines.append(l)

add_block = [
    '',
    'set_option hygiene false',
    'open Polynomial Matrix TensorProduct BigOperators in',
    'section NeonTk',
    'open Polynomial Matrix TensorProduct BigOperators',
    'local macro "dm " s:str t:term : command => `(notation $s:str => $t)',
] + kept_lines + ['end NeonTk']
# Simpler without nested `open ... in section`: just put `set_option hygiene false`, `open ...`, `local macro "dm"`, kept_lines at end of Integral.lean!
add_block = [
    '',
    'set_option hygiene false',
    'open Polynomial Matrix TensorProduct BigOperators',
    'local macro "dm " s:str t:term : command => `(notation $s:str => $t)',
] + kept_lines

new_int = int_c20.rstrip() + '\n' + '\n'.join(add_block) + '\n'
open(os.path.join(src_dir, integral_path), 'w', encoding='utf-8').write(new_int)
int_delta = tok_cnt(new_int) - int_tok_before
net_sav = tot_file_sav - int_delta

print(f"\nUpdated {updated_cnt} int_paths + Integral.lean!")
print(f"  File savings vs v20b:  -{tot_file_sav:,} tokens")
print(f"  Integral.lean Δ:       +{int_delta:,} tokens ({len(kept_lines)} macros added)")
print(f"  === NET Neon-v21 vs v20b (51.6380): -{net_sav:,} tokens ===")
print(f"  New total tokens:      ~{725772 - net_sav:,}")
print(f"  Projected score:       ~{51.6380 + (net_sav/1000.0)*0.01895:.4f} (beats #4 51.8741!!)")
