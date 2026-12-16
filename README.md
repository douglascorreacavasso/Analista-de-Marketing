# Analista de Marketing

Fundação local V0.1.0: primeira bancada de indicadores, sem IA. Python 3.10+ com Tkinter. `python -m app` abre janela, `python -m app --autoteste` executa exemplo; `python -m unittest discover -s tests -v` testa. Modo aula sem gravação; histórico local opcional. Ingestão completa, experimentos, gráficos, contratos e instalador pendentes. [Especificação](documentos/ESPECIFICACAO.md). Autor: Douglas Corrêa Cavasso.

## V0.2 — rede especializada
Chamadas reais da bancada e CLI `python -m app --entrada arquivo.json --chamada-id ID` registram experiências e falhas. Modo aula/autoteste isolados. `--resumo-rede`, `--avaliar EVENTO 1` (ou -1), `--exportar-experiencias pacote.json`. Feedback humano altera peso, não prova validade estatística. ID externo deduplica registro, não execução. Exportação proposta SkillExperiencePack sem conteúdo bruto; importação Nerael e seleção contextual pendentes.
