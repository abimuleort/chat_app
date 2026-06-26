# ---------- Importacion de Librerias ----------
import selectors # Permite manejar multiples conexiones al mismo tiempo
import socket
import datetime  #Permite trabajar con fecha y hora

# ---------- Definicion de Constantes ----------
HOST = "0.0.0.0" # Acepta conexiones desde cualquier IP
PORT = 12345     # Puerto del servidor
BUFFER = 4096    # Tamaño del buffer para recibir mensajes

clients = {}                                        # Guarda todos los clientes conectados
sel = selectors.DefaultSelector()                   # Crea el selector principal
log_file = open("chat.log", "a", encoding="utf-8")  # Guarda historial

# ---------- Funcion Tiempo ----------
def timestamp():
    return datetime.datetime.now().strftime("%H:%M:%S") # Obtiene hora actual

# ---------- Funcion Login ----------
def login(message):                 
    log_file.write(message + "\n") # Escribe el mensaje en el archivo
    log_file.flush()               # Fuerza la escritura inmediata en el disco

# ---------- Funcion Broadcast ----------
def broadcast(message, sender=None):
    muertos = []                                      # Lista de sockets muertos
    for sock in clients:
        if sock != sender:                            # No se reenvia al emisor
            try:
                sock.send(message.encode("utf-8"))
            except Exception:
                muertos.append(sock)                  # Si falla, el socket esta muerto
    for sock in muertos:
        disconnect(sock, motive="socket muerto en broadcast") # Desconecta

# ---------- Funcion Desconexion ----------
def disconnect(sock, motive="desconexión"):
    if sock not in clients:
        return
    name = clients.pop(sock)["name"]
    message = f"[{timestamp()}] *** {name} abandonó el chat ({motive}) ***"
    try: sel.unregister(sock)
    except Exception: pass
    try: sock.close()
    except Exception: pass
    broadcast(message)
    login(message)
    print(message)

# ---------- Funcion Aceptar Cliente ----------
def accept_client(server_sock):
    conn, addr = server_sock.accept()
    conn.setblocking(True)
    try:
        conn.send("Ingresá tu nombre de usuario: ".encode("utf-8"))
        conn.settimeout(30)
        name = conn.recv(BUFFER).decode("utf-8").strip() or f"Anonimo_{addr[1]}"
    except socket.timeout:
        name = f"Anonimo_{addr[1]}"
    except (ConnectionResetError, OSError):
        conn.close()
        return

    conn.setblocking(False)
    clients[conn] = {"name": name, "addr": addr, "muted": False}
    sel.register(conn, selectors.EVENT_READ, data="client")

    message = f"[{timestamp()}] *** {name} se unió al chat ***"
    broadcast(message)
    login(message)
    print(message)

# ---------- Funcion Manejo del Cliente ----------
def manage_client(sock):
    try:
        data = sock.recv(BUFFER)
        if not data:
            disconnect(sock, motive="desconexión limpia")
            return

        text = data.decode("utf-8").strip()
        name = clients[sock]["name"]

        if text == "/exit":
            disconnect(sock, motive="salida voluntaria")

        elif text.startswith("/mute "):
            objetivo_nombre = text[6:].lstrip("@").strip()
            objetivo_sock = next(
                (s for s, info in clients.items() if info["name"] == objetivo_nombre), None
            )
            if objetivo_sock:
                clients[objetivo_sock]["muted"] = True
                sock.send(f"Muteaste a {objetivo_nombre}\n".encode())
                objetivo_sock.send("[Fuiste muteado, nadie puede escucharte]\n".encode())
            else:
                sock.send(f"Usuario '{objetivo_nombre}' no encontrado.\n".encode())

        elif clients[sock]["muted"]:
            sock.send("[Estás muteado, nadie puede escucharte]\n".encode())

        else:
            message = f"[{timestamp()}] {name}: {text}\n"
            broadcast(message, sender=sock)
            login(message.strip())

    except (ConnectionResetError, OSError):
        disconnect(sock, motive="caída inesperada")

# ---------- Funcion Main ----------
def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((HOST, PORT))
    server_sock.listen()
    server_sock.setblocking(False)
    sel.register(server_sock, selectors.EVENT_READ, data="server")
    print(f"Servidor escuchando en {PORT}...")

    try:
        while True:
            for key, _ in sel.select(timeout=1):
                if key.data == "server":
                    accept_client(key.fileobj)
                else:
                    manage_client(key.fileobj)
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        sel.close()
        server_sock.close()
        log_file.close()

if __name__ == "__main__":
    main()