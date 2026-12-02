from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import re

BASE = Path(__file__).resolve().parent
BOTS = ["Fossabot", "Nightbot", "StreamElements", "Moobot"]

# Configuração das pastas conforme sua estrutura no VS Code
eventos = {
    'Worlds 2024 (LoL)': {'pasta': 'dados_mundial_lol', 'categoria': 'E-sports'},
    'Valorant Champions': {'pasta': 'dados_valorant_champions', 'categoria': 'E-sports'},
    'Final Free Fire': {'pasta': 'dados_freefire', 'categoria': 'E-sports'},
    'Playoffs CBLOL': {'pasta': 'dados_cblol', 'categoria': 'E-sports'},
    'Skate Street Fem.': {'pasta': 'dados_skate_feminino', 'categoria': 'Tradicional'},
    'Vôlei de Praia Fem.': {'pasta': 'dados_volei_de_praia_feminino', 'categoria': 'Tradicional'},
    'Tênis de Mesa': {'pasta': 'dados_tenis_de_mesa', 'categoria': 'Tradicional'}
}

# Stopwords básicas em português e inglês para limpar as wordclouds
stopwords = set([
    'de', 'a', 'o', 'que', 'e', 'do', 'da', 'em', 'um', 'para', 'com', 'não', 'uma',
    'os', 'no', 'se', 'na', 'por', 'mais', 'as', 'dos', 'como', 'mas', 'ao', 'ele',
    'das', 'à', 'seu', 'sua', 'ou', 'quando', 'muito', 'nos', 'já', 'eu', 'também',
    'só', 'pelo', 'pela', 'até', 'isso', 'ela', 'entre', 'depois', 'sem', 'mesmo',
    'aos', 'seus', 'quem', 'nas', 'me', 'esse', 'eles', 'você', 'essa', 'num', 'nem',
    'suas', 'meu', 'às', 'minha', 'numa', 'pelos', 'elas', 'qual', 'nós', 'lhe',
    'the', 'to', 'and', 'is', 'in', 'it', 'you', 'of', 'for', 'on', 'that', 'this',
    'pra', 'pro', 'tá', 'vai', 'q', 'vc', 'n', 'tb', 'pq', 'mt', 'kk', 'kkk', 'kkkk'
])

textos_esports = []
textos_tradicional = []
dados_zscore = {}

print("=== RESUMO QUANTITATIVO PARA REPRODUTIBILIDADE (PASSO 6) ===\n")

