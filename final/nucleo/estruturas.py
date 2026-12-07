"""Estruturas auxiliares do núcleo, implementadas à mão.

[R2] O enunciado proíbe no núcleo estruturas e algoritmos prontos (deque,
heapq, sorted, list.sort...). Aqui ficam as versões próprias, usando só
vetores simples (list) e tuplas:

    - Fila: FIFO para a BFS (PASSOS, ISOLADOS).
    - HeapMinimo: fila de prioridade para o Dijkstra (TEMPO, ROTA, UBSPROX).
    - ordenar: merge sort estável (ISOLADOS em ordem crescente, CRITICOS).
"""


class Fila:
    """Fila FIFO sobre um vetor simples com índice de início.

    Em vez de remover do começo do vetor (pop(0), que custa O(n) porque
    desloca todos os elementos), guardamos a posição do próximo a sair.
    enfileirar e desenfileirar ficam O(1).
    """

    def __init__(self):
        self.elementos = []
        self.inicio = 0

    def enfileirar(self, elemento):
        """Coloca o elemento no fim da fila. O(1) amortizado."""
        self.elementos.append(elemento)

    def desenfileirar(self):
        """Remove e devolve o primeiro elemento, ou None se vazia. O(1)."""
        if self.esta_vazia():
            return None
        elemento = self.elementos[self.inicio]
        self.elementos[self.inicio] = None     # libera a referência
        self.inicio += 1
        return elemento

    def esta_vazia(self):
        """True se não há elementos a sair."""
        return self.inicio >= len(self.elementos)

    def __len__(self):
        return len(self.elementos) - self.inicio


class HeapMinimo:
    """Heap binário de mínimo guardado em vetor simples.

    Cada item é uma tupla (prioridade, valor). Tuplas são comparadas campo
    a campo, então em empate de prioridade vale o menor valor.

    Filhos do nó i ficam em 2i+1 e 2i+2; o pai em (i-1)//2.
    inserir e remover_minimo custam O(log n).
    """

    def __init__(self):
        self.itens = []

    def inserir(self, prioridade, valor):
        """Insere (prioridade, valor) e sobe o item até a posição certa."""
        itens = self.itens
        itens.append((prioridade, valor))
        i = len(itens) - 1
        while i > 0:
            pai = (i - 1) // 2
            if itens[i] < itens[pai]:
                itens[i], itens[pai] = itens[pai], itens[i]
                i = pai
            else:
                break

    def remover_minimo(self):
        """Remove e devolve a tupla (prioridade, valor) de menor prioridade.

        Returns:
            A tupla mínima, ou None se o heap estiver vazio.
        """
        itens = self.itens
        if len(itens) == 0:
            return None
        minimo = itens[0]
        ultimo = itens.pop()                   # remove do fim: O(1)
        n = len(itens)
        if n > 0:
            itens[0] = ultimo
            i = 0
            while True:
                esq = 2 * i + 1
                dir = esq + 1
                menor = i
                if esq < n and itens[esq] < itens[menor]:
                    menor = esq
                if dir < n and itens[dir] < itens[menor]:
                    menor = dir
                if menor == i:
                    break
                itens[i], itens[menor] = itens[menor], itens[i]
                i = menor
        return minimo

    def esta_vazio(self):
        """True se o heap não tem itens."""
        return len(self.itens) == 0

    def __len__(self):
        return len(self.itens)


def ordenar(vetor):
    """Merge sort estável. Não altera o vetor recebido.

    Funciona com qualquer item comparável com "<": strings (comparadas
    caractere por caractere, como pede o contrato) ou tuplas como (a, b),
    que são comparadas pelo primeiro campo e, no empate, pelo segundo.

    Custo: O(n log n) no pior caso, memória extra O(n).

    Args:
        vetor: lista de itens comparáveis.

    Returns:
        Nova lista com os itens em ordem crescente.
    """
    n = len(vetor)
    atual = vetor[:]
    if n < 2:
        return atual
    auxiliar = [None] * n

    # Versão iterativa (bottom-up): intercala blocos de tamanho 1, 2, 4, ...
    # Evita recursão profunda em listas grandes.
    largura = 1
    while largura < n:
        inicio = 0
        while inicio < n:
            meio = inicio + largura
            if meio > n:
                meio = n
            fim = inicio + 2 * largura
            if fim > n:
                fim = n
            i = inicio
            j = meio
            k = inicio
            while i < meio and j < fim:
                # "<=" mantém a ordem original dos iguais (estabilidade)
                if atual[i] <= atual[j]:
                    auxiliar[k] = atual[i]
                    i += 1
                else:
                    auxiliar[k] = atual[j]
                    j += 1
                k += 1
            while i < meio:
                auxiliar[k] = atual[i]
                i += 1
                k += 1
            while j < fim:
                auxiliar[k] = atual[j]
                j += 1
                k += 1
            inicio = fim
        atual, auxiliar = auxiliar, atual
        largura *= 2
    return atual
