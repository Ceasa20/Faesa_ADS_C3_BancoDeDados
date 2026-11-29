from conexion.mongo_queries import MongoQueries
from utils import config

class SplashScreen:

    def __init__(self):
        self.mongo = MongoQueries()

        # Nome(s) do(s) criador(es)
        self.created_by = """Cesar Peixoto Silva - 25110729 
                    Daniel Stieg Radaelle  - 25110517
                    Gabriel Malheiros de Castro - 23110145
                    Lucas de Souza Barboza - 25110593
                    Enzo Ceglias Coutinho - 25110519
                    Arthur Nunes Berti Xavier - 25110636"""
        self.disciplina = "Banco de Dados"
        self.semestre = "2026/2"

    def get_total_carros(self):
        self.mongo.connect()
        total = self.mongo.db["carros"].count_documents({})
        self.mongo.close()
        return total

    def get_total_clientes(self):
        self.mongo.connect()
        total = self.mongo.db["clientes"].count_documents({})
        self.mongo.close()
        return total

    def get_total_locacao(self):
        self.mongo.connect()
        total = self.mongo.db["locacao"].count_documents({})
        self.mongo.close()
        return total


    def get_updated_screen(self):
        # Monta a tela inicial com os totais de registros do banco
        largura = 68
        borda = "+" + "=" * (largura - 2) + "+"
        separador = "+" + "-" * (largura - 2) + "+"

        def linha(texto=""):
            conteudo = str(texto)[:largura - 4]
            return "| " + conteudo.center(largura - 4) + " |"

        linhas = [
            borda,
            linha("SISTEMA DE LOCAÇÃO DE VEÍCULOS"),
            borda,
            linha("RESUMO DE REGISTROS"),
            separador,
            linha(f"CARROS CADASTRADOS: {self.get_total_carros()}"),
            linha(f"CLIENTES CADASTRADOS: {self.get_total_clientes()}"),
            linha(f"LOCAÇÕES REGISTRADAS: {self.get_total_locacao()}"),
            separador,
            linha("DESENVOLVIDO POR ALUNOS"),
        ]

        for criador in self.created_by.splitlines():
            linhas.append(linha(criador.strip()))

        linhas.extend([
            separador,
            linha(f"DISCIPLINA: {self.disciplina}"),
            linha(f"SEMESTRE: {self.semestre}"),
            borda,
        ])

        return "\n".join(linhas)
