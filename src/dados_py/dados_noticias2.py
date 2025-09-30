import os
import glob
import pandas as pd
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from drivers.conexao import get_driver

DIR_ORIGEM = os.path.join(os.getcwd(), r'src/jornais_csv')
DIR_DESTINO = os.path.join(os.getcwd(), r'src/dados_files')

def salvar_csv(df, nome):
    """Salva o DataFrame em CSV dentro da pasta de dados."""
    caminho = os.path.join(DIR_ORIGEM, f"{nome}.csv")
    print(caminho)
    df.to_csv(caminho, index=False, encoding="utf-8-sig")
    print(f"✅ {nome}.csv salvo em {caminho}")

# =========================================
# Função para unificar todos os CSVs gerados
# =========================================

def unificar_csvs():
    arquivos = glob.glob(os.path.join(DIR_ORIGEM, "*.csv"))
    lista_df = [pd.read_csv(arq) for arq in arquivos if not arq.endswith("noticias.csv")]
    noticias = pd.concat(lista_df, ignore_index=True)

    # Remove duplicatas por manchete + jornal
    noticias = noticias.drop_duplicates(subset=["manchete", "jornal"], keep="first")

    caminho_final = os.path.join(DIR_DESTINO, "noticias.csv")
    noticias.to_csv(caminho_final, index=False, encoding="utf-8-sig")
    print(f"📂 Arquivo final unificado salvo em {caminho_final}")

def make_news_df():
    return pd.DataFrame(columns=['manchete', 'subtopico', 'link', 'topico', 'jornal'], index=range(6))

# ==============================
# Globo G1
# ==============================
def g1(tema):
    if tema == "economia":
        url = 'https://g1.globo.com/economia/'
    elif tema == "tech":
        url = "https://g1.globo.com/tecnologia/"

    driver = get_driver(browser='chrome', headless=False)
    driver.get(url)
    wait = WebDriverWait(driver, 15)
    wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "feed-post-body")))
    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")
    caixas = soup.find_all("div", class_="feed-post-body")

    df = make_news_df()
    for i, noticia in enumerate(caixas[:6]):
        manchete = noticia.find(class_='feed-post-body-title').get_text(strip=True)
        subtopico = noticia.find(class_='feed-post-body-resumo').get_text(strip=True)
        link = noticia.find(class_='feed-post-body-title').a["href"]

        df.loc[i] = [manchete, subtopico, link, tema, "g1"]

    salvar_csv(df, f"g1_{tema}")
    return df

# ==============================
# Brazil Journal
# ==============================
def brazil_journal(tema):
    driver = get_driver(browser='chrome', headless=False)
    if tema == "economia":
        url = "https://braziljournal.com/categoria/economia/"
    elif tema == "tech":
        url = "https://braziljournal.com/categoria/tecnologia/"

    driver.get(url)
    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")
    caixas = soup.find_all("figcaption", class_="boxarticle-infos")

    df = make_news_df()
    for i, noticia in enumerate(caixas[:6]):
        subtopico = noticia.find("p", class_="boxarticle-infos-tag").get_text(strip=True)
        manchete = noticia.find("h2", class_="boxarticle-infos-title").get_text(strip=True)
        link = noticia.find("h2", class_="boxarticle-infos-title").a["href"]

        df.loc[i] = [manchete, subtopico, link, tema, "brazil_journal"]

    salvar_csv(df, f"brazil_journal_{tema}")
    return df


# ==============================
# Valor Econômico
# ==============================
def valor_economico(tema):
    driver = get_driver(browser='chrome', headless=False)
    if tema == "economia":
        url = "https://valor.globo.com/financas/"
    elif tema == "tech":
        url = "https://valor.globo.com/empresas/"

    driver.get(url)
    wait = WebDriverWait(driver, 15)
    wait.until(EC.presence_of_all_elements_located((By.XPATH, "/html/body/main")))
    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")
    
    caixas = soup.find("div", class_="highlight__content")
    
    manchete = caixas.find(class_ = 'highlight__title').get_text(strip=True)
    subtopico = caixas.find(class_= 'highlight__subtitle').get_text(strip=True) if caixas.find(class_= 'highlight__subtitle') else "-"
    link = caixas.find(class_ = 'highlight__title').a["href"]
    
    df = make_news_df()
    df.loc[0] = [manchete, subtopico, link, tema, "valor_economico"]
    
    caixas = soup.find_all("div", class_="feed-post-body")
    
    for i, noticia in enumerate(caixas[:5]):
        manchete = noticia.find(class_ = 'feed-post-body-title').get_text(strip=True)
        subtopico = noticia.find(class_ = 'feed-post-body-resumo').get_text(strip=True)
        link = noticia.find(class_ = 'feed-post-body-title').a["href"]

        df.loc[i+1] = [manchete, subtopico, link, tema, "valor_economico"]

    salvar_csv(df, f"valor_economico_{tema}")
    return df


