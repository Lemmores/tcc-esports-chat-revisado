
import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent

EVENTOS = {
    "Worlds 2024 (LoL)": "dados_mundial_lol",
    "Valorant Champions": "dados_valorant_champions",
    "Final Free Fire": "dados_freefire",
    "Playoffs CBLOL": "dados_cblol",
    "Tenis de Mesa": "dados_tenis_de_mesa",
    "Volei de Praia": "dados_volei_de_praia_feminino",
    "Skate Feminino": "dados_skate_feminino"
}

BOTS = [
    "Fossabot",
    "Nightbot",
    "StreamElements",
    "Moobot"
]

resultados = []

for evento, pasta in EVENTOS.items():

    caminho = BASE / pasta / "chat_youtube.json"

    if not caminho.exists():
        print(f"Arquivo nao encontrado: {caminho}")
        continue

    with open(caminho, "r", encoding="utf-8") as f:
        dados = json.load(f)

    df = pd.DataFrame(dados)

    df["timestamp"] = pd.to_numeric(
        df["timestamp"], errors="coerce"
    )

    df = df.dropna(subset=["timestamp"])

    # Considerar apenas timestamps nao negativos
    df = df[df["timestamp"] >= 0].copy()

    if df.empty:
        print(f"Sem timestamps validos: {evento}")
        continue

    # Limite temporal antes da filtragem dos bots
    ultimo_minuto = int(df["timestamp"].max() // 60)

    # Mesma filtragem utilizada no script 02
    df = df[
        ~df["autor"].str.contains(
            "|".join(BOTS),
            case=False,
            na=False
        )
    ].copy()

    df["minuto"] = (df["timestamp"] // 60).astype(int)

    # Contagem por minuto, incluindo minutos sem mensagens
    mpm = df.groupby("minuto").size()

    mpm = mpm.reindex(
        range(ultimo_minuto + 1),
        fill_value=0
    )

    media = mpm.mean()
    mediana = mpm.median()
    desvio = mpm.std(ddof=0)

    cv = (desvio / media * 100) if media > 0 else float("nan")

    resultados.append({
        "Evento": evento,
        "Mensagens": int(mpm.sum()),
        "Minutos analisados": len(mpm),
        "Minutos sem mensagens": int((mpm == 0).sum()),
        "MPM medio": round(media, 2),
        "Mediana": round(mediana, 2),
        "Desvio padrao": round(desvio, 2),
        "CV (%)": round(cv, 2),
        "Pico maximo": int(mpm.max())
    })

tabela = pd.DataFrame(resultados)

print("\nRESULTADOS DA ANALISE DE MPM\n")
print(tabela.to_string(index=False))

saida = BASE / "resultado_mpm.csv"

tabela.to_csv(
    saida,
    index=False,
    encoding="utf-8-sig"
)

print("\nAnalise concluida!")
print(f"Arquivo gerado: {saida.name}")
