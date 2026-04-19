from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, Dict, Any

class ScrapeRequest(BaseModel):
    url: HttpUrl = Field(..., description="A URL da página a ser raspada.")
    prompt: str = Field(
        ..., 
        description="Instruções para a IA sobre o que extrair. Ex: 'Extraia o nome do produto e o preço em um JSON'."
    )
    wait_for_selector: Optional[str] = Field(
        None, 
        description="Seletor CSS para esperar antes de extrair o HTML (útil para SPAs)."
    )
    bypass_cache: bool = Field(False, description="Força uma nova raspagem, ignorando o cache.")

class ScrapeResponse(BaseModel):
    task_id: str
    url: str
    status: str
    ai_extracted_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
