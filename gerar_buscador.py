"""Gera o buscador de precedentes (precedentes-fundef-trf1.html) e a planilha de auditoria (classificacao.csv).

Uso: python gerar_buscador.py
Lê _dados/ (base do acervo do CJF e PDFs fornecidos pelo escritório) e revisao_manual.json.
Para corrigir uma classificação, edite revisao_manual.json e rode de novo.
Fonte, CSS e logo (pasta mm/) são embutidos no HTML, que funciona sem internet.
"""

import base64
import csv
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import classificador as K  # noqa: E402

TIPOS = {".ttf": "font/ttf", ".svg": "image/svg+xml", ".png": "image/png"}


def _data_uri(arq: Path) -> str:
    return f"data:{TIPOS.get(arq.suffix.lower(), 'application/octet-stream')};base64," + base64.b64encode(arq.read_bytes()).decode()


def _embutir_urls(css: str, base: Path) -> str:
    def troca(m):
        ref = m.group(2)
        arq = (base / ref).resolve()
        return f"url('{_data_uri(arq)}')" if not ref.startswith(("data:", "http")) and arq.exists() else m.group(0)
    return re.sub(r"url\((['\"]?)([^'\")]+)\1\)", troca, css)


def build_inline(modelo: Path) -> str:
    """Troca a folha de estilo e as imagens de caminho relativo pelo conteúdo embutido."""
    base = modelo.parent
    html = modelo.read_text(encoding="utf-8")

    def estilo(m):
        arq = (base / m.group(1)).resolve()
        return "<style>\n" + _embutir_urls(arq.read_text(encoding="utf-8"), arq.parent) + "\n</style>"
    html = re.sub(r'<link rel="stylesheet" href="([^"]+)">', estilo, html)

    def imagem(m):
        arq = (base / m.group(1)).resolve()
        return f'<img src="{_data_uri(arq)}"' if arq.exists() else m.group(0)
    return re.sub(r'<img src="([^"]+)"', imagem, html)

LIMITES = (
    "<strong>Fonte e limites.</strong> Acervo de jurisprudência do CJF (TRF1), coletado em 27/11/2026: ementa e decisão; "
    "o acervo não traz o voto dos acórdãos. Duas decisões vêm de PDFs do PJe fornecidos pelo escritório e estão marcadas. "
    "A data é a do acervo e pode diferir da data da sessão. Monocráticas sem órgão no acervo têm a turma deduzida pelo relator. "
    "Classificação nas pastas feita por regras de texto, com leitura integral das pastas menores e conferência por amostra das maiores; "
    "o trecho que justifica cada classificação está na planilha classificacao.csv. Confira o inteiro teor antes de citar."
)


def ordem(data: str) -> str:
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", data or "")
    return f"{m.group(3)}{m.group(2)}{m.group(1)}" if m else "00000000"


def registro(d: dict) -> dict:
    classe_nome, sigla = K.classe_curta(d["classe"])
    return {
        "id": d["id"], "p": d["processo"], "cl": d["classe"], "cln": classe_nome, "sig": sigla,
        "tipo": "Acórdão" if d["tipo"].startswith("Ac") else "Monocrática",
        "rel": d["relator"], "t": d["turma"], "inf": d["turma_inferida"],
        "d": d["data"], "o": ordem(d["data"]), "res": d["resultado"], "rt": d.get("resultado_texto", ""),
        "em": d["ementa"], "de": d["decisao"], "vo": d.get("voto", ""),
        "f": d["fonte"], "dn": d.get("data_nota", ""), "or": d.get("origem", ""), "pdf": d["id"].startswith("PDF:"),
        "pa": {k: 1 for k in d["pastas"]},
        "ax": d["aux"],
    }


def main() -> None:
    decisoes = K.base()
    K.classificar(decisoes)

    # planilha de auditoria: uma linha por decisão e pasta (e uma linha para as decisões sem pasta)
    with open(AQUI / "classificacao.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "processo", "classe", "tipo", "turma", "relator", "data", "pasta", "criterio", "nota", "trecho"])
        nomes = dict(K.PASTAS)
        for d in sorted(decisoes, key=lambda x: ordem(x["data"]), reverse=True):
            base = [d["id"], d["processo"], d["classe"], d["tipo"], d["turma"], d["relator"], d["data"]]
            if not d["pastas"]:
                w.writerow(base + ["(sem pasta)", "", "", ""])
            for k, _ in K.PASTAS:
                if k in d["pastas"]:
                    p = d["pastas"][k]
                    w.writerow(base + [nomes[k], p["criterio"], p["nota"], p["trecho"]])

    pacote = {
        "pastas": K.PASTAS, "auxiliares": K.AUXILIARES, "limites": LIMITES,
        "decisoes": [registro(d) for d in decisoes],
    }
    dados = json.dumps(pacote, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = build_inline(AQUI / "modelo.html")
    if "__DADOS__" not in html:
        raise SystemExit("modelo.html sem o marcador __DADOS__")
    html = html.replace("__DADOS__", dados)
    destino = AQUI / "precedentes-fundef-trf1.html"
    destino.write_text(html, encoding="utf-8")

    contagem = {k: sum(k in d["pastas"] for d in decisoes) for k, _ in K.PASTAS}
    print(f"{len(decisoes)} decisões; {destino.name}: {destino.stat().st_size / 1e6:.2f} MB")
    for k, nome in K.PASTAS:
        print(f"  {contagem[k]:4}  {nome}")
    print(f"  {sum(not d['pastas'] for d in decisoes):4}  (sem pasta)")


if __name__ == "__main__":
    main()
