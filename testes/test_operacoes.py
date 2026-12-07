"""Testes de contrato de R1 (PONTO), R2 (TRECHO) e R3 (ALAGA/LIBERA).

Uso (da raiz do repositório): python testes/test_operacoes.py
                         ou:  python -m pytest testes

Cada teste executa operações como se viessem do arquivo de entrada e
confere a resposta exata do contrato.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from final.main import executar_operacao  # noqa: E402
from final.nucleo.grafo import GrafoBairro  # noqa: E402


def rodar(grafo, linha):
    """Executa uma linha e devolve a resposta (uma string)."""
    respostas = executar_operacao(grafo, linha.split())
    assert len(respostas) == 1, (linha, respostas)
    return respostas[0]


def grafo_com_pontos(*codigos):
    g = GrafoBairro()
    for codigo in codigos:
        assert rodar(g, "PONTO " + codigo) == "OK"
    return g


# ---------------------------------------------------------------- R1 PONTO

def test_ponto_ok_e_duplicado_mantem_primeiro_tipo():
    g = GrafoBairro()
    assert rodar(g, "PONTO CASA1") == "OK"
    assert rodar(g, "PONTO UBS_A UBS") == "OK"
    assert rodar(g, "PONTO CASA1 UBS") == "DUPLICADO"
    assert rodar(g, "PONTO UBS_A") == "DUPLICADO"
    assert g.buscar_ponto("CASA1").eh_ubs is False
    assert g.buscar_ponto("UBS_A").eh_ubs is True


def test_ponto_codigo_comparado_caractere_por_caractere():
    g = GrafoBairro()
    assert rodar(g, "PONTO casa1") == "OK"
    assert rodar(g, "PONTO CASA1") == "OK"            # outro ponto
    assert rodar(g, "PONTO x ubs") == "OK"
    assert g.buscar_ponto("x").eh_ubs is False         # só "UBS" marca UBS


# --------------------------------------------------------------- R2 TRECHO

def test_trecho_ok_e_bidirecional():
    g = grafo_com_pontos("A", "B")
    assert rodar(g, "TRECHO A B 5") == "OK"
    assert rodar(g, "TRECHO A B 7") == "DUPLICADO"
    assert rodar(g, "TRECHO B A 7") == "DUPLICADO"     # mesmo trecho, outro sentido
    assert g.buscar_trecho("B", "A") is g.buscar_trecho("A", "B")
    assert g.buscar_trecho("A", "B").minutos == 5      # mantém o primeiro


def test_trecho_naoexiste():
    g = grafo_com_pontos("A")
    assert rodar(g, "TRECHO A X 5") == "NAOEXISTE"
    assert rodar(g, "TRECHO X A 5") == "NAOEXISTE"
    assert rodar(g, "TRECHO a A 5") == "NAOEXISTE"     # "a" não é "A"


def test_trecho_invalido():
    g = grafo_com_pontos("A", "B")
    assert rodar(g, "TRECHO A A 5") == "INVALIDO"
    assert rodar(g, "TRECHO A B 0") == "INVALIDO"
    assert rodar(g, "TRECHO A B -3") == "INVALIDO"
    assert rodar(g, "TRECHO A B 4") == "OK"            # INVALIDO não cadastrou nada


def test_trecho_ordem_das_verificacoes():
    # NAOEXISTE vem antes de INVALIDO, e INVALIDO antes de DUPLICADO.
    g = grafo_com_pontos("A", "B")
    assert rodar(g, "TRECHO X X 0") == "NAOEXISTE"
    assert rodar(g, "TRECHO A X 0") == "NAOEXISTE"
    assert rodar(g, "TRECHO A X abc") == "NAOEXISTE"
    assert rodar(g, "TRECHO A B 5") == "OK"
    assert rodar(g, "TRECHO A B 0") == "INVALIDO"      # existe, mas 0 é INVALIDO
    assert rodar(g, "TRECHO B A -1") == "INVALIDO"


def test_trecho_ponto_com_muitos_trechos():
    # buscar_trecho percorre o ponto de menor grau; testa os dois lados.
    g = grafo_com_pontos("CENTRO", *["P%d" % i for i in range(50)])
    for i in range(50):
        assert rodar(g, "TRECHO CENTRO P%d %d" % (i, i + 1)) == "OK"
    assert rodar(g, "TRECHO P49 CENTRO 1") == "DUPLICADO"
    assert rodar(g, "TRECHO CENTRO P0 1") == "DUPLICADO"
    assert rodar(g, "TRECHO P0 P1 1") == "OK"
    assert g.buscar_trecho("P1", "P0").minutos == 1
    assert g.buscar_trecho("P1", "P2") is None


# -------------------------------------------------------- R3 ALAGA / LIBERA

def test_alaga_libera_ciclo_completo():
    g = grafo_com_pontos("A", "B")
    rodar(g, "TRECHO A B 5")
    assert rodar(g, "LIBERA A B") == "JA"              # nasce liberado
    assert rodar(g, "ALAGA A B") == "OK"
    assert rodar(g, "ALAGA A B") == "JA"
    assert rodar(g, "ALAGA B A") == "JA"               # sentido não importa
    assert rodar(g, "LIBERA B A") == "OK"
    assert rodar(g, "LIBERA A B") == "JA"
    assert rodar(g, "ALAGA B A") == "OK"


def test_alaga_libera_naoexiste():
    g = grafo_com_pontos("A", "B", "C")
    rodar(g, "TRECHO A B 5")
    assert rodar(g, "ALAGA A C") == "NAOEXISTE"        # pontos existem, trecho não
    assert rodar(g, "LIBERA A C") == "NAOEXISTE"
    assert rodar(g, "ALAGA A X") == "NAOEXISTE"        # ponto não existe
    assert rodar(g, "LIBERA X Y") == "NAOEXISTE"


def test_alagado_continua_no_mapa_e_bloqueia_caminho():
    g = grafo_com_pontos("A", "B")
    rodar(g, "TRECHO A B 5")
    rodar(g, "ALAGA A B")
    assert rodar(g, "TRECHO A B 9") == "DUPLICADO"     # continua no mapa
    assert rodar(g, "TEMPO A B") == "SEMCAMINHO"       # mas não pode ser usado
    assert rodar(g, "PASSOS B A") == "SEMCAMINHO"
    rodar(g, "LIBERA A B")
    assert rodar(g, "TEMPO A B") == "5"


def test_alaga_so_afeta_o_trecho_certo():
    g = grafo_com_pontos("A", "B", "C")
    rodar(g, "TRECHO A B 5")
    rodar(g, "TRECHO B C 2")
    rodar(g, "TRECHO A C 10")
    rodar(g, "ALAGA A B")
    assert rodar(g, "TEMPO A B") == "12"               # A-C-B
    assert rodar(g, "ALAGA B C") == "OK"
    assert rodar(g, "ALAGA A C") == "OK"
    assert rodar(g, "TEMPO A C") == "SEMCAMINHO"


if __name__ == "__main__":
    testes = [valor for nome, valor in list(globals().items())
              if nome.startswith("test_")]
    for teste in testes:
        teste()
        print("ok  ", teste.__name__)
    print("todos os %d testes passaram" % len(testes))
