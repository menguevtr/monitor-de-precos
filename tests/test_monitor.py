from datetime import datetime

import pytest

import monitor
from monitor import comando_adicionar, comando_grafico, criar_parser, deve_alertar
from precos.alertas import formatar_reais, montar_mensagem
from precos.armazenamento import Armazenamento
from precos.grafico import (
    _afastar,
    formatar_variacao,
    gerar_grafico,
    gerar_grafico_comparativo,
    variacao_percentual,
)


def produto_exemplo(ultimo_preco=None):
    return {"id": 1, "nome": "Fone", "url": "https://loja.com/fone",
            "preco_alvo": 200.0, "ultimo_preco": ultimo_preco, "menor_preco": None}


def test_alerta_quando_chega_no_alvo_pela_primeira_vez():
    assert deve_alertar(produto_exemplo(ultimo_preco=250.0), 199.0)


def test_nao_alerta_acima_do_alvo():
    assert not deve_alertar(produto_exemplo(ultimo_preco=250.0), 210.0)


def test_nao_repete_alerta_com_mesmo_preco():
    assert not deve_alertar(produto_exemplo(ultimo_preco=190.0), 190.0)


def test_alerta_de_novo_se_cair_mais():
    assert deve_alertar(produto_exemplo(ultimo_preco=190.0), 180.0)


def test_formatar_reais():
    assert formatar_reais(1299.9) == "R$ 1.299,90"
    assert "R$ 199,00" in montar_mensagem(produto_exemplo(), 199.0)


def test_armazenamento_e_historico(tmp_path):
    banco = Armazenamento(tmp_path)
    produto = banco.adicionar_produto("Fone", "https://loja.com/fone", 200.0)

    banco.registrar_preco(produto, 250.0, datetime(2026, 11, 1, 9))
    banco.registrar_preco(produto, 199.0, datetime(2026, 11, 2, 9))
    banco.atualizar_preco(produto["id"], 250.0)
    banco.atualizar_preco(produto["id"], 199.0)

    salvo = banco.carregar_produtos()[0]
    assert salvo["ultimo_preco"] == 199.0
    assert salvo["menor_preco"] == 199.0
    assert [h["preco"] for h in banco.historico(produto["id"])] == [250.0, 199.0]

    caminho = gerar_grafico(salvo, banco.historico(produto["id"]), tmp_path / "graficos")
    assert caminho.exists()


def test_nao_adiciona_url_repetida(tmp_path):
    banco = Armazenamento(tmp_path)
    banco.adicionar_produto("Fone", "https://loja.com/fone", 200.0)
    try:
        banco.adicionar_produto("Fone de novo", "https://loja.com/fone", 150.0)
    except ValueError:
        return
    raise AssertionError("Deveria ter recusado a URL repetida")


def test_comando_adicionar_avisa_produto_repetido(tmp_path, monkeypatch, capsys):
    consultas = []
    monkeypatch.setattr(monitor, "buscar_preco",
                        lambda url, seletor: consultas.append(url) or 100.0)
    banco = Armazenamento(tmp_path)
    args = criar_parser().parse_args(
        ["adicionar", "Fone", "https://loja.com/fone", "--alvo", "80"])

    assert comando_adicionar(args, banco) == 0
    capsys.readouterr()
    assert comando_adicionar(args, banco) == 1

    assert '"Fone" (id 1)' in capsys.readouterr().out
    assert len(consultas) == 1  # não acessa a loja de novo
    assert len(banco.carregar_produtos()) == 1
    assert len(banco.historico(1)) == 1


def test_variacao_percentual_e_formato():
    historico = [{"preco": 200.0}, {"preco": 150.0}, {"preco": 220.0}]
    assert variacao_percentual(historico) == pytest.approx([0, -25, 10])
    assert formatar_variacao(-25) == "−25,0%"
    assert formatar_variacao(7.53) == "+7,5%"
    assert formatar_variacao(-0.01) == "0,0%"


def test_rotulos_do_grafico_nao_se_sobrepoem():
    assert _afastar([5, 0, 1], 2) == [5, 0, 2]


@pytest.mark.parametrize("argumentos, arquivo", [
    ([], "comparativo.png"),
    (["1", "2"], "comparativo.png"),
    (["1"], "produto_1.png"),
    (["1", "1", "2"], "comparativo.png"),
])
def test_comando_grafico(tmp_path, argumentos, arquivo):
    banco = Armazenamento(tmp_path)
    for nome in ("Fone", "Teclado", "Sem histórico"):
        produto = banco.adicionar_produto(nome, f"https://loja.com/{nome}", 200.0)
        if nome != "Sem histórico":
            banco.registrar_preco(produto, 250.0, datetime(2026, 11, 1, 9))
            banco.registrar_preco(produto, 199.0, datetime(2026, 11, 9, 9))

    args = criar_parser().parse_args(["grafico", *argumentos])
    assert comando_grafico(args, banco) == 0
    assert [a.name for a in (tmp_path / "graficos").iterdir()] == [arquivo]


def test_comando_grafico_recusa_id_que_nao_existe(tmp_path):
    args = criar_parser().parse_args(["grafico", "9"])
    assert comando_grafico(args, Armazenamento(tmp_path)) == 1


def test_comparativo_recusa_sem_historico_e_produtos_demais(tmp_path):
    with pytest.raises(ValueError):
        gerar_grafico_comparativo([(produto_exemplo(), [])], tmp_path)
    historico = [{"data_hora": datetime(2026, 11, 1), "preco": 10.0}]
    with pytest.raises(ValueError):
        gerar_grafico_comparativo([(produto_exemplo(), historico)] * 9, tmp_path)
