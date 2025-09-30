from dash2.app import *
import dash_bootstrap_components as dbc
from dash import Dash, html, dcc, dash_table, callback
import pandas as pd
from dash.dependencies import Input, Output


lista_jornais_br = ['G1', 'Valor Econômico', 'Brazil Journal']
lista_jornais_mundo = ['WSJ', 'Financial Times', 'Fortune 500']

layout_brasil = [
    dbc.Row([
        dbc.Col([html.H1('Brasil', className='local-noticias')]),
        dbc.Col()
    ]),

    dbc.Row([
        dbc.Col([html.Img(id='imagem-jornal', style={'max-width': '50px'})],
                style={'margin-top': '24px'}, md=1),
        dbc.Col([html.Div(dcc.Dropdown(lista_jornais_br, value='Brazil Journal', id='escolher-jornal-br', className='dcc-padrao',
                                      style={'background-color': 'black', 'color': 'white', 'margin': '12px 0px 0px 0px'}),
                        style={'width': '25%'})],
                style={'margin-top': '24px'})
    ]),

    dbc.Row([html.H1('Finanças', className='classe-noticias')]),
    html.Div(id='financas-br', style={'display': 'flex', 'flex-wrap': 'wrap', 'gap': '12px'}),

    dbc.Row([html.H1('Tecnologia', className='classe-noticias')]),
    html.Div(id='tech-br', style={'display': 'flex', 'flex-wrap': 'wrap', 'gap': '12px'})
]

layout_mundo = [
    dbc.Row([
        dbc.Col(html.H1('Mundo', className='local-noticias')),
        dbc.Col([])
    ]),

    dbc.Row([
        dbc.Col(html.Img(id='imagem-jornal-mundo', style={'max-width': '50px'}),
                style={'margin-top': '24px'}, md=2),
        dbc.Col(html.Div(dcc.Dropdown(lista_jornais_mundo, value='WSJ', id='escolher-jornal-mundo', className='dcc-padrao',
                                      style={'background-color': 'black', 'color': 'white', 'margin': '12px 0px 0px 0px'}),
                        style={'width': '25%'}),
                style={'margin-top': '24px'})
    ]),

    dbc.Row([html.H1('Finanças', className='classe-noticias')]),
    html.Div(id='financas-mundo', style={'display': 'flex', 'flex-wrap': 'wrap', 'gap': '12px'}),

    dbc.Row([
        dbc.Col([html.H1('Tecnologia', className='classe-noticias')], md=4, style={'margin-left': '-14px'}),
        dbc.Col(dcc.RadioItems(['  Deep Dive/IA'], id='botao-edicao-especial'), style={'display': 'flex', 'justify-content': 'left', 'margin-top': '30px'})
    ]),

    html.Div(id='tech-mundo', style={'display': 'flex', 'flex-wrap': 'wrap', 'gap': '12px'})
]


def gerar_tabela_noticias(noticias, jornal, tema):
    # --- 1. Filtra o DataFrame como você já fazia ---
    if jornal == 'G1':
        noticias_filtradas = noticias[(noticias['jornal'] == 'g1') & (noticias['topico'] == tema)]
    elif jornal == 'Brazil Journal':
        noticias_filtradas = noticias[(noticias['jornal'] == 'brazil_journal') & (noticias['topico'] == tema)]
    elif jornal == 'Valor Econômico':
        noticias_filtradas = noticias[(noticias['jornal'] == 'valor_economico') & (noticias['topico'] == tema)]
    elif jornal == 'WSJ':
        noticias_filtradas = noticias[(noticias['jornal'] == 'wsj') & (noticias['topico'] == tema)]    
        if tema == 'ia':
            noticias_faltantes = pd.DataFrame({'manchete': '-', 'subtopico': '-', 'link': '-', 'jornal': '-'}, index=[0])
            noticias_filtradas = pd.concat([noticias, noticias_faltantes], ignore_index=True)
        #print(noticias_filtradas)
    elif jornal == 'Financial Times':
        noticias_filtradas = noticias[(noticias['jornal'] == 'ft') & (noticias['topico'] == tema)]
    elif jornal == 'Fortune 500':
        noticias_filtradas = noticias[(noticias['jornal'] == 'fortune') & (noticias['topico'] == tema)]
    else:
        noticias_filtradas = pd.DataFrame() # Retorna DF vazio se o jornal não for encontrado

    # Preenche valores nulos para evitar erros posteriores
    noticias_filtradas = noticias_filtradas.fillna('-')

    # --- 2. Verifica se há notícias para exibir ---
    if noticias_filtradas.empty:
        return dbc.Alert(f"Nenhuma notícia encontrada para '{jornal}' no momento.", color="info")

    # --- 3. Cria os componentes das notícias em um loop ---
    # .head(6) garante que nunca vamos processar mais de 6 notícias
    cols_noticias = []
    for index, noticia in noticias_filtradas.head(6).iterrows():
        coluna = dbc.Col([
            html.A(children=[
                html.P(children=noticia['subtopico'], className='h3-noticias'),
                html.H3(children=noticia['manchete'], className='manchete')
            ],
            href=noticia['link'],
            target='_blank',
            className='links-noticias')
        ], style={'width': '375px'})
        
        cols_noticias.append(coluna)

    # --- 4. Monta as linhas (Rows) com as colunas criadas ---
    # Agrupa as colunas de duas em duas para formar as linhas
    layout_final = []
    for i in range(0, len(cols_noticias), 2):
        # Pega a coluna atual e a próxima (se existir)
        linha_cols = cols_noticias[i : i+2] 
        layout_final.append(dbc.Row(linha_cols))

    return layout_final

