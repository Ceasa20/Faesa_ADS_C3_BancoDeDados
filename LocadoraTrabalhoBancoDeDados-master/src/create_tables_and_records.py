import sys
from datetime import datetime

from conexion.mongo_queries import MongoQueries
from utils import config
from utils.entrada import confirmar

CLIENTES = [
    {"id_cliente": 1, "nome": "Ana Souza", "cpf": "111.111.111-11", "telefone": "(27) 99999-1111", "status": config.ATIVO},
    {"id_cliente": 2, "nome": "Bruno Lima", "cpf": "222.222.222-22", "telefone": "(27) 99999-2222", "status": config.ATIVO},
    {"id_cliente": 3, "nome": "Carla Mendes", "cpf": "333.333.333-33", "telefone": "(27) 99999-3333", "status": config.ATIVO},
    {"id_cliente": 4, "nome": "Diego Alves", "cpf": "444.444.444-44", "telefone": "(27) 99999-4444", "status": config.INATIVO},
]

CARROS = [
    {"id_carro": 1, "modelo": "Onix", "marca": "Chevrolet", "placa": "ABC1D23", "valor_diaria": 120.00, "status": config.ATIVO},
    {"id_carro": 2, "modelo": "HB20", "marca": "Hyundai", "placa": "DEF4G56", "valor_diaria": 110.00, "status": config.ATIVO},
    {"id_carro": 3, "modelo": "Corolla", "marca": "Toyota", "placa": "GHI7J89", "valor_diaria": 180.00, "status": config.ATIVO},
    {"id_carro": 4, "modelo": "Argo", "marca": "Fiat", "placa": "JKL0M12", "valor_diaria": 100.00, "status": config.INATIVO},
]


def _locacao(id_locacao, id_cliente, id_carro, data, dias, status, devolucao=None):
    diaria = next(c["valor_diaria"] for c in CARROS if c["id_carro"] == id_carro)
    return {"id_locacao": id_locacao, "id_cliente": id_cliente, "id_carro": id_carro,
            "data_locacao": data, "dias": dias, "valor_total": round(diaria * dias, 2),
            "status": status, "data_devolucao": devolucao}


LOCACOES = [
    _locacao(1, 1, 1, datetime(2026, 10, 5), 3, config.FINALIZADA, datetime(2026, 10, 8)),
    _locacao(2, 2, 3, datetime(2026, 10, 12), 5, config.FINALIZADA, datetime(2026, 10, 17)),
    _locacao(3, 1, 2, datetime(2026, 11, 2), 2, config.FINALIZADA, datetime(2026, 11, 4)),
    _locacao(4, 3, 3, datetime(2026, 11, 20), 7, config.EM_ANDAMENTO),
]

# coleção -> (chave primária lógica, outros campos únicos, documentos de exemplo)
COLECOES = {
    config.COL_CLIENTES: ("id_cliente", ["cpf"], CLIENTES),
    config.COL_CARROS: ("id_carro", ["placa"], CARROS),
    config.COL_LOCACOES: ("id_locacao", [], LOCACOES),
}


def create_collections(reset: bool = False):
    """Cria as coleções e os índices únicos (equivale ao create_tables.sql)."""
    mongo = MongoQueries()
    try:
        db = mongo.connect()
        for nome, (chave, unicos, _) in COLECOES.items():
            if reset and nome in db.list_collection_names():
                db.drop_collection(nome)
                print(f"Coleção '{nome}' removida")
            if nome not in db.list_collection_names():
                db.create_collection(nome)
                print(f"Coleção '{nome}' criada")
            db[nome].create_index(chave, unique=True)      # chave primária lógica
            for campo in unicos:
                db[nome].create_index(campo, unique=True)  # CPF / placa sem duplicidade
            print("Successfully executed")
    finally:
        mongo.close()


def generate_records():
    """Carrega os documentos de exemplo (equivale ao inserirDados.sql)."""
    mongo = MongoQueries()
    try:
        db = mongo.connect()
        for nome, (_, _, dados) in COLECOES.items():
            if db[nome].count_documents({}) == 0:
                db[nome].insert_many([dict(d) for d in dados])  # cópia: insert_many adiciona _id
                print(f"{len(dados)} documento(s) inserido(s) em '{nome}'")
            else:
                print(f"'{nome}' já possui dados: carga de exemplo ignorada")
    finally:
        mongo.close()


def run():
    reset = "--reset" in sys.argv
    if reset and not confirmar("Isso APAGARÁ clientes, carros e locações."):
        print("Operação cancelada.")
        return

    print("Creating collections...")
    create_collections(reset=reset)
    print("Collections successfully created!")

    print("Generating records")
    generate_records()
    print("Records successfully generated!")


if __name__ == "__main__":
    run()
