"""Base consolidada e classificação nas 14 pastas do escritório (precedentes da ACP FUNDEF no TRF1).

Lido por gerar_buscador.py. As regras são expressões sobre o texto normalizado (sem acentos, maiúsculas);
revisao_manual.json acrescenta ou retira decisões de cada pasta e guarda notas de leitura.
"""

import json
import re
import unicodedata
from pathlib import Path

AQUI = Path(__file__).parent
DADOS = AQUI / "_dados"

PASTAS = [
    ("ajuste", "Ajuste de contas"),
    ("art104", "Art. 104 CDC"),
    ("coisa_julgada", "Coisa julgada"),
    ("renuncia", "Desnecessidade de homologação do pedido de renúncia"),
    ("destaque", "Destaque"),
    ("extrapolacao", "Extrapolação dos limites do recurso"),
    ("ilegitimidade", "Ilegitimidade"),
    ("incontroverso", "Incontroverso"),
    ("sindicato", "Intervenção de sindicato"),
    ("nt07", "Nota Técnica n. 07.2018"),
    ("prescricao", "Prescrição - suspensão pela resc. - 31.10"),
    ("regularizacao", "Regularização processual"),
    ("equidade", "Sucumbência por equidade"),
    ("supressao", "Supressão de instância"),
]

AUXILIARES = [
    ("competencia_df", "Foro do DF"),
    ("litispendencia", "Litispendência"),
    ("causa_madura", "Causa madura"),
    ("excesso", "Excesso de execução"),
]

