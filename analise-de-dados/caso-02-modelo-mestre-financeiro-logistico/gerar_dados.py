"""Gera as bases FICTÍCIAS do Modelo Mestre (financeiro e logístico).

Seis clientes inventados, oito meses (jan a ago/2026). Cada mês tem
entregas, entregas no prazo, receita e custo por cliente, mais as
despesas compartilhadas da operação. Nenhum dado vem de empresa real.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEMENTE = 7
PASTA = Path(__file__).parent / "dados"

# id, nome, rota, entregas/mês, SLA típico, custo como % da receita
CLIENTES = [
    ("C01", "Cliente A – Distribuidor", "Capital", 32, 0.96, 0.58),
    ("C02", "Cliente B – Varejo", "Interestadual", 42, 0.88, 0.74),
    ("C03", "Cliente C – Farma", "Capital", 48, 0.97, 0.55),
    ("C04", "Cliente D – Autopeças", "Interestadual", 55, 0.91, 0.69),
    ("C05", "Cliente E – Indústria", "Capital", 62, 0.94, 0.63),
    ("C06", "Cliente F – Alimentos", "Interestadual", 70, 0.84, 0.81),
]
# categoria e gasto mensal típico (curva concentrada, como na vida real)
DESPESAS = [("Folha operacional", 9800), ("Frete terceiro", 7400), ("Combustível", 6100),
            ("Manutenção", 2600), ("Pedágio", 2100), ("Aluguel", 1800), ("Software", 900), ("Energia", 700)]
MESES = pd.period_range("2026-01", "2026-08", freq="M")


def gerar():
    rng = np.random.default_rng(SEMENTE)
    log, fin = [], []
    for m_i, mes in enumerate(MESES):
        for cid, nome, rota, base_ent, sla, custo_pct in CLIENTES:
            entregas = int(base_ent * (1 + 0.03 * m_i) * rng.uniform(0.9, 1.1))
            no_prazo = min(entregas, int(round(entregas * sla * rng.uniform(0.97, 1.03))))
            frete_medio = 180 + 20 * int(cid[1:]) + 4 * m_i + rng.normal(0, 6)
            receita = round(entregas * frete_medio * rng.uniform(1.6, 1.9), 2)
            custo = round(receita * custo_pct * rng.uniform(0.96, 1.04), 2)
            log.append([f"L{len(log) + 1:05d}", str(mes), cid, nome, rota, entregas, no_prazo,
                        round(frete_medio, 2), custo, receita])
            dia = f"{mes}-15"
            fin.append([str(mes), dia, cid, nome, "Receita", "Faturamento de frete", receita])
            fin.append([str(mes), dia, cid, nome, "Custo operacional", "Custo de atendimento", custo])
        for cat, tipico in DESPESAS:
            valor = round(tipico * rng.uniform(0.9, 1.15), 2)
            fin.append([str(mes), f"{mes}-20", "ADM", "Custos compartilhados", "Despesa", cat, valor])

    logistico = pd.DataFrame(log, columns=["id", "competencia", "cliente_id", "cliente", "rota", "entregas",
                                           "no_prazo", "frete_medio", "custo_total", "receita_total"])
    financeiro = pd.DataFrame(fin, columns=["competencia", "data", "cliente_id", "cliente", "natureza",
                                            "categoria", "valor"])
    financeiro.insert(0, "id", [f"F{i:05d}" for i in range(1, len(financeiro) + 1)])
    return financeiro, logistico


if __name__ == "__main__":
    PASTA.mkdir(exist_ok=True)
    fin, log = gerar()
    fin.to_csv(PASTA / "base_financeira_ficticia.csv", index=False)
    log.to_csv(PASTA / "base_logistica_ficticia.csv", index=False)
    print(f"{len(fin)} linhas financeiras e {len(log)} logísticas gravadas em {PASTA}")
