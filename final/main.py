
import sys
import time

from final.nucleo import grafo as modulo_grafo
from final.nucleo import algoritmos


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


def ordenar_codigos(codigos):
    """Ordena os códigos sem utilizar sorted() ou list.sort()."""

    resultado = codigos[:]

    for i in range(len(resultado)):
        menor = i

        for j in range(i + 1, len(resultado)):
            if resultado[j] < resultado[menor]:
                menor = j

        resultado[i], resultado[menor] = resultado[menor], resultado[i]

    return resultado


def executar_operacao(grafo, partes):
    """Interpreta e executa uma operação do arquivo de entrada."""

    if len(partes) == 0:
        return []

    comando = partes[0].upper()

    if comando == "PONTO":

        if len(partes) not in (2, 3):
            return []

        codigo = partes[1]
        eh_ubs = len(partes) == 3 and partes[2].upper() == "UBS"

        if grafo.buscar_ponto(codigo) is not None:
            return ["DUPLICADO"]

        ponto = modulo_grafo.Ponto(codigo, eh_ubs)
        grafo.adicionar_ponto(ponto)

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

        isolados = ordenar_codigos(isolados)

        respostas = [str(len(isolados))]

        for codigo in isolados:
            respostas.append(codigo)

        return respostas

    return []


def main():

    linhas = sys.stdin.readlines()

    operacoes = []

    for linha in linhas:

        linha = linha.strip()

        if linha == "":
            continue

        if linha.startswith("#"):
            continue

        partes = linha.split()

        operacoes.append(partes)

    grafo = modulo_grafo.GrafoBairro()

    respostas = []

    inicio = time.perf_counter()

    for partes in operacoes:

        resultado = executar_operacao(grafo, partes)

        for resposta in resultado:
            respostas.append(resposta)

    fim = time.perf_counter()

    for resposta in respostas:
        print(resposta)

    tempo_ms = (fim - inicio) * 1000

    print(
        f"TEMPO_MS {tempo_ms:.3f}",
        file=sys.stderr
    )


if __name__ == "__main__":
    main()
