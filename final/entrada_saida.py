"""Leitura do arquivo de operações e escrita das respostas.

[R1] Fica fora do núcleo: aqui é permitido usar recursos prontos da
linguagem (open, split, sys.stdout).
"""

import sys


def ler_operacoes(caminho):
    """Lê o arquivo inteiro e devolve as operações já separadas em palavras.

    Linhas em branco e linhas iniciadas por # são ignoradas.

    Args:
        caminho: caminho do arquivo de entrada.

    Returns:
        Lista de operações; cada operação é uma lista de palavras,
        por exemplo ["TRECHO", "A", "B", "5"].
    """
    operacoes = []
    with open(caminho, "r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if linha == "" or linha[0] == "#":
                continue
            operacoes.append(linha.split())
    return operacoes


def escrever_respostas(respostas):
    """Escreve todas as respostas na saída padrão, uma por linha."""
    if respostas:
        sys.stdout.write("\n".join(respostas) + "\n")


def escrever_tempo(tempo_ms):
    """Escreve o tempo gasto com as operações na saída de erro."""
    sys.stderr.write("TEMPO_MS %.3f\n" % tempo_ms)
