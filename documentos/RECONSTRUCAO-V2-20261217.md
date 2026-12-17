# Reconstrução V2 — Laboratório de desempenho e otimização
Reprovação do autor em 17/12/2026. Não reduzir a três campos numéricos. Manter motor legado como calculadora auxiliar.
## Bancadas
Painel executivo: campanhas, produtos, canais, período e objetivo, alcance/impressões/cliques/conversões/receita/custos com fonte e cobertura. Comparação de criativos lado a lado (foto, vídeo, texto, tags e CTA, vínculo de versão). Funil, séries temporais, horários, tendências, audiência agregada. Monitor de publicação/recebimento e conciliação CMP/VA. Laboratório A/B com plano, amostra, intervalo de confiança, efeitos e limitações; separar observação de experimento. Diagnóstico por formato, tema, efeito FOTON e receita com contexto; recomendações explicáveis para Marketron e Pesquisador, resultados negativos preservados. MRC como adaptador após validação.
## Interface
Topo: filtros, importação, atualizar e exportar; esquerda hierarquia campanha/produto/canal, centro gráficos, tabelas e preview do criativo, direita explicação e qualidade dos dados, inferior histórico e tarefas. Abas desempenho, funil, comparador, experimentos e memória.
## Aceite
Conciliar 100% dos totais contra fonte independente, deduplicar, distinguir zero de dado ausente, comparar períodos equivalentes, demonstrar 3 campanhas e 3 canais, exportar feedback versionado. Não inferir vendas de terceiros ou atribuir causalidade sem teste.
## R0
app/metricas_v2.py consolida CSV de eventos agregados com identidade única por linha, denominadores e cobertura explícitos; sem dashboard ou integração remota nesta etapa.