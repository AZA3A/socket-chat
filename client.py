import socket
import threading
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "localhost"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 12345


def receive(sock):
    while True:
        try:
            data = sock.recv(1024)
        except OSError:
            break
        if not data:
            print("\nСоединение с сервером закрыто")
            break
        print("\r" + data.decode("utf-8"), end="")
        print("> ", end="", flush=True)


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((HOST, PORT))
    except ConnectionRefusedError:
        print(f"Не удалось подключиться к {HOST}:{PORT}")
        return

    name = input("Ваше имя: ").strip()
    sock.sendall(name.encode("utf-8"))
    print(f"Вы в чате на {HOST}:{PORT}. Напишите exit для выхода.")

    threading.Thread(target=receive, args=(sock,), daemon=True).start()

    message = ""
    while message != "exit":
        try:
            message = input("> ")
        except (EOFError, KeyboardInterrupt):
            message = "exit"
        if message:
            sock.sendall(message.encode("utf-8"))

    sock.close()


if __name__ == "__main__":
    main()
