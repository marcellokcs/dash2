import pandas as pd
from pathlib import Path
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from drivers.conexao import get_driver # Supondo que você tenha essa função

# =========================================
# Configurações e Funções Auxiliares (Mantidas e Melhoradas)
# =========================================
DIR_ORIGEM = Path.cwd() / "src" / "jornais_csv"
DIR_DESTINO = Path.cwd() / "src" / "dados_files"
DIR_ORIGEM.mkdir(parents=True, exist_ok=True)
DIR_DESTINO.mkdir(parents=True, exist_ok=True)

def salvar_csv(df, nome):
    caminho_final = DIR_ORIGEM / f"{nome}.csv"
    df.to_csv(caminho_final, index=False, encoding="utf-8-sig")
    print(f"✅ {nome}.csv salvo.")

def unificar_csvs():
    print("\n unifying CSV files...")
    arquivos_csv = list(DIR_ORIGEM.glob("*.csv"))

    if not arquivos_csv:
        print("Nenhum arquivo CSV encontrado para unificar.")
        return
    
    lista_df = [pd.read_csv(arq) for arq in arquivos_csv]
    
    noticias = pd.concat(lista_df, ignore_index=True)
    noticias = noticias.drop_duplicates(subset=["manchete", "jornal"], keep="first")
    
    caminho_final = DIR_DESTINO / "noticias.csv"
    noticias.to_csv(caminho_final, index=False, encoding="utf-8-sig")
    print(f"📂 Arquivo final unificado salvo em {caminho_final}")

def limpar_csvs():
    print("\n🧹 Limpando arquivos temporários com pathlib...")
    arquivos_csv = list(DIR_ORIGEM.glob("*.csv"))

    if not arquivos_csv:
        print("Nenhum arquivo temporário para limpar.")
        return

    for file_path in arquivos_csv:
        try:
            file_path.unlink() # .unlink() é o método para remover arquivos
            print(f"  🗑️ Removido: {file_path.name}")
        except Exception as e:
            print(f"❌ Erro ao remover o arquivo {file_path}: {e}")
            
    print("✅ Limpeza concluída.")
# =================================================================
# PASSO 1: ISOLAR A LÓGICA DE EXTRAÇÃO (PARSERS) PARA CADA JORNAL
# Cada função recebe o 'soup' e retorna uma lista de dicionários.
# =================================================================

def parse_g1(soup, tema):
    caixas = soup.find_all("div", class_="feed-post-body")
    dados = []
    for noticia in caixas[:6]:
        try:
            manchete = noticia.find(class_='feed-post-body-title').get_text(strip=True)
            subtopico = noticia.find(class_='feed-post-body-resumo').get_text(strip=True)
            link = noticia.find(class_='feed-post-body-title').a["href"]
            dados.append({"manchete": manchete, "subtopico": subtopico, "link": link, "topico": tema, "jornal": "g1"})
        except AttributeError:
            continue # Pula se uma notícia não tiver a estrutura esperada
    return dados

def parse_brazil_journal(soup, tema):
    caixas = soup.find_all("figcaption", class_="boxarticle-infos")
    dados = []
    for noticia in caixas[:6]:
        try:
            subtopico = noticia.find("p", class_="boxarticle-infos-tag").get_text(strip=True)
            manchete = noticia.find("h2", class_="boxarticle-infos-title").get_text(strip=True)
            link = noticia.find("h2", class_="boxarticle-infos-title").a["href"]
            dados.append({"manchete": manchete, "subtopico": subtopico, "link": link, "topico": tema, "jornal": "brazil_journal"})
        except AttributeError:
            continue
    return dados

def parse_valor_economico(soup, tema):
    dados = []
    i=6

    # Notícia de destaque
    caixa_destaque = soup.find("div", class_="highlight__content")
    if caixa_destaque:
        i=5
        manchete = caixa_destaque.find(class_='highlight__title').get_text(strip=True)
        subtopico = caixa_destaque.find(class_='highlight__subtitle').get_text(strip=True) if caixa_destaque.find(class_='highlight__subtitle') else "-"
        link = caixa_destaque.find(class_='highlight__title').a["href"]
        dados.append({"manchete": manchete, "subtopico": subtopico, "link": link, "topico": tema, "jornal": "valor_economico"})

    # Outras notícias
    caixas = soup.find_all("div", class_="feed-post-body")
    for noticia in caixas[:i]:
        manchete = noticia.find(class_ = 'feed-post-body-title').get_text(strip=True)
        subtopico = noticia.find(class_ = 'feed-post-body-resumo').get_text(strip=True)
        link = noticia.find(class_ = 'feed-post-body-title').a["href"]
        dados.append({"manchete": manchete, "subtopico": subtopico, "link": link, "topico": tema, "jornal": "valor_economico"})
    return dados

def parse_fortune(soup, tema):
    caixas = soup.find_all("div", class_="card-wrapper")
    dados = []
    for noticia in caixas[:6]:
        try:
            if tema != "ia":
                manchete = noticia.find(class_ = "card-title").get_text(strip=True)
                subtopico = noticia.find(class_="hero-article-card").get_text(strip=True) if noticia.find(class_="hero-article-card") else "-"
                link = noticia.find(class_ = 'title-link')["href"]
            else:
                manchete = noticia.find(class_="card-title").get_text(strip=True)
                subtopico = noticia.find(class_="card-eyebrow").get_text(strip=True)
                link = noticia.find(class_='title-link')['href']
                
            dados.append({"manchete": manchete, "subtopico": subtopico, "link": link, "topico": tema, "jornal": "fortune"})
        except AttributeError:
            continue
    return dados

