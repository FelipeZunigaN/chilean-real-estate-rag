import os
import json
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ValidationError
from playwright.sync_api import sync_playwright, ElementHandle

class Propiedad(BaseModel):
    titulo: str
    comuna: str
    tipo: str
    dormitorios: Optional[str]
    banos: Optional[str]
    superficie: Optional[str]
    precio_clp: Optional[str]
    precio_uf: Optional[str]
    publicado: Optional[str]
    link: str


class ToctocScraper:
    def __init__(self, comuna: str, max_pages: int = 5):
        self.comuna = comuna.lower()
        self.start_url = self.get_scraper_url(self.comuna)
        self.max_pages = max_pages
        self.properties: List[dict] = []

    def get_scraper_url(self, comuna: str) -> str:
        return f"https://www.toctoc.com/arriendo/departamento/metropolitana/{comuna}?o=menu_arriendodepto"

    def scrape(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(self.start_url, wait_until="domcontentloaded", timeout=60000)

            for page_num in range(1, self.max_pages + 1):
                print(f"📄 Procesando página {page_num}")
                page.wait_for_selector("a.contenedorCard-ds", timeout=15000)
                cards = page.query_selector_all("a.contenedorCard-ds")
                print(f"🔗 Encontradas {len(cards)} tarjetas")

                for idx, card in enumerate(cards, 1):
                    try:
                        prop = self._parse_card(card)
                        self.properties.append(prop.model_dump(mode="json"))
                        print(f"   ✅ [{idx}/{len(cards)}] {prop.titulo!r}")
                    except ValidationError as ve:
                        print("   ❌ Validación:", ve)
                    except Exception as e:
                        print("   ❌ Error genérico:", e)

                next_btn = page.query_selector('button[aria-label^="Go to next page"]')
                disabled = next_btn.get_attribute("disabled") if next_btn else None
                if next_btn and not disabled:
                    next_btn.click()
                    page.wait_for_timeout(3000)
                else:
                    break

            browser.close()
        return self.properties

    def _parse_card(self, card: ElementHandle) -> Propiedad:
        def txt(sel: str) -> str:
            el = card.query_selector(sel)
            return el.text_content().strip() if el else ""

        titulo     = txt(".nombre-ds")
        comuna     = txt(".comuna-ds")
        tipo       = txt(".infoTipo-ds")
        dormitorios= txt(".ico-room + p")
        banos      = txt(".ico-bathrooms + p")
        superficie = txt(".superficie-ds")
        precio_clp = txt(".txtPrecioA-ds")
        precio_uf  = txt(".txtPrecioB-ds")
        publicado  = txt(".infoDias-ds")
        link       = card.get_attribute("href") or ""

        return Propiedad(
            titulo=titulo,
            comuna=comuna,
            tipo=tipo,
            dormitorios=dormitorios or None,
            banos=banos or None,
            superficie=superficie or None,
            precio_clp=precio_clp or None,
            precio_uf=precio_uf or None,
            publicado=publicado or None,
            link=link if link.startswith("http") else f"https://www.toctoc.com{link}"
        )

    def save_json(self):
        today = datetime.now().strftime("%Y-%m-%d")
        ts = datetime.now().strftime("%H-%M-%S")
        dir_path = os.path.join("scraped_data", today)
        os.makedirs(dir_path, exist_ok=True)
        filename = f"{self.comuna}_{today}_{ts}.json"
        path = os.path.join(dir_path, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.properties, f, ensure_ascii=False, indent=2)
        print(f"\n✅ Guardado {len(self.properties)} propiedades en {path}")
