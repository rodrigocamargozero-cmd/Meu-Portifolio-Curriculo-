# Caso 04 · Modelo Power BI financeiro e logístico

**Pergunta de negócio:** como dar a uma transportadora pequena, que hoje controla tudo em planilha, um painel no Power BI que mostre DRE, caixa, custo por km, frota e orçado x realizado, sem mudar o jeito que ela já lança os dados?

![Modelo de dados](imagens/modelo_de_dados.png)

## Abordagem

1. **Ler a planilha como ela é.** A empresa continua lançando no Excel. O Power Query lê cada aba procurando a linha do cabeçalho pelo texto da coluna A, então linhas a mais no topo (título, logo) não quebram a carga. Veja `powerquery/02_fnLerAba.pq`.
2. **Modelo estrela.** Quatro fatos (lançamentos, operação, manutenção e orçamento) no centro e dimensões em volta: calendário, plano de contas, clientes, rotas, frota e motoristas. São 15 tabelas e 16 relações, todas de um para muitos com filtro num sentido só.
3. **Competência e caixa no mesmo fato.** `fLancamentos` tem duas datas. A relação pela data de competência é a ativa e alimenta a DRE. A relação pela data de caixa fica inativa e as medidas de caixa a ligam com `USERELATIONSHIP`.
4. **Medidas organizadas por assunto.** 168 medidas em 12 pastas: parâmetros, DRE, caixa, indicadores (prazos, ciclo financeiro, ponto de equilíbrio), transporte, clientes, rotas, curva ABC, frota, orçado x realizado, painel e cores condicionais.
5. **Conferência automática.** Um script em Python refaz a conta de cada medida e compara com a planilha original: 1.098 valores conferidos, sem nenhuma diferença.

## O que está nesta pasta

| Arquivo | O que mostra |
|---|---|
| `powerquery/02_fnLerAba.pq` | Função que lê qualquer aba pulando o cabeçalho decorativo |
| `powerquery/20_fLancamentos.pq` | Tratamento do fato principal: tipos, grupos da DRE, data de caixa, situação |
| `powerquery/30_dCalendario.pq` | Tabela de datas gerada a partir dos próprios lançamentos |
| `dax/medidas_amostra.dax` | Cerca de 60 medidas: DRE completa, fluxo de caixa com saldo acumulado, margem por cliente com rateio e curva ABC |
| `tema/tema_dreams_shop_93.json` | Tema de cores frias, com coral reservado para alertas |
| `imagens/modelo_de_dados.png` | Diagrama do modelo |
| `imagens/painel_v3_excel.png` | Painel da planilha que o modelo reproduz |

![Painel](imagens/painel_v3_excel.png)

## Exemplos de DAX

Margem do cliente com rateio das deduções pela participação na receita:

```dax
Participação na receita = DIVIDE ( [Receita bruta], CALCULATE ( [Receita bruta], REMOVEFILTERS ( dClientes ) ) )
Deduções rateadas = CALCULATE ( [Deduções], REMOVEFILTERS ( dClientes ) ) * [Participação na receita]
Margem do cliente = [Receita bruta] - [Deduções rateadas] - [Custo variável do cliente]
```

Caixa pela relação inativa:

```dax
Valor no caixa =
CALCULATE (
    [Valor lançado],
    USERELATIONSHIP ( fLancamentos[DataCaixa], dCalendario[Data] ),
    fLancamentos[Situacao] IN { "Realizado", "A vencer" }
)
```

## Sobre os dados e o escopo

Os dados são 100% fictícios ("Transportadora Exemplo Ltda"). Nenhum dado de empresa real foi usado.

Este caso é uma amostra. O modelo completo (projeto `.pbip`, todas as consultas e medidas) e as planilhas fazem parte de um kit de gestão vendido separadamente, por isso não estão aqui.

**Ferramentas:** Power BI (Power Query M, DAX, modelagem estrela), Excel, Python para conferência.
