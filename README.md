# Precedentes do TRF1 nos cumprimentos da ACP do FUNDEF

Buscador de decisões do Tribunal Regional Federal da 1ª Região, proferidas em 2026, em cumprimentos de sentença da Ação Civil Pública nº 0050616-27.1999.4.03.6100 (complementação do FUNDEF). As decisões estão organizadas em 14 pastas temáticas usadas pela Monteiro e Monteiro Advogados Associados.

O buscador é um único arquivo HTML, que funciona sem internet e sem servidor: [`index.html`](index.html). Baixe o arquivo e abra-o no navegador.

## O que o buscador faz

- Filtra por pasta (qualquer uma ou todas as marcadas), turma, relator, tipo de decisão (acórdão ou monocrática), resultado do recurso e período.
- Pesquisa no texto da ementa, da decisão e do voto, sem distinguir acentos e maiúsculas: termos combinados, "frase exata" entre aspas e `-termo` para excluir.
- Mostra a íntegra disponível de cada decisão e copia a referência de uma decisão ou a lista das decisões filtradas.
- "Ver pdf" abre a certidão da publicação no DJEN, em PDF, quando a publicação traz o texto da decisão. Em 02/12/2026, 33 das 275 decisões tinham esse link; nas demais, o DJEN só publicou a pauta, um aviso sem o texto ou nada. O link da consulta de documento do PJe que o DJEN informa não entra: conferido em 02/12/2026, não abre o acórdão.
- Mostra, em cada pasta da decisão, o resultado para o Município (favorável, desfavorável, parcial, sem exame de mérito, inconclusivo, tutela de urgência não avaliada ou "não se aplica" quando o exequente é sindicato) e filtra por esse resultado. Na íntegra aparecem a justificativa, o trecho que a sustenta, a base dos honorários contratuais (Destaque) e o sentido (Coisa julgada). O mapa de pastas indica quantas decisões são favoráveis e desfavoráveis em cada uma.
- A avaliação vem de `avaliacao_municipio.csv`; para corrigir um resultado, edite a planilha e rode `python gerar_buscador.py`.

## Pastas

| Pasta | Decisões |
|---|---:|
| Ajuste de contas | 10 |
| Art. 104 CDC | 12 |
| Coisa julgada | 41 |
| Desnecessidade de homologação do pedido de renúncia | 1 |
| Destaque | 56 |
| Extrapolação dos limites do recurso | 3 |
| Ilegitimidade | 137 |
| Incontroverso | 42 |
| Intervenção de sindicato | 48 |
| Nota Técnica n. 07.2018 | 41 |
| Prescrição - suspensão pela resc. - 31.10 | 35 |
| Regularização processual | 17 |
| Sucumbência por equidade | 1 |
| Supressão de instância | 6 |

São 275 decisões ao todo; uma decisão pode estar em mais de uma pasta e 16 não se enquadram em nenhuma.

## Fonte e limites

- **Acervo de jurisprudência do Conselho da Justiça Federal** (portal antigo), base do TRF1, coletado em 27/11/2026: 309 decisões, com ementa e decisão. O acervo não traz o voto dos acórdãos.
- **36 decisões do acervo foram excluídas** por não serem cumprimento da ACP 0050616-27.1999.4.03.6100: ações próprias de sindicatos ou de Municípios, ações sobre contratos de honorários, improbidade e casos de outra matéria. A lista, com o motivo de cada uma, está em `revisao_manual.json` (`excluir_decisoes`). Restam 273 decisões do acervo.
- **Avaliação do resultado para o Município** em cada decisão e pasta: `avaliacao_municipio.csv`.
- **Duas decisões** que não estavam no acervo vêm de PDFs públicos do PJe e estão marcadas no buscador: EDcl no AG 1034146-79.2023.4.01.0000 e AG 1016625-19.2026.4.01.0000.
- A data é a do acervo e pode diferir da data da sessão. Monocráticas sem órgão julgador no acervo têm a turma deduzida pelo relator.
- **Classificação:** feita por regras de texto (`classificador.py`). As pastas menores foram lidas integralmente e as maiores conferidas por amostra. `classificacao.csv` traz, para cada decisão e pasta, o trecho que justifica a classificação.
- Confira o inteiro teor antes de citar.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `index.html` | o buscador |
| `classificacao.csv` | auditoria da classificação (abre no Excel) |
| `revisao_manual.json` | inclusões, exclusões e notas feitas na revisão manual |
| `classificador.py` | base consolidada e regras de classificação |
| `gerar_buscador.py` | gera o HTML e a planilha |
| `modelo.html` | modelo da página |
| `verificar_buscador.py` | testes no navegador (Playwright) |
| `mapear_links.py` | consulta o DJEN (API pública do CNJ), associa cada decisão à sua publicação e verifica os links do botão "Ver pdf" |
| `_dados/` | base coletada do acervo do CJF e texto dos dois PDFs |
| `mm/` | estilo, fonte Outfit (licença SIL OFL) e logo |

## Como regenerar

Requer Python 3.10 ou superior.

```
python gerar_buscador.py
```

Para corrigir uma classificação, edite `revisao_manual.json` e rode o comando de novo. Para atualizar os links do "Ver pdf", rode antes `python mapear_links.py coletar`, `casar` e `validar` (a coleta leva cerca de 30 minutos pelo limite da API; apague `_dados/djen/` para coletar de novo). Para testar (requer `pip install playwright` e `playwright install chromium`):

```
python verificar_buscador.py
```

O logo e a identidade visual pertencem à Monteiro e Monteiro Advogados Associados.
