import socket
import threading
import json
import time
import random

HOST = "127.0.0.1"
PORT = 5555

BOT_COUNT = 20

def bot():

    try:

        s = socket.socket()
        s.connect((HOST, PORT))

        print("Bot conectado")

        while True:

            msg = {
                "action": "accelerate"
            }

            s.send(json.dumps(msg).encode())

            time.sleep(random.uniform(0.1, 0.5))

    except Exception as e:
        print("Error:", e)

for i in range(BOT_COUNT):

    threading.Thread(
        target=bot,
        daemon=True
    ).start()

print(f"{BOT_COUNT} bots iniciados")

while True:
    time.sleep(1)