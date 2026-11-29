# Sistema de Locadora com CRUD no MongoDB

Aplicação de console em Python para gerenciar clientes, carros e locações. O
MongoDB é o banco usado pela aplicação. Oracle é usado somente como origem dos
dados da C2, durante a preparação e a migração inicial.

## Requisitos

- Linux;
- Python 3.10;
- MongoDB Server;
- Oracle da disciplina e Oracle Instant Client, somente para criar ou migrar os
  dados da C2;
- credenciais Oracle e MongoDB configuradas localmente, se for executar a
  migração.

## Instalação do ambiente Python

Na raiz deste repositório:

```bash
cd LocadoraTrabalhoBancoDeDados-master/src
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

O pacote `cx-Oracle` depende do Oracle Instant Client no Linux. Instale e
configure a versão disponibilizada pela disciplina antes de usar os scripts
Oracle.

## Configuração do MongoDB

Inicie o serviço MongoDB:

```bash
sudo systemctl enable --now mongod
```

Crie o arquivo local de credenciais MongoDB a partir do exemplo:

```bash
cp -n LocadoraTrabalhoBancoDeDados-master/src/conexion/passphrase/authentication.mongo.example \
  LocadoraTrabalhoBancoDeDados-master/src/conexion/passphrase/authentication.mongo
```

Edite `authentication.mongo` com `usuario,senha` de um usuário cadastrado em
`admin` com permissão `readWrite` no banco `labdatabase`. O comando de cópia
preserva as credenciais quando o arquivo local já existe.

## Ordem de preparação e execução

### 1. Criar e preencher as tabelas Oracle (somente se ainda não existirem)

Crie e configure o arquivo local Oracle somente se for criar ou migrar as
tabelas da C2:

```bash
cp -n LocadoraTrabalhoBancoDeDados-master/src/conexion/passphrase/authentication.oracle.example \
  LocadoraTrabalhoBancoDeDados-master/src/conexion/passphrase/authentication.oracle
```

Edite `authentication.oracle` para usar as credenciais Oracle da disciplina.
Com o Oracle iniciado, execute:

```bash
cd LocadoraTrabalhoBancoDeDados-master/src
source .venv/bin/activate
python create_tables_and_records.py
```

Esse script usa os arquivos de criação e carga em `../sql`. Execute-o apenas
quando o esquema Oracle ainda não tiver sido criado e carregado.

Se as tabelas da C2 já existirem e tiverem dados, pule esta etapa.

### 2. Migrar os dados Oracle para as coleções MongoDB

Com Oracle e MongoDB ativos, execute:

```bash
cd LocadoraTrabalhoBancoDeDados-master/src
source .venv/bin/activate
python create_collections.py
```

O script cria as coleções `clientes`, `carros` e `locacao`, cria índices para
as chaves e importa os registros Oracle. A migração atualiza documentos pelas
chaves principais e pode ser executada novamente sem duplicar esses registros.
Ela não apaga documentos existentes.

### 3. Usar a aplicação

Depois da migração, a aplicação precisa somente do MongoDB; o Oracle pode ser
desligado:

```bash
cd LocadoraTrabalhoBancoDeDados-master/src
source .venv/bin/activate
python principal.py
```

## Funcionalidades

- Relatórios MongoDB com `$group` e `$lookup`;
- Inserção, atualização e remoção de clientes, carros e locações;
- Confirmação de remoção de registros relacionados e opção de continuar
  removendo documentos;
- Contagem de documentos exibida na tela inicial.

## Organização

As pastas `src` e `sql` ficam dentro de `LocadoraTrabalhoBancoDeDados-master`.

- `src/model`: entidades do sistema;
- `src/controller`: operações CRUD;
- `src/conexion`: conexões Oracle de migração e MongoDB da aplicação;
- `src/reports`: relatórios MongoDB;
- `diagrams`: diagrama relacional;
- `sql`: criação e carga Oracle da C2.

## Integrantes

- Cesar Peixoto Silva
- Daniel Stieg Radaelle
- Gabriel Malheiros de Castro
- Lucas de Souza Barboza
- Enzo Ceglias Coutinho
- Arthur Nunes Berti Xavier
