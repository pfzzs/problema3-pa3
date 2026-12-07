from final.nucleo import grafo
from final.nucleo import grafo as modulo_grafo

# A Fila foi para estruturas.py com a mesma interface
# (enfileirar / desenfileirar / esta_vazia), mas com desenfileirar O(1):
# a versão anterior usava pop(0), que desloca o vetor inteiro (O(n)).
from final.nucleo.estruturas import Fila

# [OTIMIZACAO 07/12 - Pedro] import novo: heap de mínimo para o Dijkstra.
from final.nucleo.estruturas import HeapMinimo

# =============================================================================
# [OTIMIZACAO 07/12 - Pedro] RESUMO DAS ALTERAÇÕES NESTE ARQUIVO
#
# Problema medido com as cargas do professor: com 5.000 pontos a final levava
# 98 s (mais que a alternativa, 61 s) e com 20.000 não terminava em 5 min.
#
# Causa: três buscas lineares escondidas, repetidas dentro dos laços, que
# deixavam cada consulta O(n²) (n = número de pontos):
#   1. pontos.index(ponto)     -> percorre todos os pontos para achar a posição
#   2. x in visitados (lista)  -> percorre a lista de visitados
#   3. Dijkstra procurando o menor ponto não finalizado em TODOS os pontos
#
# Trocas (os algoritmos continuam os mesmos: BFS e Dijkstra):
#   1. pontos.index(ponto)  -> ponto.indice (posição guardada no cadastro)
#   2. lista de visitados   -> vetor de tamanho n indexado por ponto.indice
#   3. laço do menor        -> HeapMinimo (nucleo/estruturas.py), O(log n)
#
# Nomes, parâmetros e retornos das funções NÃO mudaram (main.py não muda).
# bfs_rota não foi alterada (não é usada por nenhuma operação).
#
# Resultado medido: carga de 50.000 pontos em ~9 s; respostas iguais às da
# alternativa nas cargas de 1.000 e 5.000 e ao arquivo pequeno do professor.
# =============================================================================


def _inverter(vetor):
    # [OTIMIZACAO 07/12 - Pedro] função nova; substitui rota.reverse().
    # Motivo: evitar método pronto da linguagem no núcleo (regra do enunciado).
    i = 0
    j = len(vetor) - 1
    while i < j:
        vetor[i], vetor[j] = vetor[j], vetor[i]
        i += 1
        j -= 1


