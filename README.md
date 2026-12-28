# Analista de Marketing

Fundação local V0.1.0: primeira bancada de indicadores, sem IA. Python 3.10+ com Tkinter. `python -m app` abre janela, `python -m app --autoteste` executa exemplo; `python -m unittest discover -s tests -v` testa. Modo aula sem gravação; histórico local opcional. Ingestão completa, experimentos, gráficos, contratos e instalador pendentes. [Especificação](documentos/ESPECIFICACAO.md). Autor: Douglas Corrêa Cavasso.

## V0.2 — rede especializada
Chamadas reais da bancada e CLI `python -m app --entrada arquivo.json --chamada-id ID` registram experiências e falhas. Modo aula/autoteste isolados. `--resumo-rede`, `--avaliar EVENTO 1` (ou -1), `--exportar-experiencias pacote.json`. Feedback humano altera peso, não prova validade estatística. ID externo deduplica registro, não execução. Exportação proposta SkillExperiencePack sem conteúdo bruto; importação Nerael e seleção contextual pendentes.

## Continuidade de 17/12/2026 — arquitetura ampliada
[Documento técnico completo](documentos/ARQUITETURA-AMPLIADA.md) · [Espelho na DOCUMENTA-O-BASE](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/main/atualizacoes/2026-12-17/Analista-de-Marketing.md). A interface existente identifica-se como 0.5.0; nova operação candidata comparar_padroes (PatternReport), comparação descritiva pareada por contexto, botão de exemplo em modo aula. Testes em tests/test_padroes.py; não implica homologação ou release. A interface HTML V0.2 é referência paralela e não substitui a versão publicada. Execute python -m unittest discover -s tests -v para verificar.

## V0.6.0 candidata — Central de campanhas
[Documentação da rodada](documentos/RODADA-V060.md). Projetos persistentes, importação CSV transacional, filtros, KPIs, gráfico de cliques e previsão exploratória validada por backtest cronológico. Desmarque Modo Aula para abrir a base própria. Testes e instalador são requisitos independentes; ainda não é release homologada.

## Instalador candidato compilado e validado em CI
Execução https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50116023033 concluída com sucesso. PyInstaller e Inno Setup compilaram o EXE; instalação silenciosa em runner Windows, autoteste do executável, reinstalação da mesma versão, preservação de arquivo sentinela no diretório de dados e novo autoteste passaram. Artefato ZIP de 10.357.859 bytes, contém EXE único e SHA256SUMS.txt: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50116023033/artifacts/17142594924 . Artefato temporário do Actions, não release oficial nem homologação integral de atualização entre versões/rollback/GUI Windows.

## V0.7.0 candidata — rodada 1/5
[Relatório técnico e benchmarks](documentos/RODADA-V070.md). DuckDB/Polars sobre SQLite, dashboard ECharts offline, River na memória e PoC PyMC-Marketing isolada. Instale requirements-analytics.txt para execução por fonte com motores; requirements-mmm.txt é opcional separado. O instalador V0.6 acima permanece como baseline; V0.7 depende da homologação da nova CI.

## V0.7.1 candidata - CAIN R24 na recuperacao descritiva
[Provas, limites e arquitetura](documentos/CAIN-R24-PADROES.md).
