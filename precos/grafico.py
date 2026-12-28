"""Gera gráficos com a evolução do preço de um ou de vários produtos."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # gera a imagem sem abrir janela
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from precos.alertas import formatar_reais  # noqa: E402


# Cores em ordem fixa, escolhidas para serem distinguíveis por daltônicos.
CORES = ["#257de0", "#f47230", "#00b894", "#f2a600",
         "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def _formatar_datas(eixo, datas):
    localizador = mdates.AutoDateLocator(maxticks=8)
    eixo.xaxis.set_major_locator(localizador)
    if (max(datas) - min(datas)).days >= 2:
        eixo.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    else:
        # Período curto: o formatador conciso mostra horas/minutos sem repetir datas.
        eixo.xaxis.set_major_formatter(mdates.ConciseDateFormatter(localizador))


def _salvar(figura, pasta_saida, nome_arquivo):
    pasta_saida = Path(pasta_saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)
    caminho = pasta_saida / nome_arquivo
    figura.savefig(caminho, dpi=120)
    plt.close(figura)
    return caminho


def gerar_grafico(produto, historico, pasta_saida):
    if not historico:
        raise ValueError("Ainda não há histórico para esse produto. Rode 'verificar' antes.")

    datas = [registro["data_hora"] for registro in historico]
    precos = [registro["preco"] for registro in historico]

    figura, eixo = plt.subplots(figsize=(9, 4.5))
    eixo.plot(datas, precos, marker="o", linewidth=2, color="#2563eb", label="Preço")
    eixo.axhline(produto["preco_alvo"], color="#16a34a", linestyle="--",
                 linewidth=1.5, label=f"Alvo ({formatar_reais(produto['preco_alvo'])})")

    menor = min(precos)
    indice_menor = precos.index(menor)
    eixo.annotate(f"Menor: {formatar_reais(menor)}", (datas[indice_menor], menor),
                  textcoords="offset points", xytext=(0, -16), ha="center",
                  fontsize=9, color="#475569")

    # Deixa uma folga em cima e embaixo para os rótulos não encostarem no eixo.
    valores = precos + [produto["preco_alvo"]]
    folga = max((max(valores) - min(valores)) * 0.15, max(valores) * 0.02)
    eixo.set_ylim(min(valores) - folga, max(valores) + folga)

    eixo.set_title(produto["nome"], fontsize=13, fontweight="bold", loc="left")
    eixo.set_ylabel("Preço (R$)")
    eixo.yaxis.set_major_formatter(lambda valor, _: formatar_reais(valor))
    _formatar_datas(eixo, datas)
    eixo.grid(alpha=0.3)
    eixo.spines[["top", "right"]].set_visible(False)
    eixo.legend(frameon=False)
    figura.autofmt_xdate()
    figura.tight_layout()

    return _salvar(figura, pasta_saida, f"produto_{produto['id']}.png")


def variacao_percentual(historico):
    """Variação de cada preço em relação ao primeiro registrado, em %."""
    primeiro = historico[0]["preco"]
    return [(registro["preco"] / primeiro - 1) * 100 for registro in historico]


def formatar_variacao(valor):
    texto = f"{valor:+.1f}%".replace(".", ",").replace("-", "−")
    return "0,0%" if texto in ("+0,0%", "−0,0%") else texto


def _afastar(valores, distancia):
    """Afasta os rótulos que ficariam um em cima do outro, mantendo a ordem."""
    ordem = sorted(range(len(valores)), key=lambda i: valores[i])
    posicoes = list(valores)
    for anterior, atual in zip(ordem, ordem[1:]):
        posicoes[atual] = max(posicoes[atual], posicoes[anterior] + distancia)
    return posicoes


def gerar_grafico_comparativo(itens, pasta_saida):
    """Compara vários produtos. `itens` é uma lista de (produto, historico).

    Usa a variação em %, porque em reais um produto caro esconderia os baratos.
    """
    itens = [(produto, historico) for produto, historico in itens if historico]
    if not itens:
        raise ValueError("Ainda não há histórico para comparar. Rode 'verificar' antes.")
    if len(itens) > len(CORES):
        raise ValueError(f"Dá para comparar até {len(CORES)} produtos por vez. "
                         "Informe os ids, por exemplo: grafico 1 2 3")

    figura, eixo = plt.subplots(figsize=(9, 5))
    eixo.axhline(0, color="#666666", linestyle="--", linewidth=1.2)

    todas_datas, finais, todos_valores = [], [], [0]
    for (produto, historico), cor in zip(itens, CORES):
        datas = [registro["data_hora"] for registro in historico]
        valores = variacao_percentual(historico)
        eixo.plot(datas, valores, linewidth=2, color=cor, solid_capstyle="round",
                  solid_joinstyle="round")
        eixo.plot(datas[-1], valores[-1], marker="o", markersize=8, color=cor,
                  markeredgecolor="white", markeredgewidth=1.5)
        todas_datas += datas
        todos_valores += valores
        finais.append((datas[-1], valores[-1], produto["nome"], cor))

    folga = max((max(todos_valores) - min(todos_valores)) * 0.1, 1)
    minimo, maximo = min(todos_valores) - folga, max(todos_valores) + folga
    # O nome fica no fim de cada linha, com um traço da mesma cor ligando os dois.
    alturas = _afastar([valor for _, valor, _, _ in finais], (maximo - minimo) * 0.1)
    for (data, valor, nome, cor), altura in zip(finais, alturas):
        nome_curto = nome if len(nome) <= 24 else nome[:23] + "…"
        eixo.annotate(f"{nome_curto}\n{formatar_variacao(valor)}", xy=(data, valor),
                      xytext=(1.03, altura), textcoords=eixo.get_yaxis_transform(),
                      va="center", fontsize=9, color="#191919", annotation_clip=False,
                      arrowprops={"arrowstyle": "-", "color": cor, "linewidth": 1})
    eixo.set_ylim(minimo, max(maximo, max(alturas) + folga * 0.5))

    eixo.set_title("Variação do preço desde a primeira consulta", fontsize=13,
                   fontweight="bold", loc="left")
    eixo.yaxis.set_major_formatter(lambda valor, _: f"{valor:+.0f}%".replace("-", "−")
                                   if abs(valor) >= 0.5 else "0%")
    _formatar_datas(eixo, todas_datas)
    eixo.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    eixo.set_axisbelow(True)
    eixo.tick_params(colors="#666666", length=0)
    eixo.spines[["top", "right", "left"]].set_visible(False)
    eixo.spines["bottom"].set_color("#cccccc")
    figura.tight_layout()
    return _salvar(figura, pasta_saida, "comparativo.png")
