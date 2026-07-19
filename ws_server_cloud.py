import asyncio
import websockets
import json
import os

# Bağlı olan tüm istemcileri burada tutuyoruz
connected_clients = {}


async def broadcast(message, sender_socket=None):
    """Gelen mesajı, gönderen hariç herkese yollar."""
    if connected_clients:
        for client_socket in list(connected_clients.keys()):
            if client_socket != sender_socket:
                try:
                    await client_socket.send(message)
                except:
                    pass


async def handle_client(websocket):
    """Her yeni bağlantı için çalışır."""
    nickname = None
    try:
        first_message = await websocket.recv()
        data = json.loads(first_message)
        nickname = data.get("nickname", "Bilinmeyen")

        connected_clients[websocket] = nickname
        print(f"[BAĞLANDI] {nickname}")

        join_message = json.dumps({
            "type": "system",
            "text": f"{nickname} sohbete katıldı!"
        })
        await broadcast(join_message, sender_socket=websocket)

        async for message in websocket:
            data = json.loads(message)
            chat_message = json.dumps({
                "type": "message",
                "nickname": nickname,
                "text": data.get("text", "")
            })
            print(f"[MESAJ] {nickname}: {data.get('text', '')}")
            await broadcast(chat_message, sender_socket=websocket)

    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if websocket in connected_clients:
            del connected_clients[websocket]
            if nickname:
                leave_message = json.dumps({
                    "type": "system",
                    "text": f"{nickname} sohbetten ayrıldı."
                })
                await broadcast(leave_message)
                print(f"[AYRILDI] {nickname}")


async def main():
    HOST = "0.0.0.0"
    # Render gibi servisler PORT numarasını kendisi belirler (ortam değişkeni ile)
    # Yerelde (kendi bilgisayarında) test ederken PORT ayarlı değilse 5555 kullanılır
    PORT = int(os.environ.get("PORT", 5555))
    print(f"[SUNUCU BAŞLADI] {HOST}:{PORT} adresinde WebSocket dinleniyor...")
    async with websockets.serve(handle_client, HOST, PORT):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