@app.callback(Output('imagem-jornal', 'src'), Input('escolher-jornal-br', 'value'))
def update_options(jornal):
    if jornal == 'G1':
        src = 'assets/g1.png'
    if jornal == 'Valor Econômico':
        src = 'assets/valor.png'
    if jornal == 'Brazil Journal':
        src = 'assets/bj.png'
    
    return src

@app.callback(Output('imagem-jornal-mundo', 'src'), Input('escolher-jornal-mundo', 'value'))
def update_options(jornal):
    if jornal == 'WSJ':
        src = 'assets/wsj.png'
    if jornal == 'Financial Times':
        src = 'assets/ft.png'
    if jornal == 'Fortune 500':
        src = 'assets/fortune.png'
    
    return src

@callback(Output('financas-br', 'children'), Input('escolher-jornal-br', 'value'))
def update_options(jornal):
    noticias = pd.read_csv('src/dados_files/noticias.csv')
    noticias['manchete'] = noticias['manchete'].str.strip()

    layout_tabela = gerar_tabela_noticias(noticias, jornal, 'economia')

    return layout_tabela

@app.callback(Output('tech-br', 'children'), Input('escolher-jornal-br', 'value'))
def update_options(jornal):
    noticias = pd.read_csv('src/dados_files/noticias.csv')
    noticias['manchete'] = noticias['manchete'].str.strip()

    layout_tabela = gerar_tabela_noticias(noticias, jornal, 'tech')

    return layout_tabela

@app.callback(Output('financas-mundo', 'children'), Input('escolher-jornal-mundo', 'value'))
def update_options(jornal):
    noticias = pd.read_csv('src/dados_files/noticias.csv')
    noticias['manchete'] = noticias['manchete'].str.strip()

    layout_tabela = gerar_tabela_noticias(noticias, jornal, 'economia')

    return layout_tabela

@app.callback(Output('tech-mundo', 'children'), [Input('escolher-jornal-mundo', 'value'), Input('botao-edicao-especial', 'value')])
def update_options(jornal, botao):
    noticias = pd.read_csv('src/dados_files/noticias.csv')
    noticias['manchete'] = noticias['manchete'].str.strip()

    if botao == 'Deep Dive/IA':
        if jornal == 'Financial Times':
            layout_tabela = gerar_tabela_noticias(noticias, jornal, 'deep_dive')
        else:
            layout_tabela = gerar_tabela_noticias(noticias, jornal, 'ia')
    else:
        layout_tabela = gerar_tabela_noticias(noticias, jornal, 'tech')

    return layout_tabela


if __name__ == '__main__':
    noticias = pd.read_csv('src/dados_files/noticias.csv')
    noticias['manchete'] = noticias['manchete'].str.strip()
    a = gerar_tabela_noticias(noticias, 'WSJ', 'tech')
    #print(a)
    #noticias['manchete'] = noticias['manchete'].str.strip()
    #noticias = noticias[(noticias['jornal'] == 'g1') & (noticias['topico'] == 'economia')]
    #noticias.fillna('-')
    
    #print(noticias)

    #print(noticias['manchete'].iloc[0])
    #print(noticias['subtopico'].iloc[0])