for nome, info in eventos.items():
    caminho_json = BASE / info['pasta'] / 'chat_youtube.json'
    
    if not caminho_json.exists():
        print(f"[AVISO] Arquivo não encontrado: {caminho_json}")
        continue

    with open(caminho_json, 'r', encoding='utf-8') as f:
        dados = json.load(f)
    
    df = pd.DataFrame(dados)
    
    # Verifica os nomes das colunas comuns geradas pelos seus scripts anteriores
    col_msg = 'mensagem'
    col_autor = 'autor'
    col_tempo = 'timestamp'

    colunas_obrigatorias = {col_msg, col_autor, col_tempo}

    if not colunas_obrigatorias.issubset(df.columns):
        print(f"[AVISO] Colunas incompatíveis: {nome}")
        continue

    total_msgs = len(df)
    usuarios_unicos = df[col_autor].nunique() if col_autor else "N/A"
    
    print(f"Evento: {nome} ({info['categoria']})")
    print(f"  - Total de mensagens: {total_msgs}")
    print(f"  - Usuários únicos: {usuarios_unicos}")

    # Coleta texto para Wordcloud: corpus original, sem filtro temporal ou de bots.
    mensagens_limpas = df[col_msg].dropna().astype(str).tolist()
    if info['categoria'] == 'E-sports':
        textos_esports.extend(mensagens_limpas)
    else:
        textos_tradicional.extend(mensagens_limpas)

    # MPM: mesmos critérios temporais e de bots do script 06.
    temporal = df.copy()
    temporal[col_tempo] = pd.to_numeric(temporal[col_tempo], errors='coerce')
    temporal = temporal.dropna(subset=[col_tempo])
    temporal = temporal[np.isfinite(temporal[col_tempo]) & (temporal[col_tempo] >= 0)].copy()
    if temporal.empty:
        print(f"[AVISO] Sem timestamps válidos: {nome}")
        continue

    ultimo_minuto = int(temporal[col_tempo].max() // 60)
    temporal = temporal[~temporal[col_autor].str.contains(
        '|'.join(BOTS), case=False, na=False)].copy()
    temporal['minuto'] = (temporal[col_tempo] // 60).astype(int)
    mpm = temporal.groupby('minuto').size().reindex(
        range(ultimo_minuto + 1), fill_value=0)
    media = mpm.mean()
    desvio = mpm.std(ddof=0)
    print(f"  - Média MPM filtrado: {media:.2f} | Pico MPM: {mpm.max()}")
    if desvio == 0:
        print(f"[AVISO] Z-score indefinido (desvio zero): {nome}")
        continue
    z_score = (mpm - media) / desvio
    dados_zscore[nome] = {
        'z': z_score,
        'categoria': info['categoria'],
        'media_mpm': media,
        'pico_mpm': mpm.max()
    }

# --- 1. GERAR GRÁFICO COMPARATIVO COM Z-SCORE (PASSO 4) ---
if dados_zscore:
    plt.figure(figsize=(14, 6))
    for nome, d in dados_zscore.items():
        # Normaliza o eixo X (0% a 100% do recorte observado) para comparar lives de durações diferentes
        progresso_tempo = np.linspace(0, 100, len(d['z']))
        estilo = '-' if d['categoria'] == 'E-sports' else '--'
        alpha = 0.85 if d['categoria'] == 'E-sports' else 0.75
        plt.plot(progresso_tempo, d['z'].values, linestyle=estilo, alpha=alpha, label=f"{nome} ({d['categoria']})")

    plt.axhline(0, color='black', linewidth=0.8, linestyle=':')
    plt.axhline(2, color='red', linewidth=0.8, linestyle=':', label='Referência exploratória (Z = 2)')
    plt.title('Atividade Relativa do Chat (Z-Score do MPM)', fontsize=13)
    plt.xlabel('Progresso do recorte analisado (%)', fontsize=11)
    plt.ylabel('Z-Score (Desvios Padrão acima/abaixo da média)', fontsize=11)
    plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(BASE / 'grafico_zscore_comparativo.png', dpi=300)
    plt.close()
    print("[OK] Gráfico 'grafico_zscore_comparativo.png' gerado com sucesso!")

# --- 2. GERAR WORDCLOUDS COMPARATIVAS (PASSO 7) ---
def gerar_nuvem(lista_textos, titulo, arquivo_saida, colormap):
    texto_unico = " ".join(lista_textos).lower()
    # Remove URLs e caracteres especiais mantendo letras e acentos
    texto_unico = re.sub(r'http\S+|[^a-zà-ú0-9!\s]', '', texto_unico)
    
    wc = WordCloud(
        width=1200, height=600,
        background_color='white',
        stopwords=stopwords,
        max_words=100,
        colormap=colormap,
        collocations=False,
        random_state=42
    ).generate(texto_unico)
    
    plt.figure(figsize=(12, 6))
    plt.imshow(wc, interpolation='bilinear')
    plt.axis('off')
    plt.title(titulo, fontsize=15, pad=15)
    plt.tight_layout()
    plt.savefig(BASE / arquivo_saida, dpi=300)
    plt.close()
    print(f"[OK] Nuvem de palavras '{arquivo_saida}' gerada com sucesso!")

if textos_esports:
    gerar_nuvem(textos_esports, 'Vocabulário Predominante - Transmissões de E-sports', 'wordcloud_esports.png', 'viridis')

if textos_tradicional:
    gerar_nuvem(textos_tradicional, 'Vocabulário Predominante - Esportes Tradicionais (CazéTV)', 'wordcloud_tradicional.png', 'plasma')