# ------------------------------------------------------------------ regras
# Cada pasta: expressões que indicam que a decisão trata do ponto. Procuradas primeiro na parte
# decisória (ementa a partir da "questão em discussão"; nas monocráticas, depois de "Decido").
R = {
    "ajuste": [
        r"ULTIMO AJUSTE", r"(APOS|A PARTIR D[OA]) (O |DO )?AJUSTE ANUAL", r"AJUSTE ANUAL (DO FUNDEF|DAS CONTAS|DO FUNDO)",
        r"ENCONTRO DE CONTAS", r"VALORES NEGATIVOS", r"COMPETENCIAS (FINANCEIRAS )?DISTINTAS",
        r"EXERCICIOS (FINANCEIROS )?DISTINTOS", r"REPASSES? (\w+ )?A MAIOR", r"PAGOS? A MAIOR",
        r"TEMA (N\.? ?)?1\.?326",
    ],
    "art104": [
        r"ART(IGO)?\.? ?104,? DO (CDC|CODIGO DE DEFESA)", r"ART\. 104 DA LEI (N\.? ?)?8\.?078",
        r"CIENCIA INEQUIVOCA", r"SUSPENSAO DA ACAO INDIVIDUAL", r"REQUER\w* A SUSPENSAO .{0,40}INDIVIDUAL",
        r"OPCAO PELA ACAO INDIVIDUAL", r"RENUNCI\w+ .{0,40}EFEITOS DA (COISA JULGADA|ACAO) COLETIVA",
    ],
    "coisa_julgada": [
        r"(OFENSA|VIOLACAO|AFRONTA) A COISA JULGADA", r"LIMITES (OBJETIVOS )?DA COISA JULGADA",
        r"LIMITES (OBJETIVOS )?DO TITULO", r"FIDELIDADE AO TITULO", r"(PARAMETROS|CRITERIOS) (FIXADOS |DEFINIDOS )?NO TITULO",
        r"COISA JULGADA (MATERIAL )?(FORMADA )?(NA|EM) ACAO (INDIVIDUAL|ANTERIOR|ORDINARIA)",
        r"ACAO (INDIVIDUAL|ORDINARIA) (ANTERIOR|PROPOSTA|AJUIZADA).{0,160}COISA JULGADA",
        r"COISA JULGADA.{0,160}ACAO (INDIVIDUAL|ORDINARIA)", r"BIS IN IDEM", r"DUPLICIDADE DE (PAGAMENTO|EXECUC|COBRANC|RECEBIMENTO)",
        r"SOBREPOSICAO", r"PAGAMENTO EM DUPLICIDADE", r"RELATIVIZACAO DA COISA JULGADA", r"COISA JULGADA INCONSTITUCIONAL",
        r"ART\. ?525,? .{0,6}1[25]", r"ART\. ?535,? .{0,6}[58]",
    ],
    "renuncia": [
        r"HOMOLOGA\w+ D[AO] (PEDIDO DE )?(RENUNCIA|DESISTENCIA)", r"RENUNCIA.{0,220}HOMOLOGA", r"HOMOLOGA.{0,220}RENUNCIA",
        r"DESISTENCIA.{0,200}HOMOLOGA", r"HOMOLOGA.{0,200}DESISTENCIA",
    ],
    "destaque": [
        r"HONORARIOS (ADVOCATICIOS )?CONTRATUAIS", r"DESTAQUE D\w+ HONORARIOS", r"22-A", r"ADPF (N\.? ?)?528",
        r"TEMA (N\.? ?)?1\.?256", r"RESERVA DE HONORARIOS",
    ],
    "extrapolacao": [
        r"MATERIA NAO DEVOLVIDA", r"NAO (FOI |FORA )?DEVOLVIDA", r"ULTRAPASS\w+ (OS )?LIMITES DA (CONTROVERSIA|MATERIA) DEVOLVIDA",
        r"INOVACAO RECURSAL", r"AUSENCIA DE IMPUGNACAO ESPECIFICA", r"DIALETICIDADE", r"TANTUM DEVOLUTUM",
        r"REFORMATIO IN PEJUS", r"(EXTRA|ULTRA) PETITA", r"NAO CONHE\w+ .{0,60}(NA PARTE|PARCIALMENTE|DO CAPITULO)",
        r"CONHE\w+ PARCIALMENTE", r"LIMITES DO (RECURSO|PEDIDO RECURSAL|EFEITO DEVOLUTIVO)", r"EFEITO DEVOLUTIVO",
    ],
    "ilegitimidade": [
        r"(I?LEGITIMIDADE|LEGITIMAD\w+) (ATIVA )?(AD CAUSAM )?(DO|DOS|DE|PARA O|PARA OS) MUNICIPI",
        r"MUNICIPI\w+ .{0,60}(I?LEGITIMIDADE|LEGITIMAD|PARTE LEGITIMA)",
        r"(I?LEGITIMIDADE|LEGITIMAD\w+) .{0,80}(MUNICIPI|ENTE (FEDERADO|MUNICIPAL|BENEFICIARIO))",
        r"ILEGITIMIDADE ATIVA", r"LEGITIMIDADE ATIVA",
    ],
    "incontroverso": [r"INCONTROVERS"],
    "sindicato": [r"SINDICATO", r"SINDICA(L|IS)\b", r"TEMA (N\.? ?)?1\.?408", r"\bAPLB\b", r"\bAPEOC\b", r"\bSINTEGO\b", r"\bSINDSERV\b"],
    "nt07": [
        r"NOTA TECNICA (N\W{0,3})?0?7", r"N\.? ?T\.? ?(N\W{0,3})?0?7/2018", r"RECEITA (TOTAL )?(PREVISTA|REALIZADA|ESTIMADA)",
        r"RECEITA EFETIVAMENTE (ARRECADADA|REALIZADA)", r"EFETIVA ARRECADACAO", r"PREVISAO DA RECEITA",
    ],
    "prescricao": [r"PRESCRI(CAO|CIONAL|TA|TAS|TO)"],
    "regularizacao": [
        r"REGULARIZ\w+ (DA )?(REPRESENTACAO|PROCESSUAL|CAPACIDADE)", r"IRREGULARIDADE (NA|DA) REPRESENTACAO",
        r"(VICIO|DEFEITO) (NA|DE|DA) REPRESENTACAO", r"CAPACIDADE POSTULATORIA", r"REPRESENTACAO PROCESSUAL",
        r"PROCURACAO", r"INSTRUMENTO DE MANDATO", r"ART\. ?76 DO (CPC|CODIGO)",
        r"(INEXIGIBILIDADE DE |SEM |AUSENCIA DE )LICITACAO", r"CONTRATACAO D\w+ (ADVOGAD|ESCRITORIO)",
    ],
    "equidade": [r"EQUIDADE", r"EQUITATIV", r"TEMA (N\.? ?)?1\.?076", r"85,? .{0,4}8"],
    "supressao": [r"SUPRESSAO DE (INSTANCIA|GRAU)", r"NAO (FOI |FORA )?(APRECIAD|EXAMINAD|ANALISAD)\w* (PELO JUIZO|NA ORIGEM|NA INSTANCIA|EM PRIMEIRO)"],
}
# Janela em volta do achado que descarta a ocorrência (ex.: legitimidade do sindicato não é a pasta Ilegitimidade).
DESCARTE = {
    "ilegitimidade": r"SINDIC|ASSOCIAC",
}
# Pastas em que basta a menção na ementa/decisão (as demais exigem a parte decisória ou revisão).
EXIGE_DECISORIA = {"ajuste", "art104", "coisa_julgada", "renuncia", "destaque", "extrapolacao", "ilegitimidade",
                   "incontroverso", "nt07", "prescricao", "regularizacao", "equidade", "supressao", "sindicato"}
