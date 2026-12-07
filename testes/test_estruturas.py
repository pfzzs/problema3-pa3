"""Testes das estruturas do núcleo: Fila, HeapMinimo e ordenar.

Uso (da raiz do repositório): python testes/test_estruturas.py
                         ou:  python -m pytest testes

Fora do núcleo é permitido usar sorted/heapq como gabarito.
"""

import heapq
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from final.nucleo.estruturas import Fila, HeapMinimo, ordenar  # noqa: E402


def test_fila_fifo():
    f = Fila()
    assert f.esta_vazia()
    assert f.desenfileirar() is None
    for i in range(5):
        f.enfileirar(i)
    assert len(f) == 5
    assert f.desenfileirar() == 0
    f.enfileirar(5)
    saida = []
    while not f.esta_vazia():
        saida.append(f.desenfileirar())
    assert saida == [1, 2, 3, 4, 5]
    assert f.desenfileirar() is None


def test_heap_com_gabarito():
    random.seed(7)
    h = HeapMinimo()
    gabarito = []
    for _ in range(20000):
        if gabarito and random.random() < 0.4:
            assert h.remover_minimo() == heapq.heappop(gabarito)
        else:
            item = (random.randint(0, 1000), "P%d" % random.randint(0, 50))
            h.inserir(item[0], item[1])
            heapq.heappush(gabarito, item)
        assert len(h) == len(gabarito)
    while gabarito:
        assert h.remover_minimo() == heapq.heappop(gabarito)
    assert h.esta_vazio()
    assert h.remover_minimo() is None


def test_heap_empate_desempata_pelo_valor():
    # Útil para UBSPROX: mesmo tempo -> menor código primeiro.
    h = HeapMinimo()
    h.inserir(5, "UBS_B")
    h.inserir(5, "UBS_A")
    h.inserir(7, "UBS_0")
    assert h.remover_minimo() == (5, "UBS_A")
    assert h.remover_minimo() == (5, "UBS_B")


def test_ordenar_strings_e_pares():
    random.seed(3)
    for n in [0, 1, 2, 3, 7, 8, 9, 100, 1000]:
        v = ["%x" % random.randint(0, 5000) for _ in range(n)]
        original = v[:]
        assert ordenar(v) == sorted(v)
        assert v == original                     # não altera a entrada
    pares = [(random.choice("ABC"), random.choice("XYZ")) for _ in range(500)]
    assert ordenar(pares) == sorted(pares)


def test_ordenar_caractere_por_caractere():
    # Maiúsculas vêm antes de minúsculas e "10" antes de "9" (como strcmp).
    assert ordenar(["b", "B", "a", "10", "9"]) == ["10", "9", "B", "a", "b"]


if __name__ == "__main__":
    testes = [test_fila_fifo, test_heap_com_gabarito,
              test_heap_empate_desempata_pelo_valor,
              test_ordenar_strings_e_pares, test_ordenar_caractere_por_caractere]
    for teste in testes:
        teste()
        print("ok  ", teste.__name__)
    print("todos os %d testes passaram" % len(testes))
