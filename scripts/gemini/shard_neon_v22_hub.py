import os, re, math

build_src = os.path.expanduser('~/core32_build/src')
cap_dir = os.path.join(build_src, 'Development/AutomorphicArithmetic/IntegralCasts/CapelliIdentities')
hub_path = os.path.join(cap_dir, 'UnopSMul.lean')

with open(hub_path, 'r', encoding='utf-8') as f:
    lines = [l.rstrip('\n') for l in f]

header = []
defs = []
for l in lines:
    if l.startswith('qD ') or l.startswith('qT '):
        defs.append(l)
    elif l.strip():
        header.append(l)

print(f"Header lines ({len(header)}):", header)
print(f"Total defs: {len(defs)}")

# Split into 6 sequential shards H1..H6 (~622 defs each)
N_SHARDS = 6
chunk_size = math.ceil(len(defs) / N_SHARDS)
mod_prefix = 'Development.AutomorphicArithmetic.IntegralCasts.CapelliIdentities'

for idx in range(N_SHARDS):
    shard_num = idx + 1
    chunk = defs[idx * chunk_size : (idx + 1) * chunk_size]
    shard_lines = []
    if idx == 0:
        shard_lines.append('import Mathlib')
    else:
        shard_lines.append(f'import {mod_prefix}.H{idx}')
    for h in header:
        if h.startswith('import '):
            continue
        shard_lines.append(h)
    shard_lines.extend(chunk)
    shard_path = os.path.join(cap_dir, f'H{shard_num}.lean')
    with open(shard_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(shard_lines) + '\n')
    print(f"Wrote H{shard_num}.lean ({len(chunk)} defs)")

# UnopSMul.lean just re-exports H6!
with open(hub_path, 'w', encoding='utf-8') as f:
    f.write(f'import {mod_prefix}.H{N_SHARDS}\n')
print("Updated UnopSMul.lean -> import H6")
