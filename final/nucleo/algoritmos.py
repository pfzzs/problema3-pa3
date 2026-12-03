from final.nucleo import grafo
from final.nucleo import grafo as modulo_grafo

class Fila:

    def __init__(self):
        self.elementos = []

    def enfileirar(self, elemento):
        self.elementos.append(elemento)


    def desenfileirar(self):
        if self.esta_vazia():
            return None

        return self.elementos.pop(0)


    def esta_vazia(self):
        return len(self.elementos) == 0

def bfs(grafo, codigo_origem, codigo_destino):

    origem = grafo.buscar_ponto(codigo_origem)
    destino = grafo.buscar_ponto(codigo_destino)

    if origem is None or destino is None:
        return -1

    fila = Fila()
    visitados = []
    distancias = []

    fila.enfileirar(origem)
    visitados.append(origem)
    distancias.append(0)

    while not fila.esta_vazia():

        ponto_atual = fila.desenfileirar()

        indice = visitados.index(ponto_atual)
        distancia_atual = distancias[indice]

        if ponto_atual == destino:
            return distancia_atual

        for trecho in ponto_atual.conexoes:

            if not trecho.disponibilidade:
                continue

            if ponto_atual == trecho.ponto_origem:
                proximo_ponto = trecho.ponto_destino
            else:
                proximo_ponto = trecho.ponto_origem

            if proximo_ponto not in visitados:

                visitados.append(proximo_ponto)
                distancias.append(distancia_atual + 1)

                fila.enfileirar(proximo_ponto)

    return -1


def bfs_rota(grafo, codigo_origem, codigo_destino):

    origem = grafo.buscar_ponto(codigo_origem)
    destino = grafo.buscar_ponto(codigo_destino)

    if origem is None or destino is None:
        return None

    fila = Fila()

    pontos_visitados = []
    predecessores = []

    fila.enfileirar(origem)
    pontos_visitados.append(origem)
    predecessores.append(None)

    while not fila.esta_vazia():

        ponto_atual = fila.desenfileirar()

        if ponto_atual == destino:
            break

        for trecho in ponto_atual.conexoes:

            # Ignora trechos alagados
            if not trecho.disponibilidade:
                continue

            # Identifica o outro ponto da conexão
            if ponto_atual == trecho.ponto_origem:
                proximo_ponto = trecho.ponto_destino
            else:
                proximo_ponto = trecho.ponto_origem

            # Verifica se já foi visitado
            if proximo_ponto not in pontos_visitados:

                pontos_visitados.append(proximo_ponto)
                predecessores.append(ponto_atual)

                fila.enfileirar(proximo_ponto)

    # Verifica se o destino foi encontrado
    if destino not in pontos_visitados:
        return None

    # Reconstrói a rota
    rota = []
    ponto_atual = destino

    while ponto_atual is not None:

        rota.append(ponto_atual.codigo)

        indice = pontos_visitados.index(ponto_atual)
        ponto_atual = predecessores[indice]

    # Inverte a rota para apresentar origem -> destino
    rota.reverse()

    return rota


def dijkstra(grafo, codigo_origem, codigo_destino):
    origem = grafo.buscar_ponto(codigo_origem)
    destino = grafo.buscar_ponto(codigo_destino)

    if origem is None or destino is None:
        return -1, None

    pontos = grafo.pontos
    quantidade = len(pontos)

    indice_origem = pontos.index(origem)
    indice_destino = pontos.index(destino)

    distancias = [float("inf")] * quantidade
    predecessores = [None] * quantidade
    finalizados = [False] * quantidade

    distancias[indice_origem] = 0

    for _ in range(quantidade):

        indice_menor = -1
        menor_distancia = float("inf")

        for i in range(quantidade):
            if not finalizados[i] and distancias[i] < menor_distancia:
                menor_distancia = distancias[i]
                indice_menor = i

        if indice_menor == -1:
            break

        ponto_atual = pontos[indice_menor]
        finalizados[indice_menor] = True


        if indice_menor == indice_destino:
            break

        for trecho in ponto_atual.conexoes:

            if not trecho.disponibilidade:
                continue

            if ponto_atual == trecho.ponto_origem:
                proximo_ponto = trecho.ponto_destino
            else:
                proximo_ponto = trecho.ponto_origem

            indice_proximo = pontos.index(proximo_ponto)

            if finalizados[indice_proximo]:
                continue

            novo_tempo = (
                distancias[indice_menor] + trecho.minutos
            )

            if novo_tempo < distancias[indice_proximo]:
                distancias[indice_proximo] = novo_tempo
                predecessores[indice_proximo] = ponto_atual


    if distancias[indice_destino] == float("inf"):
        return -1, None

    rota = []
    ponto_atual = destino

    while ponto_atual is not None:
        rota.append(ponto_atual.codigo)

        indice_atual = pontos.index(ponto_atual)
        ponto_atual = predecessores[indice_atual]

    rota.reverse()

    return distancias[indice_destino], rota


