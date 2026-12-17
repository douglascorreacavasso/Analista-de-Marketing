# Catálogo de candidatos open source — 17/12/2026

Pesquisa de referências para reconstrução V2. P1 = prova prioritária, P2 = comparação/segunda etapa, P3 = especializada/opcional. Lista não exaustiva; links de projetos/documentação localizados ou candidatos complementares conhecidos, licença e revisão exata ainda precisam de auditoria. Nenhum download, instalação, fork ou integração é comprovado por esta lista. Verificar LICENSE/SPDX, dependências, pesos/modelos, segurança, plataforma, manutenção e termos de API antes de incorporar código ou redistribuir. Preferir CLI/API ou biblioteca compatível; licenças copyleft exigem avaliação própria. Manter núcleo local e sem IA generativa obrigatória.

| Projeto | Fonte | Aplicação | Prioridade |
|---|---|---|---|
| Matomo | https://github.com/matomo-org/matomo | Analytics de sites, campanhas e conversões | P1 |
| Umami | https://github.com/umami-software/umami | Analytics de tráfego, eventos e campanhas | P1 |
| PostHog | https://github.com/PostHog/posthog | Funis e eventos; checar edição comunitária e licenças | P2 |
| GrowthBook | https://github.com/growthbook/growthbook | Experimentos e análise de testes A/B | P1 |
| Metabase | https://github.com/metabase/metabase | Dashboards e análise de dados | P2 |
| Apache Superset | https://github.com/apache/superset | BI e exploração de dados | P2 |
| Plausible Community Edition | https://github.com/plausible/community-edition | Analytics de sites e campanhas; edição comunitária | P2 |
| Google Meridian | https://github.com/google/meridian | Modelagem de mix de marketing, requer séries e hipóteses adequadas | P3 |
| Meta Robyn | https://github.com/facebookexperimental/Robyn | Modelagem de mix por regressão e otimização; experimental | P3 |
| PyMC-Marketing | https://github.com/pymc-labs/pymc-marketing | Modelagem bayesiana e valor de cliente; dados suficientes | P3 |
| statsmodels | https://github.com/statsmodels/statsmodels | Estatística, testes e intervalos | P1 |
| SciPy | https://github.com/scipy/scipy | Métodos estatísticos e numéricos | P1 |
| Apache ECharts | https://github.com/apache/echarts | Gráficos interativos para painel | P1 |
| DuckDB | https://github.com/duckdb/duckdb | Análise local de CSV/Parquet e SQL | P1 |

## Plano de seleção e aceite
Priorizar DuckDB, SciPy/statsmodels e ECharts para painel desktop local, Matomo/Umami como ingestão opcional, GrowthBook como benchmark experimental. Modelos de mix apenas se dados suficientes. Não imputar conversões desconhecidas ou confundir correlação/causalidade.

## Prova de integração
Registrar versão/commit, licença, interface, ambiente, entrada/saída, teste comparativo, latência, memória, falhas e rollback. Não declarar 100% sem evidência visual e funcional. Experiências de uso só entram no aprendizado quando registradas e validadas; não enviar dados privados ao repositório.
