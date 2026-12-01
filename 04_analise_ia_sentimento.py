import json
import re
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

EVENTOS = {'Worlds 2024 (LoL)': 'dados_mundial_lol', 'Valorant Champions': 'dados_valorant_champions', 'Final Free Fire': 'dados_freefire', 'Playoffs CBLOL': 'dados_cblol'}
RITUAL = {'gg','wp','f','penta'}
PROVOCACAO = {'lixo','chora','ruim','fk','apelão','apelona','puliça','ridículo'}
APOIO = {'t1','blg','loud','vit','vitality','fluxo','pain','faker','vamo','vamos','bora','boa','mito','craque','monstro','gigante'}
UTILITARIO = {'drop','drops','prêmio','premio','código','resgatar'}
POSITIVAS = {'gg','wp','foda','mito','rei','lindo','joga','ganhou','boa','perfeito','craque','monstro','top','gigante'}
NEGATIVAS = {'lixo','ruim','chora','puliça','horrível','bosta','fdp','chato','perdeu','throw','fk','apelão'}

def classificar_intencao_e_sentimento(texto):
    tokens = set(re.findall(r'![\w]+|\w+', str(texto).lower()))
    if any(t.startswith('!') for t in tokens) or tokens & UTILITARIO: categoria = 'Comando / Utilitário'
    elif tokens & RITUAL: categoria = 'Ritual Coletivo'
    elif tokens & PROVOCACAO: categoria = 'Provocação / Zoação'
    elif tokens & APOIO: categoria = 'Apoio / Torcida'
    else: categoria = 'Não classificado'
    pos, neg = bool(tokens & POSITIVAS), bool(tokens & NEGATIVAS)
    sentimento = 'Misto' if pos and neg else 'Positivo' if pos else 'Negativo' if neg else 'Sem correspondência'
    return categoria, sentimento

def main():
    linhas = []
    for evento, pasta in EVENTOS.items():
        df = pd.DataFrame(json.loads((Path(pasta)/'chat_youtube.json').read_text(encoding='utf-8')))
        mensagens = df['mensagem'].dropna().astype(str)
        for msg in mensagens.sample(n=min(1500,len(mensagens)), random_state=42):
            cat, sent = classificar_intencao_e_sentimento(msg)
            linhas.append((evento,cat,sent))
    df = pd.DataFrame(linhas, columns=['Evento','Categoria','Polaridade'])
    for coluna, arquivo in [('Categoria','grafico_ia_categorias'),('Polaridade','grafico_ia_sentimentos')]:
        tabela = pd.crosstab(df.Evento,df[coluna]).reindex(EVENTOS)
        tabela.to_csv(arquivo+'.csv')
        pct = tabela.div(tabela.sum(axis=1),axis=0)*100
        ax = pct.plot.bar(figsize=(11,5),rot=0,width=.8)
        ax.set_ylabel('Percentual da amostra (%)'); ax.set_xlabel(''); ax.legend(loc='upper center',bbox_to_anchor=(.5,-.12),ncol=3,fontsize=9)
        ax.figure.tight_layout(); ax.figure.savefig(arquivo+'.png',dpi=300); plt.close(ax.figure)
        print(tabela.to_string())
if __name__ == '__main__': main()