# Pastas pequenas: só entram as decisões confirmadas na leitura (revisao_manual.json, "incluir").
SO_MANUAL = {"ajuste", "renuncia", "extrapolacao", "equidade", "supressao", "art104"}

RELATORES = [
    ("ROBERTO CARVALHO VELOSO", "Des. Fed. Roberto Carvalho Veloso"),
    ("MAURA", "Des. Fed. Maura Moraes Tayer"),
    ("AMILCAR", "Des. Fed. José Amilcar de Queiroz Machado"),
    ("JAMIL ROSA", "Des. Fed. Jamil Rosa de Jesus Oliveira"),
    ("IVANI", "Des. Fed. Ivani Silva da Luz"),
    ("GILDA", "Des. Fed. Gilda Sigmaringa Seixas"),
    ("PEDRO BRAGA", "Des. Fed. Pedro Braga Filho"),
    ("TALO FIORAVANTI", "Des. Fed. Ítalo Fioravanti Sabo Mendes"),
    ("CARLOS EDUARDO MOREIRA ALVES", "Des. Fed. Carlos Eduardo Moreira Alves"),
    ("ROSANA NOYA", "Des. Fed. Rosana Noya Alves Weibel Kaufmann"),
    ("RUI COSTA", "Des. Fed. Rui Costa Gonçalves"),
    ("ANA CAROLINA", "Des. Fed. Ana Carolina Alves Araújo Roman"),
    ("CANDICE", "Des. Fed. Candice Lavocat Galvão Jobim"),
    ("KATIA BALBINO", "Des. Fed. Kátia Balbino de Carvalho Ferreira"),
    ("MARCUS VINICIUS", "Des. Fed. Marcus Vinicius Reis Bastos"),
    ("FLAVIO JAIME", "Des. Fed. Flávio Jaime de Moraes Jardim"),
    ("GUSTAVO SOARES AMORIM", "Des. Fed. Gustavo Soares Amorim"),
    ("HUGO LEONARDO", "Juiz Fed. Hugo Leonardo Abas Frazão (conv.)"),
    ("AVIO MOZAR", "Juiz Fed. Ávio Mozar José Ferraz de Novaes (conv.)"),
    ("BRUNO CESAR", "Juiz Fed. Bruno César Bandeira Apolinário (conv.)"),
    ("GABRIEL BRUM", "Juiz Fed. Gabriel Brum Teixeira (conv.)"),
    ("JOSE MARCIO", "Juiz Fed. José Márcio da Silveira e Silva (conv.)"),
    ("CLAUDIA OLIVEIRA", "Juíza Fed. Cláudia Oliveira da Costa Tourinho Scarpa (conv.)"),
    ("LUCYANA", "Juíza Fed. Lucyana Said Daibes Pereira (conv.)"),
    ("MARIA CECILIA", "Juíza Fed. Maria Cecília de Marco Rocha (conv.)"),
]


