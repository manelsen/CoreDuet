import os, re, zipfile
from collections import Counter

TOKEN_RE = re.compile(r'[A-Za-z0-9_]+|[^\sA-Za-z0-9_]')
def count_tokens(s: str) -> int:
    return len(TOKEN_RE.findall(s))

v23_zip = '/tmp/duet/v28.zip'
build_src = os.path.expanduser('~/core32_build/src')
hub_key = 'proof/Development/AutomorphicArithmetic/IntegralCasts/CapelliIdentities/UnopSMul.lean'

with zipfile.ZipFile(v23_zip) as z:
    files = {k: z.read(k).decode('utf-8') for k in z.namelist() if k.endswith('.lean')}

v23_total_tok = sum(count_tokens(s) for s in files.values())
print(f"Loaded v23.zip: {len(files)} files, {v23_total_tok:,} tokens")

hub_lines = files[hub_key].splitlines()
header_lines = []
defs = []  # list of (kind, name, body, raw_line)
other_hub_lines = []

for line in hub_lines:
    m_dm = re.match(r'^\s*dm\s+"([^"]+)"\s+(.+)$', line)
    m_tac = re.match(r'^\s*macro\s+"([^"]+)"\s*:\s*tactic\s*=>\s*`\(tactic\|\s*(.+)\)\s*$', line)
    if m_dm:
        defs.append(['dm', m_dm.group(1), m_dm.group(2), line])
    elif m_tac:
        defs.append(['tac', m_tac.group(1), m_tac.group(2), line])
    elif line.strip().startswith('local macro "dm "'):
        continue  # replaced by d and t
    elif not defs:
        header_lines.append(line)
    else:
        other_hub_lines.append(line)

print(f"Parsed hub: {len(header_lines)} header lines, {len(defs)} defs, {len(other_hub_lines)} trailing lines")
if other_hub_lines:
    print("Trailing lines sample:", other_hub_lines[:5])

# Step 1: Compute external usage of every macro across the 469 other files
other_text = "\n".join(v for k, v in files.items() if k != hub_key)
ext_toks = Counter(TOKEN_RE.findall(other_text))

# Step 2: Reachability (keep only macros used externally or transitively by kept macros)
used = {name for _, name, _, _ in defs if ext_toks.get(name, 0) > 0}
changed = True
while changed:
    changed = False
    for kind, name, body, _ in defs:
        if name in used:
            for tok in TOKEN_RE.findall(body):
                if tok.startswith('kZ') and tok not in used:
                    used.add(tok)
                    changed = True

kept_defs = [d for d in defs if d[1] in used]
print(f"After dead-macro pruning: {len(kept_defs)} kept (removed {len(defs) - len(kept_defs)} dead)")

# Step 3: Check net-negative dm macros that are NOT referenced inside other kept defs
# (only revert leaf-safe dm macros so we don't break nested ordering!)
body_ref_counts = Counter()
for kind, name, body, _ in kept_defs:
    for tok in TOKEN_RE.findall(body):
        if tok.startswith('kZ'):
            body_ref_counts[tok] += 1

revert_map = {}
final_defs = []
for d in kept_defs:
    kind, name, body, _ = d
    if kind == 'dm' and body_ref_counts.get(name, 0) == 0:
        uses = ext_toks.get(name, 0)
        b_tok = count_tokens(body)
        # cost of `d name body` = 2 + b_tok
        # savings of keeping = uses * (b_tok - 1) - (2 + b_tok)
        sav = uses * (b_tok - 1) - (2 + b_tok)
        if sav <= 0:
            # Safe to revert only if body does not need extra parens or we wrap in parens if multi-token
            # Wait: if body already starts with '(' and ends with ')' (balanced) or is single token, no parens needed!
            # Otherwise skip reverting if adding parens would negate savings.
            needs_paren = (b_tok > 1) and not (body.startswith('(') and body.endswith(')'))
            eff_body = f'({body})' if needs_paren else body
            eff_btok = count_tokens(eff_body)
            eff_sav = uses * (eff_btok - 1) - (2 + b_tok)
            if eff_sav <= 0:
                revert_map[name] = eff_body
                continue
    final_defs.append(d)

print(f"Reverting {len(revert_map)} net-negative leaf dm macros back into callers")

# Apply revert_map across the 469 other files
if revert_map:
    rev_pat = re.compile(r'\b(' + '|'.join(re.escape(k) for k in sorted(revert_map, key=len, reverse=True)) + r')\b')
    for k in list(files.keys()):
        if k == hub_key:
            continue
        txt = files[k]
        if 'kZ' in txt:
            files[k] = rev_pat.sub(lambda m: revert_map[m.group(1)], txt)

# Step 4: Build new compact UnopSMul.lean using quoteless `d` and `t`!
new_hub_lines = list(header_lines)
new_hub_lines.append('local macro "qD " i:ident t:term : command => do let s := Lean.Syntax.mkStrLit i.getId.toString; `(notation $s:str => $t)')
new_hub_lines.append('local macro "qT " i:ident x:tactic : command => do let s := Lean.Syntax.mkStrLit i.getId.toString; `(macro $s:str : tactic => `(tactic| $x))')

for kind, name, body, raw in final_defs:
    if kind == 'dm':
        new_hub_lines.append(f'qD {name} {body}')
    else:
        # Verify tactic body doesn't contain top-level `;` or newlines that might confuse `x:tactic`
        # If it contains `;` (rare), keep as `t name (body)` or original; actually Lean `x:tactic` parses `<;>` and `t1; t2`? Let's be careful:
        # In Lean 4, `;` is tacticSeq, NOT single tactic! Wrap in `(...)` if `;` outside `<;>` is present!
        body_no_seq = body.replace('<;>', '')
        if ';' in body_no_seq:
            new_hub_lines.append(f'qT {name} ({body})')
        else:
            new_hub_lines.append(f'qT {name} {body}')

new_hub_lines.extend(other_hub_lines)
files[hub_key] = "\n".join(new_hub_lines) + "\n"

# Step 5: Write all 470 files to ~/core32_build/src (preserving the 12 challenge frozen files already there!)
written = 0
for zname, content in files.items():
    assert zname.startswith('proof/')
    rel = zname[len('proof/'):]
    disk_path = os.path.join(build_src, rel)
    os.makedirs(os.path.dirname(disk_path), exist_ok=True)
    old = None
    if os.path.exists(disk_path):
        with open(disk_path, 'r', encoding='utf-8') as f:
            old = f.read()
    if old != content:
        with open(disk_path, 'w', encoding='utf-8') as f:
            f.write(content)
        written += 1

new_total_tok = sum(count_tokens(s) for s in files.values())
hub_tok = count_tokens(files[hub_key])
print(f"Wrote {written} changed files to ~/core32_build/src")
print(f"New UnopSMul.lean: {len(new_hub_lines)} lines, {hub_tok:,} tokens (was 51,400)")
print(f"Total Neon-v22 tokens: {new_total_tok:,} (delta vs v23: {new_total_tok - v23_total_tok:+,})")
print(f"Delta vs v20b (777,560): {new_total_tok - 777560:+,}")
print(f"Delta vs Neon-v21 (758,828): {new_total_tok - 758828:+,}")
