import pandas as pd
import time
import datetime
from io import StringIO

from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.common.exceptions import NoSuchElementException

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def webscrapping_di():
    hoje = datetime.datetime.now()
    um_ano_atras = hoje - datetime.timedelta(days=365)
    tres_anos_atras = hoje - datetime.timedelta(days=365*3)
    cinco_anos_atras = hoje - datetime.timedelta(days=365*5)
    dez_anos_atras = hoje - datetime.timedelta(days=365*10)
    hoje = datetime.datetime.now() - datetime.timedelta(days=1) # na verdade isso foi ontem

    lista_datas = [hoje, um_ano_atras, tres_anos_atras, cinco_anos_atras, dez_anos_atras]
    lista_nomes = ['hoje', 'um_ano_atras', 'tres_anos_atras', 'cinco_anos_atras', 'dez_anos_atras']
    
    legenda = pd.Series(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                        index=['F', 'G', 'H', 'J', 'K', 'M', 'N', 'Q', 'U', 'V', 'X', 'Z'])

    service = Service(r"C:\Program Files (x86)\Microsoft\msedgedriver.exe")
    options = Options()
    options.add_argument("--headless")
    #options.add_argument("--start-maximized")
    driver = webdriver.Edge(service=service, options=options)
    
    lista_dfs = []

    try:
        for n, data in enumerate(lista_datas):
            print(f"\n--- Buscando dados para a referência: {lista_nomes[n]} ---")
            data_pontual = data
            
            # Loop para encontrar um dia útil
            for i in range(5): # Tenta até 5 dias para trás
                data_teste = data_pontual.strftime('%d/%m/%Y')
                url = f'''https://www2.bmf.com.br/pages/portal/bmfbovespa/boletim1/SistemaPregao1.asp?pagetype=pop&caminho=Resumo%20Estat%EDstico%20-%20Sistema%20Preg%E3o&Data={data_teste}&Mercadoria=DI1'''
                
                # Vamos chamar a função de scraping dentro de um try/except
                # para lidar com dias sem pregão (finais de semana, feriados)
                try:
                    indice, tabela = pegando_dados_di(url, driver) 

                    # Se a função retornou dados com sucesso...
                    if indice is not None and tabela is not None:
                        print(f"Dados encontrados para o dia {data_teste}.")
                        dados_di = tratamento_dados_di(indice, tabela, legenda)
                        dados_di = dados_di.reset_index()
                        dados_di.columns = ['data_vencimento', 'preço']
                        dados_di['data_preco'] = lista_nomes[n]
                        lista_dfs.append(dados_di)
                        
                        break 
                    else:
                        print(f"Não foi possível processar dados para {data_teste}. Tentando dia anterior...")
                        data_pontual = data_pontual - datetime.timedelta(days=1)

                except NoSuchElementException:
                    # Se o elemento não foi encontrado, significa que não teve pregão nesse dia
                    print(f"Sem dados para o dia {data_teste} (provavelmente fim de semana ou feriado). Tentando dia anterior...")
                    data_pontual = data_pontual - datetime.timedelta(days=1)

    finally:
        print("\n--- Processo de scraping finalizado. Encerrando o driver. ---")
        driver.quit()

    if not lista_dfs:
        print("Nenhum dado foi coletado. A lista de DataFrames está vazia.")
        return pd.DataFrame() # Retorna um DF vazio para evitar erro

    dados_di = pd.concat(lista_dfs, ignore_index=True)
    dados_di.to_csv('src/dados_files/dados_di.csv', index=False)

    return dados_di


def pegando_dados_di(url, driver):
    
    # Tenta carregar a página com algumas tentativas
    tentativas = 3
    for i in range(tentativas):
        try:
            print(f"Tentando carregar a URL (tentativa {i+1}/{tentativas})...")
            driver.get(url)
            print("URL carregada com sucesso.")
            break # Sai do loop se carregar com sucesso
        except Exception as e:
            print(f"Falha ao carregar a URL: {e}")
            if i < tentativas - 1:
                time.sleep(5) # Espera antes de tentar novamente
            else:
                print("Não foi possível carregar a página após várias tentativas.")
                return None, None # Retorna None se todas as tentativas falharem

    try:
        # Define um tempo máximo de espera (ex: 20 segundos)
        wait = WebDriverWait(driver, 20)

        print('Aguardando e buscando o elemento do índice...')
        local_indice = '''/html/body/div/div[2]/form[1]/table[3]/tbody/tr[3]/td[1]/table'''
        # Espera ATÉ QUE o elemento esteja presente na página ANTES de tentar pegá-lo
        elemento_indice = wait.until(EC.presence_of_element_located((By.XPATH, local_indice)))
        html_indice = elemento_indice.get_attribute('outerHTML')
        print('Elemento do índice encontrado.')

        print('Aguardando e buscando o elemento da tabela...')
        local_tabela = '''/html/body/div/div[2]/form[1]/table[3]/tbody/tr[3]/td[3]/table'''
        elemento_tabela = wait.until(EC.presence_of_element_located((By.XPATH, local_tabela)))
        html_tabela = elemento_tabela.get_attribute('outerHTML')
        print('Elemento da tabela encontrado.')
        
        print('Processando dados com pandas...')
        indice = pd.read_html(StringIO(html_indice))[0]
        tabela = pd.read_html(StringIO(html_tabela))[0]
        print('Dados processados com sucesso!')
        
        return indice, tabela

    except Exception as e:
        print(f"Ocorreu um erro ao tentar encontrar os elementos ou processar os dados: {e}")
        return None, None

def tratamento_dados_di(indice, tabela, legenda):
   tabela.columns = tabela.loc[0]
   tabela = tabela['ÚLT. PREÇO']
   tabela = tabela.drop(0, axis=0)

   indice.columns = indice.loc[0]
   indice = indice.drop(0, axis=0)

   tabela.index = indice['VENCTO']
   tabela = tabela.astype(int)
   tabela = tabela[tabela != 0]
   
   df = tabela/1000

   lista_datas = []
   for indice in df.index:
      letra = indice[0]
      ano = indice[1:3]
      mes = legenda[letra]
      
      data = f'{mes}-{ano}'

      lista_datas.append(data)
    
   df.index = lista_datas
   df = df/100
   
   return df


if __name__ == '__main__':
   webscrapping_di()
   