def norm(s: str) -> str:
    """Normaliza mantendo o comprimento (cada caractere vira um), para recortar o original pelas posições."""
    saida = []
    for c in s or "":
        a = unicodedata.normalize("NFKD", c).encode("ascii", "ignore").decode()
        saida.append(a[0] if a else (" " if not c.isspace() else c))
    return "".join(saida).upper()


def relator_nome(bruto: str) -> str:
    n = norm(bruto)
    for chave, nome in RELATORES:
        if chave in n:
            return nome
    return bruto.title()


def turma_de(bruto: str) -> tuple[str, bool]:
    t = norm(bruto)
    inferida = "INFERIDA" in t
    for n in ("13", "8", "7", "3"):
        if t.startswith(n):
            return f"{n}ª Turma", inferida
    return "Órgão não indicado", False


def classe_curta(c: str) -> str:
    m = re.search(r"\(([^)]+)\)\s*$", c or "")
    nome = re.sub(r"\s*\([^)]+\)\s*$", "", c or "").strip()
    return nome.capitalize() if nome else "", (m.group(1) if m else "")


# ------------------------------------------------------------------ decisões fornecidas em PDF

def _limpar_pdf(t: str) -> str:
    fora = re.compile(r"^(Num\. \d+ - Pág\. \d+|Documento id \d+.*|Assinado eletronicamente por:.*|https://pje2g.*|"
                      r"Número do documento:.*|Este documento foi gerado pelo usuário.*)$")
    linhas = [l.rstrip() for l in t.splitlines() if not fora.match(l.strip())]
    texto = "\n".join(linhas)
    texto = re.sub(r"[ \t]+\n", "\n", texto)
    # junta linhas quebradas no meio da frase
    texto = re.sub(r"(?<![.:;!?)\n])\n(?=[a-zà-ú0-9(\"“])", " ", texto)
    return re.sub(r"\n{3,}", "\n\n", texto).strip()


def _entre(t: str, inicio: str, fim: str | None) -> str:
    i = t.find(inicio)
    if i < 0:
        return ""
    j = t.find(fim, i + len(inicio)) if fim else -1
    return t[i + len(inicio): j if j > 0 else None].strip()


