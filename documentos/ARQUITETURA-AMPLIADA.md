# Analista de Marketing — arquitetura ampliada e plano de engenharia
Revisão: 17/12/2026. Autor e direção: Douglas Corrêa Cavasso.
**Modalidade:** desktop local, Windows prioritário; Python/Tkinter existente; sem IA generativa obrigatória. Versão candidata de continuidade da linha V0.5.0 observada no código; nenhuma nova release homologada. A raiz index.html é vitrine, não aplicativo web. Repositório: https://github.com/douglascorreacavasso/Analista-de-Marketing.

## 1. Missão e limites
Investigar campanhas próprias autorizadas, comparar características dos materiais, medir desempenho, testar hipóteses, registrar resultados positivos e negativos, aprender com evidências e recomendar próximos experimentos ao Marketron. O Pesquisador investiga mercado; o Criador produz; o Publicador distribui; o Analista mede. Não publica, modifica preços, orçamento ou agenda autonomamente. Não confundir correlação, previsão, causalidade e atribuição. Ausência não é zero; dados simulados não são aprendizado real.

## 2. Baseline e continuidade
O repositório já existia em main. Foram observados app/__main__.py, app/motor.py, app/campanhas.py, app/ab.py, app/arquivos.py, app/experiencia.py, documentos/ESPECIFICACAO.md e index.html. A interface Tkinter contém indicadores, importação JSON, laboratório A/B, exportação e modo aula; há rede local de experiências, SQLite e contratos AnalysisReport/ABReport. Não substituir por um protótipo inferior. A edição HTML local V0.2 (11 bancadas, ícone ciano/dourado, servidor Python/SciPy/Statsmodels) é referência de interface paralela, não a mesma linha de versão; seus arquivos binários e fontes ainda não foram incorporados nesta revisão. A comparação de padrões agora possui módulo app/padroes.py, operação comparar_padroes no motor, exemplo na interface e nove testes unitários propostos. Resultados de CI e homologação Windows precisam ser confirmados separadamente.

