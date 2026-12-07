"""Testes da tabela hash (indice_pontos) e do cadastro de pontos (PONTO).

Uso (da raiz do repositório): python testes/test_indice_pontos.py
                         ou:  python -m pytest testes

Código de teste está fora do núcleo, então aqui PODE usar dict/random:
o dict serve de "gabarito" para conferir a tabela hash própria.
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from final.nucleo.indice_pontos import TabelaHash, NAO_ENCONTRADO  # noqa: E402
from final.nucleo.grafo import GrafoBairro, Ponto  # noqa: E402


def test_basico():
    t = TabelaHash()
    assert t.buscar("A") == NAO_ENCONTRADO
    assert t.inserir("A", 0) is True
    assert t.inserir("B", 1) is True
    assert t.inserir("A", 99) is False          # duplicado não sobrescreve
    assert t.buscar("A") == 0
    assert t.buscar("B") == 1
    assert t.buscar("C") == NAO_ENCONTRADO
    assert t.tamanho == 2


def test_maiusculas_e_minusculas_sao_diferentes():
    t = TabelaHash()
    t.inserir("ubs1", 0)
    t.inserir("UBS1", 1)
    assert t.buscar("ubs1") == 0
    assert t.buscar("UBS1") == 1


def test_redimensionamento_com_gabarito():
    # Insere 50 mil códigos aleatórios (força vários redimensionamentos)
    # e compara tudo com um dict.
    random.seed(42)
    letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
    t = TabelaHash()
    gabarito = {}
    for i in range(50000):
        codigo = "".join(random.choice(letras) for _ in range(random.randint(1, 12)))
        inseriu = t.inserir(codigo, i)
        assert inseriu == (codigo not in gabarito)
        if inseriu:
            gabarito[codigo] = i
    assert t.tamanho == len(gabarito)
    for codigo, valor in gabarito.items():
        assert t.buscar(codigo) == valor
    assert t.buscar("NAOEXISTE123") == gabarito.get("NAOEXISTE123", NAO_ENCONTRADO)


def test_ponto_no_grafo():
    g = GrafoBairro()
    assert g.adicionar_ponto(Ponto("CASA1", False)) is True
    assert g.adicionar_ponto(Ponto("UBS_A", True)) is True
    assert g.adicionar_ponto(Ponto("UBS_A", False)) is False    # DUPLICADO
    assert g.adicionar_ponto(Ponto("CASA1", True)) is False     # DUPLICADO
    assert len(g.pontos) == 2
    assert g.buscar_ponto("UBS_A").eh_ubs is True      # mantém o 1º cadastro
    assert g.buscar_ponto("CASA1").eh_ubs is False
    assert g.buscar_ponto("XYZ") is None
    assert g.buscar_ponto("casa1") is None             # comparação exata
    # indice aponta para a posição do ponto no vetor
    for i in range(len(g.pontos)):
        assert g.pontos[i].indice == i


if __name__ == "__main__":
    testes = [test_basico, test_maiusculas_e_minusculas_sao_diferentes,
              test_redimensionamento_com_gabarito, test_ponto_no_grafo]
    for teste in testes:
        teste()
        print("ok  ", teste.__name__)
    print("todos os %d testes passaram" % len(testes))
