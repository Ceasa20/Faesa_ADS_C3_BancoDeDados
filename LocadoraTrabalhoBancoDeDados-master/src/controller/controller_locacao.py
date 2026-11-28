from datetime import date

from model.carros import Carros
from model.clientes import Cliente
from model.locacao import Locacao
from conexion.mongo_queries import MongoQueries
from utils import config


class Controller_Locacao:
    def __init__(self):
        self.mongo = MongoQueries()

    def inserir_locacao(self) -> Locacao:
        self.listar_clientes()
        cpf = input("Digite o CPF do Cliente (0 para voltar): ").strip()
        if cpf == "0":
            return None
        cliente = self.valida_cliente(cpf)
        if cliente is None:
            return None

        self.listar_carros()
        placa = self.solicitar_placa("Digite a placa do Carro: ")
        carro = self.valida_carro(placa)
        if carro is None:
            return None

        data_previsao = self.solicitar_data_previsao()
        data_inicio = date.today()
        dias = (data_previsao - data_inicio).days
        valor_total = carro.get_valor_diaria() * dias

        self.mongo.connect()
        ultimo = self.mongo.db["locacao"].find_one(
            {}, sort=[("codigo_locacao", -1)], projection={"codigo_locacao": 1})
        codigo = 1 if ultimo is None else int(ultimo["codigo_locacao"]) + 1
        documento = {
            "codigo_locacao": codigo,
            "data_inicio_locacao": data_inicio.strftime("%d/%m/%Y"),
            "data_previsao_locacao": data_previsao.strftime("%d/%m/%Y"),
            "data_fim_locacao": None,
            "dias_locacao": dias,
            "valor_total": valor_total,
            "cpf": cliente.get_CPF(),
            "placa": carro.get_placa(),
        }
        self.mongo.db["locacao"].insert_one(documento)
        self.mongo.close()

        nova = Locacao(codigo, cliente, data_inicio, data_previsao, None,
                       dias, carro, valor_total)
        print(nova.to_string())
        return nova

    def atualizar_locacao(self) -> Locacao:
        self.listar_locacoes()
        codigo = self.solicitar_codigo_locacao(
            "Código da Locação que irá alterar (0 para voltar): ")
        if codigo is None:
            return None
        self.mongo.connect()
        documento = self.mongo.db["locacao"].find_one({"codigo_locacao": codigo})
        if documento is None:
            self.mongo.close()
            print(f"O código {codigo} não existe.")
            return None
        if documento.get("data_fim_locacao"):
            self.mongo.close()
            print(f"A locação {codigo} já foi finalizada e não pode ser alterada.")
            return None

        self.mongo.close()
        self.listar_carros()
        placa = self.solicitar_placa("Digite a placa do novo carro: ")
        carro = self.valida_carro(placa)
        if carro is None:
            return None

        dias = documento["dias_locacao"]
        valor_total = float(carro.get_valor_diaria()) * int(dias)
        self.mongo.connect()
        self.mongo.db["locacao"].update_one(
            {"codigo_locacao": codigo},
            {"$set": {"placa": carro.get_placa(), "valor_total": valor_total}},
        )
        self.mongo.close()
        print(f"Carro da locação {codigo} atualizado para {carro.get_modelo()}.")
        return None

    def excluir_locacao(self):
        self.mongo.connect()
        locacoes = list(self.mongo.db["locacao"].find().sort("codigo_locacao", 1))
        if not locacoes:
            self.mongo.close()
            print("Não há locações cadastradas para excluir.")
            return

        print("\nLocações:")
        for indice, locacao in enumerate(locacoes, start=1):
            cliente = self.mongo.db["clientes"].find_one({"cpf": locacao.get("cpf")})
            carro = self.mongo.db["carros"].find_one({"placa": locacao.get("placa")})
            nome_cliente = cliente["nome"] if cliente else "Cliente não encontrado"
            descricao_carro = f"{carro['placa']} {carro['modelo']}" if carro else locacao.get("placa")
            print(f"[{indice}] Código: {locacao['codigo_locacao']} | "
                  f"Cliente: {nome_cliente} | Veículo: {descricao_carro}")

        opcoes = ("0",) + tuple(str(indice) for indice in range(1, len(locacoes) + 1))
        opcao = config.solicitar_opcao(
            "Selecione a locação que deseja excluir (0 para cancelar): ", opcoes)
        if opcao == "0":
            self.mongo.close()
            return

        codigo = locacoes[int(opcao) - 1]["codigo_locacao"]
        confirmar = config.solicitar_opcao(
            f"Confirma a exclusão permanente da locação {codigo}? [S/N]: ", ("S", "N"))
        if confirmar == "S":
            self.mongo.db["locacao"].delete_one({"codigo_locacao": codigo})
            print(f"Locação {codigo} excluída com sucesso.")
        else:
            print("Exclusão cancelada.")
        self.mongo.close()

    def solicitar_codigo_locacao(self, prompt: str) -> int:
        while True:
            entrada = input(prompt).strip()
            if entrada == "0":
                return None
            try:
                codigo = int(entrada)
                if codigo > 0:
                    return codigo
            except ValueError:
                pass
            print("Código inválido. Informe um número inteiro maior que zero.")

    def solicitar_placa(self, mensagem: str) -> str:
        while True:
            placa = input(mensagem).strip().upper()
            if placa:
                return placa
            print("A placa não pode ser vazia.")

    def listar_clientes(self):
        self.mongo.connect()
        documentos = list(self.mongo.db["clientes"].find(
            {"ativo": "S"}, {"cpf": 1, "nome": 1, "_id": 0}).sort("nome", 1))
        self.mongo.close()
        print("\nClientes ativos:")
        for documento in documentos:
            print(f"{documento['cpf']} - {documento['nome']}")

    def listar_locacoes(self):
        self.mongo.connect()
        locacoes = list(self.mongo.db["locacao"].find().sort("codigo_locacao", 1))
        self.mongo.close()
        print("\nLocações:")
        for locacao in locacoes:
            print(f"{locacao['codigo_locacao']} | CPF: {locacao['cpf']} | "
                  f"Placa: {locacao['placa']} | Fim: {locacao.get('data_fim_locacao') or 'Em aberto'}")

    def listar_carros(self):
        self.mongo.connect()
        documentos = list(self.mongo.db["carros"].find(
            {"ativo": "S"}, {"placa": 1, "modelo": 1, "marca": 1,
                             "valor_diaria": 1, "_id": 0}).sort("modelo", 1))
        self.mongo.close()
        print("\nVeículos ativos:")
        for documento in documentos:
            print(f"{documento['placa']} - {documento['marca']} {documento['modelo']} "
                  f"- R$ {documento['valor_diaria']:.2f}/dia")

    def valida_cliente(self, cpf: str) -> Cliente:
        self.mongo.connect()
        documento = self.mongo.db["clientes"].find_one({"cpf": cpf})
        self.mongo.close()
        if documento is None:
            print(f"O CPF {cpf} informado não existe na base.")
            return None
        if documento.get("ativo", "S").upper() != "S":
            print(f"O cliente com CPF {cpf} está inativo e não pode alugar.")
            return None
        return Cliente(documento["cpf"], documento["nome"],
                       documento.get("telefone"), documento.get("ativo", "S"))

    def valida_carro(self, placa: str, exigir_ativo: bool = True) -> Carros:
        self.mongo.connect()
        documento = self.mongo.db["carros"].find_one({"placa": placa})
        self.mongo.close()
        if documento is None:
            print(f"A placa {placa} informada não existe na base.")
            return None
        carro = Carros(documento["placa"], documento["marca"], documento["modelo"],
                       float(documento["valor_diaria"]), documento.get("ativo", "S"))
        if exigir_ativo and carro.get_ativo().upper() != "S":
            print(f"O carro com placa {placa} está inativo e não pode ser alugado.")
            return None
        return carro

    def solicitar_data_previsao(self) -> date:
        while True:
            entrada = input(
                "Digite a data prevista para devolução (AAAA-MM-DD): ").strip()
            try:
                data = date.fromisoformat(entrada)
            except ValueError:
                print("Data inválida. Use o formato AAAA-MM-DD.")
                continue
            if data <= date.today():
                print("A data prevista deve ser posterior à data de hoje.")
                continue
            return data
