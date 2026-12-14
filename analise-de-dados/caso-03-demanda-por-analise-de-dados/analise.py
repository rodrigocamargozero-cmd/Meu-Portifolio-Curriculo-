"""Caso 03: quem procura "análise de dados" no Google, e quanto vale esse clique?

Fonte: exportação do Planejador de Palavras-chave do Google Ads
(nov/2025 a out/2026, Brasil, em BRL), feita pelo autor. São estimativas
públicas de volume de busca; não há dado de pessoa ou empresa.

A pergunta é de negócio: para vender serviço de análise de dados, que
tipo de público vale mais a pena atrair? O script limpa a exportação,
classifica cada termo por intenção e compara volume e custo por clique.
"""
import sys
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "comum"))
from estilo import AZUL, CINZA, CORAL, TURQUESA, VERDE, aplicar_estilo, brl  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402

SAIDA = AQUI / "resultados"

# ordem importa: a primeira regra que bate define a intenção
INTENCOES = [
    ("Empresas e serviços", ["empresa", "serviço", "servico", "clientes", "vendas", "tomada de decisão",
                             "fraude", "negócio", "negocio"]),
    ("Acadêmico (TCC, artigo, pesquisa)", ["tcc", "artigo", "pesquisa", "questionário", "questionario",
                                           "likert", "científic", "cientific", "ciências sociais"]),
    ("Ferramentas BI e Excel", ["power bi", " bi", "bi ", "excel", "business intelligence", "microsoft", "google"]),
    ("Programação (Python, R, SPSS)", ["python", "pandas", " r", "r ", "spss", "sas", "javascript"]),
    ("Estatística e métodos", ["estat", "preditiv", "prescritiv", "descritiv", "exploratóri", "exploratori",
                               "multivariad", "regress", "qualitativ", "quantitativ", "inferencial",
                               "bayesian", "envoltória", "envoltoria", "fatorial", "big data"]),
    ("Curiosos e iniciantes", ["o que é", "oque é", "o que faz", "iniciantes", "pdf", "udemy", "como fazer"]),
]


def numero_br(serie):
    return pd.to_numeric(serie.astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False),
                         errors="coerce")


def milhar(n):
    return f"{int(n):,}".replace(",", ".")


def classificar(termo):
    t = f" {termo.lower()} "
    for nome, chaves in INTENCOES:
        if any(c in t for c in chaves):
            return nome
    return "Genérico"


def carregar(caminho):
    df = pd.read_csv(caminho, skiprows=2)
    df = df.rename(columns={"Keyword": "termo", "Avg. monthly searches": "buscas_mes",
                            "Competition": "concorrencia", "Top of page bid (low range)": "cpc_min",
                            "Top of page bid (high range)": "cpc_max"})
    df = df[["termo", "buscas_mes", "concorrencia", "cpc_min", "cpc_max"]].dropna(subset=["termo"])
    df["buscas_mes"] = numero_br(df["buscas_mes"]).fillna(0).astype(int)
    for c in ("cpc_min", "cpc_max"):
        df[c] = numero_br(df[c])
    df["cpc_medio"] = df[["cpc_min", "cpc_max"]].mean(axis=1)
    df["intencao"] = df["termo"].apply(classificar)
    return df.drop_duplicates("termo")


def resumir(df):
    g = df.groupby("intencao").agg(
        termos=("termo", "count"),
        buscas_mes=("buscas_mes", "sum"),
        cpc_medio=("cpc_medio", "median"),
        cpc_max_mediano=("cpc_max", "median"),
    ).reset_index()
    return g.sort_values("cpc_medio", ascending=False)


def grafico(g):
    g = g.dropna(subset=["cpc_medio"]).sort_values("cpc_medio")
    cores = [VERDE if i == "Empresas e serviços" else (CORAL if "Acad" in i else TURQUESA) for i in g["intencao"]]
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    ax.barh(g["intencao"], g["cpc_medio"], color=cores)
    for y, (cpc, vol) in enumerate(zip(g["cpc_medio"], g["buscas_mes"])):
        ax.text(cpc + 0.2, y, f"{brl(cpc, 2)}  |  {milhar(vol)} buscas/mês", va="center", fontsize=9)
    ax.set_xlim(0, g["cpc_medio"].max() * 1.6)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0)
    for lado in ("bottom", "left"):
        ax.spines[lado].set_visible(False)
    ax.set_title("Quanto o mercado paga por clique (CPC mediano), por intenção de busca")
    fig.savefig(SAIDA / "01_cpc_por_intencao.png")
    plt.close(fig)


def main(caminho_bruto):
    SAIDA.mkdir(exist_ok=True)
    aplicar_estilo()
    df = carregar(caminho_bruto)
    df.to_csv(AQUI / "dados" / "palavras_chave_tratadas.csv", index=False)
    g = resumir(df)
    g.to_csv(SAIDA / "resumo_por_intencao.csv", index=False)
    grafico(g)

    top_cpc = df.dropna(subset=["cpc_max"]).nlargest(5, "cpc_max")
    linhas = [
        "# Resultados",
        "",
        f"- Termos analisados: {len(df)} | buscas/mês somadas: {milhar(df['buscas_mes'].sum())}",
        "",
        "| Intenção | Termos | Buscas/mês | CPC mediano |",
        "|---|---:|---:|---:|",
    ] + [
        f"| {r['intencao']} | {r['termos']} | {milhar(r['buscas_mes'])} | "
        f"{brl(r['cpc_medio'], 2) if pd.notna(r['cpc_medio']) else 's/ dado'} |"
        for _, r in g.iterrows()
    ] + ["", "Termos com o clique mais caro (faixa alta):", ""] + [
        f"- {r['termo']}: até {brl(r['cpc_max'], 2)}" for _, r in top_cpc.iterrows()
    ]
    (SAIDA / "resumo.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else AQUI / "dados" / "palavras_chave_bruto.csv")
