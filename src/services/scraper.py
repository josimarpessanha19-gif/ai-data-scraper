from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from loguru import logger
import asyncio

class PlaywrightScraper:
    def __init__(self, headless: bool = True):
        self.headless = headless

    async def scrape(self, url: str, wait_for_selector: str = None) -> str:
        """
        Inicia um browser invisível, acessa a URL, renderiza JS (SPAs),
        remove poluição visual (scripts/styles) e retorna o HTML limpo.
        """
        logger.info(f"Iniciando scraping da URL: {url}")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = await context.new_page()
            
            try:
                # Bloqueia recursos desnecessários para acelerar o processo e evitar rastreamento
                await page.route(
                    "**/*", 
                    lambda route: route.continue_() if route.request.resource_type in ["document", "script", "fetch", "xhr"] else route.abort()
                )
                
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                
                if wait_for_selector:
                    logger.debug(f"Esperando pelo seletor: {wait_for_selector}")
                    await page.wait_for_selector(wait_for_selector, timeout=10000)
                else:
                    # Espera genérica para SPAs renderizarem
                    await asyncio.sleep(2)
                
                html_content = await page.content()
                clean_text = self._clean_html(html_content)
                
                logger.success(f"Scraping concluído. {len(clean_text)} caracteres extraídos.")
                return clean_text
                
            except Exception as e:
                logger.error(f"Erro ao fazer scraping da URL {url}: {str(e)}")
                raise
            finally:
                await browser.close()

    def _clean_html(self, html: str) -> str:
        """
        Usa BeautifulSoup para remover tags irrelevantes e extrair apenas o texto.
        """
        soup = BeautifulSoup(html, "html.parser")
        
        # Remove tags desnecessárias
        for script in soup(["script", "style", "nav", "footer", "header", "svg", "noscript"]):
            script.extract()
            
        text = soup.get_text(separator=' ')
        
        # Remove espaços em branco excessivos
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text

scraper_service = PlaywrightScraper()