# ==============================
# Fortune
# ==============================
def fortune(tema):
    driver = get_driver(browser='chrome', headless=False)
    if tema == "economia":
        url = "https://fortune.com/section/finance/"
    elif tema == "tech":
        url = "https://fortune.com/section/tech/"
    elif tema == "ia":
        url = "https://fortune.com/tag/artificial-intelligence/"

    driver.get(url)
    wait = WebDriverWait(driver, 15)
    wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "card-wrapper")))
    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")
    caixas = soup.find_all("div", class_="card-wrapper")
    print(len(caixas))
    df = make_news_df()
    for i, noticia in enumerate(caixas[:6]):
        if tema != "ia":
            manchete = noticia.find(class_ = "card-title").get_text(strip=True)
            subtopico = noticia.find(class_="hero-article-card").get_text(strip=True) if noticia.find(class_="hero-article-card") else "-"
            link = noticia.find(class_ = 'title-link')["href"]
        else:
            manchete = noticia.find(class_="card-title").get_text(strip=True)
            subtopico = noticia.find(class_="card-eyebrow").get_text(strip=True)
            link = noticia.find(class_='title-link')['href']

        df.loc[i] = [manchete, subtopico, link, tema, "fortune"]

    salvar_csv(df, f"fortune_{tema}")
    return df


# ==============================
# Wall Street Journal (WSJ)
# ==============================
def wsj(tema):
    driver = get_driver(browser="chrome", headless=False, stealth=True)
    if tema == "economia":
        url = "https://wsj.com/finance"
    elif tema == "tech":
        url = "https://wsj.com/tech"
    elif tema == "ia":
        url = "https://wsj.com/tech/ai"

    driver.get(url)
    WebDriverWait(driver, 20).until(EC.presence_of_all_elements_located((By.CLASS_NAME, "e1sf124z9")))
    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")
    caixas = soup.find_all(class_="e1sf124z9")

    df = make_news_df()
    for i, noticia in enumerate(caixas[:6]):
        manchete = noticia.find(class_="e1sf124z8").get_text(strip=True)
        subtopico = noticia.find(class_="css-webmz9").get_text(strip=True)
        link = noticia.find(class_ = 'e1sf124z12')["href"]

        df.loc[i] = [manchete, subtopico, link, tema, "wsj"]

    salvar_csv(df, f"wsj_{tema}")
    return df


# ==============================
# Financial Times (FT)
# ==============================
def ft(tema):
    driver = get_driver(browser='chrome', headless=False)
    if tema == "economia":
        url = "https://ft.com/markets"
    elif tema == "tech":
        url = "https://ft.com/technology"
    elif tema == "deep_dive":
        url = "https://ft.com/deep-dive"

    driver.get(url)
    WebDriverWait(driver, 15).until(EC.presence_of_all_elements_located((By.CLASS_NAME, "o-teaser__content")))
    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")
    caixas = soup.find_all(class_="o-teaser__content")

    df = make_news_df()
    for i, noticia in enumerate(caixas[:6]):
        manchete = noticia.find(class_="js-teaser-heading-link").get_text(strip=True)
        subtopico = noticia.find(class_="js-teaser-standfirst-link").get_text(strip=True)
        link = noticia.find(class_="js-teaser-heading-link")["href"]

        df.loc[i] = [manchete, subtopico, link, tema, "ft"]

    salvar_csv(df, f"ft_{tema}")
    return df


if __name__ == "__main__":
    #g1('economia')
    #g1('tech')
    #brazil_journal("economia")
    #brazil_journal("tech")
    #valor_economico("economia")
    #valor_economico("tech")
    #fortune("economia")
    #fortune("tech")
    #fortune("ia")
    #wsj("economia")
    #wsj("tech")
    #wsj("ia")
    #ft("economia")
    #ft("tech")
    #ft("deep_dive")

    #unificar_csvs()

    a=valor_economico("economia")
    b=wsj("ia")
    #print(a)