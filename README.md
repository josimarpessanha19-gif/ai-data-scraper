# 🕵️ AI Data Scraper Enterprise (Python & FastAPI)

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688.svg)
![Playwright](https://img.shields.io/badge/Playwright-Web%20Scraping-2EAD33.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-black.svg)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg)

Uma API robusta, escalável e segura para raspagem avançada de dados na web. Diferente de scrapers convencionais que quebram quando um site muda o layout, este projeto utiliza **Navegação Headless (Playwright)** aliada a **Inteligência Artificial (OpenAI/Gemini)** para extrair e estruturar dados de forma autônoma.

Perfeito para extração de preços, vagas de emprego, monitoramento de concorrentes e inteligência de mercado.

---

## 🏛️ Arquitetura e Decisões Técnicas

- **Backend:** `FastAPI` — Escolhido por sua performance altíssima e validação nativa via Pydantic.
- **Scraping Engine:** `Playwright` — Permite renderizar JavaScript pesado e lidar com Single Page Applications (SPAs) melhor que BeautifulSoup e Selenium.
- **Processamento:** O HTML bruto é limpo e enviado para um LLM (GPT-4o-mini). O LLM é instruído a retornar estritamente objetos JSON, superando o problema de sites que mudam suas classes CSS de forma dinâmica.
- **Segurança (Enterprise Grade):**
  - Validação estrita de *payloads* via `Pydantic` prevenindo *Injection*.
  - Middleware de *Rate Limiting* (`slowapi`) para evitar ataques de DDoS.
  - CORS configurado restritamente para produção.
  - Imagem Docker roda com usuário *non-root*, garantindo que invasões no container não ganhem privilégios no servidor host.
  - Proteção e ocultamento de Stack Traces em produção.

---

## 🚀 Como Rodar Localmente

### 1. Requisitos
- Docker e Docker Compose instalados.

### 2. Configurando as Credenciais
Copie o arquivo de exemplo para suas variáveis de ambiente:
```bash
cp .env.example .env
```
Abra o arquivo `.env` e preencha:
- `OPENAI_API_KEY`: Sua chave de API da OpenAI.
- `SECRET_KEY`: Gere uma string longa e complexa para JWT/Sessões.

### 3. Subindo os Containers
A imagem do Playwright com Python já lida com todas as dependências do Chromium automaticamente.

```bash
docker-compose up -d --build
```

A API estará disponível em `http://localhost:8000/api/v1`

---

## 📖 Como Usar a API

### Endpoint Principal: `POST /api/v1/scrape`

**Payload (JSON):**
```json
{
  "url": "https://exemplo-ecommerce.com/celular-xyz",
  "prompt": "Extraia o nome do produto, o preço à vista, e a nota de avaliação dos usuários em um JSON com os campos 'name', 'price_cash', 'rating'.",
  "wait_for_selector": ".product-price",
  "bypass_cache": true
}
```

**Resposta:**
```json
{
  "task_id": "423ab1-...",
  "url": "https://exemplo-ecommerce.com/celular-xyz",
  "status": "success",
  "ai_extracted_data": {
    "name": "Smartphone XYZ Pro",
    "price_cash": 4599.90,
    "rating": 4.8
  }
}
```

A documentação interativa (Swagger UI) fica automaticamente disponível em: `http://localhost:8000/api/v1/openapi.json` (você pode carregar no Swagger UI ou Postman).

---

## 🔒 Segurança de Dados
Este projeto NÃO salva suas chaves da OpenAI. O código deve rodar em ambiente seguro, preferencialmente isolado numa VPC. O container limita ativamente os recursos de CPU e memória (`cpus: 1.0`, `memory: 1G`) para garantir que sites maliciosos (com scripts pesados de mineração de cripto, por exemplo) não derrubem seu servidor ao serem abertos pelo Playwright.

---

## 👨‍💻 Autor

**Josimar Pessanha de Aguiar**
- Desenvolvedor e Suporte de TI Autônomo com foco em IA e Automação
- Contato: josimarpessanha19@gmail.com
- [LinkedIn](https://linkedin.com) | [GitHub](https://github.com/josimarpessanha19-gif)
