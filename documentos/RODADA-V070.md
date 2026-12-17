# Rodada 1/5 — V0.7.0 candidata
Base preservada: V0.6, SQLite, Tkinter, PyInstaller e Inno Setup. Sem migração dos dados. Autor: Douglas Corrêa Cavasso. 17/12/2026.

## Integrações reais
- DuckDB 1.2.2 + Polars 1.27.1 + Arrow 19.0.1: app/analitica.py lê as linhas filtradas pelo SQLite canônico, transforma três colunas em Polars/Arrow e agrega SUM/COUNT em DuckDB em memória. Cobertura, nulos e zero conservados; equivalência com resumo antigo testada. Não usa extensão SQLite que exigiria download em runtime. Falta de dependência/erro retorna SQLite/Python; ANALISTA_MOTOR=sqlite força fallback. O filtro e materialização de linhas permanecem no SQLite/Python; não reivindicar aceleração geral.
- ECharts 5.6.0: app/dashboard_html.py exporta HTML autoportante de campanha filtrada com três séries, zoom, tooltip e tabela. JS embutido de asset local do npm, sem CDN; fallback HTML tabular. Instalação por fonte: npm install --no-save --ignore-scripts echarts@5.6.0. O workflow de instalador copia o asset e a licença. Não é webview interna.
- River 0.22.0: app/incremental.py usa stats.Mean.update/get e metrics.MAE, por atributo/valor, agregando um resultado por dia. Cada lote novo reconsulta e reconstrói cronologicamente o estado a partir das observações persistentes e deduplicadas; importação atrasada é reprocessada na ordem de data. Prever antes de aprender, exibir MAE em pontos percentuais e baseline do último dia. Sem pickle e sem estado persistido fora da base. Modelo simples, não garante superioridade nem identifica causalidade. Fallback média incremental Python. Dados demonstrativos não são gravados na memória real.
- PyMC-Marketing 0.12.0: app/mmm_poc.py executa MMM real sobre 80 semanas sintéticas, dois canais, GeometricAdstock(l_max=4) e LogisticSaturation, dois chains de 100 draws e 150 tune. Escolhido por API Python compatível com a arquitetura existente e execução CPU local; evita introduzir TensorFlow do Meridian nesta rodada. Dependências pesadas em requirements-mmm.txt, não embutidas no EXE. Executar em ambiente Python separado: python -m pip install -r requirements-mmm.txt; python -m app.mmm_poc --saida mmm-poc.json. Se indisponível, núcleo desktop continua operacional. Não é MMM para dados reais nem recomendação de orçamento.
- Dependências: python -m pip install -r requirements-analytics.txt para fontes; instalador candidato inclui motores opcionais e ECharts, ainda sujeito a teste de empacotamento. Sem dependência de internet em runtime após instalação. Licenças/transitivas e SBOM ainda exigem revisão completa.

## Evidências medidas
CI: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50123477746 .
Benchmark end-to-end, dados sintéticos, uma execução de aquecimento + cinco medições, mediana em ms. Inclui consulta SQLite/materialização em ambos os caminhos. Resultados equivalentes:
| SO | Linhas | SQLite/Python | DuckDB+Polars | razão baseline/novo |
|---|---:|---:|---:|---:|
| Windows | 10000 | 35.924 | 40.846 | 0.879 |
| Windows | 100000 | 373.103 | 376.243 | 0.992 |
| Ubuntu | 10000 | 46.368 | 52.248 | 0.887 |
| Ubuntu | 100000 | 506.443 | 498.136 | 1.017 |
Não houve ganho relevante geral: conversão e materialização custam tempo; manter baseline e otimizar consultas colunares de grande volume antes de prometer aceleração. Primeiro benchmark Windows falhou por conexão SQLite aberta no gerador temporário (WinError 32); fechamento explícito corrigiu e ambos os jobs analíticos passaram.
River: 240 observações sintéticas (120 dias, dois valores), 238 previsões avaliadas, MAE 1.7878059279 p.p.; baseline último dia 1.7142857143 p.p. River ficou pior neste corpus. Previsões finais A=12.975%, B=17.975%. Não extrapolar para dados próprios.
PoC MMM inicial Linux: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50122941161 . 50.541 s de fit, 0 divergências; adstock search 0.384, social 0.227 (valores geradores 0.4 e 0.2); R-hat dos seis parâmetros reportados 1.00–1.02, amostragem curta e ESS limitado. Não alegar convergência integral. Segunda execução em Windows/Ubuntu sem C++ na CI acima; resultado separado a conferir.
Regressão com dependências analíticas: 49/49 testes Windows e 49/49 Ubuntu. ECharts navegador: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50123629896 . Instalador, upgrade V0.6→V0.7 e rollback manual pelo instalador antigo: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50123621489 . Não afirmar aprovação desses jobs antes de confirmar.

