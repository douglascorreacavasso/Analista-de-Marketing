# Rodada V0.6.0 candidata — Central de campanhas e previsão
17/12/2026 — continuidade da versão existente, sem substituição dos motores anteriores.

## Entregas
- app/armazem.py: SQLite separado (campanhas.sqlite), projetos nomeados, persistência local, importação CSV UTF-8 de até 8 MiB e 10000 linhas, validação antes da transação, chave por projeto/fonte/origem, rejeição de sobreposição por campanha/produto/canal/variante/dia, rollback integral, filtros, totais e cobertura.
- app/painel.py: janela desktop com projetos, seleção de período/canal/campanha, cinco KPIs, gráfico de cliques das últimas 30 datas observadas, tabela (até 1000 linhas mostradas) e exportação JSON de todos os registros filtrados em resumo agregado. Modo Aula deve ser desmarcado para abrir a base própria. Importação exige confirmação de dados agregados autorizados. Sem rede.
- app/previsao.py: ForecastReport de 1–30 dias, métodos último valor, média móvel de sete dias e mesmo dia da semana; comparação por MAE em backtest cronológico de 14 dias, mínimo de 28 dias consecutivos completos. Dados incompletos impedem a previsão; erro de seleção de modelo, não avaliação independente nem intervalo probabilístico. Painel prevê sete dias somente com escopo explícito e cobertura dos contextos observados.
- Mantidos indicadores, A/B, PatternReport, rede de experiências, dados anteriores, modo aula e exportação sem sobrescrita. Nova versão de interface 0.6.0 candidata; não é release homologada.

## Uso
Python 3.10+ com Tkinter. Executar `python -m app`, desmarcar Modo Aula, clicar Central de campanhas, criar projeto e importar CSV próprio. Cabeçalho obrigatório (ordem livre):
```csv
fonte,origem_id,campanha,produto_id,canal,variante_id,dia,unidade,impressoes,cliques,conversoes
```
Uma linha por campanha/produto/canal/variante/dia; unidade eventos_unicos_por_dia; valores inteiros, campo vazio desconhecido, zero explícito válido. Origem estável; um novo arquivo com mesma chave e valores diferentes é rejeitado. Dados fictícios não entram no banco próprio. A declaração de autorização não prova origem nem cobertura; validar fonte. As somas do painel referem-se às linhas presentes, não garantem janela completa nem usuários únicos entre dias/canais. Não usar para atribuição causal.
Filtro exato de canal/campanha e datas ISO. Exportar resumo gera CampaignSummary sem sobrescrever arquivo existente. Prever 7 dias exige ambos os limites de data, canal e campanha, até 366 dias; datas ausentes ou contexto variável invalidam a previsão. CLI existente recebe JSON tipo prever_cliques com natureza, escopo, horizonte e observacoes (dia, cliques). Dados demonstrativos dessa operação não são gravados.

## Validação e limites
Testes unitários adicionados: dez do armazém e sete da previsão. Execução CI da central (commit 45324a2f48b97e05e1bce854652be6f17b19b76d) concluída com sucesso: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50114760685. Execução da previsão e integração final: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50115008993 (resultado a verificar). Não há ainda capturas de execução da nova GUI, homologação de instalador, integração real DuckDB/Polars/ECharts, MMM, extração multimídia, aprendizado incremental ou validação de dados reais. DNS impediu clone local; publicação via conector GitHub. SQLite preservado para evitar regressão. A arquitetura de 80 capacidades e 25 bancadas continua sendo alvo, não produto concluído. Seguir PTSA, testar migração, UI, instalação, rollback e licenças antes de release.
