
import json
from pathlib import Path
from collections import Counter

import pandas as pd
from langdetect import detect_langs, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

DetectorFactory.seed = 42

BASE = Path(__file__).resolve().parent
AMOSTRA = 1500
CONFIANCA_MINIMA = 0.80

EVENTOS = {
    "Worlds 2024": "dados_mundial_lol",
    "Final Free Fire": "dados_freefire",
    "Valorant Champions": "dados_valorant_champions",
    "Playoffs CBLOL": "dados_cblol",
    "Tenis de Mesa": "dados_tenis_de_mesa",
    "Volei de Praia": "dados_volei_de_praia_feminino",
    "Skate Street": "dados_skate_feminino"
}


def identificar_idioma(texto):
    texto = str(texto).strip()

    # Exige pelo menos 10 caracteres alfabeticos.
    if sum(c.isalpha() for c in texto) < 10:
        return "Indeterminado"

    try:
        idiomas = detect_langs(texto)
        principal = idiomas[0]

        if principal.prob >= CONFIANCA_MINIMA:
            return principal.lang

    except LangDetectException:
        pass

    return "Indeterminado"


resultados = []

for evento, pasta in EVENTOS.items():

    caminho = BASE / pasta / "chat_youtube.json"

    print(f"\nAnalisando: {evento}")

    with open(caminho, encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    df = pd.DataFrame(dados)

    mensagens = df["mensagem"].dropna().astype(str)

    amostra = mensagens.sample(
        n=min(AMOSTRA, len(mensagens)),
        random_state=42
    )

    contagem = Counter(
        identificar_idioma(msg) for msg in amostra
    )

    total = len(amostra)

    for idioma, quantidade in contagem.most_common():

        percentual = quantidade / total * 100

        print(
            f"{idioma}: {quantidade} "
            f"({percentual:.2f}%)"
        )

        resultados.append({
            "Evento": evento,
            "Idioma": idioma,
            "Quantidade": quantidade,
            "Percentual": round(percentual, 2)
        })

    cobertura = (
        total - contagem["Indeterminado"]
    ) / total * 100

    print(f"Cobertura: {cobertura:.2f}%")


pd.DataFrame(resultados).to_csv(
    BASE / "resultado_idiomas.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nAnalise concluida!")
print("Arquivo gerado: resultado_idiomas.csv")
