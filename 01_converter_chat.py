import json
import sys

def converter_chat(input_file='chat_raw.live_chat.json', output_file='chat_youtube.json'):
    mensagens = []
    print(f"Processando '{input_file}'...")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    item = json.loads(line)
                    action = item.get('replayChatItemAction', {}).get('actions', [{}])[0]
                    
                    # Trata mensagens normais
                    msg_renderer = action.get('addChatItemAction', {}).get('item', {}).get('liveChatTextMessageRenderer')
                    if msg_renderer:
                        autor = msg_renderer.get('authorName', {}).get('simpleText', 'Anônimo')
                        runs = msg_renderer.get('message', {}).get('runs', [])
                        texto = ''.join([r.get('text', '') for r in runs])
                        
                        timestamp_usec = int(item.get('replayChatItemAction', {}).get('videoOffsetTimeMsec', 0))
                        timestamp_sec = timestamp_usec / 1000.0
                        
                        mensagens.append({
                            'timestamp': timestamp_sec,
                            'autor': autor,
                            'mensagem': texto
                        })
                except Exception:
                    continue
                    
        with open(output_file, 'w', encoding='utf-8') as out:
            json.dump(mensagens, out, ensure_ascii=False, indent=4)
            
        print(f"Sucesso! Total de {len(mensagens)} mensagens convertidas para '{output_file}'.")

    except Exception as e:
        print(f"Erro ao converter: {e}")

if __name__ == '__main__':
    # Permite rodar: python 01_converter_chat.py dados_valorant_masters/chat_raw.live_chat.json dados_valorant_masters/chat_youtube.json
    inp = sys.argv[1] if len(sys.argv) > 1 else 'chat_raw.live_chat.json'
    out = sys.argv[2] if len(sys.argv) > 2 else 'chat_youtube.json'
    converter_chat(inp, out)