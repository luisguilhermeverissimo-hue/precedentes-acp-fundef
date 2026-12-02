"""Mapeia, para cada decisão do buscador, a publicação no DJEN e o link do documento no PJe do TRF1.

Uso:
  python mapear_links.py coletar   consulta a API pública do DJEN (CNJ) para cada processo; guarda em _dados/djen/
  python mapear_links.py casar     associa cada decisão à sua publicação e grava _dados/links_djen.json
  python mapear_links.py validar   abre a página de cada link escolhido e lê se o documento é válido (sem passar do captcha)
Depois: python gerar_buscador.py

Nada aqui faz login, abre autos ou resolve captcha. A API do DJEN é pública; a página do link do PJe informa,
antes do captcha, se "a assinatura é válida para o documento" ou se "o documento não é válido ou não existe".
As etapas guardam o que já baixaram e podem ser repetidas sem refazer as consultas.
"""

import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import classificador as K  # noqa: E402

DJEN = AQUI / "_dados" / "djen"
VALIDACAO = AQUI / "_dados" / "djen_validacao.json"
SAIDA = AQUI / "_dados" / "links_djen.json"
API = "https://comunicaapi.pje.jus.br/api/v1/comunicacao"
INICIO, FIM = "2025-12-01", date.today().isoformat()
UA = {"User-Agent": "Mozilla/5.0 (buscador de precedentes)"}


