# Precedentes do TRF1 nos cumprimentos da ACP do FUNDEF

Buscador de decisões do Tribunal Regional Federal da 1ª Região, proferidas em 2026, em cumprimentos de sentença da Ação Civil Pública nº 0050616-27.1999.4.03.6100 (complementação do FUNDEF). As decisões estão organizadas em 14 pastas temáticas usadas pela Monteiro e Monteiro Advogados Associados.

O buscador é um único arquivo HTML, que funciona sem internet e sem servidor: [`precedentes-fundef-trf1.html`](precedentes-fundef-trf1.html). Baixe o arquivo e abra-o no navegador.

## O que o buscador faz

- Filtra por pasta (qualquer uma ou todas as marcadas), turma, relator, tipo de decisão (acórdão ou monocrática), resultado do recurso e período.
- Pesquisa no texto da ementa, da decisão e do voto, sem distinguir acentos e maiúsculas: termos combinados, "frase exata" entre aspas e `-termo` para excluir.
- Mostra a íntegra disponível de cada decisão e copia a referência de uma decisão ou a lista das decisões filtradas.

## Pastas

| Pasta | Decisões |
|---|---:|
| Ajuste de contas | 10 |
| Art. 104 CDC | 12 |
| Coisa julgada | 45 |
| Desnecessidade de homologação do pedido de renúncia | 1 |
| Destaque | 61 |
| Extrapolação dos limites do recurso | 6 |
| Ilegitimidade | 144 |
| Incontroverso | 45 |
| Intervenção de sindicato | 69 |
| Nota Técnica n. 07.2018 | 41 |
| Prescrição - suspensão pela resc. - 31.10 | 38 |
| Regularização processual | 19 |
| Sucumbência por equidade | 2 |
| Supressão de instância | 7 |

São 311 decisões ao todo; uma decisão pode estar em mais de uma pasta e 19 não se enquadram em nenhuma.

## Fonte e limites

- **Acervo de jurisprudência do Conselho da Justiça Federal** (portal antigo), base do TRF1, coletado em 27/11/2026: 309 decisões, com ementa e decisão. O acervo não traz o voto dos acórdãos.
- **Duas decisões** que não estavam no acervo vêm de PDFs públicos do PJe e estão marcadas no buscador: EDcl no AG 1034146-79.2023.4.01.0000 e AG 1016625-19.2026.4.01.0000.
- A data é a do acervo e pode diferir da data da sessão. Monocráticas sem órgão julgador no acervo têm a turma deduzida pelo relator.
- **Classificação:** feita por regras de texto (`classificador.py`). As pastas menores foram lidas integralmente e as maiores conferidas por amostra. `classificacao.csv` traz, para cada decisão e pasta, o trecho que justifica a classificação.
- Confira o inteiro teor antes de citar.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `precedentes-fundef-trf1.html` | o buscador |
| `classificacao.csv` | auditoria da classificação (abre no Excel) |
| `revisao_manual.json` | inclusões, exclusões e notas feitas na revisão manual |
| `classificador.py` | base consolidada e regras de classificação |
| `gerar_buscador.py` | gera o HTML e a planilha |
| `modelo.html` | modelo da página |
| `verificar_buscador.py` | testes no navegador (Playwright) |
| `_dados/` | base coletada do acervo do CJF e texto dos dois PDFs |
| `mm/` | estilo, fonte Outfit (licença SIL OFL) e logo |

## Como regenerar

Requer Python 3.10 ou superior.

```
python gerar_buscador.py
```

Para corrigir uma classificação, edite `revisao_manual.json` e rode o comando de novo. Para testar (requer `pip install playwright` e `playwright install chromium`):

```
python verificar_buscador.py
```

O logo e a identidade visual pertencem à Monteiro e Monteiro Advogados Associados.
