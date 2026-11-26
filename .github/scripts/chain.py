"""Fila de sondas: lê a tentativa mais recente; se rejeitada (score 0), envia a próxima da fila.
Se aceita (score > 0), esvazia a fila. Saída: 'submit vNN' ou nada."""
import json, os, re, glob, urllib.request
def ver(p): return int(re.search(r'v(\d+)', os.path.basename(p)).group(1))
atts = sorted(glob.glob('results/v*.attempt'), key=ver)
if not atts: raise SystemExit
cur = atts[-1]; v = os.path.basename(cur)[:-8]; aid = open(cur).read().strip()
fin = f'results/{v}.final.json'
if not os.path.exists(fin):
    d = json.load(urllib.request.urlopen(f'https://play.bohrium.com/api/attempts/{aid}', timeout=60))
    st = str(d.get('status')); state = str((d.get('scoringState') or {}).get('state') or '')
    print(f'{v} #{aid} status={st} state={state} score={d.get("score")}', flush=True)
    if not (state == 'final' or st in ('scored', 'failed', 'evaluation_error', 'rejected')):
        open('/tmp/watch', 'w').write(v)
        raise SystemExit
    json.dump(d, open(fin, 'w'), indent=1)
d = json.load(open(fin))
q = [l.strip() for l in open('submissions/queue.txt') if l.strip()]
score = float(d.get('score') or 0)
if score > 0:
    open('submissions/queue.txt', 'w').write('')
    print(f'{v} aceita com score {score}; fila encerrada')
elif q:
    nxt = q.pop(0); open('submissions/queue.txt', 'w').write(''.join(x + '\n' for x in q))
    open('/tmp/next', 'w').write(nxt)
    print(f'{v} rejeitada; próxima: {nxt}')
