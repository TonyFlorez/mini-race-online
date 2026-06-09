import socket
import threading
import json

HOST = "0.0.0.0"
PORT = 5555

FINISH_LINE = 750

players = {}
connections = []
player_counter = 0

lock = threading.Lock()


def broadcast_game_state():
    state = {
        "players": players
    }

    data = json.dumps(state).encode()

    for conn in connections[:]:
        try:
            conn.send(data)
        except:
            connections.remove(conn)


def handle_client(conn, player_id):

    global players

    try:

        while True:

            data = conn.recv(1024)

            if not data:
                break

            message = json.loads(data.decode())

            if message["action"] == "join":

                 players[str(player_id)]["name"] = message["name"]

            elif message["action"] == "accelerate":

                with lock:

                    players[str(player_id)]["x"] += 10

                    if players[str(player_id)]["x"] >= FINISH_LINE:

                        print(
                                f"🏆 {players[str(player_id)]['name']} ganó la carrera"
                )

            broadcast_game_state()

    except Exception as e:
        print(f"Error jugador {player_id}: {e}")

    finally:

        print(f"Jugador {player_id} desconectado")

        if str(player_id) in players:
            del players[str(player_id)]

        if conn in connections:
            connections.remove(conn)

        conn.close()


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((HOST, PORT))
server.listen()

print(f"Servidor iniciado en puerto {PORT}")

while True:

    conn, addr = server.accept()

    player_counter += 1

    lane = (player_counter - 1) % 4

    players[str(player_counter)] = {
    "name": "SinNombre",
    "x": 50,
    "lane": lane
}

    connections.append(conn)

    print(
        f"Jugador {player_counter} conectado desde {addr}"
    )

    threading.Thread(
        target=handle_client,
        args=(conn, player_counter),
        daemon=True
    ).start()

    broadcast_game_state()