def _get(url: str, tentativas: int = 5) -> tuple[bytes, dict]:
    for n in range(tentativas):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(30 * (n + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(15 * (n + 1))
    raise RuntimeError(f"falhou: {url}")


def processos() -> list[str]:
    return sorted({d["processo"] for d in K.base()})


def coletar() -> None:
    DJEN.mkdir(parents=True, exist_ok=True)
    lista = processos()
    for i, p in enumerate(lista, 1):
        num = re.sub(r"\D", "", p)
        arq = DJEN / f"{num}.json"
        if arq.exists():
            continue
        itens, pagina = [], 1
        while True:
            q = urllib.parse.urlencode({"numeroProcesso": num, "dataDisponibilizacaoInicio": INICIO,
                                        "dataDisponibilizacaoFim": FIM, "itensPorPagina": 100, "pagina": pagina})
            corpo, cab = _get(f"{API}?{q}")
            d = json.loads(corpo)
            itens += d.get("items", [])
            restante = int(cab.get("X-RateLimit-Remaining", cab.get("x-ratelimit-remaining", "5")) or 5)
            time.sleep(3.2 if restante > 2 else 30)
            if len(itens) >= int(d.get("count", 0)) or not d.get("items"):
                break
            pagina += 1
        arq.write_text(json.dumps({"processo": p, "coletado_em": datetime.now().isoformat(timespec="seconds"),
                                   "items": itens}, ensure_ascii=False), encoding="utf-8")
        print(f"{i}/{len(lista)} {p}: {len(itens)} publicações", flush=True)


def validar() -> None:
    """Verifica só os links escolhidos por `casar` e regrava links_djen.json com a situação de cada um."""
    val = json.loads(VALIDACAO.read_text(encoding="utf-8")) if VALIDACAO.exists() else {}
    escolhidos = json.loads(SAIDA.read_text(encoding="utf-8"))
    links = sorted({x["link"] for x in escolhidos.values()})
    for i, link in enumerate(links, 1):
        if link in val:
            continue
        try:
            corpo, _ = _get(link)
            t = corpo.decode("latin-1")
            if "assinatura é válida" in t or "assinatura &eacute; v&aacute;lida" in t:
                situacao = "valido"
            elif "não é válido ou não existe" in t or "n&atilde;o &eacute; v&aacute;lido" in t:
                situacao = "invalido"
            else:
                situacao = "indeterminado"
        except Exception as e:  # noqa: BLE001
            situacao = f"erro: {e}"
        val[link] = {"situacao": situacao, "verificado_em": datetime.now().isoformat(timespec="seconds")}
        VALIDACAO.write_text(json.dumps(val, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"{i}/{len(links)} {situacao}", flush=True)
        time.sleep(1.5)
    # certidões do DJEN: só as que trazem o texto da decisão; confere se abrem em PDF
    for x in escolhidos.values():
        c = x.get("certidao")
        if not (x["texto_integral"] and c) or c in val:
            continue
        try:
            corpo, _ = _get(c)
            ok = corpo[:5] == b"%PDF-"
        except Exception:  # noqa: BLE001
            ok = False
        val[c] = {"situacao": "valido" if ok else "invalido", "verificado_em": datetime.now().isoformat(timespec="seconds")}
        VALIDACAO.write_text(json.dumps(val, ensure_ascii=False, indent=0), encoding="utf-8")
        time.sleep(3.2)
    for x in escolhidos.values():
        x["situacao"] = val[x["link"]]["situacao"]
        x["certidao_ok"] = val.get(x.get("certidao"), {}).get("situacao") == "valido"
    SAIDA.write_text(json.dumps(escolhidos, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(Counter(x["situacao"] for x in escolhidos.values()))


# ---------- casamento decisão x publicação ----------

def _n(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


def _data(s: str):
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", s or "")
    return date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None


def _assinatura(texto: str, passo: int = 1) -> set[str]:
    """Sequências de 6 palavras do texto, para medir se a publicação reproduz a decisão.
    A decisão é amostrada (passo 3); a publicação entra inteira (passo 1), para as sequências se alinharem."""
    p = [w for w in _n(texto).split() if len(w) > 2]
    return {" ".join(p[i:i + 6]) for i in range(0, max(0, len(p) - 5), passo)}


def casar() -> None:
    val = json.loads(VALIDACAO.read_text(encoding="utf-8")) if VALIDACAO.exists() else {}
    decisoes = K.base()
    saida = {}
    for d in decisoes:
        arq = DJEN / f"{re.sub(r'[^0-9]', '', d['processo'])}.json"
        if not arq.exists():
            continue
        itens = [it for it in json.loads(arq.read_text(encoding="utf-8"))["items"]
                 if "pauta" not in (it.get("tipoDocumento") or "").lower() and "pje2g" in (it.get("link") or "")]
        dd = _data(d["data"])
        ref = _assinatura(d["ementa"] if d["tipo"].startswith("Ac") else d["decisao"], 3)
        melhores = []
        for it in itens:
            dp = datetime.strptime(it["data_disponibilizacao"], "%Y-%m-%d").date()
            if dd and not (dd - timedelta(days=5) <= dp <= dd + timedelta(days=120)):
                continue
            pub = _assinatura(it.get("texto", ""))
            comum = len(ref & pub) / len(ref) if ref else 0
            classe_ok = _n(it.get("nomeClasse", "")).split()[:2] == _n(d["classe"]).split()[:2]
            perto = (dp - dd).days if dd else 999
            # texto parcial em outra classe é, em geral, decisão posterior que transcreve esta (ex.: agravo interno)
            bom = comum >= 0.3 and (classe_ok or comum >= 0.6)
            melhores.append((bom, comum, classe_ok, -abs(perto), it))
        if not melhores:
            continue
        melhores.sort(key=lambda x: (x[0], x[2], x[1], x[3]), reverse=True)
        bom, comum, classe_ok, _, it = melhores[0]
        texto_n = _n(it.get("texto", ""))
        if bom:
            confianca = "texto"        # a publicação reproduz a ementa ou a decisão
        elif classe_ok and ("INTEIRO TEOR" in texto_n or "DECISAO" in texto_n or "ACORDAO" in texto_n):
            confianca = "data"         # aviso do ato, sem o texto, na classe e no prazo esperados
        else:
            continue
        saida[d["id"]] = {
            "link": it["link"],
            "situacao": val.get(it["link"], {}).get("situacao", "não verificado"),
            "certidao": f"{API}/{it['hash']}/certidao" if it.get("hash") else "",
            "certidao_ok": val.get(f"{API}/{it.get('hash')}/certidao", {}).get("situacao") == "valido",
            "disponibilizacao": it["datadisponibilizacao"],
            "tipo": it.get("tipoDocumento", ""),
            "classe": it.get("nomeClasse", ""),
            "texto_integral": bom,
            "confianca": confianca,
            "semelhanca": round(comum, 2),
        }
    SAIDA.write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(f"{len(saida)} de {len(decisoes)} decisões com publicação no DJEN")
    print(Counter(v["confianca"] for v in saida.values()))
    print(Counter(v["situacao"] for v in saida.values()))


if __name__ == "__main__":
    {"coletar": coletar, "validar": validar, "casar": casar}[sys.argv[1]]()
