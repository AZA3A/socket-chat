import socket
import threading
import sys

HOST = "0.0.0.0"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 12345

clients = {}
lock = threading.Lock()


def broadcast(message, sender=None):
    with lock:
        for conn in list(clients):
            if conn is sender:
                continue
            try:
                conn.sendall(message.encode("utf-8"))
            except OSError:
                clients.pop(conn, None)


def handle(conn, addr):
    try:
        name = conn.recv(1024).decode("utf-8").strip() or f"{addr[0]}:{addr[1]}"
        with lock:
            clients[conn] = name
        print(f"[+] Подключение: {name} ({addr[0]}:{addr[1]})")
        broadcast(f"*** {name} присоединяется к чату ***\n", conn)

        while True:
            data = conn.recv(1024)
            if not data:
                break
            text = data.decode("utf-8").strip()
            if text == "exit":
                break
            print(f"{name}: {text}")
            broadcast(f"{name}: {text}\n", conn)
    except (ConnectionResetError, OSError):
        pass
    finally:
        with lock:
            name = clients.pop(conn, "кто-то")
        conn.close()
        print(f"[-] Отключение: {name}")
        broadcast(f"*** {name} покидает чат ***\n")


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(10)
    print(f"Сервер чата запущен на порту {PORT}. Ctrl+C для остановки.")
    try:
        while True:
            conn, addr = server.accept()
            threading.Thread(target=handle, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nСервер остановлен")
    finally:
        server.close()


if __name__ == "__main__":
    main()
