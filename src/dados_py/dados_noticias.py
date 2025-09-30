import pandas as pd
import time
import undetected_chromedriver as uc
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def g1_tech():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    driver = webdriver.Edge(service=service, options=options)
    
    url = 'https://g1.globo.com/tecnologia/'
    driver.get(url)
    todas_noticias = driver.find_element('xpath', '/html')
    html_noticias = todas_noticias.get_attribute('outerHTML')
    driver.quit()

    soup = BeautifulSoup(html_noticias, 'html.parser')
    df_noticias = pd.DataFrame(columns=['manchete', 'subtopico', 'link', 'topico', 'jornal'], index=[0, 1, 2, 3, 4, 5])

    caixas_de_noticias = soup.find_all('div', class_='feed-post bstn-item-shape type-materia')
    for i, noticia in enumerate(caixas_de_noticias):
        manchete = noticia.find('p', elementtiming='text-csr').text
        link = noticia.find('h2').a['href']

        df_noticias.loc[i, 'subtopico'] = 'Tecnologia'
        df_noticias.loc[i, 'manchete'] = manchete
        df_noticias.loc[i, 'link'] = link
        df_noticias.loc[i, 'topico'] = 'tech'
        df_noticias.loc[i, 'jornal'] = 'g1'

        if i == 5:
            break
    
    return df_noticias


def g1_economia():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    driver = webdriver.Edge(service=service, options=options)
    
    url = 'https://g1.globo.com/economia/'
    driver.get(url)
    todas_noticias = driver.find_element('xpath', '/html')
    html_noticias = todas_noticias.get_attribute('outerHTML')
    driver.quit()

    soup = BeautifulSoup(html_noticias, 'html.parser')
    df_noticias = pd.DataFrame(columns=['manchete', 'subtopico', 'link', 'topico', 'jornal'], index=[0, 1, 2, 3, 4, 5])

    i=0
    caixas_destaque = soup.find_all('div', class_ = 'bstn-h1-wrapper')
    for noticia in caixas_destaque:
        subtopico = noticia.find('li', class_ = 'bstn-h1-itemlist bstn-h1-chapeuitem').span.text
        manchete = noticia.find('div', class_ ='_evt').span.text
        link = noticia.a['href']

        df_noticias.loc[i, 'subtopico'] = subtopico
        df_noticias.loc[i, 'manchete'] = manchete
        df_noticias.loc[i, 'link'] = link
        df_noticias.loc[i, 'topico'] = 'economia'
        df_noticias.loc[i, 'jornal'] = 'g1'

        if i == len(caixas_destaque)-1:
            i = i + 1

    caixas_de_noticias = soup.find_all('div', class_='feed-post bstn-item-shape type-materia')
    for noticia in caixas_de_noticias:
        manchete = noticia.find('p', elementtiming='text-csr').text
        link = noticia.find('h2').a['href']

        df_noticias.loc[i, 'subtopico'] = 'Economia'
        df_noticias.loc[i, 'manchete'] = manchete
        df_noticias.loc[i, 'link'] = link
        df_noticias.loc[i, 'topico'] = 'economia'
        df_noticias.loc[i, 'jornal'] = 'g1'

        if i == 5:
            break
        i = i + 1

    return df_noticias


def brazil_journal(tema):
    options = Options()
    options.add_argument("--headless=new")  # headless mais estável
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    driver = webdriver.Edge(service=service, options=options)
    #driver = webdriver.Edge(service=service)

    if tema == 'economia':
        url = 'https://braziljournal.com/categoria/economia/'
    elif tema == 'tech':
        url = 'https://braziljournal.com/categoria/tecnologia/'
    
    driver.get(url)
    todas_noticias = driver.find_element('xpath', '/html')
    html_noticias = todas_noticias.get_attribute('outerHTML')
    driver.quit()

    soup = BeautifulSoup(html_noticias, 'html.parser')
    caixas_de_noticias = soup.find_all('figcaption', class_ = 'boxarticle-infos')

    df_noticias = pd.DataFrame(columns=['manchete', 'subtopico', 'link', 'topico', 'jornal'], index=[0, 1, 2, 3, 4, 5])
    for i, noticia in enumerate(caixas_de_noticias):
        subtopico =  noticia.find('p', class_='boxarticle-infos-tag').text
        manchete = noticia.find('h2', class_='boxarticle-infos-title').text
        link = noticia.find('h2', class_='boxarticle-infos-title').a['href']

        df_noticias.loc[i, 'subtopico'] = subtopico.strip()
        df_noticias.loc[i, 'manchete'] = manchete.strip()
        df_noticias.loc[i, 'link'] = link.strip()
        df_noticias.loc[i, 'topico'] = tema
        df_noticias.loc[i, 'jornal'] = 'brazil_journal'

        if i == 5:
            break
    
    return df_noticias


