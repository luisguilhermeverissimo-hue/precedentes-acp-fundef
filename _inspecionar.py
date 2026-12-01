"""Uso: python _inspecionar.py saida.txt "REGEX" id1 id2 ... (ou 'todos'); --dec só parte decisória; --w=300; --n=3"""
import re
import sys

sys.path.insert(0, ".")
import classificador as K  # noqa: E402

args = sys.argv[1:]
saida, pat = args[0], args[1]
ops = [a for a in args[2:] if a.startswith("--")]
ids = [a for a in args[2:] if not a.startswith("--")]
so_dec = "--dec" in ops
w = int(next((o[4:] for o in ops if o.startswith("--w=")), 300))
nmax = int(next((o[4:] for o in ops if o.startswith("--n=")), 3))
ds = {d["id"]: d for d in K.base()}
if ids == ["todos"]:
    ids = list(ds)
with open(saida, "w", encoding="utf-8") as f:
    for i in ids:
        d = ds[i]
        t, ini = K.parte_decisoria(d)
        n = K.norm(t)
        ms = [m for m in re.finditer(pat, n) if (not so_dec or m.start() >= ini)]
        if not ms:
            continue
        f.write(f"\n== {i} {d['processo']} {d['tipo'][:4]} {d['relator']} | {d['turma']} | {d['resultado']} | ini={ini}/{len(t)} n={len(ms)}\n")
        for m in ms[:nmax]:
            f.write(f"  @{m.start()} >> " + " ".join(t[max(0, m.start() - w): m.end() + w].split()) + "\n")
