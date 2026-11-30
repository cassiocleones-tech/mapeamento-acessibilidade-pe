# Acessibilidade em portais públicos de Pernambuco

Este levantamento examina três portas de entrada para quem busca informações e serviços do governo estadual pelo celular. Em 29 de novembro de 2026, a auditoria móvel apontou saltos na hierarquia de títulos nas três páginas. Duas apresentaram contraste insuficiente. A amostra é intencional e cobre a tela inicial de cada endereço listado.

| Página medida | Nota de acessibilidade (0 a 100) | Regras binárias com falha |
| --- | ---: | ---: |
| [Portal da Transparência](https://transparencia.pe.gov.br/) | 81 | 6 |
| [Fale Conosco do Detran-PE](https://www.detran.pe.gov.br/fale-conosco/) | 95 | 2 |
| [Carta de Serviços](https://www.pe.gov.br/app/catalog/carta-de-servicos) | 85 | 4 |

Uma regra conta uma vez em cada página, mesmo quando aponta vários elementos. A soma de 12 pares página–regra corresponde a nove regras diferentes. A nota ponderada do Lighthouse usa os pesos definidos pela ferramenta. O número de pessoas afetadas e a conclusão de tarefas por cidadãos exigem observação com usuários.

[Abrir o caderno Jupyter](analise.ipynb) · [Ver o resumo por página](dados/resumo_paginas.csv) · [Consultar os scripts](scripts/)

## Como consultar as evidências

O arquivo [amostra.json](amostra.json) contém os endereços das páginas, os horários de emissão e os links dos três relatórios. No PageSpeed Insights, selecione a aba de celular, abra a categoria de acessibilidade e expanda a regra que deseja conferir. A lista de elementos afetados permite localizar cada exemplo. O extrato e as tabelas continuam disponíveis localmente se os relatórios públicos expirarem.

| Arquivo | Conteúdo |
| --- | --- |
| [dados/extrato_2026-11-29.json](dados/extrato_2026-11-29.json) | Extrato da coleta original, com versão, nota, contagens e exemplos observados por regra. |
| [dados/resumo_paginas.csv](dados/resumo_paginas.csv) | Uma linha por página, com data, nota e origem da medição. |
| [dados/falhas_por_pagina.csv](dados/falhas_por_pagina.csv) | Uma linha por par página–regra, com descrição e exemplo. |
| [dados/frequencia_regras.csv](dados/frequencia_regras.csv) | Número de páginas atingidas por cada regra e tamanho da amostra medida. |
| [dados/regras.json](dados/regras.json) | Nomes das nove regras em português. |
| [analise.ipynb](analise.ipynb) | Caderno Jupyter com cálculos e resultados da coleta. |

Os arquivos CSV usam ponto e vírgula e codificação UTF-8 com marca de ordem de bytes para facilitar a abertura no Excel. O campo `instante` do extrato histórico indica o horário local de emissão do relatório, com fuso UTC−03:00. As páginas foram medidas na mesma janela de um minuto, com Lighthouse 13.6.0, Moto G Power emulado e perfil de rede 4G lenta. Os itens manuais, informativos e não aplicáveis ficam fora da contagem de falhas.

## Como reproduzir a análise

Na pasta que contém este arquivo, execute o comando abaixo com Python 3.10 ou superior. O script [consolidar.py](scripts/consolidar.py) consolida os dados históricos sem internet e utiliza a biblioteca padrão do Python.

```sh
python scripts/consolidar.py
```

Para conferir a execução passo a passo, abra `analise.ipynb` no Jupyter com um kernel Python 3 e execute as células na ordem. O caderno também traz as saídas já calculadas.

## Como reler os relatórios na web

O script [conferir_web.py](scripts/conferir_web.py) usa Playwright para extrair a nota e os identificadores das regras da seção de acessibilidade de cada relatório histórico e compará-los ao extrato. Ele lê os dados exibidos pelo PageSpeed Insights, sem preencher formulários dos portais. A execução requer internet e acesso aos relatórios originais.

```sh
python -m pip install playwright
python -m playwright install chromium
python scripts/conferir_web.py
```

## Como obter uma nova medição

O script [coletar.py](scripts/coletar.py) solicita uma auditoria móvel nova pela API pública v5 do PageSpeed Insights. Ele grava evidências, extrato e tabelas em uma pasta exclusiva em `coletas/`. O serviço aplica limites de uso. Quando necessário, informe uma chave pela variável de ambiente `PAGESPEED_API_KEY`.

```sh
python scripts/coletar.py
```

Uma página que falha na coleta fica identificada no campo `erros` do extrato. O denominador da tabela de frequência corresponde às páginas efetivamente medidas. A versão da ferramenta, o conteúdo das páginas e o estado inicial podem variar entre execuções.

## Devolutiva para cidadãos e equipes dos portais

- **Transparência.** Nos cartões de receitas e despesas, o relatório encontrou links sem nome acessível. Quem percorre uma lista de links com leitor de tela pode ter dificuldade para escolher o destino. A equipe pode nomear os links pela consulta que abrem e conferir a leitura.
- **Detran-PE.** “Imprensa” e “Ouvidoria” aparecem entre os alvos de toque sinalizados. Vale ampliar a área acionável ou o espaço ao redor e repetir a tarefa de localizar a Ouvidoria em um celular.
- **Carta de Serviços.** O relatório encontrou uma configuração que restringe o zoom e um botão sem nome na barra de acessibilidade. A equipe pode liberar a ampliação e atribuir ao botão um nome que descreva sua função.

Uma validação futura com pessoas que utilizam leitor de tela, ampliação ou navegação por teclado pode registrar, para cada tarefa, se foi concluída com autonomia, com ajuda ou se ficou interrompida, além do ponto de dificuldade. O material documenta a etapa de levantamento técnico.

## Referências técnicas

- [W3C — Web Content Accessibility Guidelines 2.2](https://www.w3.org/TR/WCAG22/)
- [W3C WAI — Primeiras verificações de acessibilidade](https://www.w3.org/WAI/test-evaluate/preliminary/)
- [Google Chrome — Cálculo da nota de acessibilidade do Lighthouse](https://developer.chrome.com/docs/lighthouse/accessibility/scoring)
- [Google — API v5 do PageSpeed Insights](https://developers.google.com/speed/docs/insights/v5/reference/pagespeedapi/runpagespeed)
- [Deque — Regra de hierarquia de títulos](https://dequeuniversity.com/rules/axe/4.11/heading-order)
