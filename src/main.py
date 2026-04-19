from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from loguru import logger

from src.core.config import get_settings
from src.api.routes import router as api_router

settings = get_settings()

# Setup Rate Limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    description="Enterprise API for intelligent web scraping using Playwright and AI.",
)

# Adicionando o Limiter à aplicação
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Segurança - CORS Restrito
# Em produção, trocar por domínios específicos
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.ENVIRONMENT == "development" else ["https://seu-dominio.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Middleware de Segurança e Logging
@app.middleware("http")
async def security_and_logging_middleware(request: Request, call_next):
    # Log da requisição
    logger.info(f"Request: {request.method} {request.url.path}")
    
    # Executar a requisição
    response = await call_next(request)
    
    # Segurança - Headers Anti-Sniffing e Clickjacking
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    # Log da resposta
    logger.info(f"Response: {response.status_code}")
    return response

# Error Handler Genérico para não vazar stack traces em produção
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error(f"Erro inesperado: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Erro interno no servidor. A equipe técnica já foi notificada."},
    )

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["Health"])
@limiter.limit("5/minute")
async def health_check(request: Request):
    return {"status": "healthy", "environment": settings.ENVIRONMENT}
