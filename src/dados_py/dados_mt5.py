import pandas as pd
import MetaTrader5 as mt5
import datetime
import pytz
from dados_py.calendario import CalendarioUtil

def pegando_todos_os_tickers():
    mt5.initialize()
    simbolos = mt5.symbols_get()
    #mt5.shutdown()

    tickers = [simbolo.name for simbolo in simbolos]
    tickers = sorted(tickers, reverse=True)
    
    acoes = []
    for ticker in tickers:
        try:
            int(ticker[3])
        except:
            final_ticker = ticker[4:]
            if len(final_ticker) == 2:
                if final_ticker == '11':
                    if (ticker[0:4]+'3') in acoes or (ticker[0:4]+'4') in acoes:
                        acoes.append(ticker)
            if len(final_ticker) == 1:
                if final_ticker == '3' or final_ticker == '4':
                    acoes.append(ticker)

    return sorted(acoes)

def gerar_lista_principais():
    ano = datetime.datetime.now().year
    mes = datetime.datetime.now().month

    hoje = datetime.datetime.today()
    ultimo_dia_util = CalendarioUtil.ultimo_dia_util(ano, mes, 'SP')
    if hoje == ultimo_dia_util:
        mes  = hoje.month + 1


    tickers_juros = ['DI1F' + str(ano_escolhido)[2:] for ano_escolhido in range(ano+1, ano+12)]

    legenda_indice = pd.Series(list(range(2, 13, 2)), index=['G', 'J', 'M', 'Q', 'V', 'Z'])
    legenda_dolar = pd.Series(list(range(1, 13)), index=['F', 'G', 'H', 'J', 'K', 'M', 'N', 'Q', 'U', 'V', 'X', 'Z'])


    if mes == 12:
        letra_indice = 'G'
        letra_dolar = 'F'
        ano = ano + 1
    else:
        letra_indice = (legenda_indice[legenda_indice > mes]).index[0]
        letra_dolar = (legenda_dolar[legenda_dolar > mes]).index[0]

    codigo_mine_indice = 'WIN' + letra_indice + str(ano)[2:]
    codigo_indice_cheio = 'IND' + letra_indice + str(ano)[2:]
    codigo_mine_dolar = 'WDO' + letra_dolar + str(ano)[2:]
    codigo_dolar_cheio = 'DOL' + letra_dolar + str(ano)[2:]

    tickers_mercado = [codigo_mine_indice, codigo_indice_cheio, codigo_mine_dolar, codigo_dolar_cheio, 'SMAL11', 'IVVB11'] + tickers_juros

    return tickers_mercado

def selecionando_tickers():
    acoes = pegando_todos_os_tickers()
    tickers_mercado = gerar_lista_principais()
    tickers_totais = acoes + tickers_mercado

    for ticker in tickers_totais:
        mt5.symbol_select(ticker)

def puxando_cotacoes(tickers_escolhidos, principal=False):
    mt5.initialize()
    df_cotacoes = pd.DataFrame(columns=['Ticker', 'Preço', 'Retorno'], index=list(range(0, len(tickers_escolhidos))))

    for i, ticker in enumerate(tickers_escolhidos):
        if principal == False:
            if mt5.symbol_info(ticker).session_deals > 10:
                retorno = mt5.symbol_info(ticker).price_change
                fechamento = mt5.symbol_info(ticker).last
                df_cotacoes.loc[i, :] = [ticker, fechamento, retorno]

        else:
            retorno = mt5.symbol_info(ticker).price_change
            fechamento = mt5.symbol_info(ticker).last
            df_cotacoes.loc[i, :] = [ticker, fechamento, retorno]
    
    return df_cotacoes

def maiores_altas(tickers_ibov):
    acoes = pegando_todos_os_tickers()
    df = puxando_cotacoes(acoes)
    
    df = df[df['Ticker'].isin(tickers_ibov)]
    df = df.sort_values('Retorno', ascending=False)
    df = df.head(5)
    df = df.reset_index(drop=True)

    return df

def maiores_baixas(tickers_ibov):
    acoes = pegando_todos_os_tickers()
    df = puxando_cotacoes(acoes)
    
    df = df[df['Ticker'].isin(tickers_ibov)]
    df = df.sort_values('Retorno', ascending=True)
    df = df.head(5)
    df = df.reset_index(drop=True)

    return df

def construcao_historica_cotacoes():
    mt5.initialize()
    acoes = pegando_todos_os_tickers()
    
    timezone = pytz.timezone('Brazil/West')
    data_inicial = (datetime.datetime.now(tz=timezone) - datetime.timedelta(days = 1095))
    data_final = datetime.datetime.now(tz=timezone)

    lista_df_cotacoes = []
    for acao in acoes:
        try:
            cotacoes = mt5.copy_rates_range(acao, mt5.TIMEFRAME_D1, data_inicial, data_final)
            cotacoes = pd.DataFrame(cotacoes)

            cotacoes = cotacoes[['time', 'open', 'high', 'low', 'close']]
            cotacoes['time'] = pd.to_datetime(cotacoes['time'], unit='s')
            cotacoes['ticker'] = acao
        except:
            print(acao)
        
        lista_df_cotacoes.append(cotacoes)

    cotacoes_finais = pd.concat(lista_df_cotacoes)
    empresas = cotacoes_finais['ticker'].unique()
    df_empresas = pd.DataFrame({'tickers': empresas})

    df_empresas.to_csv('src/dados_files/tickers.csv', index=False)
    cotacoes_finais.to_parquet('src/dados_files/cotacoes.parquet', index=False)


if __name__ == '__main__':
    construcao_historica_cotacoes()
    