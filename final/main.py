"""Versão final - ponto de entrada.

Uso (da raiz do repositório): python final/main.py <arquivo-entrada>

[R1] 1. Lê o arquivo inteiro ANTES de executar (exigência do enunciado).
     2. Executa as operações, guardando as respostas em uma lista.
     3. Escreve as respostas na saída padrão e o tempo gasto somente com as
        operações na saída de erro, como "TEMPO_MS valor".
"""

import os
import sys
import time

# Quando rodamos "python final/main.py", o Python só enxerga a pasta final/,
# e os imports "from final.nucleo ..." falhariam (ModuleNotFoundError).
# Colocamos a raiz do repositório no caminho de busca de módulos.
RAIZ_REPOSITORIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ_REPOSITORIO not in sys.path:
    sys.path.insert(0, RAIZ_REPOSITORIO)

from final.nucleo import grafo as modulo_grafo  # noqa: E402
from final.nucleo import algoritmos  # noqa: E402
from final.nucleo.estruturas import ordenar  # noqa: E402
from final import entrada_saida  # noqa: E402


def buscar_trecho(grafo, codigo_a, codigo_b):
    """Localiza um trecho entre dois pontos, independentemente do sentido."""

    origem = grafo.buscar_ponto(codigo_a)
    destino = grafo.buscar_ponto(codigo_b)

    if origem is None or destino is None:
        return None

    for trecho in origem.conexoes:
        conecta_pontos = (
            (trecho.ponto_origem == origem and trecho.ponto_destino == destino)
            or
            (trecho.ponto_origem == destino and trecho.ponto_destino == origem)
        )

        if conecta_pontos:
            return trecho

    return None


def executar_operacao(grafo, partes):
    """Interpreta e executa uma operação do arquivo de entrada."""

    if len(partes) == 0:
        return []

    comando = partes[0].upper()

    if comando == "PONTO":

        if len(partes) not in (2, 3):
            return []

        # [R3] Uma única consulta à tabela hash: adicionar_ponto já
        # devolve False quando o código existe, e aí o ponto mantém o tipo
        # do primeiro cadastro.
        codigo = partes[1]
        eh_ubs = len(partes) == 3 and partes[2] == "UBS"

        ponto = modulo_grafo.Ponto(codigo, eh_ubs)

        if not grafo.adicionar_ponto(ponto):
            return ["DUPLICADO"]

        return ["OK"]


    elif comando == "TRECHO":

        if len(partes) != 4:
            return []

        codigo_a = partes[1]
        codigo_b = partes[2]

        try:
            minutos = int(partes[3])
        except ValueError:
            return ["INVALIDO"]

        if (
            grafo.buscar_ponto(codigo_a) is None
            or grafo.buscar_ponto(codigo_b) is None
        ):
            return ["NAOEXISTE"]

        if codigo_a == codigo_b or minutos <= 0:
            return ["INVALIDO"]

        if buscar_trecho(grafo, codigo_a, codigo_b) is not None:
            return ["DUPLICADO"]

        grafo.adicionar_trecho(codigo_a, codigo_b, minutos)

        return ["OK"]

    elif comando == "ALAGA":

        if len(partes) != 3:
            return []

        trecho = buscar_trecho(grafo, partes[1], partes[2])

        if trecho is None:
            return ["NAOEXISTE"]

        if not trecho.disponibilidade:
            return ["JA"]

        grafo.alterar_disponibilidade(
            partes[1], partes[2], False
        )

        return ["OK"]

    elif comando == "LIBERA":

        if len(partes) != 3:
            return []

        trecho = buscar_trecho(grafo, partes[1], partes[2])

        if trecho is None:
            return ["NAOEXISTE"]

        if trecho.disponibilidade:
            return ["JA"]

        grafo.alterar_disponibilidade(
            partes[1], partes[2], True
        )

        return ["OK"]

    elif comando == "PASSOS":

        if len(partes) != 3:
            return []

        origem = grafo.buscar_ponto(partes[1])
        destino = grafo.buscar_ponto(partes[2])

        if origem is None or destino is None:
            return ["NAOEXISTE"]

        resultado = algoritmos.bfs(
            grafo, partes[1], partes[2]
        )

        if resultado == -1:
            return ["SEMCAMINHO"]

        return [str(resultado)]

    elif comando == "TEMPO":

        if len(partes) != 3:
            return []

        origem = grafo.buscar_ponto(partes[1])
        destino = grafo.buscar_ponto(partes[2])

        if origem is None or destino is None:
            return ["NAOEXISTE"]

        tempo, rota = algoritmos.dijkstra(
            grafo, partes[1], partes[2]
        )

        if tempo == -1:
            return ["SEMCAMINHO"]

        return [str(tempo)]

    elif comando == "ROTA":

        if len(partes) != 3:
            return []

        origem = grafo.buscar_ponto(partes[1])
        destino = grafo.buscar_ponto(partes[2])

        if origem is None or destino is None:
            return ["NAOEXISTE"]

        tempo, rota = algoritmos.dijkstra(
            grafo, partes[1], partes[2]
        )

        if tempo == -1 or rota is None:
            return ["SEMCAMINHO"]

        resposta = str(tempo) + " " + " ".join(rota)

        return [resposta]

    elif comando == "UBSPROX":

        if len(partes) != 2:
            return []

        origem = grafo.buscar_ponto(partes[1])

        if origem is None:
            return ["NAOEXISTE"]

        ubs, tempo, rota = algoritmos.ubs_mais_proxima(
            grafo, partes[1]
        )

        if ubs is None:
            return ["NENHUMA"]

        return [str(ubs) + " " + str(tempo)]

    elif comando == "ISOLADOS":

        isolados = algoritmos.pontos_isolados(grafo)

        # [R2] merge sort próprio: O(n log n) em vez do O(n²) da seleção
        isolados = ordenar(isolados)

        respostas = [str(len(isolados))]

        for codigo in isolados:
            respostas.append(codigo)

        return respostas

    return []


def main():

    # [R1] O arquivo vem como argumento (executar.txt:
    # "python final/main.py <arquivo-entrada>") e é lido inteiro antes de
    # começar a contar o tempo.
    if len(sys.argv) < 2:
        sys.stderr.write("uso: python final/main.py <arquivo-entrada>\n")
        sys.exit(1)

    operacoes = entrada_saida.ler_operacoes(sys.argv[1])

    grafo = modulo_grafo.GrafoBairro()

    respostas = []

    inicio = time.perf_counter()

    for partes in operacoes:

        resultado = executar_operacao(grafo, partes)

        for resposta in resultado:
            respostas.append(resposta)

    fim = time.perf_counter()

    # Escreve tudo de uma vez (um print por resposta é lento em cargas grandes).
    entrada_saida.escrever_respostas(respostas)
    entrada_saida.escrever_tempo((fim - inicio) * 1000)


if __name__ == "__main__":
    main()
