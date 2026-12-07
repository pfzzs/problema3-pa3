from final.nucleo.indice_pontos import TabelaHash, NAO_ENCONTRADO


class Trecho:

    def __init__(self, ponto_origem, ponto_destino, minutos, disponibilidade):
        self.ponto_origem = ponto_origem
        self.ponto_destino = ponto_destino
        self.minutos = minutos
        self.disponibilidade = disponibilidade


class Ponto:
    """Ponto do bairro (esquina, casa ou porta de UBS).

    Attributes:
        codigo: código do ponto (até 12 caracteres, sem espaços).
        eh_ubs: True se o ponto é a porta de uma UBS.
        conexoes: trechos que tocam este ponto (lista de adjacência).
        indice: posição do ponto em GrafoBairro.pontos, atribuída no
            cadastro. Permite indexar vetores de distância/visitados em
            O(1), sem precisar de pontos.index(ponto), que é O(n).
    """

    def __init__(self, codigo, eh_ubs):
        self.codigo = codigo
        self.eh_ubs = eh_ubs
        self.conexoes = []
        self.indice = -1


class GrafoBairro:
        """Bairro como grafo não direcionado com lista de adjacência.

        [R3] Os pontos ficam no vetor self.pontos, na ordem de cadastro, e a
        tabela hash self.indice_por_codigo traduz código -> posição nesse
        vetor. Assim buscar e cadastrar ponto custam O(1) em média, em vez
        de percorrer todos os pontos (O(n)) a cada operação.
        """

        def __init__(self):
            self.pontos = []
            self.indice_por_codigo = TabelaHash()

        def adicionar_ponto(self, ponto):
            """Operação PONTO: cadastra o ponto se o código ainda não existe.

            Se o código já existe, nada é alterado: o ponto mantém o tipo
            (UBS ou não) do primeiro cadastro.

            Args:
                ponto: objeto Ponto a cadastrar.

            Returns:
                True se cadastrou; False se o código já existia (DUPLICADO).
            """
            if not self.indice_por_codigo.inserir(ponto.codigo, len(self.pontos)):
                return False
            ponto.indice = len(self.pontos)
            self.pontos.append(ponto)
            return True

        def buscar_ponto(self, codigo):
            """Devolve o Ponto com esse código, ou None se não existe.

            A comparação é exata, caractere por caractere ("ubs1" != "UBS1").
            """
            indice = self.indice_por_codigo.buscar(codigo)
            if indice == NAO_ENCONTRADO:
                return None
            return self.pontos[indice]

        def adicionar_trecho(self, codigo_origem, codigo_destino, minutos):

            origem = self.buscar_ponto(codigo_origem)
            destino = self.buscar_ponto(codigo_destino)

            if origem is None or destino is None:
                return False

            trecho = Trecho(origem, destino, minutos, True)

            origem.conexoes.append(trecho)
            destino.conexoes.append(trecho)

            return True

        def alterar_disponibilidade(self, codigo_origem, codigo_destino, disponibilidade):

            origem = self.buscar_ponto(codigo_origem)
            destino = self.buscar_ponto(codigo_destino)

            if origem is None or destino is None:
                return False

            for trecho in origem.conexoes:

                conecta_pontos = (
                                         trecho.ponto_origem == destino and trecho.ponto_destino == origem
                                 ) or (
                                         trecho.ponto_origem == origem and trecho.ponto_destino == destino
                                 )

                if conecta_pontos:
                    trecho.disponibilidade = disponibilidade
                    return True

            return False


if __name__ == "__main__":

     pass
