# Analista de Marketing 0.7.1 — integração CAIN R24 candidata

Na operação existente comparar_padroes, o pareamento estrito por campanha, contexto
e dia continua soberano. Se retorna E0 (nenhum par diário válido), CAIN R24 pode
propor operações combinadas: contar observações completas, agregar somente a mesma
campanha/contexto em semana ou janela declarada e calcular taxa observada ponderada
ou média de taxas por grupo. Nenhum resultado anterior é reclassificado. O relatório
continua E0 e taxas estritas nulas; as alternativas são suplementares, explicitamente
não pareadas por dia. Não inferem causalidade, significância, vencedor, atributos
individuais ou recomendações de campanha. Sem denominadores válidos, não roda CAIN.
Contextos distintos não são agrupados juntos, duplicatas não contam duas vezes,
lacunas não são zeros. Não há ações externas.

O motor real CAIN R24 é vendorizado com manifesto SHA-256 intacto. Node 22+ local
(opcional, fallback explícito quando indisponível). Somente ações genéricas vão ao
CAIN; nenhuma observação, identificador de cliente, nome, credencial ou texto bruto.
O aplicativo hospedeiro verifica conservação e contabiliza o resultado; exclusivamente
em operação própria autorizada, após aceite do processo normal, salva recibos de
estratégia estruturalmente verificada em cain24-padroes.sqlite, distinto do banco e
grafo do Analista. Grafo de aprendizagem autêntico R17 da base R24 com arestas
acertos/erros persistidas, ordena ações na consulta seguinte. Não se confunde
verificação estrutural com eficácia de marketing ou aprendizado neural treinado.
Modo Aula não escreve experiência CAIN.

Validação local em fixtures: 57/57 testes (inclui 4 novos), caso com dias distintos
mantém baseline E0 e apresenta 4 alternativas verificadas, contagens sem duplicação,
taxa observada 10% em ambos os grupos; contextos distintos e denominadores ausentes
abstêm; falha Node mantém resultado original; entrada inválida continua recusada.
CLI real python -m app --entrada e --autoteste-cain, deduplicação após reabertura, bases
separadas e sem escrita no Modo Aula. Um erro existente no teste de grafo anfitrião
com arquivo corrompido no Windows (handle SQLite aberto após falha) foi corrigido
fechando conexão ao abortar inicialização; o esquema/dados não mudaram.

Instalador candidato 0.7.1 preparado com dados vendorizados e smoke adicional.
Não foi localizada instalação real registrada; não instalado neste PC. Instalação
em runner/CI depende de workflow e não equivale a promoção física. Branch própria,
main e releases anteriores preservadas.
