FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

WORKDIR /app

# Variáveis de Ambiente para segurança do container
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instala dependências do Python
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copia a aplicação
COPY . .

# Criar usuário não-root (Segurança)
RUN useradd -m appuser && chown -R appuser /app
USER appuser

# Executa com Uvicorn
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