def decisoes_pdf() -> list[dict]:
    saida = []
    t = _limpar_pdf((DADOS / "pdfs" / "extrapolacao_1034146.txt").read_text(encoding="utf-8"))
    ementa = _entre(t, "E M E N T A", "Desembargador Federal GUSTAVO SOARES AMORIM")
    # o PDF quebra o cabeçalho da ementa palavra por palavra: só os itens numerados abrem linha
    ementa = re.sub(r"\s*\n\s*(?!\d+\. )", " ", ementa)
    voto = _entre(t, "VOTO", "É como voto.")
    voto = re.sub(r"^O EXMO\. SR\. DESEMBARGADOR FEDERAL GUSTAVO SOARES AMORIM\s*\(RELATOR\):\s*", "", voto)
    saida.append({
        "id": "PDF:1034146-79.2023.4.01.0000", "processo": "1034146-79.2023.4.01.0000",
        "classe": "EMBARGOS DE DECLARAÇÃO CÍVEL (EDCIV)", "tipo": "Acórdão",
        "relator": "GUSTAVO SOARES AMORIM", "turma": "7ª Turma", "data_decisao": "13/10/2026",
        "ementa": ementa.split("Desembargador Federal")[0].strip(),
        "decisao": "A Turma, à unanimidade, acolheu os embargos de declaração do Município de Areia Branca/SE, sem "
                   "alteração do dispositivo do acórdão, e rejeitou os embargos de declaração da União, nos termos do voto do Relator.",
        "voto": voto, "resultado": "",
        "resultado_texto": "EDcl do Município acolhidos; EDcl da União rejeitados",
        "fonte": "PDF do PJe fornecido pelo escritório (não consta do acervo do CJF)",
        "data_nota": "data da assinatura eletrônica", "origem": "Município de Areia Branca/SE",
    })
    t = _limpar_pdf((DADOS / "pdfs" / "ajuste_1016625.txt").read_text(encoding="utf-8"))
    ementa = _entre(t, "E M E N T A", "ACÓRDÃO")
    ementa = re.sub(r"\s*\n\s*(?!(\d+\. |[IV]+\. |Tese de julgamento))", " ", ementa)
    voto = _entre(t, "V O T O", "Brasília, 07 de outubro de 2026.")
    voto = re.sub(r"^O\(A\) EXMO\(A\)\. SR\(A\)\. DESEMBARGADOR\(A\) FEDERAL IVANI SILVA DA LUZ\s*\(RELATOR\(A\)\):\s*", "", voto)
    saida.append({
        "id": "PDF:1016625-19.2026.4.01.0000", "processo": "1016625-19.2026.4.01.0000",
        "classe": "AGRAVO DE INSTRUMENTO (AG)", "tipo": "Acórdão",
        "relator": "IVANI SILVA DA LUZ", "turma": "8ª Turma", "data_decisao": "07/10/2026",
        "ementa": ementa,
        "decisao": "Decide a Oitava Turma do Tribunal Regional Federal da 1ª Região, por unanimidade, NEGAR PROVIMENTO "
                   "ao Agravo de Instrumento da União, nos termos do voto da Relatora.",
        "voto": voto, "resultado": "desprovido", "resultado_texto": "",
        "fonte": "PDF do PJe fornecido pelo escritório (não consta do acervo do CJF)",
        "data_nota": "data da sessão (assinado em 09/10/2026)", "origem": "Município de Solonópole/CE",
    })
    return saida


# ------------------------------------------------------------------ base consolidada

def base() -> list[dict]:
    catalogo = {d["id"]: d for d in json.loads((DADOS / "catalogo.json").read_text(encoding="utf-8"))}
    completos = json.loads((DADOS / "classificado.json").read_text(encoding="utf-8"))
    # decisões que não são cumprimento da ACP 0050616-27.1999.4.03.6100 (revisao_manual.json, "excluir_decisoes")
    excluidas = revisao().get("excluir_decisoes", {})
    saida = []
    for d in completos:
        c = catalogo[d["id"]]
        if c["grupo"] == "fora" or d["id"] in excluidas:
            continue
        turma, inferida = turma_de(c["turma"])
        saida.append({
            "id": d["id"], "processo": d["processo"], "classe": d["classe"], "tipo": c["tipo"],
            "relator_bruto": d["relator"], "relator": relator_nome(d["relator"]), "turma": turma, "turma_inferida": inferida,
            "data": d["data_decisao"] or d.get("data_publicacao", ""), "ementa": d.get("ementa", ""), "decisao": d.get("decisao", ""),
            "voto": "", "resultado": c["resultado"], "resultado_texto": "", "tags": c["tags"],
            "fonte": "Acervo de jurisprudência do CJF (TRF1), coletado em 27/11/2026", "data_nota": "", "origem": "",
        })
    for d in decisoes_pdf():
        d["relator_bruto"] = d["relator"]
        d["relator"] = relator_nome(d["relator"])
        d["turma_inferida"] = False
        d["data"] = d.pop("data_decisao")
        d["tags"] = []
        saida.append(d)
    return saida


