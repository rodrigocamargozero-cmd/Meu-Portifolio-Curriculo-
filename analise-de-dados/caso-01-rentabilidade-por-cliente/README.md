# Caso 01 · O cliente que mais fatura é o que mais dá lucro?

> **Dados 100% fictícios.** A transportadora, o cliente e as praças foram inventados e os números são gerados por `gerar_dados.py`. O caso reproduz um tipo de análise que fiz na prática, mas nenhum dado, nome ou valor do trabalho original está aqui.

## O problema

Uma transportadora atende um cliente "âncora", uma indústria de alimentos, que tem o maior ticket por documento da carteira. Na planilha comercial a conta parece ótima: depois do frete de terceiros e do ICMS, sobra quase metade da receita.

A pergunta da diretoria: **essa margem é real?**

## Abordagem

1. **Base por documento (CT-e):** frete, custo de terceiros, ICMS, comissão, coletas, estadias e seguro por documento, com praça de destino e canal (filial própria ou representante comissionado).
2. **DRE em duas visões:** a margem "comercial" (frete − terceiros − ICMS) contra a margem real, que soma os custos que normalmente ficam de fora.
3. **Custo do prazo:** o cliente paga em 120 dias, e a transportadora paga motorista e pedágio na hora. O custo de financiar esse prazo é `(1 + taxa mensal)^(dias/30) − 1`, com juros compostos.
4. **Rentabilidade por praça:** a mesma conta, praça por praça, para achar onde o dinheiro se perde.
5. **Três cenários**, cada um somando o anterior:
   - **Operacional:** consolidar cargas e buscar frete de retorno para baixar o custo de terceiros;
   - **Comercial:** propor ao cliente pagar em 30 dias com 2% de desconto;
   - **Reestruturação:** calcular a comissão dos representantes sobre a receita líquida de ICMS.

## Resultados (base fictícia)

![Cascata da margem](resultados/01_cascata_margem.png)

- Margem na visão comercial: **45,7%**. Margem real: **16,3%**.
- Só o prazo de 120 dias custa **5,7% da receita**.
- Quatro das sete praças dão **prejuízo**. Nas praças do oeste, frete de terceiros mais comissão já passam de 100% do frete cobrado.
- Na praça de fronteira, mesmo sem comissão, a distância e a carga com pouca ocupação deixam a conta no prejuízo.

![Margem por praça](resultados/02_margem_por_praca.png)

| Cenário | Resultado mensal | Margem |
|---|---:|---:|
| Atual | R$ 6.371 | 16,3% |
| 1. Operacional | R$ 9.838 | 25,1% |
| 2. Comercial | R$ 11.298 | 29,4% |
| 3. Reestruturação | R$ 11.904 | 31,0% |

O cenário 2 também reduz o dinheiro parado em duplicatas de R$ 156,6 mil para R$ 38,4 mil, ou seja, **libera cerca de R$ 118 mil de caixa**.

![Cenários](resultados/03_cenarios.png)

## O que este caso mostra

- Montar uma DRE gerencial por cliente e por praça;
- Encontrar custos escondidos (comissão, prazo, last-mile) que mudam a decisão;
- Traduzir números em cenários com impacto em resultado **e** em caixa;
- Python (pandas, matplotlib) e Excel formatado como entrega.

## Arquivos

| Arquivo | O que é |
|---|---|
| `gerar_dados.py` | Gera a base fictícia de CT-es |
| `dados/ctes_ficticios.csv` | A base gerada (950 documentos) |
| `analise.py` | DRE, rentabilidade por praça, cenários, gráficos e Excel |
| `resultados/resultados_caso01.xlsx` | Tabelas finais formatadas |
| `resultados/resumo.md` | Números-chave gerados pelo script |

```bash
python gerar_dados.py
python analise.py
```