def ubs_mais_proxima(grafo, codigo_origem):
    origem = grafo.buscar_ponto(codigo_origem)

    if origem is None:
        return None, -1, None

    pontos = grafo.pontos
    quantidade = len(pontos)

    indice_origem = pontos.index(origem)

    distancias = [float("inf")] * quantidade
    predecessores = [None] * quantidade
    finalizados = [False] * quantidade

    distancias[indice_origem] = 0

    for _ in range(quantidade):

        indice_menor = -1
        menor_distancia = float("inf")

        for i in range(quantidade):
            if not finalizados[i] and distancias[i] < menor_distancia:
                menor_distancia = distancias[i]
                indice_menor = i


        if indice_menor == -1:
            break

        ponto_atual = pontos[indice_menor]
        finalizados[indice_menor] = True

        if ponto_atual.eh_ubs:

            rota = []
            ponto_rota = ponto_atual

            while ponto_rota is not None:
                rota.append(ponto_rota.codigo)

                indice_rota = pontos.index(ponto_rota)
                ponto_rota = predecessores[indice_rota]

            rota.reverse()

            return (
                ponto_atual.codigo,
                distancias[indice_menor],
                rota
            )

        for trecho in ponto_atual.conexoes:

            if not trecho.disponibilidade:
                continue

            if ponto_atual == trecho.ponto_origem:
                proximo_ponto = trecho.ponto_destino
            else:
                proximo_ponto = trecho.ponto_origem

            indice_proximo = pontos.index(proximo_ponto)

            if finalizados[indice_proximo]:
                continue

            novo_tempo = distancias[indice_menor] + trecho.minutos

            if novo_tempo < distancias[indice_proximo]:
                distancias[indice_proximo] = novo_tempo
                predecessores[indice_proximo] = ponto_atual

    # Nenhuma UBS foi encontrada.
    return None, -1, None


def pontos_isolados(grafo):
    pontos = grafo.pontos

    fila = Fila()
    visitados = []

    # Adiciona todas as UBS à fila.
    for ponto in pontos:
        if ponto.eh_ubs:
            fila.enfileirar(ponto)
            visitados.append(ponto)

    # Explora os caminhos disponíveis a partir das UBS.
    while not fila.esta_vazia():

        ponto_atual = fila.desenfileirar()

        for trecho in ponto_atual.conexoes:

            if not trecho.disponibilidade:
                continue

            # Identifica o outro extremo do trecho.
            if ponto_atual == trecho.ponto_origem:
                proximo_ponto = trecho.ponto_destino
            else:
                proximo_ponto = trecho.ponto_origem

            if proximo_ponto not in visitados:
                visitados.append(proximo_ponto)
                fila.enfileirar(proximo_ponto)

    # Os pontos não alcançados por nenhuma UBS são isolados.
    isolados = []

    for ponto in pontos:
        if ponto not in visitados:
            isolados.append(ponto.codigo)

    return isolados



if __name__ == "__main__":
    grafo = modulo_grafo.GrafoBairro()

    grafo.adicionar_ponto(modulo_grafo.Ponto("A1", False))
    grafo.adicionar_ponto(modulo_grafo.Ponto("A2", False))
    grafo.adicionar_ponto(modulo_grafo.Ponto("A3", False))
    grafo.adicionar_ponto(modulo_grafo.Ponto("B1", False))
    grafo.adicionar_ponto(modulo_grafo.Ponto("B2", False))
    grafo.adicionar_ponto(modulo_grafo.Ponto("UBS1", True))

    grafo.adicionar_trecho("A1", "A2", 3)
    grafo.adicionar_trecho("A2", "A3", 4)
    grafo.adicionar_trecho("A3", "UBS1", 2)

    grafo.adicionar_trecho("B1", "B2", 5)

    print("Pontos isolados:", pontos_isolados(grafo))