## 3. Referências de mimetismo e integração
Rill (https://github.com/rilldata/rill) é a referência primária para navegação analítica, filtros e exploração; Umami (https://github.com/umami-software/umami) para métricas e aquisição; Tabler (https://github.com/tabler/tabler) para componentes, Apache Superset para exploração e Perspective para tabelas. Mimetismo funcional e layout original, sem copiar marcas. Antes de importar código, fixar revisão, auditar licenças e dependências, medir integração versus adaptação. O fork/mesclagem não ocorreu nesta rodada. Preferir bibliotecas leves; plataformas pesadas como Matomo/PostHog via conectores opcionais. Núcleo funciona offline.
 
| Camada | Repositórios candidatos e aproveitamento |
|---|---|
| Interface | https://github.com/rilldata/rill ; https://github.com/umami-software/umami ; https://github.com/tabler/tabler ; https://github.com/apache/superset ; https://github.com/metabase/metabase ; https://github.com/perspective-dev/perspective ; https://github.com/apache/echarts ; https://github.com/evidence-dev/evidence ; https://github.com/lightdash/lightdash |
| Dados | https://github.com/duckdb/duckdb ; https://github.com/pola-rs/polars ; https://github.com/dlt-hub/dlt ; https://github.com/airbytehq/airbyte ; https://github.com/OpenRefine/OpenRefine ; https://github.com/matomo-org/matomo ; https://github.com/PostHog/posthog ; https://github.com/plausible/analytics |
| Ciência | https://github.com/growthbook/growthbook ; https://github.com/google/meridian ; https://github.com/facebookexperimental/Robyn ; https://github.com/pymc-labs/pymc-marketing ; https://github.com/facebookincubator/GeoLift ; https://github.com/google/matched_markets ; https://github.com/facebookexperimental/siMMMulator ; https://github.com/py-why/dowhy ; https://github.com/statsmodels/statsmodels |
| Aprendizado | https://github.com/online-ml/river ; https://github.com/evidentlyai/evidently ; https://github.com/lightgbm-org/LightGBM ; https://github.com/Breakthrough/PySceneDetect ; https://github.com/scikit-learn/scikit-learn ; https://github.com/optuna/optuna ; https://github.com/mlflow/mlflow ; https://github.com/Nixtla/mlforecast |

Fontes e distribuições externas: Orange (https://orangedatamining.com), KNIME (https://www.knime.com), jamovi (https://www.jamovi.org), JASP (https://jasp-stats.org), Gretl (https://gretl.org), R/CRAN (https://cran.r-project.org), Quarto (https://quarto.org), Airbyte (https://docs.airbyte.com/integrations). Orange/KNIME são referências para laboratório visual; jamovi/JASP/Gretl para análise científica. Nenhuma redistribuição automática: componentes GPL/AGPL, source-available, enterprise e conectores podem ter condições próprias. Elaborar SBOM, avisos e revisão de licenças por versão, manter código próprio separado e testar compatibilidade.

## 4. Mapa dos 80 módulos candidatos (não são 80 instalações)
| IDs | Grupo | Capacidades e tecnologias, na ordem |
|---|---|---|
| 01–10 | Dados | Tráfego Matomo; campanhas Umami; comportamento PostHog; importação dlt; conectores Airbyte; banco DuckDB; Polars; Arrow; Parquet; dbt Core |
| 11–20 | Ciência | Statsmodels; SciPy; NumPy; Pingouin; PyMC; ArviZ; DoWhy; EconML; CausalImpact; HEUREKA/PySR |
| 21–30 | Marketing | Meridian; Robyn; PyMC-Marketing; GrowthBook; siMMMulator; CLV PyMC; segmentação Scikit-learn; RFM DuckDB; funil PostHog/DuckDB; conversões VA |
| 31–40 | Previsão | StatsForecast; MLForecast; Prophet; Darts; tendências SciPy; sazonalidade Statsmodels; Optuna; pymoo; OR-Tools; ONÍRIA |
| 41–50 | Multimídia | Fotografia OTA/OCROTA; vídeo OCROTA/VID&A; interfaces CIS; padrões MRC; ImageHash; OpenCV; OCR Tesseract/PaddleOCR; PySceneDetect; Librosa/ORFEU; FFmpeg/VID&A |
| 51–60 | Aprendizado | River; MNEMOS; MRC; Evidently; PyOD; Scikit-learn; LightGBM; SHAP; MLflow; GÊNESIS |
| 61–70 | Visualização | Superset; ECharts; Plotly; Vega-Lite; Cytoscape.js; React Flow; Leaflet; Quarto; ReportLab/Pandoc; OpenPyXL/XlsxWriter |
| 71–80 | Engenharia | RIP Studio; CMP; Great Expectations; Pandera; Pytest; Hypothesis; CERBERUS; Pydantic/JSON Schema; MLflow/SHA-256; recomendações próprias/MRC |

## 5. Interface e identidade
Manter a identidade já existente no repositório (azul noturno e dourado, ícone identidade_visual) até a migração controlada. Proposta da interface paralela: #0B1320, #101B2B, #142235, #25384C, #63F3D3 ciano-menta, #599DFF azul, #F3C779 dourado, #EAF3FA texto, #92A6BB secundário. Símbolo: olho analítico geométrico, gráfico e núcleo dourado. Aplicar a mesma marca na janela, atalho, barra e instalador somente após teste. Não substituir os arquivos aprovados sem aprovação e verificação visual.
Topo: projeto, importar, validar, período, relatório. Esquerda: bancadas e filtros. Centro: área de trabalho com KPIs, gráficos, tabelas e edição. Direita: cobertura, hipóteses, metodologia, evidências e ações. Rodapé: progresso, logs e estado dos motores.
25 bancadas alvo: 01 Comando; 02 Importação; 03 Explorador; 04 Campanhas; 05 Concorrentes (dados públicos permitidos); 06 Fotografias; 07 Vídeos; 08 Textos; 09 Públicos agregados; 10 Comportamento; 11 Conversões; 12 Funis; 13 Estatística; 14 Causal; 15 A/B; 16 Previsão; 17 Simulador de campanhas; 18 Orçamento; 19 Aprendizado; 20 Rede de padrões; 21 Recomendações; 22 Relatórios; 23 Integrações; 24 Validação; 25 Modo aula. Cada tela terá estados vazio, carregando, erro, resultado e exemplo; teste real de navegação, filtros e operações.

## 6. Fluxograma
```mermaid
flowchart TD
 A[Fontes autorizadas e arquivos] --> B[Validar origem, esquema e cobertura]
 B --> C[Dados locais: SQLite atual; DuckDB e Parquet alvo]
 C --> D[Indicadores, funis e criativos]
 D --> E[Comparação por contexto e hipóteses]
 E --> F[Testes A/B e modelos quando adequados]
 F --> G[Validação e classificação de evidência]
 G --> H[Memória de campanhas e contraexemplos]
 H --> I[Recomendação com justificativa]
 I --> J[Aprovação humana / Marketron]
 J --> A
```

## 7. Aprendizado especializado
Características: cores, contraste, luminosidade, enquadramento, duração, ritmo, áudio, título, CTA, horário, canal, formato, oferta, preço, orçamento, público agregado e contexto. Identificar versões e origem; comparar períodos e contextos compatíveis; separar treino/teste temporal, evitar vazamento e dupla contagem; avaliar confusão, sazonalidade, cobertura e drift. Dados de aula em namespace isolado. Classificação: E0 desconhecido; E1 observação; E2 indício; E3 associação estatística; E4 associação robusta em validação externa; E5 experimento controlado; E6 replicação independente. Não promover por p-valor isolado; considerar efeito, incerteza, desenho, tamanho amostral, multiplicidade e custos. Modelos Meridian/Robyn/PyMC exigem histórico, variação, diagnósticos e hipóteses adequadas; não executar à força com poucos dados.

### PatternReport — contrato candidato implementado
Entrada JSON tipo comparar_padroes, produto_id, canal, atributo, valor_a, valor_b, inicio/fim ISO, natureza (demonstrativo ou proprio_autorizado), metrica (ctr ou conversao_por_clique), observacoes. Cada linha contém origem_id, produto_id, canal, campanha_id, contexto_id, dia, valor, expostos, eventos, natureza, unidade eventos_unicos_por_dia. Para CTR, expostos=impressões e eventos=cliques; para conversão, expostos=cliques e eventos=conversões. Denominadores declarados pelo produtor, não verificados contra a fonte. Pares por campanha/contexto/dia; origem idempotente, conflitos rejeitados, pares incompletos excluídos e contados, zero real preservado. Média de diferenças pareadas em pp e taxas agregadas descritivas. E2 somente quando pelo menos cinco pares em duas campanhas e todos favorecem o mesmo lado (heurística conservadora de triagem, não inferência nem prova de independência). Nenhum p-valor ou vencedor é produzido. O modo aula não exporta ou registra o relatório na rede; CLI demonstração calcula sem registro. Relatório JSON com hash, limites e recomendação de experimento; compatibilidade externa ainda não homologada.
Execução: python -m app ; botão Padrões — exemplo; para dados próprios, importar JSON autorizado e desmarcar Modo Aula. CLI: python -m app --entrada arquivo.json. Testes: python -m unittest discover -s tests -v. Não importar PII, credenciais ou dados de clientes brutos.

## 8. Integração do ecossistema
Marketron coordena; Pesquisador, Criador e Publicador fornecem contexto, criativos e publicações; CMP e VA fornecem métricas autorizadas e agregadas; MRC/MRCF (MCRF no inventário) padrões; OTA/OCROTA/CIS visão e interface; VID&A, ORFEU, FOTON multimídia; RIP Studio automação; MNEMOS memória; HEUREKA ciência; ONÍRIA simulação; GÊNESIS alternativas; CERBERUS validação; Arquiteto Infinity opcional. Adaptadores versionados e opcionais: não assumir que motores internos existem ou já interoperam. Exportação AnalysisReport, ABReport, PatternReport e futuro RecipeFeedback. Não alterar contratos antigos sem regressão.

## 9. Etapas e aceite
1. Preservar baseline e documentação; validar nova comparação em CI. 2. Migrar dados incrementalmente: DuckDB/Polars opcionais, SQLite preservado, importação CSV/JSON com deduplicação e rollback. 3. Evoluir interface a partir do protótipo visual: gráficos ECharts, 25 bancadas, projetos isolados. 4. Conectores autorizados Umami/Matomo/PostHog/CMP/VA; funções sem rede continuam. 5. Laboratório estatístico e A/B com planejamento prévio, ajuste Holm, métodos apropriados e resultados inconclusivos. 6. Extração automática de características multimídia; padrões e memória. 7. Modelagem MMM e otimização sob condições adequadas, simulações e limites. 8. Aprendizado incremental, drift e testes fora da amostra. 9. Relatórios, integrações, segurança e modo aula. 10. PTSA, testes de carga, regressão, acessibilidade e Windows limpo; instalador EXE/MSI único que detecta instalação, preserva dados e permite rollback; releases com hashes e capturas reais. 
Critérios: não duplicar eventos; rejeitar contexto/unidade incompatíveis; ausência diferente de zero; não registrar aula; reproduzir contas independentes; preservar CLI e contratos; bloquear promoção indevida de evidência; não alterar campanhas; medir latência/memória; testar instalação/reparo/atualização/rollback. Meta de operação em computador com 32 GB RAM e GPU 12 GB, sem exigir GPU no núcleo. Requisitos mínimos serão medidos. Não declarar conclusão antes da homologação.

## 10. Estado
Publicado nesta etapa: módulo de comparação, integração ao motor/GUI/CLI, testes de unidade adicionados, documentação. Pendente: executar e confirmar regressão completa, migração da interface HTML, auditoria de licenças, integração de motores externos e internos, persistência analítica multi-projetos, 25 bancadas completas, capturas da nova execução, instalador e release Windows. A referência normativa é https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/main/PROTOCOLO.md e PTSA_PROTOCOLO_V1.0.md. A documentação anterior deve ser conservada; versões e evidências reais são distintas de planejamento.


## Evidência posterior de CI — 17/12/2026
Execução GitHub Actions **50089482946**, commit `a6c205c19c5650e352cc0945cfad68768027383b`: jobs Ubuntu e Windows concluídos com sucesso. Logs consultados: **20 testes aprovados em cada sistema**, incluindo os nove novos de padrões; compileall e python -m app --autoteste concluídos. Evidência: https://github.com/douglascorreacavasso/Analista-de-Marketing/actions/runs/50089482946 . Isto confirma regressão automatizada nessa revisão, não teste visual da GUI, instalador, homologação integral PTSA ou execução com dados reais. O clone local não pôde ser realizado devido à resolução DNS do ambiente; a publicação foi feita pela conexão GitHub e verificada por leitura de volta.
