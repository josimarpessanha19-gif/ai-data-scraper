from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from loguru import logger
import uuid

from src.models.schemas import ScrapeRequest, ScrapeResponse
from src.core.security import get_api_key
from src.services.scraper import scraper_service
from src.services.ai_processor import extract_structured_data

router = APIRouter()

@router.post("/scrape", response_model=ScrapeResponse, tags=["Scraping"])
async def run_scrape(
    request: ScrapeRequest,
    api_key: str = Depends(get_api_key)
):
    """
    Inicia uma rotina de scraping em uma URL e usa a IA para estruturar os dados.
    """
    task_id = str(uuid.uuid4())
    logger.info(f"[Task {task_id}] Recebida requisição para a URL: {request.url}")
    
    try:
        # 1. Extração do Texto Bruto com Playwright
        raw_text = await scraper_service.scrape(
            url=str(request.url),
            wait_for_selector=request.wait_for_selector
        )
        
        if not raw_text or len(raw_text) < 50:
            raise HTTPException(status_code=400, detail="Página retornou pouco ou nenhum conteúdo útil.")
            
        # 2. Processamento Inteligente com IA
        structured_data = await extract_structured_data(
            raw_text=raw_text,
            user_prompt=request.prompt
        )
        
        # Aqui, poderíamos salvar no Supabase (omitido para brevidade do boiler plate)
        # supabase.table('scraped_data').insert({'url': str(request.url), 'data': structured_data}).execute()
        
        return ScrapeResponse(
            task_id=task_id,
            url=str(request.url),
            status="success",
            ai_extracted_data=structured_data
        )
        
    except Exception as e:
        logger.error(f"[Task {task_id}] Falha: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro interno ao processar a página: {str(e)}")
