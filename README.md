# Backend Ordlin

API REST para uma plataforma de organização e descoberta de leituras de manga,
manhwa, manhua e livros. O Ordlin permite cadastrar usuários, consultar obras,
publicar avaliações e criar listas de leitura.

O projeto foi desenvolvido com FastAPI, SQLAlchemy assíncrono e PostgreSQL.
A aplicação segue uma arquitetura modular, separando configuração, modelos,
schemas, autenticação e rotas.

> Status do projeto: em desenvolvimento ativo. Algumas áreas descritas nesta
> documentação existem como modelos ou módulos separados, mas ainda não estão
> conectadas a todos os pontos da API. Consulte a seção
> [Estado atual da implementação](#estado-atual-da-implementação).

## Índice

- [Principais recursos](#principais-recursos)
- [Tecnologias](#tecnologias)
- [Arquitetura](#arquitetura)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Pré-requisitos](#pré-requisitos)
- [Configuração](#configuração)
- [Executando com Docker](#executando-com-docker)
- [Executando localmente](#executando-localmente)
- [Migrações do banco](#migrações-do-banco)
- [Autenticação](#autenticação)
- [Referência de endpoints](#referência-de-endpoints)
- [Testes](#testes)
- [Qualidade e ferramentas](#qualidade-e-ferramentas)
- [Estado atual da implementação](#estado-atual-da-implementação)
- [Contribuindo](#contribuindo)

## Principais recursos

- Cadastro, consulta, atualização e exclusão de usuários.
- Autenticação por email e senha com token JWT Bearer.
- Renovação de token para usuários autenticados.
- Catálogo de obras com busca e filtros por tipo, gênero e status.
- Detalhes de uma obra e avaliações associadas.
- Avaliações com nota de 1 a 5 e comentário opcional.
- Avaliações públicas por nome de usuário.
- Listas públicas de leitura e itens ordenados por posição.
- Operações autenticadas protegidas contra alteração por outro usuário.
- Migrações de banco com Alembic.
- Ambiente integrado com Docker Compose.

## Tecnologias

| Tecnologia | Uso |
|---|---|
| Python 3.14 | Linguagem da aplicação |
| FastAPI | Framework HTTP e documentação OpenAPI |
| Pydantic | Validação de entrada e saída |
| SQLAlchemy 2.1 | ORM assíncrono |
| asyncpg / psycopg | Drivers assíncrono e de banco |
| PostgreSQL 16 | Banco de dados principal |
| Alembic | Versionamento do esquema |
| PyJWT | Criação e validação de JWT |
| pwdlib + Argon2 | Hash seguro de senhas |
| Poetry | Dependências e scripts do projeto |
| Docker Compose | Orquestração local da API e do banco |
| pytest + Testcontainers | Testes com PostgreSQL isolado |
| Ruff | Lint e formatação |

## Arquitetura

```text
Cliente HTTP
    |
    v
FastAPI (rotas e validação)
    |
    +--> Schemas Pydantic
    |
    +--> Regras de autenticação e autorização
    |
    v
SQLAlchemy AsyncSession
    |
    v
PostgreSQL
```

O fluxo típico de uma requisição é:

1. FastAPI recebe e valida os dados pelo schema Pydantic.
2. A dependência `get_session` fornece uma sessão assíncrona do SQLAlchemy.
3. Rotas autenticadas usam `get_current_user` para validar o bearer token.
4. O serviço consulta ou altera entidades em `core/models.py`.
5. O resultado é convertido pelo `response_model` da rota.

## Estrutura do projeto

```text
backend_ordlin/
├── core/
│   ├── app.py        # Instância FastAPI e registro dos routers ativos
│   ├── database.py   # Engine assíncrono e dependência de sessão
│   ├── models.py     # Entidades, enums e relações SQLAlchemy
│   ├── security.py   # Hash, JWT e usuário autenticado
│   └── settings.py   # Configuração carregada por variáveis de ambiente
├── routers/
│   ├── auth.py       # Login e renovação de token
│   ├── users.py      # Cadastro e gerenciamento de usuários
│   ├── works.py      # Catálogo e detalhes das obras
│   ├── reviews.py    # Avaliações
│   └── list.py       # Listas personalizadas
├── schemas/           # Contratos Pydantic de entrada e saída
└── migrations/
    ├── env.py         # Configuração assíncrona do Alembic
    └── versions/      # Revisões do banco

tests/                 # Testes unitários e de integração
compose.yaml           # API e PostgreSQL
Dockerfile             # Imagem de produção
entrypoint.sh          # Migrações antes da inicialização da API
pyproject.toml         # Dependências e tarefas Poetry
alembic.ini            # Configuração do Alembic
```

## Pré-requisitos

### Com Docker

- Docker
- Docker Compose

### Sem Docker

- Python 3.14
- Poetry
- PostgreSQL acessível por uma URL assíncrona

## Configuração

A aplicação lê as configurações das variáveis de ambiente e também procura um
arquivo `.env` na raiz do projeto.

| Variável | Obrigatória | Padrão | Descrição |
|---|---:|---|---|
| `DATABASE_URL` | Sim | — | URL SQLAlchemy assíncrona, por exemplo `postgresql+asyncpg://usuario:senha@localhost:5778/banco` |
| `SECRET_KEY` | Sim | — | Chave usada para assinar os JWT |
| `ALGORITHM` | Sim | — | Algoritmo de assinatura, normalmente `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Não | `30` | Validade do token em minutos |



> Nunca use a chave padrão ou senhas de exemplo em produção. Gere uma chave
> forte, mantenha o `.env` fora do controle de versão e use segredos gerenciados
> pelo ambiente de implantação.

## Executando com Docker

Na raiz do projeto:

```bash
docker compose up -d  --build
```

Serviços disponíveis:

| Serviço | Endereço |
|---|---|
| API | `http://localhost:8000` |
| Swagger UI | `http://localhost:8000/docs` |
| ReDoc | `http://localhost:8000/redoc` |
| OpenAPI JSON | `http://localhost:8000/openapi.json` |
| PostgreSQL | `localhost:5437` |

O PostgreSQL do Compose usa:

```text
Banco: app_db
Usuário: app_user
Senha: app_password
```

O comando do contêiner da API executa `alembic upgrade head` antes de iniciar
o Uvicorn. Para encerrar os serviços:

```bash
docker compose down
```

Para remover também o volume persistente do banco:

```bash
docker compose down -v
```

## Executando localmente

Instale o Poetry e as dependências:

```bash
poetry install
```

Inicie PostgreSQL e configure as variáveis de ambiente. Em seguida, aplique as
migrações e execute o servidor:

```bash
poetry run alembic upgrade head
poetry run fastapi dev backend_ordlin/core/app.py
```

Também é possível usar a tarefa definida no projeto:

```bash
poetry run task serve
```

A resposta de saúde básica pode ser consultada em:

```bash
curl http://localhost:8000/
```

Resposta esperada:

```json
{"message":"Aplicação no ar"}
```

## Migrações do banco

Crie uma nova revisão após alterar `backend_ordlin/core/models.py`:

```bash
poetry run alembic revision --autogenerate -m "descricao da mudanca"
```

Aplicar todas as migrações:

```bash
poetry run alembic upgrade head
```

Consultar o estado atual:

```bash
poetry run alembic current
poetry run alembic history
```

Reverter uma revisão:

```bash
poetry run alembic downgrade -1
```

Revise sempre uma migração autogerada antes de aplicá-la. Em particular,
verifique renomeações, perda de dados, enums, constraints e índices.

## Autenticação

### Criar usuário

```bash
curl -X POST 'http://localhost:8000/api/v1/users/create_user/' \
  -H 'Content-Type: application/json' \
  -d '{
    "username": "joao",
    "email": "joao@example.com",
    "password": "uma-senha-forte"
  }'
```

### Obter token

O endpoint de login utiliza o formato OAuth2 password:

```bash
curl -X POST 'http://localhost:8000/auth/token' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'username=joao@example.com&password=uma-senha-forte'
```

Exemplo de resposta:

```json
{
  "access_token": "<jwt>",
  "token_type": "Bearer"
}
```

### Chamar uma rota protegida

```bash
curl 'http://localhost:8000/api/v1/users/users/' \
  -H 'Authorization: Bearer <jwt>'
```

### Renovar o token

```bash
curl -X POST 'http://localhost:8000/auth/refresh_token' \
  -H 'Authorization: Bearer <jwt>'
```

O token contém o email do usuário no campo `sub`. Senhas são armazenadas com
hash; os tokens não devem ser persistidos no frontend como informação sensível
e devem ser enviados com HTTPS em produção.

## Referência de endpoints

### Geral e autenticação

| Método | Rota | Autenticação | Descrição |
|---|---|:---:|---|
| `GET` | `/` | Não | Verifica se a API está no ar |
| `POST` | `/auth/token` | Não | Login OAuth2; recebe `username` com o email |
| `POST` | `/auth/refresh_token` | Bearer | Emite novo token |

### Usuários

| Método | Rota | Autenticação | Descrição |
|---|---|:---:|---|
| `POST` | `/api/v1/users/create_user/` | Não | Cria usuário |
| `GET` | `/api/v1/users/users/` | Bearer | Lista usuários com `limit` e `offset` |
| `PUT` | `/api/v1/users/update/{user_id}` | Bearer | Atualiza o próprio usuário |
| `DELETE` | `/api/v1/users/delete/{user_id}` | Bearer | Remove o próprio usuário |

Consulta paginada:

```text
GET /api/v1/users/users/?limit=10&offset=0
```

### Obras

| Método | Rota | Autenticação | Descrição |
|---|---|:---:|---|
| `GET` | `/api/v1/works/` | Não | Lista obras com filtros |
| `GET` | `/api/v1/works/{work_id}` | Não | Detalha uma obra |
| `GET` | `/api/v1/works/{work_id}/reviews` | Não | Lista avaliações da obra |

Filtros suportados em `/api/v1/works/`:

| Parâmetro | Valores |
|---|---|
| `search` | Título, título alternativo, autor ou artista |
| `work_type` | `manga`, `manhwa`, `manhua`, `book` |
| `genre` | `romance`, `action`, `fantasy`, `drama`, `mystery`, `adventure`, `horror`, `science_fiction` |
| `status` | `In progress`, `Completed`, `On hiatus` |
| `page` | Página, iniciando em `1` |
| `limit` | Itens por página, de `1` a `50` |

Exemplo:

```text
GET /api/v1/works/?search=solo&work_type=manga&status=In%20progress&page=1&limit=12
```

### Avaliações

| Método | Rota | Autenticação | Descrição |
|---|---|:---:|---|
| `GET` | `/api/v1/reviews/{username}/reviews` | Não | Lista avaliações públicas de um usuário |
| `POST` | `/api/v1/reviews/{work_id}` | Bearer | Cria avaliação; exige `user_id` como query parameter |
| `PATCH` | `/api/v1/reviews/{review_id}` | Bearer | Atualiza avaliação; exige `user_id` como query parameter |
| `DELETE` | `/api/v1/reviews/{review_id}` | Bearer | Remove avaliação; exige `user_id` como query parameter |

Exemplo de criação:

```text
POST /api/v1/reviews/<work_id>?user_id=<current_user_id>
```

Corpo:

```json
{
  "rating": 5,
  "comment": "Excelente obra."
}
```

### Listas de leitura

| Método | Rota | Autenticação | Descrição |
|---|---|:---:|---|
| `GET` | `/api/v1/lists/{username}/list` | Não | Lista as listas públicas de um usuário |
| `GET` | `/api/v1/lists/{username}/list/{list_id}` | Não | Lista os itens públicos de uma lista |
| `POST` | `/api/v1/lists/` | Bearer | Cria lista; exige `user_id` como query parameter |
| `PATCH` | `/api/v1/lists/{list_id}` | Bearer | Atualiza lista; exige `user_id` |
| `DELETE` | `/api/v1/lists/{list_id}` | Bearer | Remove lista; exige `user_id` |
| `POST` | `/api/v1/lists/{list_id}/items` | Bearer | Adiciona obra; exige `user_id` |
| `PATCH` | `/api/v1/lists/{list_id}/items/{item_id}` | Bearer | Atualiza posição; exige `user_id` |
| `DELETE` | `/api/v1/lists/{list_id}/items/{item_id}` | Bearer | Remove obra; exige `user_id` e `work_id` |

Exemplo de criação de lista:

```text
POST /api/v1/lists/?user_id=<current_user_id>
```

```json
{
  "name": "Para ler no fim de semana",
  "description": "Minhas próximas leituras",
  "is_public": true,
  "cover_url": null
}
```

## Testes

Os testes usam PostgreSQL real fornecido pelo Testcontainers. Portanto, Docker
precisa estar disponível ao executar a suíte.

Executar tudo:

```bash
poetry run pytest
```

Ou com as tarefas do projeto:

```bash
poetry run task test
```

Cobertura HTML gerada pelo hook `pos_test`:

```text
htmlcov/index.html
```

Os fixtures atuais substituem a sessão assíncrona da aplicação por uma sessão
do banco temporário, criam as tabelas antes de cada teste e removem o esquema
ao final. Isso mantém os testes isolados do banco de desenvolvimento.

## Qualidade e ferramentas

Verificar lint:

```bash
poetry run task lint
```

Corrigir problemas de formatação e lint possíveis:

```bash
poetry run task pre_format
poetry run task format
```

Formatar o código manualmente:

```bash
poetry run ruff format .
```

Verificar arquivos com Ruff:

```bash
poetry run ruff check .
```

## Estado atual da implementação

Para manter o projeto previsível, esta seção registra diferenças conhecidas
entre os modelos, os módulos e a API registrada em `core/app.py`.

### Routers ativos

A instância principal registra atualmente:

- autenticação;
- usuários;
- obras;
- avaliações;
- listas de leitura.

### Biblioteca e favoritos

Os arquivos `routers/UserLibrary.py` e `routers/UserFavorite.py` existem e os
modelos correspondentes estão definidos, mas os dois routers não são registrados
por `backend_ordlin/core/app.py`. Os módulos também precisam de revisão antes de
serem considerados estáveis.

Motivos observados:

- imports internos desatualizados ou incorretos;
- uso incompleto de objetos `ScalarsResult`;
- chamadas de `commit` que não correspondem à API assíncrona usada no restante
  do projeto;
- ausência de revisão das respostas Pydantic.

Não espere rotas de biblioteca ou favoritos até que esses módulos sejam
corrigidos e incluídos no aplicativo.

### Migração inicial

A revisão inicial em `migrations/versions/` usa nomes e enums em português,
enquanto `core/models.py` utiliza a nomenclatura em inglês definida no estado
atual da API. Por isso, a migração atual não deve ser tratada como espelho
automático e confiável dos modelos atuais sem uma revisão cuidadosa.

Antes de executar um banco novo em um ambiente real, compare a migração com
`Base.metadata` e gere ou ajuste uma migração coerente com o esquema desejado.

### Convenções pendentes

Algumas melhorias recomendadas são:

- padronizar nomes de arquivos e tabelas;
- registrar biblioteca e favoritos após corrigir os módulos;
- atualizar ou substituir a migração inicial;
- adicionar testes para obras, avaliações, listas e novos routers;
- centralizar a codificação dos parâmetros de listagem;
- adicionar seed opcional para gêneros e obras;
- configurar CORS de forma explícita quando houver frontend separado;
- configurar logs estruturados e monitoramento;
- revisar limites, índices e regras de unicidade antes da produção.

## Contribuindo

1. Crie uma branch a partir de `main`.
2. Faça mudanças pequenas e específicas.
3. Siga a formatação do Ruff.
4. Atualize modelos, schemas, migration e documentação em conjunto.
5. Adicione ou ajuste testes antes de enviar a alteração.
6. Execute pelo menos `poetry run ruff check .` e `poetry run pytest`.

Fluxo recomendado:

```bash
git switch -c feat/minha-funcionalidade
poetry run task lint
poetry run task test
git add .
git commit -m "feat: adiciona minha funcionalidade"
git push origin feat/minha-funcionalidade
```

## Licença

Nenhum arquivo de licença foi encontrado no repositório no momento desta
documentação. Adicione uma licença antes de distribuir o projeto publicamente.