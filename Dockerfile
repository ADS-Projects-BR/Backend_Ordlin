
FROM python:3.14-slim

ENV POETRY_VIRTUALENVS_CREATE=False

WORKDIR /app

# Instala uma versão fixa do Poetry
RUN pip install poetry==2.5.1

# Configura o instalador do Poetry
RUN poetry config installer.max-workers 10

# Copia primeiro os arquivos de dependências
COPY pyproject.toml poetry.lock README.md ./

# Instala somente as dependências de produção
RUN poetry install --no-interaction --no-ansi --without dev --no-root

# Copia o restante do projeto
COPY . .

EXPOSE 8000

CMD ["poetry", "run", "uvicorn", "backend_ordlin.core.app:app", "--host", "0.0.0.0", "--port", "8000"]
