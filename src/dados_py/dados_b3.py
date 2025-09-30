import os
import pandas as pd
import time
from datetime import date

from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
 
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def setores_bolsa(caminho_downloads):
    options = Options()
    options.add_argument("--headless=new")  # headless mais estável
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    driver = webdriver.Edge(service=service, options=options)

    try:
        url = "https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/renda-variavel/empresas-listadas.htm"
        driver.get(url)

        wait = WebDriverWait(driver, 20)

        # Troca para o iframe
        wait.until(EC.frame_to_be_available_and_switch_to_it((By.ID, "bvmf_iframe")))

        # Botão expandir (espera ser clicável)
        botao_expandir = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/app-root/app-companies-home/div/div/div/div/div[2]/div[1]/div/div/a/h6"))
        )
        driver.execute_script("arguments[0].click()", botao_expandir)

        # Botão planilha (espera ser clicável)
        botao_planilha = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/app-root/app-companies-home/div/div/div/div/div[2]/div[2]/div/app-companies-home-filter-classification/form/div[2]/div[3]/div[2]/p/button"))
        )
        driver.execute_script("arguments[0].click()", botao_planilha)

        # Espera até o arquivo aparecer na pasta
        timeout = 30
        start_time = time.time()
        
        while not os.path.exists(caminho_downloads+r'\ClassifSetorial.xlsx'):
            if time.time() - start_time > timeout:
                raise TimeoutError("Arquivo não foi baixado no tempo esperado")
            time.sleep(1)

    finally:
        driver.quit()


    setores = pd.read_excel(caminho_downloads+r'\ClassifSetorial.xlsx', skiprows=1)
    os.remove(caminho_downloads+r'\ClassifSetorial.xlsx')

    setores = setores.rename(columns={'EMISSOR': 'EMPRESA','Unnamed: 5': 'TICKER'})
    setores['SUBSETOR'] = setores['SUBSETOR'].ffill()
    setores = setores.dropna(subset = ['SUBSETOR'])
    setores = setores[['SUBSETOR', 'EMPRESA', 'TICKER']]
    setores = setores[setores['SUBSETOR'] != 'SUBSETOR']

    setores.to_csv("src/dados_files/setores.csv", index=False)  


def composicao_ibov(caminho_downloads):
    options = Options()
    #options.add_argument("--start-maximized")
    options.add_argument("--headless")

    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    driver = webdriver.Edge(service=service, options=options)

    url = 'https://www.b3.com.br/pt_br/market-data-e-indices/indices/indices-amplos/indice-ibovespa-ibovespa-composicao-da-carteira.htm'
    driver.get(url)

    WebDriverWait(driver, 10).until(
        EC.frame_to_be_available_and_switch_to_it((By.ID, 'bvmf_iframe')))

    planilha = driver.find_element('xpath', '/html/body/app-root/app-day-portfolio/div/div/div[1]/form/div[2]/div/div[2]/div/div/div[1]/div[2]/p/a')

    #'/html/body/app-root/app-day-portfolio/div/div/div[1]/form/div[2]/div/table'

    driver.execute_script('arguments[0].click()', planilha)
    time.sleep(5)

    driver.quit()


    dia = date.today().day
    mes = date.today().month
    ano = date.today().year

    if dia < 10:
        dia = '0'+str(dia)
    if mes < 10:
        mes = '0'+str(mes)
    ano = str(ano)[2:]


    ibovespa_comp = pd.read_csv(caminho_downloads + fr'\IBOVDia_{dia}-{mes}-{ano}.csv', 
                                sep=';', skipfooter=2, encoding='ISO-8859-1', engine='python', 
                                decimal=',', thousands='.', header=1, index_col=False)

    ibovespa_comp.columns = ['codigo', 'nome', 'classe', 'qtd', 'part']

    os.remove(caminho_downloads + fr'\IBOVDia_{dia}-{mes}-{ano}.csv')
    ibovespa_comp.to_csv('src/dados_files/comp_ibov.csv', index=False)


if __name__ == '__main__':    
    setores_bolsa(r'C:\Users\marce\Downloads')
    composicao_ibov(r'C:\Users\marce\Downloads')