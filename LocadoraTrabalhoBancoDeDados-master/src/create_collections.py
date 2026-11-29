import logging
from decimal import Decimal

import pandas as pd

from conexion.mongo_queries import MongoQueries
from conexion.oracle_queries import OracleQueries


COLLECTIONS = {
    "clientes": ("cpf", [("cpf", True)]),
    "carros": ("placa", [("placa", True)]),
    "locacao": (
        "codigo_locacao",
        [("codigo_locacao", True), ("cpf", False), ("placa", False)],
    ),
}
DATE_COLUMNS = {
    "locacao": (
        "data_inicio_locacao",
        "data_previsao_locacao",
        "data_fim_locacao",
    ),
}
DATE_FORMAT = "%d/%m/%Y"

logger = logging.getLogger("Locadora_CRUD_MongoDB")
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def create_collections(mongo: MongoQueries):
    """Create missing collections and indexes without deleting existing data."""
    existing = set(mongo.db.list_collection_names())
    for collection, (_, indexes) in COLLECTIONS.items():
        if collection not in existing:
            mongo.db.create_collection(collection)
            logger.info("Coleção %s criada.", collection)
        else:
            logger.info("Coleção %s já existe; mantendo os documentos.", collection)

        for field, unique in indexes:
            mongo.db[collection].create_index(field, unique=unique)


def normalize_records(dataframe: pd.DataFrame, collection: str) -> list:
    dataframe.columns = [str(column).lower() for column in dataframe.columns]

    for column in DATE_COLUMNS.get(collection, ()):
        if column in dataframe.columns:
            dates = pd.to_datetime(dataframe[column], errors="coerce")
            dataframe[column] = dates.dt.strftime(DATE_FORMAT)

    dataframe = dataframe.astype(object).where(pd.notna(dataframe), None)
    records = dataframe.to_dict(orient="records")
    for record in records:
        for field, value in record.items():
            if value is None:
                continue
            if isinstance(value, Decimal):
                record[field] = float(value)
            elif hasattr(value, "item"):
                record[field] = value.item()
    return records


def migrate_oracle_data():
    oracle = OracleQueries()
    mongo = MongoQueries()
    try:
        oracle.connect()
        mongo.connect()
        create_collections(mongo)

        for collection, (primary_key, _) in COLLECTIONS.items():
            dataframe = oracle.sqlToDataFrame(
                f"select * from labdatabase.{collection}"
            )
            records = normalize_records(dataframe, collection)
            if not records:
                logger.info("A tabela Oracle %s não possui registros.", collection)
                continue

            target = mongo.db[collection]
            for record in records:
                target.replace_one(
                    {primary_key: record[primary_key]},
                    record,
                    upsert=True,
                )
            logger.info(
                "%s documento(s) de %s migrado(s) para o MongoDB.",
                len(records),
                collection,
            )
    finally:
        oracle.close()
        mongo.close()


if __name__ == "__main__":
    migrate_oracle_data()
