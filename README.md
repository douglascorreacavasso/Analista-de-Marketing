# Analista de Marketing

Fundação local V0.1.0: primeira bancada de indicadores, sem IA. Python 3.10+ com Tkinter. `python -m app` abre janela, `python -m app --autoteste` executa exemplo; `python -m unittest discover -s tests -v` testa. Modo aula sem gravação; histórico local opcional. Ingestão completa, experimentos, gráficos, contratos e instalador pendentes. [Especificação](documentos/ESPECIFICACAO.md). Autor: Douglas Corrêa Cavasso.

## V0.2 — rede especializada
Chamadas reais da bancada e CLI `python -m app --entrada arquivo.json --chamada-id ID` registram experiências e falhas. Modo aula/autoteste isolados. `--resumo-rede`, `--avaliar EVENTO 1` (ou -1), `--exportar-experiencias pacote.json`. Feedback humano altera peso, não prova validade estatística. ID externo deduplica registro, não execução. Exportação proposta SkillExperiencePack sem conteúdo bruto; importação Nerael e seleção contextual pendentes.

## Rodada V5 — prova de integração
SciPy para Fisher; IC Wilson/Newcombe, efeito absoluto e Holm. Não atribui causalidade. Dashboard ECharts, DuckDB e ingestão CMP/VA pendentes.
Executar: `python -m app.laboratorio_v3 --help`. Instalar dependências de desenvolvimento conforme requirements.txt. Arquitetura: [V4 combinada](documentos/ARQUITETURA-COMBINADA-V4-20261217.md). Testes em CI vinculados ao commit; não homologação. Sem alteração da entrada legada, sem release ou instalador novo.
