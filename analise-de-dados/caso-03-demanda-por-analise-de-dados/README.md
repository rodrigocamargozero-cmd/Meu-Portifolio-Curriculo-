# Caso 03 · Quem procura "análise de dados" no Google, e quanto vale esse clique?

> **Fonte:** exportação do Planejador de Palavras-chave do Google Ads (Brasil, nov/2025 a out/2026), feita por mim. São estimativas públicas de volume de busca e de custo por clique. Não há dado de pessoa ou empresa.

## O problema

Antes de oferecer serviço de análise de dados como freelancer, eu quis saber: **que público vale mais a pena atrair?** Volume de busca mostra o tamanho do interesse. O custo por clique (CPC) que os anunciantes pagam indica quanto aquele público vale para quem vende.

## Abordagem

1. **Limpeza da exportação:** cabeçalho em linhas extras, números no formato brasileiro, colunas vazias e termos repetidos;
2. **Classificação por intenção** com regras de palavras-chave: empresas e serviços, acadêmico, ferramentas de BI e Excel, programação, estatística, iniciantes e genérico;
3. **Comparação** de volume somado e CPC mediano por intenção.

## Resultados

![CPC por intenção](resultados/01_cpc_por_intencao.png)

| Intenção | Termos | Buscas/mês | CPC mediano |
|---|---:|---:|---:|
| Empresas e serviços | 13 | 600 | R$ 16,48 |
| Ferramentas BI e Excel | 50 | 3.850 | R$ 6,48 |
| Estatística e métodos | 109 | 17.600 | R$ 6,04 |
| Genérico | 56 | 59.000 | R$ 5,83 |
| Programação (Python, R, SPSS) | 60 | 6.150 | R$ 5,00 |
| Acadêmico (TCC, artigo, pesquisa) | 55 | 3.900 | R$ 4,51 |
| Curiosos e iniciantes | 14 | 2.500 | R$ 4,38 |

**Leitura:**

- Quem busca como **empresa** ("empresas de análise de dados", "análise de dados para empresas") é pouca gente, mas o clique vale **2,5 a 4 vezes mais** que o dos outros grupos. É o público com dinheiro para pagar o serviço.
- O público **acadêmico** (TCC, questionários) procura bastante, mas paga menos. Serve para serviço rápido e de entrada.
- **Power BI e Excel** têm o segundo clique mais caro: é a vitrine certa para planilhas e painéis.

## O que este caso mostra

- Tratamento de dados "sujos" exportados de uma ferramenta real;
- Classificação por regras e agregação com pandas;
- Pesquisa de mercado orientada a decisão de negócio.

## Arquivos

| Arquivo | O que é |
|---|---|
| `dados/palavras_chave_bruto.csv` | Exportação do Planejador (colunas úteis) |
| `dados/palavras_chave_tratadas.csv` | Base limpa e classificada |
| `analise.py` | Limpeza, classificação, resumo e gráfico |
| `resultados/resumo_por_intencao.csv` | Tabela final |

```bash
python analise.py
```
