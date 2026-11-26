import os, re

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

src_dir = os.path.expanduser('~/core32_build/src')
v10_dir = os.path.expanduser('~/core32_v10/proof')
v10_set = set()
for root, _, files in os.walk(v10_dir):
    for f in files:
        if f.endswith('.lean'):
            v10_set.add(os.path.relpath(os.path.join(root, f), v10_dir))

int_path = os.path.join(src_dir, 'Development/AutomorphicArithmetic/AutomorphicVarieties/FrobeniusSmoothVectors/Integral.lean')
int_txt = open(int_path).read()

atomic_macros = set(re.findall(r'^(?:du|dt[234]|dm[234]|dar|daa)\s+"([^"]+)"', int_txt, re.M))
atomic_macros.update(re.findall(r'^macro\s+"([^"]+)"\s*:\s*term\s*=>', int_txt, re.M))
atomic_macros.update(re.findall(r'^(?:notation|dn)\s+"([^"]+)"', int_txt, re.M))
atomic_macros.update({'kO', 'b_s', 'b_d', 'b_o'})
atomic_macros = {m for m in atomic_macros if re.match(r"^[A-Za-z_𝕄𝔾][A-Za-z0-9_'₀-₉]*$", m)}

cd_paths = sorted(p for p in v10_set if (
    p.startswith('Development/AutomorphicArithmetic/AutomorphicVarieties/CurveDVRSpecialization/') or
    p.startswith('Development/AutomorphicArithmetic/AutomorphicVarieties/FrobeniusSmoothVectors/')
) and 'SecondThirdPrimeConditionTransferAlt' not in p and not p.endswith('Integral.lean'))

pat = re.compile(r'\((' + '|'.join(re.escape(m) for m in sorted(atomic_macros, key=lambda x: -len(x))) + r')\)(?!\.)')
WORD_CH = re.compile(r"[A-Za-z0-9_'₀-₉]")

tot_sav = 0
changed = 0
for p in cd_paths:
    full = os.path.join(src_dir, p)
    code = open(full, encoding='utf-8').read()
    masked = mask_cs(code)
    matches = list(pat.finditer(masked))
    if not matches: continue
    out = []; last = 0; hit = 0
    for m in matches:
        ls = code.rfind('\n', 0, m.start()) + 1
        le = code.find('\n', m.start())
        if le == -1: le = len(code)
        fl = masked[ls:le].lstrip()
        if fl.startswith(('notation ', 'macro ', 'syntax ', 'local ', 'scoped ')): continue
        inner = m.group(1)
        prev_ch = code[m.start()-1] if m.start() > 0 else ' '
        next_ch = code[m.end()] if m.end() < len(code) else ' '
        if prev_ch in '.@`': continue
        rep = (' ' if WORD_CH.match(prev_ch) else '') + inner + (' ' if WORD_CH.match(next_ch) else '')
        out.append(code[last:m.start()]); out.append(rep); last = m.end(); hit += 1
    if hit:
        out.append(code[last:])
        nc = ''.join(out)
        sv = tok_cnt(code) - tok_cnt(nc)
        if sv > 0:
            open(full, 'w', encoding='utf-8').write(nc)
            tot_sav += sv
            changed += 1

print(f"Stripped redundant `(macro)` parens across {changed} files -> NET -{tot_sav:,} tokens (0 Integral.lean rebuild!)")
