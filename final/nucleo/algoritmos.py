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


if __name__ == "__main__":

    grafo = modulo_grafo.GrafoBairro()

    a1 = modulo_grafo.Ponto("A1", False)
    a2 = modulo_grafo.Ponto("A2", False)
    a3 = modulo_grafo.Ponto("A3", False)
    b1 = modulo_grafo.Ponto("B1", False)

    grafo.adicionar_ponto(a1)
    grafo.adicionar_ponto(a2)
    grafo.adicionar_ponto(a3)
    grafo.adicionar_ponto(b1)

    grafo.adicionar_trecho("A1", "A2", 5)
    grafo.adicionar_trecho("A2", "A3", 3)
    grafo.adicionar_trecho("A2", "B1", 4)

    print("Pontos cadastrados:", len(grafo.pontos))

    print("Conexões A1:", len(a1.conexoes))
    print("Conexões A2:", len(a2.conexoes))
    print("Conexões A3:", len(a3.conexoes))
    print("Conexões B1:", len(b1.conexoes))

    print("A1 até A3:", bfs(grafo, "A1", "A3"))
    print("A1 até B1:", bfs(grafo, "A1", "B1"))
    print("A1 até A1:", bfs(grafo, "A1", "A1"))

    grafo.alterar_disponibilidade("A2", "A3", False)

    print("A1 até A3 após alagamento:", bfs(grafo, "A1", "A3"))
    print("A1 até B1 após alagamento:", bfs(grafo, "A1", "B1"))
