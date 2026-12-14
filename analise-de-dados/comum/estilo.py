"""Paleta e helpers visuais compartilhados pelos casos do portfólio.

Paleta fria (azul-marinho, turquesa, verde) para dados neutros e
um tom quente (coral) reservado para alertas, como prejuízo.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AZUL = "#1F3A5F"
TURQUESA = "#2A9D8F"
VERDE = "#57A773"
CINZA = "#8D99AE"
CORAL = "#E76F51"
AREIA = "#F4A261"
FUNDO = "#FFFFFF"

SERIE = [AZUL, TURQUESA, VERDE, CINZA, AREIA, "#4A6FA5"]


def aplicar_estilo():
    """Remove grades e bordas desnecessárias: gráfico limpo, foco no dado."""
    plt.rcParams.update(
        {
            "figure.facecolor": FUNDO,
            "axes.facecolor": FUNDO,
            "axes.edgecolor": CINZA,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelcolor": "#333333",
            "xtick.color": "#333333",
            "ytick.color": "#333333",
            "font.size": 10,
            "savefig.dpi": 150,
            "savefig.bbox": "tight",
        }
    )


def brl(valor, casas=0):
    """Formata número no padrão brasileiro: R$ 1.234,56."""
    texto = f"{abs(valor):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{'-' if valor < 0 else ''}R$ {texto}"


def pct(valor, casas=1):
    return f"{valor * 100:.{casas}f}%".replace(".", ",")
