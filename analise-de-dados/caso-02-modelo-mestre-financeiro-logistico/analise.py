"""Caso 02: Modelo Mestre, um painel financeiro e logístico reaproveitável.

Ideia: todo cliente de transporte manda as bases num formato diferente.
O Modelo Mestre padroniza tudo em dois layouts (financeiro e logístico),
calcula os indicadores com SQL e entrega um painel em Excel, pronto para
trocar a base e reaproveitar. Base 100% fictícia (gerar_dados.py).
"""
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "comum"))
from estilo import AZUL, CINZA, CORAL, SERIE, TURQUESA, VERDE, aplicar_estilo, brl, pct  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402

SAIDA = AQUI / "resultados"
META_SLA = 0.90


def carregar_consultas():
    texto = (AQUI / "consultas.sql").read_text(encoding="utf-8")
    blocos = re.split(r"^-- name: (\w+)\s*$", texto, flags=re.M)[1:]
    return {nome: sql.strip() for nome, sql in zip(blocos[::2], blocos[1::2])}


def rodar_sql():
    con = sqlite3.connect(":memory:")
    pd.read_csv(AQUI / "dados" / "base_financeira_ficticia.csv").to_sql("financeiro", con, index=False)
    pd.read_csv(AQUI / "dados" / "base_logistica_ficticia.csv").to_sql("logistico", con, index=False)
    return {nome: pd.read_sql_query(sql, con) for nome, sql in carregar_consultas().items()}


def abc(df):
    df = df.copy()
    df["participacao"] = df["total"] / df["total"].sum()
    df["acumulado"] = df["participacao"].cumsum()
    df["classe"] = pd.cut(df["acumulado"], [0, 0.8, 0.95, 1.0001], labels=["A", "B", "C"])
    return df


