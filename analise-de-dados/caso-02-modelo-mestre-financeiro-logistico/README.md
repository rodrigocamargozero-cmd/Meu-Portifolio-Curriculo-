# Caso 02 · Modelo Mestre: um painel financeiro e logístico que se reaproveita

> **Dados 100% fictícios**, gerados por `gerar_dados.py`. Os clientes são "Cliente A" a "Cliente F".

## O problema

Cada empresa de transporte manda as bases de um jeito: uma planilha de contas, outra de entregas, nomes de coluna diferentes. Refazer o painel do zero para cada cliente é caro e lento.

## Abordagem

O **Modelo Mestre** é um padrão de dois layouts que serve para qualquer cliente:

- **Base financeira:** competência, data, cliente, natureza (receita, custo, despesa), categoria e valor;
- **Base logística:** competência, cliente, rota, entregas, entregas no prazo, frete médio, receita e custo.

Com a base nesse formato, as mesmas consultas SQL (`consultas.sql`) calculam tudo:

1. **DRE gerencial mensal:** receita, custo de atendimento, despesas e resultado;
2. **Rentabilidade e SLA por cliente:** margem de contribuição e % de entregas no prazo;
3. **Curva ABC das despesas:** quais categorias concentram 80% do gasto.

A entrega é uma **planilha-modelo** (`painel_modelo_mestre.xlsx`) com aba de indicadores, tabelas formatadas e gráficos nativos do Excel. Para outro cliente, basta trocar a base.

## Resultados (base fictícia)

![Receita x custos](resultados/01_receita_x_custos.png)

- Receita de jan a ago/26: **R$ 1,31 milhão**, com resultado de **11,5%**.
- O cliente mais rentável (Farma, 45,8% de margem de contribuição) também tem o melhor SLA.
- Os dois clientes interestaduais de menor margem (Varejo e Alimentos) também ficam **abaixo da meta de 90% de entregas no prazo**. O problema é de rota, não só de preço.
- Três categorias (folha, frete de terceiros e combustível) concentram **cerca de 75% das despesas**. Corte de custo começa por elas.

![Margem e SLA por cliente](resultados/02_margem_e_sla_por_cliente.png)

![Curva ABC](resultados/03_curva_abc_despesas.png)

## O que este caso mostra

- Modelagem de dados e padronização de layout (base pronta para Power BI);
- SQL para indicadores financeiros e operacionais;
- Planilha de entrega com visual limpo, sem linhas de grade, com KPIs e gráficos;
- Leitura de negócio cruzando margem e nível de serviço.

## Arquivos

| Arquivo | O que é |
|---|---|
| `gerar_dados.py` | Gera as bases fictícias |
| `dados/base_financeira_ficticia.csv` | 160 lançamentos financeiros |
| `dados/base_logistica_ficticia.csv` | 48 registros de entregas por cliente e mês |
| `consultas.sql` | As três consultas de indicadores |
| `analise.py` | Roda o SQL (SQLite), gera gráficos e a planilha-modelo |
| `resultados/painel_modelo_mestre.xlsx` | Painel em Excel |

```bash
python gerar_dados.py
python analise.py
```
