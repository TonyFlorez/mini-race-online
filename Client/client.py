import socket
import threading
import json
import pygame

from config import *

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mini Race Online")

clock = pygame.time.Clock()


font = pygame.font.SysFont(None, 24)

def main_menu():

    input_box = pygame.Rect(250, 220, 300, 50)

    start_button = pygame.Rect(300, 320, 200, 50)

    exit_button = pygame.Rect(300, 390, 200, 50)

    player_name = ""

    active = False

    while True:

        screen.fill((30, 30, 30))

        title_font = pygame.font.SysFont(None, 60)

        title = title_font.render(
            "MINI RACE ONLINE",
            True,
            (255, 255, 255)
        )

        screen.blit(title, (170, 100))

        pygame.draw.rect(
            screen,
            (255, 255, 255),
            input_box,
            2
        )

        name_text = font.render(
            player_name,
            True,
            (255, 255, 255)
        )

        screen.blit(
            name_text,
            (input_box.x + 10, input_box.y + 15)
        )

        label = font.render(
            "Nombre:",
            True,
            (255, 255, 255)
        )

        screen.blit(label, (250, 190))

        pygame.draw.rect(
            screen,
            (0, 180, 0),
            start_button
        )

        start_text = font.render(
            "Iniciar Carrera",
            True,
            (255, 255, 255)
        )

        screen.blit(
            start_text,
            (340, 337)
        )

        pygame.draw.rect(
            screen,
            (180, 0, 0),
            exit_button
        )

        exit_text = font.render(
            "Salir",
            True,
            (255, 255, 255)
        )

        screen.blit(
            exit_text,
            (385, 407)
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if input_box.collidepoint(event.pos):
                    active = True
                else:
                    active = False

                if start_button.collidepoint(event.pos):

                    if player_name.strip() != "":
                        return player_name

                if exit_button.collidepoint(event.pos):

                    pygame.quit()
                    exit()

            if event.type == pygame.KEYDOWN and active:

                if event.key == pygame.K_BACKSPACE:

                    player_name = player_name[:-1]

                else:

                    if len(player_name) < 15:
                        player_name += event.unicode

player_name = main_menu()

client = socket.socket()
client.connect((SERVER_IP, SERVER_PORT))

join_msg = {
    "action": "join",
    "name": player_name
}

client.send(
    json.dumps(join_msg).encode()
)

game_state = {"players": {}}

colors = [
    (255, 0, 0),
    (0, 0, 255),
    (0, 255, 0),
    (255, 255, 0),
    (255, 0, 255),
    (0, 255, 255),
]


def receive_data():
    global game_state

    while True:
        try:
            data = client.recv(4096)

            if not data:
                break

            game_state = json.loads(data.decode())

        except:
            break


threading.Thread(
    target=receive_data,
    daemon=True
).start()

running = True
while running:

    clock.tick(FPS)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_SPACE:

                msg = {
                    "action": "accelerate"
                }

                client.send(
                    json.dumps(msg).encode()
                )

    # Fondo
    screen.fill((40, 40, 40))

    # Carriles
    for lane_y in [100, 200, 300, 400]:
        pygame.draw.line(
            screen,
            (255, 255, 255),
            (0, lane_y),
            (WIDTH, lane_y),
            2
        )

    # Meta tipo bandera a cuadros
    for y in range(0, HEIGHT, 40):

        if (y // 40) % 2 == 0:
            color_meta = (255, 255, 255)
        else:
            color_meta = (0, 0, 0)

        pygame.draw.rect(
            screen,
            color_meta,
            (780, y, 20, 40)
        )

    players = game_state.get("players", {})

    for i, (pid, player) in enumerate(players.items()):

        x = player["x"]

        lane = player["lane"]

        y = 50 + lane * 100

        car_color = colors[i % len(colors)]

        # Nombre del jugador
        text = font.render(
            player["name"],
            True,
            (255, 255, 255)
        )

        screen.blit(
            text,
            (x, y - 25)
        )

        # Cuerpo del carro
        pygame.draw.rect(
            screen,
            car_color,
            (x, y, 60, 25)
        )

        # Techo
        pygame.draw.rect(
            screen,
            car_color,
            (x + 15, y - 10, 30, 10)
        )

        # Ruedas
        pygame.draw.circle(
            screen,
            (0, 0, 0),
            (x + 10, y + 25),
            5
        )

        pygame.draw.circle(
            screen,
            (0, 0, 0),
            (x + 50, y + 25),
            5
        )

        pygame.draw.circle(
            screen,
            (0, 0, 0),
            (x + 10, y),
            5
        )

        pygame.draw.circle(
            screen,
            (0, 0, 0),
            (x + 50, y),
            5
        )

    pygame.display.flip()

pygame.quit()
client.close()