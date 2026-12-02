# Equipe 02 — Fase 2

Integrantes: (Antonio Barros de Alcantara Neto - 123110363) (Denis Almeida Ferreira - 123210975) (Arlis Brito de Oliveira Filho - 122210510)

ID: equipe_02

Fórmula da fusão: Fazemos duas buscas: uma procura as mesmas palavras da pergunta e a outra procura textos com significado parecido. Depois juntamos as duas listas. Cada documento ganha pontos pela posição em que apareceu em cada lista:

`pontos = peso_palavras / (60 + posição na lista de palavras) + peso_significado / (60 + posição na lista de significado)`

Quem aparece bem colocado nas duas listas sobe. Quem não aparece em uma delas não ganha pontos por ela. Em caso de empate, vale a ordem do ID. Na entrega, os dois pesos são iguais a 1.

Uso do reranker: Depois da fusão, um modelo lê a pergunta junto com cada um dos até 100 documentos encontrados e os coloca em uma nova ordem, do mais ao menos adequado. Ele não acrescenta documentos novos.

Alteração própria e comparação antes/depois: Nossa alteração foi dar pesos diferentes às duas buscas na fusão: 0,7 para palavras e 1,3 para significado. O "antes" usa pesos iguais.

| Teste | Resposta certa no topo (NDCG@10) | Posição da primeira resposta certa (MRR@10) | Respostas certas encontradas (Recall@100) |
|---|---|---|---|
| Só busca por significado | 0,890 | 0,875 | 0,967 |
| Fusão das duas buscas | 0,842 | 0,833 | 1,000 |
| **Fusão + nova ordenação, pesos iguais (antes; escolhida)** | **0,966** | **0,956** | **1,000** |
| Fusão + nova ordenação, pesos 0,7 e 1,3 (depois) | 0,971 | 0,961 | 1,000 |

Quanto mais perto de 1, melhor. Os valores completos estão em `resultados_dev/comparison.csv`.

Fora da tabela, refizemos só a fusão, sem a nova ordenação, com as listas de busca salvas em cinco execuções. Com as mesmas listas, os pesos 0,7 e 1,3 melhoraram o NDCG@10 em todas: de 0,842 para 0,866 em três delas e de 0,875 para 0,900 nas outras duas. Os pesos 1,3 e 0,7 subiram a nota de 0,842 para 0,852 em três e não a mudaram nas outras duas.

Configuração final e justificativa: Escolhemos juntar as duas buscas com pesos iguais e depois ordenar de novo os resultados (`mode: reranked`).

- **Uma busca completa a outra.** Juntas, encontraram todas as respostas certas das 30 perguntas. A busca por significado, sozinha, encontrou cerca de 97%.
- **A nova ordenação coloca a resposta certa mais perto do topo.** A nota subiu de 0,842 para 0,966. Na Fase 1, só com palavras, era 0,853.
- **Mantivemos os pesos iguais, mesmo com a nota um pouco menor.** Com a nova ordenação, que é o modo escolhido, mudar os pesos melhorou a nota em apenas 1 das 30 perguntas (a resposta certa foi da 6ª para a 3ª posição), o que pode ser acaso. Sem a nova ordenação, o ganho foi maior, mas não é esse o modo entregue. Preferimos a opção mais simples, por não haver prova suficiente de que a outra funcione melhor com perguntas novas.

Observação: usamos valores da Fase 1 nesta entrega, embora o enunciado não exija isso. Na busca por palavras, mantivemos os ajustes da solução entregue na Fase 1 (`portuguese`, `bm25_k1: 0.9`, `bm25_b: 0.75`); o padrão do pacote é `bm25_k1: 1.2`. Também citamos acima a nota da Fase 1 (NDCG@10 de 0,853) como referência. Assim, a comparação com a Fase 1 mostra o efeito da busca por significado, da fusão e da nova ordenação, sem misturar com uma mudança nos ajustes da busca por palavras.

Comando de reprodução, a partir da raiz do pacote: `python entregas/equipe_02_phase2_solution/run.py --data data/dev --out resultados/check_fase2 --index ri-equipe_02-check-fase2`

Dificuldades conhecidas:

- São só 30 perguntas de teste, então diferenças pequenas entre as notas não são conclusivas.
- A busca por significado é aproximada (HNSW) e pode mudar quando o índice é recriado: o NDCG@10 dela foi 0,890 em duas execuções e 0,856 em três. Cada linha da tabela usou um índice próprio, então as linhas não partem exatamente das mesmas listas. Com a nova ordenação e pesos iguais, as duas execuções deram 0,966.
- Preparar os 10 mil documentos leva alguns minutos no processador, e os modelos são baixados na primeira execução.
- O `config.json` da entrega inclui também a versão do OpenSearch e os modelos usados, porque o programa precisa dessas informações para rodar sozinho.