## Auditoria das 25 bancadas (escopo integral da arquitetura)
Nenhuma declarada 100% homologada nesta revisão; 15 com alguma função parcial, 10 ainda sem bancada funcional no escopo correspondente.
| Nº | Bancada | Estado e limite |
|---:|---|---|
| 01 | Comando | Parcial: KPIs e gráfico; falta hub completo |
| 02 | Importação | Parcial: CSV/JSON; faltam bancos e APIs |
| 03 | Explorador | Parcial: tabela, filtros e motor agregado; faltam consultas avançadas |
| 04 | Campanhas | Parcial: projetos, indicadores, HTML; faltam custos e atribuição |
| 05 | Concorrentes | Pendente |
| 06 | Fotografias | Pendente |
| 07 | Vídeos | Pendente |
| 08 | Textos | Pendente |
| 09 | Públicos | Pendente |
| 10 | Comportamento | Pendente |
| 11 | Conversões | Parcial: contagens e taxas, falta VA e receita |
| 12 | Funis | Parcial: etapas básicas, falta eventos e abandono |
| 13 | Estatística | Parcial: proporções e padrões, falta laboratório avançado |
| 14 | Causal | Pendente |
| 15 | A/B | Parcial: dois grupos, falta planejamento bloqueado/múltiplos testes |
| 16 | Previsão | Parcial: baselines e River; falta avaliação avançada |
| 17 | Simulador de campanhas | Pendente |
| 18 | Orçamento | Pendente: MMM PoC não otimiza orçamento |
| 19 | Aprendizado | Parcial: memória e River; falta modelos especializados |
| 20 | Rede de padrões | Pendente: não há grafo visual |
| 21 | Recomendações | Parcial: sugestões conservadoras, sem decisão completa |
| 22 | Relatórios | Parcial: JSON e HTML local; falta editor/exportações avançadas |
| 23 | Integrações | Parcial: contratos/exportação; falta conectores Marketron |
| 24 | Validação | Parcial: validação de dados, testes CI; falta homologação PTSA |
| 25 | Modo aula | Parcial: exemplos isolados; falta tutorial completo |
As 80 capacidades permanecem inventário-alvo, não módulos concluídos. Próxima prioridade: integração MARKETRON (contratos, ingestão agregada CMP/VA e retorno versionado de PatternReport/ForecastReport, teste ponta a ponta sem dados pessoais), seguida de otimização colunar e bancadas especializadas.

## Confirmação ECharts offline
Job 154552056167, execução 50123629896: navegador real em modo offline renderizou três séries ECharts, canvas presente, zero erros JavaScript e zero requisições HTTP/HTTPS. Artefato com HTML autoportante e PNG de execução sintética: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50123629896/artifacts/17148927322 . Os benchmarks Windows e Ubuntu estão disponíveis na execução 50123477746, artefatos 17149795545 e 17149011069. 

## Gate de distribuição V0.7 — ocorrência e correção
A execução 50123621489 compilou o EXE e o instalador e chegou ao autoteste integrado após instalação V0.6, upgrade e reinstalação V0.7, mas o gate dos motores opcionais no EXE falhou. Não houve artefato V0.7 liberado; rollback não chegou a executar nesse job. A causa específica não apareceu no log original. Foram acrescentados diagnósticos, metadados de dependências e typing_extensions ao empacotamento; novo gate executa rollback antes da verificação dos motores. Commit d41b94316f6a1ee24cb4ff9bafcf7c7aac8842dc; execução https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50124523766 . Teste independente de compatibilidade do banco (código V0.6→V0.7, gravação adicional e leitura V0.6) em .github/workflows/compatibilidade-v07.yml, commit 8ba781d364e265cd6aeee2a4c87c6049ef800b59. Preservar o instalador V0.6 como baseline até gate V0.7 aprovado; não confundir compatibilidade de fonte com rollback do EXE.