# ------------------------------------------------------------------ classificação

_MARCAS_DECISAO = [r"\bDECIDO\b", r"E O RELATORIO", r"E O BREVE RELATORIO", r"PASSO A DECIDIR", r"FUNDAMENTO E DECIDO",
                   r"II\.? ?QUESTAO EM DISCUSSAO", r"III\.? ?RAZOES DE DECIDIR", r"\bV O T O\b", r"^VOTO\b"]


def parte_decisoria(d: dict) -> tuple[str, int]:
    """(texto completo, posição onde começa a parte decisória)."""
    texto = "\n\n".join(p for p in (d["ementa"], d["decisao"], d.get("voto", "")) if p)
    n = norm(texto)
    if d["tipo"].startswith("Ac"):
        # acórdão: a ementa inteira é decisão; se tiver "caso em exame", começa na questão em discussão
        m = re.search(r"II\.? ?QUESTAO EM DISCUSSAO", n)
        return texto, (m.start() if m else 0)
    inicio = 0
    for p in _MARCAS_DECISAO:
        for m in re.finditer(p, n, flags=re.M):
            inicio = max(inicio, m.start())
    return texto, inicio


def trecho(texto: str, ini: int, fim: int, largura: int = 260) -> str:
    a = max(0, ini - largura)
    b = min(len(texto), fim + largura)
    # recorta em limite de frase quando possível
    pa = max(texto.rfind(". ", a, ini), texto.rfind("\n", a, ini))
    if pa > 0:
        a = pa + 1
    pb = texto.find(". ", fim, b)
    if pb > 0:
        b = pb + 1
    s = " ".join(texto[a:b].split())
    return ("… " if a > 0 else "") + s + (" …" if b < len(texto) else "")


def candidatos(d: dict) -> dict[str, dict]:
    texto, inicio = parte_decisoria(d)
    n = norm(texto)
    # nos acórdãos a ementa inteira é decisão do colegiado
    fim_ementa = len(d["ementa"]) if d["tipo"].startswith("Ac") else -1
    achados = {}
    for chave, padroes in R.items():
        melhor = None
        for p in padroes:
            for m in re.finditer(p, n):
                if chave in DESCARTE and re.search(DESCARTE[chave], n[max(0, m.start() - 90): m.end() + 90]):
                    continue
                decisoria = m.start() >= inicio or m.start() < fim_ementa
                if melhor is None or (decisoria and not melhor[2]):
                    melhor = (m.start(), m.end(), decisoria)
                if decisoria:
                    break
            if melhor and melhor[2]:
                break
        if melhor:
            achados[chave] = {"decisoria": melhor[2], "trecho": trecho(texto, melhor[0], melhor[1]),
                              "n_mencoes": sum(len(re.findall(p, n)) for p in padroes)}
    return achados


def revisao() -> dict:
    arq = AQUI / "revisao_manual.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {"incluir": {}, "excluir": {}, "notas": {}}


def classificar(decisoes: list[dict]) -> None:
    rev = revisao()
    for d in decisoes:
        cands = candidatos(d)
        d["_cands"] = cands
        pastas = {}
        for chave, _ in PASTAS:
            c = cands.get(chave)
            incluir = d["id"] in rev["incluir"].get(chave, [])
            excluir = d["id"] in rev["excluir"].get(chave, [])
            if excluir:
                continue
            automatico = c is not None and chave not in SO_MANUAL and (c["decisoria"] or chave not in EXIGE_DECISORIA)
            if incluir or automatico:
                nota = rev["notas"].get(d["id"], {}).get(chave, "")
                pastas[chave] = {"trecho": c["trecho"] if c else "", "nota": nota,
                                 "criterio": "revisão manual" if incluir else "regra automática"}
        d["pastas"] = pastas
        d["aux"] = [k for k, _ in AUXILIARES if k in d["tags"]]
