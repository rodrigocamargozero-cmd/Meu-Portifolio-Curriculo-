"""Caso 01: a margem real de um cliente "âncora" de uma transportadora.

Pergunta de negócio: o cliente que mais fatura por documento é mesmo o
mais rentável? A planilha comercial mostra só frete menos terceiro e
ICMS. Aqui entram os custos que costumam ficar de fora: comissão de
representante, custo financeiro do prazo longo, coletas, estadias e
seguro. Depois, a análise desce até cada praça e simula três cenários.

Base 100% fictícia (gerar_dados.py).
"""
import sys
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "comum"))
from estilo import AZUL, CINZA, CORAL, TURQUESA, VERDE, aplicar_estilo, brl, pct  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402

TAXA_MENSAL = 0.014  # custo do capital de giro da transportadora (fictício)
SAIDA = AQUI / "resultados"


def custo_financeiro(prazo_dias, taxa=TAXA_MENSAL):
    """Custo de financiar o prazo: (1 + i)^(meses) - 1, juros compostos."""
    return (1 + taxa) ** (prazo_dias / 30) - 1


def dre(df):
    receita = df["frete_bruto"].sum()
    fator = custo_financeiro(df["prazo_recebimento_dias"].iloc[0])
    linhas = [
        ("Receita bruta (frete)", receita),
        ("(-) Frete de terceiros", -df["custo_terceiro"].sum()),
        ("(-) ICMS", -df["icms"].sum()),
    ]
    margem_primaria = sum(v for _, v in linhas)
    ocultos = [
        ("(-) Comissão de representantes", -df["comissao"].sum()),
        ("(-) Custo financeiro do prazo", -receita * fator),
        ("(-) Coletas (first-mile)", -df["first_mile"].sum()),
        ("(-) Estadias e ajudantes", -df["estadias"].sum()),
        ("(-) Seguro e gerenciamento de risco", -df["seguro_gris"].sum()),
    ]
    resultado = margem_primaria + sum(v for _, v in ocultos)
    tabela = pd.DataFrame(
        linhas + [("(=) Margem primária (visão comercial)", margem_primaria)] + ocultos
        + [("(=) Resultado líquido real", resultado)],
        columns=["Linha", "Valor"],
    )
    tabela["% da receita"] = tabela["Valor"] / receita
    return tabela, margem_primaria / receita, resultado / receita


def por_praca(df):
    fator = custo_financeiro(df["prazo_recebimento_dias"].iloc[0])
    g = df.groupby(["praca", "canal"]).agg(
        ctes=("cte_id", "count"),
        receita=("frete_bruto", "sum"),
        terceiro=("custo_terceiro", "sum"),
        comissao=("comissao", "sum"),
        icms=("icms", "sum"),
        outros=("first_mile", "sum"),
    ).reset_index()
    g["outros"] += df.groupby(["praca", "canal"])[["estadias", "seguro_gris"]].sum().sum(axis=1).values
    g["financeiro"] = g["receita"] * fator
    g["resultado"] = g["receita"] - g[["terceiro", "comissao", "icms", "outros", "financeiro"]].sum(axis=1)
    g["margem"] = g["resultado"] / g["receita"]
    g["terceiro_pct"] = g["terceiro"] / g["receita"]
    g["status"] = pd.cut(g["margem"], [-10, -0.05, 0.05, 0.25, 10],
                         labels=["Prejuízo", "Margem zero", "Sustentável", "Motor de lucro"])
    return g.sort_values("margem", ascending=False)


def cenarios(df):
    """Média mensal em quatro situações. Cada cenário soma o anterior."""
    meses = pd.to_datetime(df["data_emissao"]).dt.to_period("M").nunique()
    r = df["frete_bruto"].sum() / meses
    base = {
        "receita": r,
        "terceiro": df["custo_terceiro"].sum() / meses,
        "comissao": df["comissao"].sum() / meses,
        "icms": df["icms"].sum() / meses,
        "financeiro": r * custo_financeiro(120),
        "outros": df[["first_mile", "estadias", "seguro_gris"]].sum().sum() / meses,
    }
    c1 = dict(base, terceiro=r * 0.36, outros=r * 0.08)  # consolidação de carga e frete de retorno
    r2 = r * 0.98  # 2% de desconto para receber em 30 dias
    c2 = dict(c1, receita=r2, terceiro=r2 * 0.36, outros=r2 * 0.08, icms=r2 * 0.12,
              comissao=c1["comissao"] * 0.98, financeiro=r2 * custo_financeiro(30))
    c3 = dict(c2, comissao=c2["comissao"] * (1 - 0.12))  # comissão sobre receita líquida de ICMS
    linhas = []
    for nome, c in [("Atual", base), ("1. Operacional", c1), ("2. Comercial", c2), ("3. Reestruturação", c3)]:
        res = c["receita"] - sum(c[k] for k in ["terceiro", "comissao", "icms", "financeiro", "outros"])
        linhas.append({"Cenário": nome, **{k: round(v, 2) for k, v in c.items()},
                       "resultado": round(res, 2), "margem": res / c["receita"]})
    return pd.DataFrame(linhas)


