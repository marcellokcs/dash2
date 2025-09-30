import pandas as pd
from bcb import sgs
from datetime import datetime
from datetime import timedelta

def att_inflacao():
    hoje = datetime.now()
    inicio = hoje - timedelta(days = 4000)

    inflacao = None
    while not isinstance(inflacao, pd.DataFrame):
        inflacao = sgs.get({'ipca': 433, 'igp-m': 189}, start=inicio)

    inflacao = inflacao/100
    inflacao.to_csv('src/dados_files/inflacao.csv')

def att_divida_pib():
    hoje = datetime.now()
    #ano_passado = hoje.year - 1
    um_ano_atras = hoje - timedelta(days = 4000)

    dados = None
    while not isinstance(dados, pd.DataFrame):
        dados = sgs.get({'DIVIDA_PIB': 13762}, start=um_ano_atras)

    dados = dados/100
    dados.to_csv('src/dados_files/divida_pib.csv')

def att_dolar():
    hoje = datetime.now()
    inicio = hoje - timedelta(days = 3650) #3653

    dados = None
    while not isinstance(dados, pd.DataFrame):
        dados = sgs.get({'DOLAR': 1}, start=inicio)

    dados.to_csv('src/dados_files/dolar.csv')


if __name__ == '__main__':
    att_inflacao()
    att_divida_pib()
    att_dolar()