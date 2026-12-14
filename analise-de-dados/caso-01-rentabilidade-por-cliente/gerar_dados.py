"""Gera a base FICTÍCIA de conhecimentos de transporte (CT-es) do caso 01.

Nenhum número aqui vem de empresa real. A transportadora, o cliente e as
praças são inventados; os parâmetros só imitam a forma do problema
(praças com representante comissionado, trechos longos com frete de
terceiros caro, prazo de recebimento longo).
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEMENTE = 42
PASTA = Path(__file__).parent / "dados"

# praça: canal, comissão do representante sobre o frete, distância (km),
# fatia dos CT-es, custo de terceiros médio como % do frete
PRACAS = {
    "Capital (filial própria)": ("Filial própria", 0.00, 410, 0.40, 0.27),
    "Interior Norte (representante)": ("Representante", 0.25, 380, 0.19, 0.24),
    "Interior Leste (representante)": ("Representante", 0.25, 430, 0.16, 0.27),
    "Oeste A (representante)": ("Representante", 0.20, 900, 0.07, 0.86),
    "Oeste B (representante)": ("Representante", 0.20, 980, 0.06, 0.80),
    "Fronteira (filial própria)": ("Filial própria", 0.00, 1050, 0.05, 0.79),
    "Sudoeste (representante)": ("Representante", 0.21, 760, 0.07, 0.64),
}


def gerar(n_ctes=950):
    rng = np.random.default_rng(SEMENTE)
    nomes = list(PRACAS)
    fatias = np.array([PRACAS[p][3] for p in nomes])
    praca = rng.choice(nomes, size=n_ctes, p=fatias / fatias.sum())

    # carga bimodal: maioria fracionada leve, parte de lotes pesados
    pesado = rng.random(n_ctes) < 0.28
    peso = np.where(pesado, rng.uniform(3000, 10000, n_ctes), rng.uniform(10, 600, n_ctes))

    km = np.array([PRACAS[p][2] for p in praca])
    frete = 140 + peso * 0.045 + km * 0.18 + rng.normal(0, 40, n_ctes)
    frete = np.clip(frete, 120, None).round(2)

    custo_terc_pct = np.array([PRACAS[p][4] for p in praca]) * rng.uniform(0.9, 1.1, n_ctes)
    comissao_pct = np.array([PRACAS[p][1] for p in praca])

    dias = rng.integers(0, 243, n_ctes)
    # picos no fechamento do mês
    datas = pd.Timestamp("2026-01-01") + pd.to_timedelta(dias, unit="D")
    fim_mes = rng.random(n_ctes) < 0.35
    datas = datas.where(~fim_mes, datas + pd.offsets.MonthEnd(0) - pd.to_timedelta(rng.integers(0, 4, n_ctes), unit="D"))

    df = pd.DataFrame(
        {
            "cte_id": [f"CTE{i:05d}" for i in range(1, n_ctes + 1)],
            "data_emissao": datas.date,
            "praca": praca,
            "canal": [PRACAS[p][0] for p in praca],
            "peso_kg": peso.round(1),
            "frete_bruto": frete,
            "custo_terceiro": (frete * custo_terc_pct).round(2),
            "icms": (frete * 0.12).round(2),
            "comissao": (frete * comissao_pct).round(2),
            "first_mile": (frete * rng.uniform(0.03, 0.05, n_ctes)).round(2),
            "estadias": (frete * rng.uniform(0.02, 0.05, n_ctes)).round(2),
            "seguro_gris": (frete * 0.03).round(2),
            "prazo_recebimento_dias": 120,
        }
    )
    return df.sort_values("data_emissao").reset_index(drop=True)


if __name__ == "__main__":
    PASTA.mkdir(exist_ok=True)
    base = gerar()
    base.to_csv(PASTA / "ctes_ficticios.csv", index=False)
    print(f"{len(base)} CT-es fictícios gravados em {PASTA / 'ctes_ficticios.csv'}")
