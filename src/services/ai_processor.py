from openai import AsyncOpenAI
import json
from loguru import logger
from src.core.config import get_settings

settings = get_settings()

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

async def extract_structured_data(raw_text: str, user_prompt: str) -> dict:
    """
    Envia o texto bruto raspado para a OpenAI (GPT-4o-mini) e obriga o retorno
    no formato JSON estruturado baseado no prompt do usuário.
    """
    if not client:
        raise ValueError("OPENAI_API_KEY não configurada no servidor.")
        
    logger.info("Enviando dados para a IA estruturar...")
    
    # Prevenção de token overflow (limitamos a string crua)
    truncated_text = raw_text[:15000] 
    
    system_prompt = (
        "Você é um especialista em Data Scraping. "
        "Sua função é ler um texto extraído de um site e transformá-lo "
        "exatamente no formato solicitado pelo usuário. "
        "RESPONDA APENAS COM UM OBJETO JSON VÁLIDO. "
        "NÃO inclua markdown como ```json, apenas o JSON bruto."
    )
    
    user_message = f"DADOS BRUTOS:\n{truncated_text}\n\nINSTRUÇÕES DO USUÁRIO:\n{user_prompt}"
    
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            response_format={"type": "json_object"},
            temperature=0.0 # Temperatura zero para respostas precisas/fatuais
        )
        
        result_content = response.choices[0].message.content
        
        try:
            parsed_json = json.loads(result_content)
            return parsed_json
        except json.JSONDecodeError:
            logger.error("Falha ao parsear o JSON da OpenAI.")
            return {"raw_ai_response": result_content}
            
    except Exception as e:
        logger.error(f"Erro na comunicação com a IA: {str(e)}")
        raise
