class Trecho:

    def __init__(self, ponto_origem, ponto_destino, minutos, disponibilidade):
        self.ponto_origem = ponto_origem
        self.ponto_destino = ponto_destino
        self.minutos = minutos
        self.disponibilidade = disponibilidade


class Ponto:

    def __init__(self, codigo, eh_ubs):
        self.codigo = codigo
        self.eh_ubs = eh_ubs
        self.conexoes = []


class GrafoBairro:

        def __init__(self):
            self.pontos = []

        def adicionar_ponto(self, ponto):
            self.pontos.append(ponto)


        def buscar_ponto(self, codigo):
            for ponto in self.pontos:
                if ponto.codigo.upper() == codigo.upper():
                    return ponto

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
