import socket
import ipaddress
import sys
from concurrent.futures import ThreadPoolExecutor

TIMEOUT = 0.5


def check(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(TIMEOUT)
        return host, port, sock.connect_ex((host, port)) == 0


def main():
    if len(sys.argv) < 3:
        print("Использование: python3 scanner.py <IP или сеть> <порт | начало-конец>")
        print("Пример: python3 scanner.py 192.168.1.0/24 12345")
        print("Пример: python3 scanner.py localhost 1-1024")
        return

    target, ports_arg = sys.argv[1], sys.argv[2]
    if "/" in target:
        hosts = [str(h) for h in ipaddress.ip_network(target, strict=False).hosts()]
    else:
        hosts = [target]

    if "-" in ports_arg:
        start, end = map(int, ports_arg.split("-"))
        ports = range(start, end + 1)
    else:
        ports = [int(ports_arg)]

    print(f"Сканирую {len(hosts)} узл. x {len(ports)} порт(ов)...")
    found = 0
    with ThreadPoolExecutor(max_workers=200) as pool:
        for host, port, is_open in pool.map(lambda hp: check(*hp), [(h, p) for h in hosts for p in ports]):
            if is_open:
                print(f"Открыт: {host}:{port}")
                found += 1
    print(f"Готово. Открытых портов: {found}")


if __name__ == "__main__":
    main()