def valor_economico(tema):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    
    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    driver = webdriver.Edge(service=service, options=options)

    if tema == 'economia':
        url = 'https://valor.globo.com/financas/'
    elif tema == 'tech':
        url = 'https://valor.globo.com/empresas/'
    
    df_noticias = pd.DataFrame(columns=['manchete', 'subtopico', 'link', 'topico', 'jornal'], index=[0,1,2,3,4,5])
    
    try:
        driver.get(url)
        wait = WebDriverWait(driver, 15)
        caixas_de_noticias = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.highlight__content"))
        )
        print(f"Encontradas {len(caixas_de_noticias)} caixas de notícias.")

        for i, noticia_element in enumerate(caixas_de_noticias[:6]):
            try:
                # Encontra os elementos dentro de cada caixa
                manchete_element = noticia_element.find_element(By.TAG_NAME, 'h2').find_element(By.TAG_NAME, 'a')
                
                manchete = manchete_element.get_attribute('title')
                subtopico = noticia_element.find_element(By.TAG_NAME, 'h3').find_element(By.TAG_NAME, 'a').text
                link = manchete_element.get_attribute('href')
                
                df_noticias.loc[i, 'manchete'] = manchete
                df_noticias.loc[i, 'subtopico'] = subtopico
                df_noticias.loc[i, 'link'] = link
                df_noticias.loc[i, 'topico'] = tema
                df_noticias.loc[i, 'jornal'] = 'valor_economico'

            except Exception as e:
                print(f"Erro ao processar notícia {i+1}: {e}")
                continue

    finally:
        driver.quit()
    
    return df_noticias


def fortune(tema):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    
    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    driver = webdriver.Edge(service=service, options=options)

    if tema == 'economia':
        url = 'https://fortune.com/section/finance/'
    elif tema == 'tech':
        url = 'https://fortune.com/section/tech/'
    elif tema == 'ia':
        url = 'https://fortune.com/tag/artificial-intelligence/'
    
    df_noticias = pd.DataFrame(columns=['manchete', 'subtopico', 'link', 'topico', 'jornal'], index=[0,1,2,3,4,5])
    
    try:
        driver.get(url)
        wait = WebDriverWait(driver, 15)
        caixas_de_noticias = wait.until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "card-wrapper"))
        )
        print(f"Encontradas {len(caixas_de_noticias)} caixas de notícias.")
        
        for i, noticia_element in enumerate(caixas_de_noticias[:6]):
            try:
                if tema != 'ia':
                    manchete = noticia_element.find_element(By.CLASS_NAME, 'card-title').text
                    subtopico = noticia_element.find_element(By.CLASS_NAME, 'card-authors').text
                    link = noticia_element.find_element(By.TAG_NAME, 'a').get_attribute('href')
                else:
                    manchete = noticia_element.find_element(By.CLASS_NAME, 'title-link').text
                    subtopico = noticia_element.find_element(By.TAG_NAME, 'a').text
                    link = noticia_element.find_element(By.TAG_NAME, 'a').get_attribute('href')

                df_noticias.loc[i, 'manchete'] = manchete
                df_noticias.loc[i, 'subtopico'] = subtopico
                df_noticias.loc[i, 'link'] = link
                df_noticias.loc[i, 'topico'] = tema
                df_noticias.loc[i, 'jornal'] = 'fortune'

            except Exception as e:
                print(f"Erro ao processar notícia {i+1}: {e}")
                continue
        
    finally:
        driver.quit()
    
    return df_noticias


