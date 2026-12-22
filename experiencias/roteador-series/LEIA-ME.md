# Roteador de previsão de séries agregadas — Analista

Experimento consultivo offline. O módulo usa a classe real GrafoAprendizado e
o limite inferior de Wilson por estado (sazonal semanal, tendência ou estável).
O contexto é determinado apenas pelo histórico anterior. A observação ocorre
após a janela futura: o menor MAE entre métodos candidatos marca o sucesso.
O banco experimental armazena estado, método, sucesso e ID técnico; não
armazena séries, campanhas, clientes ou conteúdo. Use banco separado e IDs
opacos; não entregue dados pessoais. Sem oito experiências no contexto,
cai para média dos últimos sete dias. Não altera a previsão de produção
nem conecta redes externas.

Treino: 60 séries independentes (IDs 100–159). Reserva: 60 séries independentes
(IDs 200–259), sem gravação, reutilizando o banco reaberto. MAE de sete dias
no roteador: 2,288 contagens contra 4,259 do método instalado no código
`app.previsao.prever` e 5,408 do melhor método fixo selecionado no treino.
O candidato adicional de tendência não existe no método atual; a comparação
não isola toda a contribuição do grafo. A geração sintética representa os
três regimes projetados e não demonstra generalização para dados reais,
mensuração causal, performance de campanha ou orientação de investimento.

    PYTHONPATH=. python experiencias/roteador-series/avaliar.py
    python -m unittest discover -s tests

O JSON registra cada resultado da reserva e os totais do grafo. Uso
programático: `Roteador(path_isolado).observe(id_opaco,historico,realizado)`
e `recommend(historico, horizonte)` (o parâmetro posicional tem nome
`horizon`). Feche com `close()`.
