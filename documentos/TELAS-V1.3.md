# Analista de Marketing — especificação das telas V1.3

**Estado:** Fundação V0.1: indicadores de contagens únicas, CTR e conversão por clique; demais bancadas planejadas.

Repositório: https://github.com/douglascorreacavasso/Analista-de-Marketing. Paleta: #FBBF24. [Padrão visual e ícones](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/23c0d7af034d31a1449f980b07d9dcd030b40118/planejamento/Marketron/PADRAO-VISUAL-E-ICONES-V1.3.md) · [Rede interna e Nerael](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/23c0d7af034d31a1449f980b07d9dcd030b40118/planejamento/Marketron/REDE-ESPECIALIZADA-NERAEL-V1.3.md).

## Mapa de telas e controles
| Tela | Posicionamento | Botões e ações | Critério de comportamento |
|---|---|---|---|
| Dados | Importações, origem e qualidade; erros à direita | Importar CSV/JSON; Validar; Revisar; Reprocessar | Deduplicar, não tratar ausente como zero |
| Painel | KPIs, gráficos e cobertura | Filtrar; Comparar; Exportar | Denominador e período explícitos |
| Radar | Janelas equivalentes e séries | Selecionar período; Detectar tendência; Ver lacunas | Sem tendência com amostra insuficiente |
| Funil | Etapas centrais e critérios | Definir eventos; Comparar; Ver gargalo | Não misturar unidades |
| Laboratório A/B | Hipótese, desenho, grupos e resultado | Novo teste; Fixar plano; Avaliar; Encerrar | Diferenciar efeito, IC e significância |
| Comparação de técnicas | Receitas por versão e contexto | Agrupar; Comparar; Ver contraexemplo | Não generalizar indevidamente |
| Otimizador | Recomendações e justificativas | Simular; Propor; Enviar ao gerente | Não alterar campanha sozinho |
| Memória de campanhas | Histórico de decisões e receitas, não grafo visual | Buscar; Revisar evidência; Versionar; Reverter | Preservar negativos |
| Relatórios | Tabelas, gráficos, métodos e limitações | Gerar; Exportar AnalysisReport; Enviar RecipeFeedback | Rastreabilidade |
| Modo Aula | Casos fictícios e gabaritos | Iniciar; Avaliar; Repetir | Não misturar dados reais |

## Navegação e aceite
Menu lateral por bancada, barra superior com nome/ícone e ação contextual, área central flexível, painel de propriedades quando necessário, rodapé com estado real. Abrir cada bancada com estado vazio, exemplo e operação real; validar pré-requisitos, ações, cancelamento, erro, retorno, persistência, foco e DPI. Cada botão terá teste e captura real quando implementado. Não exibir rede neural, nós ou arestas na interface. Aprendizado técnico em background, com histórico funcional e diagnóstico sem visualizar a topologia. Nenhuma captura ou botão planejado é evidência de implementação.
