# Mineração de chats

Python 3.10+. Instale com `pip install -r requirements.txt`. Use yt-dlp para obter os chats das transmissões indicadas no TCC. Execute 01_converter_chat.py com os caminhos de entrada e saída, 02_gerar_grafico.py para cada evento, e 03 e 04 na raiz com as pastas dados_* locais. Não publique logs brutos nem convertidos. Os resultados do script 04 são agregados; amostra de até 1500 mensagens por evento, semente 42.


## Identificação exploratória dos idiomas

O script `05_identificar_idiomas.py` realiza a identificação
automática dos idiomas das mensagens das sete transmissões
analisadas no TCC.

### Execução

    python 05_identificar_idiomas.py

### Parâmetros metodológicos

- Amostra de até 1.500 mensagens por transmissão.
- Semente aleatória fixa: 42.
- Biblioteca: langdetect.
- Mínimo de 10 caracteres alfabéticos por mensagem.
- Limiar de classificação: 0,80.
- Mensagens sem classificação: Indeterminado.

### Resultados

O arquivo `resultado_idiomas.csv` contém os resultados
agregados por evento, idioma, quantidade e percentual.

### Limitações

A identificação possui caráter exploratório e não foi
submetida à validação manual sistemática. Gírias, emojis,
abreviações e mensagens curtas podem comprometer a
classificação automática.

Os registros brutos e convertidos dos chats não são
disponibilizados neste repositório, visando preservar
a privacidade dos usuários.

## Análise estatística do MPM

O script `06_analise_mpm.py` calcula estatísticas descritivas
das mensagens por minuto (MPM) das sete transmissões analisadas.

### Execução

```bash
python 06_analise_mpm.py
```

### Métricas calculadas

- Total de mensagens após filtragem;
- Quantidade de minutos analisados;
- Minutos sem mensagens;
- MPM médio;
- Mediana;
- Desvio-padrão populacional;
- Coeficiente de variação (CV);
- Pico máximo de mensagens por minuto.

Os intervalos sem mensagens são preenchidos com zero.
São descartados timestamps inválidos ou negativos e
mensagens de bots conhecidos.

Os resultados agregados são disponibilizados no arquivo
`resultado_mpm.csv`.

O MPM não é normalizado pela audiência simultânea.
As comparações possuem caráter exploratório e não
permitem estabelecer relações causais entre modalidade
esportiva e intensidade de engajamento.
