from telethon import TelegramClient, events
import asyncio
import random

api_id = 37967480
api_hash = '65fd82cf905e336479b128164fde45ba'

GRUPO_ORIGEM = -1002177664248
GRUPO_DESTINO = -5120389844

DELAY_MIN = 5
DELAY_MAX = 12

fila = asyncio.Queue()

client = TelegramClient('sessao_local', api_id, api_hash)

@client.on(events.NewMessage)
async def handler(event):
    try:
        print(f"Mensagem recebida | chat_id={event.chat_id} | texto={event.raw_text!r}")

        if event.chat_id == GRUPO_ORIGEM:
            print("Mensagem do grupo de origem detectada")
            await fila.put(event.message)
            print("Mensagem adicionada à fila")
    except Exception as e:
        print("Erro no handler:", e)

async def worker():
    while True:
        msg = await fila.get()

        delay = random.randint(DELAY_MIN, DELAY_MAX)
        print(f"Aguardando {delay}s...")
        await asyncio.sleep(delay)

        try:
            if msg.media:
                await client.send_file(
                    GRUPO_DESTINO,
                    msg.media,
                    caption=msg.text or ""
                )
            else:
                if msg.text:
                    await client.send_message(GRUPO_DESTINO, msg.text)

            print("Mensagem enviada com sucesso")
        except Exception as e:
            print("Erro ao enviar:", e)

        fila.task_done()

async def main():
    print("Iniciando client...")
    await client.start()
    print("Client iniciou.")
    print("Bot rodando...")

    print("Grupos visíveis nesta sessão:")
    async for dialog in client.iter_dialogs():
        print(f"Nome: {dialog.name} | ID: {dialog.id}")

    asyncio.create_task(worker())

    print("Entrando em escuta...")
    await client.run_until_disconnected()

try:
    asyncio.run(main())
except Exception as e:
    print("Erro fatal:", e)
input("Pressione Enter para fechar...")
