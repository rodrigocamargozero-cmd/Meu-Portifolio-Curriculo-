-- Consultas do Modelo Mestre. Rodam em SQLite (analise.py carrega os CSVs).

-- name: dre_mensal
-- DRE gerencial por mês: receita, custo de atendimento, despesas e resultado.
SELECT
    competencia,
    SUM(CASE WHEN natureza = 'Receita' THEN valor ELSE 0 END)           AS receita,
    SUM(CASE WHEN natureza = 'Custo operacional' THEN valor ELSE 0 END) AS custo_operacional,
    SUM(CASE WHEN natureza = 'Despesa' THEN valor ELSE 0 END)           AS despesas,
    SUM(CASE WHEN natureza = 'Receita' THEN valor ELSE -valor END)      AS resultado
FROM financeiro
GROUP BY competencia
ORDER BY competencia;

-- name: rentabilidade_cliente
-- Rentabilidade e nível de serviço (SLA) por cliente no período.
SELECT
    cliente,
    rota,
    SUM(entregas)                                        AS entregas,
    ROUND(1.0 * SUM(no_prazo) / SUM(entregas), 4)        AS sla,
    SUM(receita_total)                                   AS receita,
    SUM(custo_total)                                     AS custo,
    ROUND(1.0 - SUM(custo_total) / SUM(receita_total), 4) AS margem_contribuicao
FROM logistico
GROUP BY cliente, rota
ORDER BY margem_contribuicao DESC;

-- name: curva_abc_despesas
-- Despesas compartilhadas por categoria, para a curva ABC.
SELECT categoria, SUM(valor) AS total
FROM financeiro
WHERE natureza = 'Despesa'
GROUP BY categoria
ORDER BY total DESC;
