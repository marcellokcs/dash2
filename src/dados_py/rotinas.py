from dados_py.dados_b3 import composicao_ibov, setore_bolsa
from dados_py.dados_di import webscrapping_di
from dados_py.dados_mt5 import construcao_historica_cotacoes, selecionando_tickers
from dados_py.dados_bacen import att_inflacao, att_divida_pib, att_dolar
from dados_py.dados_noticias import scrapping_noticias

def atualiza_rotinas():
    caminho_downloads = r'C:\Users\marce\Downloads'

    selecionando_tickers()
    construcao_historica_cotacoes()
    composicao_ibov(caminho_downloads)
    setore_bolsa(caminho_downloads)
    att_inflacao()
    att_divida_pib()
    att_dolar()
    webscrapping_di()
    scrapping_noticias()


if __name__ == '__main__':
    atualiza_rotinas()