def graficos(r):
    dre, cli, curva = r["dre_mensal"], r["rentabilidade_cliente"], r["curva_abc_despesas"]
    meses = [m[5:] + "/26" for m in dre["competencia"]]

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(meses, dre["receita"], color=AZUL, marker="o", label="Receita")
    ax.plot(meses, dre["custo_operacional"] + dre["despesas"], color=CINZA, marker="o", label="Custos + despesas")
    ax.fill_between(meses, dre["custo_operacional"] + dre["despesas"], dre["receita"], color=TURQUESA, alpha=0.15)
    ax.set_title("Receita x custos por mês (a área é o resultado)")
    ax.legend(frameon=False, loc="upper left")
    ax.yaxis.set_major_formatter(lambda v, _: brl(v / 1000) + " mil")
    fig.savefig(SAIDA / "01_receita_x_custos.png")
    plt.close(fig)

    c = cli.sort_values("margem_contribuicao")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.barh(c["cliente"], c["margem_contribuicao"], color=[VERDE if m >= 0.3 else TURQUESA for m in c["margem_contribuicao"]])
    for y, (m, s) in enumerate(zip(c["margem_contribuicao"], c["sla"])):
        cor = CORAL if s < META_SLA else "#333333"
        ax.text(m + 0.005, y, f"{pct(m)}  |  SLA {pct(s)}", va="center", fontsize=9, color=cor)
    ax.set_xlim(0, c["margem_contribuicao"].max() * 1.45)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0)
    for lado in ("bottom", "left"):
        ax.spines[lado].set_visible(False)
    ax.set_title(f"Margem de contribuição e SLA por cliente (coral: SLA abaixo de {pct(META_SLA, 0)})")
    fig.savefig(SAIDA / "02_margem_e_sla_por_cliente.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.2))
    cores = {"A": AZUL, "B": TURQUESA, "C": CINZA}
    ax.bar(curva["categoria"], curva["participacao"], color=[cores[k] for k in curva["classe"]])
    ax2 = ax.twinx()
    ax2.plot(curva["categoria"], curva["acumulado"], color=CORAL, marker="o")
    ax2.set_ylim(0, 1.05)
    ax2.yaxis.set_major_formatter(lambda v, _: pct(v, 0))
    ax2.spines["top"].set_visible(False)
    ax.yaxis.set_major_formatter(lambda v, _: pct(v, 0))
    ax.tick_params(axis="x", rotation=30)
    ax.set_title("Curva ABC das despesas compartilhadas")
    fig.savefig(SAIDA / "03_curva_abc_despesas.png")
    plt.close(fig)


def painel_excel(r):
    """Planilha-modelo: aba de indicadores, tabelas formatadas e gráficos nativos do Excel."""
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, LineChart, Reference
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils.dataframe import dataframe_to_rows

    dre, cli, curva = r["dre_mensal"], r["rentabilidade_cliente"], r["curva_abc_despesas"]
    wb = Workbook()
    azul = PatternFill("solid", fgColor=AZUL.strip("#"))
    claro = PatternFill("solid", fgColor="EAF4F4")
    branco = Font(color="FFFFFF", bold=True)
    fina = Border(bottom=Side(style="thin", color="D9D9D9"))

    ws = wb.active
    ws.title = "Painel"
    ws.sheet_view.showGridLines = False
    ws["B2"] = "Modelo Mestre | Painel financeiro e logístico (dados fictícios)"
    ws["B2"].font = Font(size=16, bold=True, color=AZUL.strip("#"))
    receita = dre["receita"].sum()
    kpis = [
        ("Receita no período", receita, '"R$" #,##0'),
        ("Resultado", dre["resultado"].sum(), '"R$" #,##0'),
        ("Margem líquida", dre["resultado"].sum() / receita, "0.0%"),
        ("SLA geral", (cli["sla"] * cli["entregas"]).sum() / cli["entregas"].sum(), "0.0%"),
    ]
    for i, (rotulo, valor, fmt) in enumerate(kpis):
        col = 2 + i * 3
        topo = ws.cell(row=4, column=col, value=rotulo)
        topo.fill, topo.font = azul, branco
        ws.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col + 1)
        cel = ws.cell(row=5, column=col, value=float(valor))
        cel.number_format, cel.fill = fmt, claro
        cel.font = Font(size=18, bold=True, color=AZUL.strip("#"))
        ws.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col + 1)
        for c in (topo, cel):
            c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[5].height = 34
    for letra in "BCDEFGHIJKLM":
        ws.column_dimensions[letra].width = 13

    abas = {
        "DRE mensal": (dre, {"receita": '"R$" #,##0', "custo_operacional": '"R$" #,##0',
                             "despesas": '"R$" #,##0', "resultado": '"R$" #,##0'}),
        "Clientes": (cli, {"receita": '"R$" #,##0', "custo": '"R$" #,##0', "sla": "0.0%",
                           "margem_contribuicao": "0.0%"}),
        "Curva ABC": (abc(curva).astype({"classe": str}), {"total": '"R$" #,##0', "participacao": "0.0%",
                                                         "acumulado": "0.0%"}),
    }
    for nome, (df, formatos) in abas.items():
        w = wb.create_sheet(nome)
        w.sheet_view.showGridLines = False
        for linha in dataframe_to_rows(df, index=False, header=True):
            w.append(linha)
        for j, col in enumerate(df.columns, start=1):
            cab = w.cell(row=1, column=j)
            cab.fill, cab.font = azul, branco
            cab.alignment = Alignment(horizontal="center")
            w.column_dimensions[cab.column_letter].width = max(14, len(col) + 4, int(df[col].astype(str).str.len().max()) + 2)
            for i in range(2, len(df) + 2):
                c = w.cell(row=i, column=j)
                c.border = fina
                if i % 2 == 0:
                    c.fill = claro
                if col in formatos:
                    c.number_format = formatos[col]
        w.freeze_panes = "A2"

    n = len(dre)
    linhas = LineChart()
    linhas.title, linhas.height, linhas.width = "Receita x resultado por mês", 7.5, 16
    dados = wb["DRE mensal"]
    linhas.add_data(Reference(dados, min_col=2, min_row=1, max_row=n + 1), titles_from_data=True)
    linhas.add_data(Reference(dados, min_col=5, min_row=1, max_row=n + 1), titles_from_data=True)
    linhas.set_categories(Reference(dados, min_col=1, min_row=2, max_row=n + 1))
    for s, cor in zip(linhas.series, (AZUL, VERDE)):
        s.graphicalProperties.line.solidFill = cor.strip("#")
        s.graphicalProperties.line.width = 28000
    linhas.y_axis.majorGridlines = None
    ws.add_chart(linhas, "B8")

    barras = BarChart()
    barras.type, barras.title, barras.height, barras.width = "bar", "Margem de contribuição por cliente", 7.5, 16
    tab = wb["Clientes"]
    barras.add_data(Reference(tab, min_col=7, min_row=1, max_row=len(cli) + 1), titles_from_data=True)
    barras.set_categories(Reference(tab, min_col=1, min_row=2, max_row=len(cli) + 1))
    barras.series[0].graphicalProperties.solidFill = TURQUESA.strip("#")
    barras.y_axis.majorGridlines = None
    barras.legend = None
    ws.add_chart(barras, "B24")

    wb.save(SAIDA / "painel_modelo_mestre.xlsx")


def main():
    SAIDA.mkdir(exist_ok=True)
    aplicar_estilo()
    r = rodar_sql()
    r["curva_abc_despesas"] = abc(r["curva_abc_despesas"])
    graficos(r)
    painel_excel(r)

    dre, cli = r["dre_mensal"], r["rentabilidade_cliente"]
    receita = dre["receita"].sum()
    abaixo = cli[cli["sla"] < META_SLA]["cliente"].tolist()
    classe_a = r["curva_abc_despesas"].query("classe == 'A'")["categoria"].tolist()
    resumo = [
        "# Resultados (base fictícia)",
        "",
        f"- Receita jan-ago/26: {brl(receita)} | Resultado: {brl(dre['resultado'].sum())} "
        f"({pct(dre['resultado'].sum() / receita)})",
        f"- Melhor margem de contribuição: {cli.iloc[0]['cliente']} ({pct(cli.iloc[0]['margem_contribuicao'])})",
        f"- Pior margem de contribuição: {cli.iloc[-1]['cliente']} ({pct(cli.iloc[-1]['margem_contribuicao'])})",
        f"- Clientes com SLA abaixo de {pct(META_SLA, 0)}: {', '.join(abaixo) if abaixo else 'nenhum'}",
        f"- Despesas classe A (80% do gasto): {', '.join(classe_a)}",
    ]
    (SAIDA / "resumo.md").write_text("\n".join(resumo) + "\n", encoding="utf-8")
    print("\n".join(resumo))


if __name__ == "__main__":
    main()
