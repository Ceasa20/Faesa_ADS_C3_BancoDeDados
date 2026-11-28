from conexion.mongo_queries import MongoQueries


class Relatorio:
    def __init__(self):
        self.mongo = MongoQueries()

    def _exibir(self, titulo: str, documentos):
        print(f"\n{'=' * 68}")
        print(titulo.center(68))
        print("=" * 68)
        if not documentos:
            print("Nenhum registro encontrado.")
        else:
            colunas = list(documentos[0])
            larguras = {
                coluna: max(
                    len(coluna),
                    *(len(str(documento.get(coluna, ""))) for documento in documentos),
                )
                for coluna in colunas
            }
            print(" | ".join(coluna.ljust(larguras[coluna]) for coluna in colunas))
            print("-+-".join("-" * larguras[coluna] for coluna in colunas))
            for documento in documentos:
                print(" | ".join(
                    str(documento.get(coluna, "")).ljust(larguras[coluna])
                    for coluna in colunas
                ))
        print("=" * 68)
        input("\nPressione Enter para voltar ao menu de relatórios...")

    def get_relatorio_carros(self):
        self.mongo.connect()
        documentos = list(self.mongo.db["carros"].find(
            {}, {"_id": 0}).sort("placa", 1))
        self.mongo.close()
        self._exibir("RELATÓRIO DE CARROS", documentos)

    def get_relatorio_clientes(self):
        self.mongo.connect()
        documentos = list(self.mongo.db["clientes"].find(
            {}, {"_id": 0}).sort("nome", 1))
        self.mongo.close()
        self._exibir("RELATÓRIO DE CLIENTES", documentos)

    def get_relatorio_locacao_por_carro(self):
        self.mongo.connect()
        pipeline = [
            {"$group": {
                "_id": "$placa",
                "quantidade_locacoes": {"$sum": 1},
                "valor_total_locado": {"$sum": "$valor_total"},
            }},
            {"$lookup": {
                "from": "carros",
                "localField": "_id",
                "foreignField": "placa",
                "as": "carro",
            }},
            {"$unwind": "$carro"},
            {"$project": {
                "_id": 0,
                "placa": "$_id",
                "modelo": "$carro.modelo",
                "quantidade_locacoes": 1,
                "valor_total_locado": 1,
            }},
            {"$sort": {"quantidade_locacoes": -1}},
        ]
        documentos = list(self.mongo.db["locacao"].aggregate(pipeline))
        self.mongo.close()
        self._exibir("LOCAÇÕES POR CARRO - AGRUPAMENTO", documentos)

    def get_relatorio_geral(self):
        self.mongo.connect()
        pipeline = [
            {"$lookup": {
                "from": "clientes",
                "localField": "cpf",
                "foreignField": "cpf",
                "as": "cliente",
            }},
            {"$unwind": "$cliente"},
            {"$lookup": {
                "from": "carros",
                "localField": "placa",
                "foreignField": "placa",
                "as": "carro",
            }},
            {"$unwind": "$carro"},
            {"$project": {
                "_id": 0,
                "codigo_locacao": 1,
                "nome_cliente": "$cliente.nome",
                "cpf": 1,
                "placa": 1,
                "modelo": "$carro.modelo",
                "data_inicio_locacao": 1,
                "data_previsao_locacao": 1,
                "data_fim_locacao": 1,
                "valor_total": 1,
            }},
            {"$sort": {"codigo_locacao": 1}},
        ]
        documentos = list(self.mongo.db["locacao"].aggregate(pipeline))
        self.mongo.close()
        self._exibir("RELATÓRIO GERAL - JUNÇÃO DE COLEÇÕES", documentos)