def bfs(grafo, codigo_origem, codigo_destino):

    origem = grafo.buscar_ponto(codigo_origem)
    destino = grafo.buscar_ponto(codigo_destino)

    if origem is None or destino is None:
        return -1

    fila = Fila()

    # [OTIMIZACAO 07/12 - Pedro] antes: visitados = [] e distancias = [],
    # listas que cresciam durante a busca.
    # Motivo: "in visitados" e "visitados.index" percorriam a lista toda.
    # Agora: um vetor do tamanho do mapa, -1 = ainda não visitado.
    distancias = [-1] * len(grafo.pontos)

    fila.enfileirar(origem)
    distancias[origem.indice] = 0           # [OTIMIZACAO 07/12 - Pedro] antes: visitados.append / distancias.append

    while not fila.esta_vazia():

        ponto_atual = fila.desenfileirar()

        # [OTIMIZACAO 07/12 - Pedro] antes: indice = visitados.index(ponto_atual)
        # Motivo: index() é O(n); ponto.indice é O(1).
        distancia_atual = distancias[ponto_atual.indice]

        if ponto_atual == destino:
            return distancia_atual

        for trecho in ponto_atual.conexoes:

            if not trecho.disponibilidade:
                continue

            if ponto_atual == trecho.ponto_origem:
                proximo_ponto = trecho.ponto_destino
            else:
                proximo_ponto = trecho.ponto_origem

            # [OTIMIZACAO 07/12 - Pedro] antes: if proximo_ponto not in visitados:
            # Motivo: "in" em lista é O(n); leitura no vetor é O(1).
            if distancias[proximo_ponto.indice] == -1:

                distancias[proximo_ponto.indice] = distancia_atual + 1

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

    # [OTIMIZACAO 07/12 - Pedro] antes: pontos.index(origem) / pontos.index(destino)
    # Motivo: index() percorre todos os pontos (O(n)); ponto.indice é O(1).
    indice_origem = origem.indice
    indice_destino = destino.indice

    distancias = [float("inf")] * quantidade
    predecessores = [None] * quantidade
    finalizados = [False] * quantidade

    distancias[indice_origem] = 0

    # [OTIMIZACAO 07/12 - Pedro] antes: "for _ in range(quantidade)" com um
    # laço interno "for i in range(quantidade)" procurando o menor ponto não
    # finalizado.
    # Motivo: isso custa n passos por ponto, n² no total (2,5 bilhões com
    # 50.000 pontos). O heap devolve o menor em O(log n).
    # Quando um ponto melhora, ele entra de novo no heap; a entrada antiga é
    # ignorada ao sair, porque o ponto já está finalizado (remoção preguiçosa).
    heap = HeapMinimo()
    heap.inserir(0, indice_origem)

    while not heap.esta_vazio():

        menor_distancia, indice_menor = heap.remover_minimo()

        if finalizados[indice_menor]:
            continue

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

            # [OTIMIZACAO 07/12 - Pedro] antes: pontos.index(proximo_ponto)
            # Motivo: era O(n) e rodava para CADA trecho examinado.
            indice_proximo = proximo_ponto.indice

            if finalizados[indice_proximo]:
                continue

            novo_tempo = (
                distancias[indice_menor] + trecho.minutos
            )

            if novo_tempo < distancias[indice_proximo]:
                distancias[indice_proximo] = novo_tempo
                predecessores[indice_proximo] = ponto_atual
                heap.inserir(novo_tempo, indice_proximo)   # [OTIMIZACAO 07/12 - Pedro] linha nova: candidato vai para o heap


    if distancias[indice_destino] == float("inf"):
        return -1, None

    rota = []
    ponto_atual = destino

    while ponto_atual is not None:
        rota.append(ponto_atual.codigo)

        # [OTIMIZACAO 07/12 - Pedro] antes: pontos.index(ponto_atual)
        # Motivo: O(n) por ponto da rota; ponto.indice é O(1).
        indice_atual = ponto_atual.indice
        ponto_atual = predecessores[indice_atual]

    _inverter(rota)     # [OTIMIZACAO 07/12 - Pedro] antes: rota.reverse() (método pronto)

    return distancias[indice_destino], rota