def grafico_cascata(tabela, receita):
    passos = tabela[~tabela["Linha"].str.startswith("(=)")].copy()
    fig, ax = plt.subplots(figsize=(10, 5))
    acumulado = 0
    for i, (linha, valor) in enumerate(zip(passos["Linha"], passos["Valor"])):
        if i == 0:
            ax.bar(i, valor, color=AZUL)
            acumulado = valor
        else:
            acumulado += valor
            ax.bar(i, -valor, bottom=acumulado, color=CORAL if i > 2 else CINZA)
        ax.text(i, max(acumulado, 0) + receita * 0.015, pct(abs(valor) / receita), ha="center", fontsize=9)
    final = len(passos)
    ax.bar(final, acumulado, color=VERDE)
    ax.text(final, acumulado + receita * 0.015, pct(acumulado / receita), ha="center", fontsize=9, weight="bold")
    rotulos = [l.replace("(-) ", "") for l in passos["Linha"]] + ["Resultado real"]
    ax.set_xticks(range(final + 1), rotulos, rotation=30, ha="right")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_title("Da receita ao resultado real: onde a margem some")
    ax.text(0.99, 0.95, "Cinza: visão comercial  |  Coral: custos que ficavam de fora",
            transform=ax.transAxes, ha="right", fontsize=8, color="#555555")
    fig.savefig(SAIDA / "01_cascata_margem.png")
    plt.close(fig)


def grafico_pracas(g):
    g = g.sort_values("margem")
    cores = [CORAL if m < 0 else (CINZA if m < 0.05 else TURQUESA) for m in g["margem"]]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.barh(g["praca"], g["margem"], color=cores)
    for y, m in enumerate(g["margem"]):
        ax.text(m + (0.01 if m >= 0 else -0.01), y, pct(m), va="center",
                ha="left" if m >= 0 else "right", fontsize=9)
    ax.axvline(0, color="#333333", linewidth=0.8)
    ax.set_xlim(min(g["margem"].min() * 1.35, -0.05), g["margem"].max() * 1.2)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0)
    for lado in ("bottom", "left"):
        ax.spines[lado].set_visible(False)
    ax.set_title("Margem real por praça de destino")
    fig.savefig(SAIDA / "02_margem_por_praca.png")
    plt.close(fig)


def grafico_cenarios(c):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    cores = [CINZA, TURQUESA, TURQUESA, VERDE]
    ax.bar(c["Cenário"], c["resultado"], color=cores)
    for i, (v, m) in enumerate(zip(c["resultado"], c["margem"])):
        ax.text(i, v * 1.02, f"{brl(v)}\n{pct(m)}", ha="center", fontsize=9)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(0, c["resultado"].max() * 1.2)
    ax.set_title("Resultado mensal médio por cenário", pad=12)
    fig.savefig(SAIDA / "03_cenarios.png")
    plt.close(fig)


def salvar_excel(tabela, g, c):
    caminho = SAIDA / "resultados_caso01.xlsx"
    with pd.ExcelWriter(caminho, engine="openpyxl") as xl:
        tabela.to_excel(xl, sheet_name="DRE", index=False)
        g.to_excel(xl, sheet_name="Por praça", index=False)
        c.to_excel(xl, sheet_name="Cenários", index=False)
    formatar_excel(caminho)


def formatar_excel(caminho):
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = load_workbook(caminho)
    cab = PatternFill("solid", fgColor=AZUL.strip("#"))
    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False  # sem linhas de grade
        for cel in ws[1]:
            cel.fill = cab
            cel.font = Font(bold=True, color="FFFFFF")
            cel.alignment = Alignment(horizontal="center", wrap_text=True)
        for col in ws.columns:
            titulo = str(col[0].value or "")
            largura = max(len(titulo), *(len(str(c.value or "")) for c in col[1:])) + 2
            ws.column_dimensions[col[0].column_letter].width = min(largura, 42)
            for cel in col[1:]:
                if isinstance(cel.value, (int, float)):
                    if titulo in ("margem", "terceiro_pct", "% da receita"):
                        cel.number_format = "0.0%"
                    elif titulo != "ctes":
                        cel.number_format = '"R$" #,##0.00'
        ws.freeze_panes = "A2"
    wb.save(caminho)


def main():
    SAIDA.mkdir(exist_ok=True)
    aplicar_estilo()
    df = pd.read_csv(AQUI / "dados" / "ctes_ficticios.csv")
    tabela, m_primaria, m_real = dre(df)
    g = por_praca(df)
    c = cenarios(df)
    receita = df["frete_bruto"].sum()

    grafico_cascata(tabela, receita)
    grafico_pracas(g)
    grafico_cenarios(c)
    salvar_excel(tabela, g, c)

    deficit = g[g["resultado"] < 0]
    # duplicatas em aberto: prazo de 120 dias = 4 meses de faturamento; 30 dias = 1 mês
    giro_atual = c.loc[0, "receita"] * 4
    giro_c2 = c.loc[2, "receita"] * 1
    resumo = [
        "# Resultados (base fictícia)",
        "",
        f"- CT-es analisados: {len(df)} | Receita: {brl(receita)}",
        f"- Margem na visão comercial: {pct(m_primaria)}",
        f"- Margem real, com todos os custos: {pct(m_real)}",
        f"- Custo financeiro de 120 dias a {pct(TAXA_MENSAL, 2)} a.m.: {pct(custo_financeiro(120), 2)} da receita",
        f"- Praças no prejuízo: {', '.join(deficit['praca'])} (somam {brl(deficit['resultado'].sum())})",
        f"- Capital parado em duplicatas: {brl(giro_atual)} hoje; {brl(giro_c2)} no cenário 2 "
        f"(libera {brl(giro_atual - giro_c2)} de caixa)",
        "",
        "| Cenário | Resultado mensal | Margem |",
        "|---|---:|---:|",
    ] + [f"| {r['Cenário']} | {brl(r['resultado'])} | {pct(r['margem'])} |" for _, r in c.iterrows()]
    (SAIDA / "resumo.md").write_text("\n".join(resumo) + "\n", encoding="utf-8")
    print("\n".join(resumo))


if __name__ == "__main__":
    main()
