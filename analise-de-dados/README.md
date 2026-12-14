# Portfólio de Análise de Dados · Rodrigo Camargo

Analista de dados com formação em Administração e experiência em **finanças e logística de transporte rodoviário**. Transformo planilhas soltas em indicadores, painéis e recomendações que ajudam a decidir: onde a empresa ganha, onde perde e o que fazer.

**Ferramentas:** Excel · Power BI (Power Query, DAX) · SQL · Python (pandas, matplotlib)

---

## Casos

| # | Caso | Pergunta de negócio | Técnicas |
|---|---|---|---|
| 01 | [Rentabilidade real por cliente](caso-01-rentabilidade-por-cliente/) | O cliente que mais fatura é o que mais dá lucro? | DRE gerencial, custo financeiro do prazo, análise por praça, cenários |
| 02 | [Modelo Mestre financeiro e logístico](caso-02-modelo-mestre-financeiro-logistico/) | Como entregar o mesmo painel para qualquer cliente, só trocando a base? | Modelagem de dados, SQL, SLA, curva ABC, painel em Excel |
| 03 | [Demanda por análise de dados](caso-03-demanda-por-analise-de-dados/) | Que público vale mais a pena atrair para um serviço de dados? | Limpeza de dados, classificação por regras, pesquisa de mercado |
| 04 | [Modelo Power BI financeiro e logístico](caso-04-modelo-powerbi-financeiro-logistico/) | Como levar uma transportadora da planilha para o Power BI sem mudar o jeito de lançar? | Power Query (M), modelo estrela, DAX, relação inativa com USERELATIONSHIP, conferência automática |

### Destaques

- **Caso 01:** a margem que parecia ser de 45,7% era, na real, de 16,3%. Quatro de sete praças davam prejuízo. Uma proposta de prazo menor com desconto libera cerca de R$ 118 mil de caixa.
- **Caso 02:** os clientes de menor margem são também os de pior entrega no prazo, e três categorias concentram três quartos das despesas.
- **Caso 03:** buscas feitas por empresas são poucas, mas o clique vale 2,5 a 4 vezes mais que o dos outros públicos.
- **Caso 04:** 168 medidas DAX conferidas contra a planilha original em 1.098 valores, sem nenhuma diferença.

![Cascata da margem](caso-01-rentabilidade-por-cliente/resultados/01_cascata_margem.png)

---

## Sobre os dados

Os casos 01, 02 e 04 usam **bases fictícias**. Eles reproduzem o tipo de problema que resolvi na prática, sem nenhum dado, nome ou valor de empresas reais. Trabalhos feitos para empregadores e clientes são confidenciais e não estão publicados aqui.

O caso 04 é uma amostra de um modelo maior, que faz parte de um produto vendido separadamente.

O caso 03 usa estimativas públicas de busca do Planejador de Palavras-chave do Google Ads.

## Como rodar

```bash
pip install -r requirements.txt

cd caso-01-rentabilidade-por-cliente && python gerar_dados.py && python analise.py && cd ..
cd caso-02-modelo-mestre-financeiro-logistico && python gerar_dados.py && python analise.py && cd ..
cd caso-03-demanda-por-analise-de-dados && python analise.py && cd ..
```

Cada script grava gráficos, planilhas e um `resumo.md` na pasta `resultados/` do caso.

## Estrutura

```
├── comum/estilo.py          # paleta e formatação (R$, %) usadas nos casos em Python
├── caso-01-rentabilidade-por-cliente/
├── caso-02-modelo-mestre-financeiro-logistico/
├── caso-03-demanda-por-analise-de-dados/
│   ├── README.md            # problema, abordagem e resultados
│   ├── dados/
│   ├── resultados/
│   └── *.py / *.sql
└── caso-04-modelo-powerbi-financeiro-logistico/
    ├── README.md
    ├── powerquery/          # amostra das consultas em M
    ├── dax/                 # amostra das medidas
    ├── tema/
    └── imagens/
```

## Contato

[LinkedIn](#) · [E-mail](#)