def ubs_mais_proxima(grafo, codigo_origem):
    origem = grafo.buscar_ponto(codigo_origem)

    if origem is None:
        return None, -1, None

    pontos = grafo.pontos
    quantidade = len(pontos)

    # [OTIMIZACAO 07/12 - Pedro] antes: pontos.index(origem). Motivo: O(n).
    indice_origem = origem.indice

    distancias = [float("inf")] * quantidade
    predecessores = [None] * quantidade
    finalizados = [False] * quantidade

    distancias[indice_origem] = 0

    # [OTIMIZACAO 07/12 - Pedro] antes: laço sobre todos os pontos para achar
    # o menor (O(n²) no total). Mesma troca do dijkstra: HeapMinimo.
    heap = HeapMinimo()
    heap.inserir(0, indice_origem)

    # [OTIMIZACAO 07/12 - Pedro] variável nova: UBS escolhida até agora.
    # Motivo (CORREÇÃO DO CONTRATO): antes a função retornava a PRIMEIRA UBS
    # que saía da busca; no empate de tempo isso dava a UBS cadastrada
    # primeiro. O enunciado pede, no empate, a de MENOR CÓDIGO. Agora a busca
    # continua até esgotar os pontos com o mesmo tempo e compara os códigos.
    indice_ubs = -1

    while not heap.esta_vazio():

        menor_distancia, indice_menor = heap.remover_minimo()

        if finalizados[indice_menor]:
            continue

        # [OTIMIZACAO 07/12 - Pedro] linha nova: já passou do tempo da melhor
        # UBS encontrada, então nenhuma outra UBS empata com ela.
        if indice_ubs != -1 and menor_distancia > distancias[indice_ubs]:
            break

        ponto_atual = pontos[indice_menor]
        finalizados[indice_menor] = True

        if ponto_atual.eh_ubs:

            # [OTIMIZACAO 07/12 - Pedro] antes: montava a rota e retornava aqui.
            # Agora guarda a UBS e só troca se o código for menor (empate).
            if indice_ubs == -1 or ponto_atual.codigo < pontos[indice_ubs].codigo:
                indice_ubs = indice_menor

            continue

        for trecho in ponto_atual.conexoes:

            if not trecho.disponibilidade:
                continue

            if ponto_atual == trecho.ponto_origem:
                proximo_ponto = trecho.ponto_destino
            else:
                proximo_ponto = trecho.ponto_origem

            # [OTIMIZACAO 07/12 - Pedro] antes: pontos.index(proximo_ponto). Motivo: O(n) por trecho.
            indice_proximo = proximo_ponto.indice

            if finalizados[indice_proximo]:
                continue

            novo_tempo = distancias[indice_menor] + trecho.minutos

            if novo_tempo < distancias[indice_proximo]:
                distancias[indice_proximo] = novo_tempo
                predecessores[indice_proximo] = ponto_atual
                heap.inserir(novo_tempo, indice_proximo)   # [OTIMIZACAO 07/12 - Pedro] linha nova

    # Nenhuma UBS foi encontrada.
    if indice_ubs == -1:
        return None, -1, None

    # [OTIMIZACAO 07/12 - Pedro] a montagem da rota saiu de dentro do laço
    # para cá (depois do desempate). Mesmo código, com ponto.indice no lugar
    # de pontos.index() e _inverter no lugar de reverse().
    ponto_ubs = pontos[indice_ubs]
    rota = []
    ponto_rota = ponto_ubs

    while ponto_rota is not None:
        rota.append(ponto_rota.codigo)

        indice_rota = ponto_rota.indice
        ponto_rota = predecessores[indice_rota]

    _inverter(rota)

    return (
        ponto_ubs.codigo,
        distancias[indice_ubs],
        rota
    )


def pontos_isolados(grafo):
    pontos = grafo.pontos

    fila = Fila()

    # [OTIMIZACAO 07/12 - Pedro] antes: visitados = [] (lista que crescia).
    # Motivo: "in visitados" era O(n) e rodava para cada trecho e, no fim,
    # para cada ponto (O(n²)). Agora: vetor True/False indexado por ponto.indice.
    visitados = [False] * len(pontos)

    # Adiciona todas as UBS à fila.
    for ponto in pontos:
        if ponto.eh_ubs:
            fila.enfileirar(ponto)
            visitados[ponto.indice] = True      # [OTIMIZACAO 07/12 - Pedro] antes: visitados.append(ponto)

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

            # [OTIMIZACAO 07/12 - Pedro] antes: if proximo_ponto not in visitados:
            if not visitados[proximo_ponto.indice]:
                visitados[proximo_ponto.indice] = True    # [OTIMIZACAO 07/12 - Pedro] antes: visitados.append(proximo_ponto)
                fila.enfileirar(proximo_ponto)

    # Os pontos não alcançados por nenhuma UBS são isolados.
    isolados = []

    for ponto in pontos:
        # [OTIMIZACAO 07/12 - Pedro] antes: if ponto not in visitados:
        if not visitados[ponto.indice]:
            isolados.append(ponto.codigo)

    return isolados



if __name__ == "__main__":

   pass