def wsj(tema):
    options = uc.ChromeOptions()
    # options.add_argument("--headless") # Headless pode ser mais fácil de detectar, teste com e sem
    driver = uc.Chrome(options=options, use_subprocess=True)

    if tema == 'economia':
        url = 'https://wsj.com/finance'
    elif tema == 'tech':
        url = 'https://wsj.com/tech'
    elif tema == 'ia':
        url = 'https://wsj.com/tech/ai'

    df_noticias = pd.DataFrame(columns=['manchete', 'subtopico', 'link', 'topico', 'jornal'], index=[0,1,2,3,4,5])

    try:
        print(f"Acessando {url} de forma furtiva...")
        driver.get(url)

        time.sleep(20) 

        html_final = driver.page_source
        soup = BeautifulSoup(html_final, 'html.parser')

        caixas_de_noticias = soup.find_all('div', class_="e1u7xa1g3")

        for i, noticia in enumerate(caixas_de_noticias[:6]): # Pega as 6 primeiras
            try:
                # Usar .text ou .get_text(strip=True) no BS4
                manchete = noticia.find(class_='e1sf124z8').get_text(strip=True)
                subtopico = noticia.find(class_='css-webmz9').get_text(strip=True)
                # O link está dentro de uma tag 'a'
                link = noticia.find(class_='css-fsvegl').find('a')['href']

                df_noticias.loc[i, 'manchete'] = manchete
                df_noticias.loc[i, 'subtopico'] = subtopico
                df_noticias.loc[i, 'link'] = link
                df_noticias.loc[i, 'topico'] = tema
                df_noticias.loc[i, 'jornal'] = 'wsj'

            except (AttributeError, TypeError) as e:
                print(f"Não foi possível extrair dados de uma notícia: {e}")
                continue

    finally:
        driver.quit()
    
    return df_noticias



def ft(tema):
    options = Options()
    options.add_argument("--start-maximized")
    #options.add_argument("--headless=new")
    #options.add_argument("--disable-gpu")
    #options.add_argument("--window-size=1920,1080")
    
    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    driver = webdriver.Edge(service=service, options=options)

    if tema == 'economia':
        url = 'https://ft.com/markets'
    elif tema == 'tech':
        url = 'https://ft.com/technology'
    elif tema == 'deep_dive':
        url = 'https://ft.com/deep-dive'
    
    df_noticias = pd.DataFrame(columns=['manchete', 'subtopico', 'link', 'topico', 'jornal'], index=[0,1,2,3,4,5])
    
    try:
        driver.get(url)
        wait = WebDriverWait(driver, 15)
        #if tema == 'deep_dive':
        #    caixas_de_noticias = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, 'o-teaser__content')))
        #else:
        #    caixas_de_noticias = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, 'o-teaser__content')))
        caixas_de_noticias = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "o-teaser--article")))
        print(f"Encontradas {len(caixas_de_noticias)} caixas de notícias.")
        
        for i, noticia_element in enumerate(caixas_de_noticias[:6]):
            try:
                manchete = noticia_element.find_element(By.CLASS_NAME, 'o-teaser__heading').text
                subtopico = noticia_element.find_element(By.CLASS_NAME, 'o-teaser__standfirst').text
                link = noticia_element.find_element(By.CLASS_NAME, 'js-teaser-heading-link').get_attribute('href')

                df_noticias.loc[i, 'manchete'] = manchete
                df_noticias.loc[i, 'subtopico'] = subtopico
                df_noticias.loc[i, 'link'] = link
                df_noticias.loc[i, 'topico'] = tema
                df_noticias.loc[i, 'jornal'] = 'ft'

            except Exception as e:
                print(f"Erro ao processar notícia {i+1}: {e}")
                continue
        
    finally:
        ...#driver.quit()
    
    return df_noticias


def scrapping_noticias():
    #EUA
    f_e = fortune('economia')
    wsj_e = wsj('economia')
    f_t = fortune('tech')
    f_ia = fortune('ia')
    wsj_t = wsj('tech')
    ft_e = ft('economia')
    ft_t = ft('tech')
    ft_dd = ft('deep_dive')
    wsj_ia = wsj('ia')

    
    #BR
    bj_e = brazil_journal('economia')
    bj_t = brazil_journal('tech')
    g1_e = g1_economia()
    g1_t = g1_tech()    
    valor_e = valor_economico('economia')
    valor_t = valor_economico('tech')

    noticias = pd.concat([bj_e, bj_t, g1_e, g1_t, valor_e, valor_t, wsj_e, wsj_t, wsj_ia, f_e, f_t, f_ia, ft_e, ft_t, ft_dd], ignore_index=True)
    noticias.to_csv('src/dados_files/noticias.csv', index=False)

if __name__ == '__main__':
    scrapping_noticias()
    #ft_e = ft('economia')
    #print(ft_e)