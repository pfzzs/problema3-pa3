"""Índice de pontos: tabela hash própria que traduz código -> índice interno.

[R2] Substitui o dict do Python, que é proibido no núcleo.

Técnica: endereçamento aberto com sondagem linear.
    - Os dados ficam em dois vetores simples: chaves[] e valores[].
    - A função hash percorre o código caractere a caractere.
    - Se a posição calculada estiver ocupada, tenta a seguinte (circular).
    - Quando a ocupação passa de 70%, a tabela dobra de tamanho e todas as
      chaves são reinseridas (redimensionamento).

Custo: buscar e inserir são O(1) em média; o redimensionamento é O(n), mas
acontece cada vez mais raramente (custo amortizado O(1)). Memória O(n).

Os códigos são comparados caractere por caractere (como pede o contrato):
"ubs1" e "UBS1" são pontos diferentes.
"""

CAPACIDADE_INICIAL = 16      # sempre potência de 2 (permite usar & no lugar de %)
CARGA_MAXIMA_NUM = 7         # ocupação máxima = 7/10 = 70%
CARGA_MAXIMA_DEN = 10
NAO_ENCONTRADO = -1


def calcular_hash(texto):
    """Hash polinomial do texto: h = h * 31 + código do caractere.

    O "& 0x7FFFFFFF" limita o número a 31 bits para ele não crescer sem fim.

    Args:
        texto: código do ponto.

    Returns:
        Inteiro não negativo.
    """
    h = 0
    for c in texto:
        h = (h * 31 + ord(c)) & 0x7FFFFFFF
    return h


class TabelaHash:
    """Mapa código (str) -> valor (int) com endereçamento aberto."""

    def __init__(self, capacidade=CAPACIDADE_INICIAL):
        self.capacidade = capacidade
        self.tamanho = 0                      # quantas chaves estão guardadas
        self.chaves = [None] * capacidade     # None = posição livre
        self.valores = [0] * capacidade

    def _posicao(self, chave):
        """Posição onde a chave está OU a posição livre onde ela entraria.

        capacidade - 1 funciona como máscara porque a capacidade é potência
        de 2 (equivale a hash % capacidade).
        """
        mascara = self.capacidade - 1
        i = calcular_hash(chave) & mascara
        chaves = self.chaves
        while chaves[i] is not None and chaves[i] != chave:
            i = (i + 1) & mascara             # sondagem linear
        return i

    def buscar(self, chave):
        """Devolve o valor associado à chave, ou NAO_ENCONTRADO (-1)."""
        i = self._posicao(chave)
        if self.chaves[i] is None:
            return NAO_ENCONTRADO
        return self.valores[i]

    def inserir(self, chave, valor):
        """Insere a chave se ela ainda não existe.

        Returns:
            True se inseriu; False se a chave já estava na tabela (nesse caso
            o valor antigo é mantido).
        """
        i = self._posicao(chave)
        if self.chaves[i] is not None:
            return False
        self.chaves[i] = chave
        self.valores[i] = valor
        self.tamanho += 1
        if self.tamanho * CARGA_MAXIMA_DEN > self.capacidade * CARGA_MAXIMA_NUM:
            self._redimensionar()
        return True

    def _redimensionar(self):
        """Dobra a capacidade e reinsere tudo (as posições dependem dela)."""
        chaves_antigas = self.chaves
        valores_antigos = self.valores
        self.capacidade *= 2
        self.chaves = [None] * self.capacidade
        self.valores = [0] * self.capacidade
        for j in range(len(chaves_antigas)):
            if chaves_antigas[j] is not None:
                i = self._posicao(chaves_antigas[j])
                self.chaves[i] = chaves_antigas[j]
                self.valores[i] = valores_antigos[j]