def parse_wsj(soup, tema):
    caixas = soup.find_all(class_="e1sf124z9")
    dados = []
    for noticia in caixas[:6]:
        try:
            manchete = noticia.find(class_="e1sf124z8").get_text(strip=True)
            subtopico = noticia.find(class_="css-webmz9").get_text(strip=True)
            link = noticia.find(class_ = 'e1sf124z12')["href"]
            dados.append({"manchete": manchete, "subtopico": subtopico, "link": link, "topico": tema, "jornal": "wsj"})
        except AttributeError:
            continue # Pula se uma notícia não tiver a estrutura esperada
    return dados

def parse_ft(soup, tema):
    caixas = soup.find_all(class_="o-teaser__content")
    dados = []
    for noticia in caixas[:6]:
        try:
            manchete = noticia.find(class_="js-teaser-heading-link").get_text(strip=True)
            subtopico = noticia.find(class_="js-teaser-standfirst-link").get_text(strip=True)
            link = noticia.find(class_="js-teaser-heading-link")["href"]
            dados.append({"manchete": manchete, "subtopico": subtopico, "link": link, "topico": tema, "jornal": "ft"})
        except AttributeError:
            continue # Pula se uma notícia não tiver a estrutura esperada
    return dados

# ==================================================================
# PASSO 2: CENTRALIZAR AS CONFIGURAÇÕES DE CADA SCRAPER
# ==================================================================

SCRAPERS_CONFIG = {
    "g1": {
        "urls": {
            "economia": "https://g1.globo.com/economia/",
            "tech": "https://g1.globo.com/tecnologia/"
        },
        "wait_for": (By.CLASS_NAME, "feed-post-body"),
        "parser": parse_g1
    },
    "brazil_journal": {
        "urls": {
            "economia": "https://braziljournal.com/categoria/economia/",
            "tech": "https://braziljournal.com/categoria/tecnologia/"
        },
        "wait_for": (By.CLASS_NAME, "boxarticle-infos"), # Exemplo simples, pode melhorar
        "parser": parse_brazil_journal
    },
    "valor_economico": {
        "urls": {
            "economia": "https://valor.globo.com/financas/",
            "tech": "https://valor.globo.com/empresas/"
        },
        "wait_for": (By.CLASS_NAME, "highlight__content"),
        "parser": parse_valor_economico
    },
    "fortune": {
        "urls": {
            "economia": "https://fortune.com/section/finance/",
            "tech": "https://fortune.com/section/tech/",
            "ia": "https://fortune.com/tag/artificial-intelligence/"
        },
        "wait_for": (By.CLASS_NAME, "card-wrapper"),
        "parser": parse_fortune
    },
    "ft": {
        "urls": {
            "economia": "https://ft.com/markets",
            "tech": "https://ft.com/technology",
            "deep-dive": "https://ft.com/deep-dive"
        },
        "wait_for": (By.CLASS_NAME, "o-teaser__content"),
        "parser": parse_ft
    },
    "wsj": {
        "urls": {
            "economia": "https://wsj.com/finance",
            "tech": "https://wsj.com/tech",
            "ia": "https://wsj.com/ia"
        },
        "wait_for": (By.CLASS_NAME, "e1sf124z9"),
        "parser": parse_wsj
    },
}

# =================================================================
# PASSO 3: CRIAR UM ORQUESTRADOR QUE GERENCIA UM ÚNICO DRIVER
# =================================================================

def scrape_all_sites():
    print("🚀 Iniciando o processo de web scraping...")
    # Abre o navegador UMA ÚNICA VEZ
    driver = get_driver(browser='chrome', headless=False, stealth=True) 
    #driver = get_driver(browser='chrome', stealth=True) 
    
    try:
        # Itera sobre as configurações
        for nome_jornal, config in SCRAPERS_CONFIG.items():
            # Itera sobre os temas (economia, tech, etc.) de cada jornal
            for tema, url in config["urls"].items():
                print(f"\n scraping {nome_jornal} - tema: {tema}...")
                
                try:
                    driver.get(url)
                    # Espera genérica baseada na configuração
                    wait = WebDriverWait(driver, 15)
                    wait.until(EC.presence_of_all_elements_located(config["wait_for"]))
                    
                    html = driver.page_source
                    soup = BeautifulSoup(html, "html.parser")
                    
                    # Chama a função de parse específica para este site
                    dados_extraidos = config["parser"](soup, tema)
                    
                    if dados_extraidos:
                        df = pd.DataFrame(dados_extraidos)
                        salvar_csv(df, f"{nome_jornal}_{tema}")
                    else:
                        print(f"⚠️ Nenhum dado extraído para {nome_jornal} - {tema}.")

                except Exception as e:
                    print(f"❌ Erro ao processar {nome_jornal} - {tema}: {e}")
                    continue # Continua para o próximo
    finally:
        # Fecha o navegador UMA ÚNICA VEZ no final de tudo
        print("\n✅ Processo de scraping finalizado. Fechando o navegador.")
        driver.quit()


# =================================================================
# Bloco Principal Simplificado
# =================================================================

if __name__ == "__main__":
    #scrape_all_sites()
    unificar_csvs()
    #limpar_csvs()