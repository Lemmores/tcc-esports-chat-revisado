import json
import sys
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams.update({'font.size': 12, 'font.family': 'sans-serif'})

def analisar_dados(input_file='chat_youtube.json', output_img='grafico_mpm.png', titulo='Volume de Mensagens por Minuto (MPM)'):
    with open(input_file, 'r', encoding='utf-8') as f:
        dados = json.load(f)
        
    df = pd.DataFrame(dados)
    
    # Filtrar bots comuns (pode adicionar mais se necessário)
    bots = ['Fossabot', 'Nightbot', 'StreamElements', 'Moobot']
    df = df[~df['autor'].str.contains('|'.join(bots), case=False, na=False)]
    
    df['minuto'] = (df['timestamp'] // 60).astype(int)
    mpm = df.groupby('minuto').size().reset_index(name='total_mensagens')
    
    plt.figure(figsize=(11, 4.5))
    plt.plot(mpm['minuto'], mpm['total_mensagens'], color='#2b5c8f', linewidth=1.8)
    
    plt.title(titulo, fontsize=12, fontweight='bold', pad=15)
    plt.xlabel('Tempo decorrido (Minutos)', fontsize=11)
    plt.ylabel('Quantidade de Mensagens', fontsize=11)
    plt.grid(True, linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    plt.savefig(output_img, dpi=300)
    print(f"Gráfico '{output_img}' exportado com alta resolução!")

    palavras = pd.Series(' '.join(df['mensagem'].dropna()).split()).value_counts()
    print("\n--- Top 15 Termos/Emotes Mais Frequentes ---")
    print(palavras.head(15))

if __name__ == '__main__':
    inp = sys.argv[1] if len(sys.argv) > 1 else 'chat_youtube.json'
    out = sys.argv[2] if len(sys.argv) > 2 else 'grafico_mpm.png'
    tit = sys.argv[3] if len(sys.argv) > 3 else 'Volume de Mensagens por Minuto (MPM) - Chat ao Vivo'
    analisar_dados(inp, out, tit)