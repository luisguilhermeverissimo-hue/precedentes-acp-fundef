import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).parent
ARQ = (AQUI / "index.html").resolve().as_uri()
PREV = AQUI / "_previas"
PREV.mkdir(exist_ok=True)
falhas = []


def checar(nome, cond, extra=""):
    print(("OK   " if cond else "FALHA") + f" {nome} {extra}")
    if not cond:
        falhas.append(nome)


with sync_playwright() as p:
    nav = p.chromium.launch()
    ctx = nav.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    externas = []
    ctx.route("**/*", lambda r: (externas.append(r.request.url), r.abort()) if not r.request.url.startswith(("file:", "data:")) else r.continue_())
    pg = ctx.new_page()
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.on("console", lambda m: erros.append(m.text) if m.type == "error" else None)
    pg.goto(ARQ)
    pg.wait_for_timeout(600)
    total = lambda: int(pg.inner_text("#total"))
    TOTAL = 275  # 311 do acervo e PDFs, menos as 36 excluídas em revisao_manual.json
    checar(f"carrega {TOTAL}", total() == TOTAL, str(total()))
    checar("fonte Outfit carregada", pg.evaluate("document.fonts.check('300 16px Outfit')"))
    checar("sem requisições externas", not externas, str(externas[:3]))
    pg.screenshot(path=str(PREV / "1-inicial.png"), full_page=False)

    def buscar(q):
        pg.fill("#q", q)
        pg.wait_for_timeout(450)
        return pg.evaluate("window.__buscador.atuais().map(d => [d.p, Object.keys(d.pa)])")

    r = buscar("1015489-21.2025")
    checar("Jundiá 1015489-21.2025 em Destaque", any(p_ == "1015489-21.2025.4.01.0000" and "destaque" in ks for p_, ks in r), str(r))
    r = buscar("metade")
    checar("'metade' acha Martins Soares (1105893-74.2023) em Prescrição", any(p_.startswith("1105893-74.2023") and "prescricao" in ks for p_, ks in r), str([x[0] for x in r]))
    a = len(buscar("ciência inequívoca")); b = len(buscar("ciencia inequivoca")); c = len(buscar("CIÊNCIA INEQUÍVOCA"))
    checar("busca ignora acentos e maiúsculas", a == b == c and a > 0, f"{a} {b} {c}")
    r = buscar('"encontro de contas"')
    checar("frase exata 'encontro de contas' acha Solonópole", any(p_.startswith("1016625-19.2026") for p_, _ in r), str([x[0] for x in r]))
    n1 = len(buscar("sindicato")); n2 = len(buscar("sindicato -assistente"))
    checar("exclusão com -termo reduz", 0 < n2 < n1, f"{n1} -> {n2}")
    pg.screenshot(path=str(PREV / "2-busca.png"))
    buscar("")

    # pasta pelo mapa
    pg.click("#mapa button[data-pasta=ajuste]")
    pg.wait_for_timeout(300)
    checar("pasta Ajuste = 10", total() == 10, str(total()))
    pg.click("#lista .item button[data-abrir]")
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(PREV / "3-ajuste-aberto.png"), full_page=False)
    checar("íntegra sem 'Por que está em cada pasta'", pg.locator(".integra").count() > 0 and "POR QUE EST" not in pg.inner_text(".integra").upper())
    # combinação qualquer/todas
    pg.check("#f-pastas input[value=nt07]")
    pg.wait_for_timeout(250)
    qualquer = total()
    pg.click("#modoPastas button[data-m=todas]")
    pg.wait_for_timeout(250)
    todas = total()
    esperado_t = pg.evaluate("window.__buscador.D.filter(d => d.pa.ajuste && d.pa.nt07).length")
    esperado_q = pg.evaluate("window.__buscador.D.filter(d => d.pa.ajuste || d.pa.nt07).length")
    checar("qualquer/todas", qualquer == esperado_q and todas == esperado_t, f"{qualquer}/{esperado_q} {todas}/{esperado_t}")
    pg.click("#limparTudo")
    pg.wait_for_timeout(250)
    checar(f"limpar filtros volta a {TOTAL}", total() == TOTAL)

    # filtros gerais
    pg.check("#f-turma input[value='8ª Turma']")
    pg.wait_for_timeout(250)
    esperado = pg.evaluate("window.__buscador.D.filter(d => d.t === '8ª Turma').length")
    checar("turma 8ª", total() == esperado, f"{total()}/{esperado}")
    pg.check("#f-tipo input[value='Monocrática']")
    pg.wait_for_timeout(250)
    esperado = pg.evaluate("window.__buscador.D.filter(d => d.t === '8ª Turma' && d.tipo === 'Monocrática').length")
    checar("8ª + monocrática", total() == esperado, f"{total()}/{esperado}")
    pg.click("#limparTudo")
    pg.select_option("#f-relator", "Des. Fed. Ivani Silva da Luz")
    pg.wait_for_timeout(250)
    esperado = pg.evaluate("window.__buscador.D.filter(d => d.rel === 'Des. Fed. Ivani Silva da Luz').length")
    checar("relator Ivani", total() == esperado and esperado > 0, f"{total()}/{esperado}")
    pg.fill("#f-de", "2026-10-01")
    pg.dispatch_event("#f-de", "change")
    pg.wait_for_timeout(250)
    esperado = pg.evaluate("window.__buscador.D.filter(d => d.rel === 'Des. Fed. Ivani Silva da Luz' && d.o >= '20261001').length")
    checar("relator + período", total() == esperado, f"{total()}/{esperado}")
    pg.click("#limparTudo")
    # contagem facetada da pasta bate com o total ao filtrar
    soma_ok = True
    for k in ["destaque", "sindicato", "prescricao", "extrapolacao"]:
        n_label = int(pg.inner_text(f"#f-pastas input[value={k}] ~ .qt"))
        pg.check(f"#f-pastas input[value={k}]")
        pg.wait_for_timeout(200)
        soma_ok &= (total() == n_label)
        pg.uncheck(f"#f-pastas input[value={k}]")
        pg.wait_for_timeout(200)
    checar("contagem ao lado da pasta = total filtrado", soma_ok)
    texto = pg.evaluate("(() => { const b = window.__buscador; b.estado.pastas = ['extrapolacao']; b.tudo(); return document.querySelector('#lista').innerText; })()")
    checar("Areia Branca em Extrapolação com marca de PDF", "1034146-79.2023" in texto and "PDF do PJe" in texto)
    # resultado para o Município
    b = pg.evaluate("(() => { const b = window.__buscador; b.estado.pastas = []; b.estado.avm = []; b.tudo(); return 1; })()")
    pg.check("#f-pastas input[value=destaque]")
    pg.check("#f-avm input[value=desf]")
    pg.wait_for_timeout(250)
    esperado = pg.evaluate("window.__buscador.D.filter(d => d.av.destaque && d.av.destaque.r === 'desf').length")
    checar("Destaque + desfavorável", total() == esperado and esperado > 0, f"{total()}/{esperado}")
    checar("pasta mostra o resultado", pg.locator("#lista .pasta.av-desf").count() > 0)
    pg.click("#limparTudo")
    pg.wait_for_timeout(250)
    sem_av = pg.evaluate("window.__buscador.D.filter(d => Object.keys(d.pa).some(k => !d.av[k])).length")
    checar("toda decisão × pasta tem avaliação", sem_av == 0, str(sem_av))
    # botão "Ver pdf": só nas decisões com link funcional, logo depois de "Copiar referência"
    com_link = pg.evaluate("window.__buscador.D.filter(d => d.lk).length")
    pg.evaluate("(() => { const b = window.__buscador; b.estado.limite = 9999; b.tudo(); })()")
    pg.wait_for_timeout(300)
    botoes = pg.locator("#lista a.botao", has_text="Ver pdf")
    checar("botão 'Ver pdf' = decisões com link", botoes.count() == com_link and com_link > 0, f"{botoes.count()}/{com_link}")
    ordem_ok = pg.evaluate("[...document.querySelectorAll('#lista a.botao')].every(a => a.previousElementSibling && a.previousElementSibling.textContent === 'Copiar referência')")
    hrefs = pg.evaluate("[...document.querySelectorAll('#lista a.botao')].map(a => a.href)")
    checar("'Ver pdf' ao lado de 'Copiar referência', só certidão do DJEN",
           ordem_ok and all(re.match(r"https://comunicaapi\.pje\.jus\.br/api/v1/comunicacao/\w+/certidao$", h) for h in hrefs),
           str(hrefs[:2]))
    pg.click("#limparTudo")
    pg.wait_for_timeout(250)
    checar("sem erros de JavaScript", not erros, str(erros[:3]))

    # tela estreita
    m = nav.new_page(viewport={"width": 390, "height": 860})
    m.goto(ARQ)
    m.wait_for_timeout(500)
    larg = m.evaluate("document.documentElement.scrollWidth")
    checar("sem rolagem horizontal em 390 px", larg <= 390, str(larg))
    m.screenshot(path=str(PREV / "4-celular.png"))
    nav.close()

print("\n", "TUDO OK" if not falhas else f"{len(falhas)} FALHA(S): {falhas}")
sys.exit(1 if falhas else 0)
