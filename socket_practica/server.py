# server.py
import socket
import threading

HOST = '127.0.0.1'   # localhost
PORT = 5000

def handle_client(conn: socket.socket, addr):
    print(f"[CONNECT] Cliente conectado desde {addr}")
    try:
        with conn:
            while True:
                data = conn.recv(1024)
                if not data:
                    # cliente desconectó inesperadamente
                    print(f"[DISCONNECT] Cliente {addr} desconectó (socket cerrado).")
                    break

                text = data.decode('utf-8').strip()
                if text.lower() == 'quit':
                    conn.sendall('RESULT:bye\n'.encode('utf-8'))
                    print(f"[DISCONNECT] Cliente {addr} pidió quit.")
                    break

                # Esperamos formato: number1,number2,operation
                parts = [p.strip() for p in text.split(',')]
                if len(parts) != 3:
                    resp = "ERROR:Formato inválido. Uso: number1,number2,operation\n"
                    conn.sendall(resp.encode('utf-8'))
                    print(f"[ERROR] Cliente {addr}: formato inválido -> {text}")
                    continue

                n1_s, n2_s, op = parts
                try:
                    # Permitimos enteros o decimales
                    n1 = float(n1_s)
                    n2 = float(n2_s)
                except ValueError:
                    resp = "ERROR:Número inválido.\n"
                    conn.sendall(resp.encode('utf-8'))
                    print(f"[ERROR] Cliente {addr}: número inválido -> {n1_s}, {n2_s}")
                    continue

                op = op.lower()
                try:
                    if op == 'add':
                        result = n1 + n2
                    elif op == 'sub':
                        result = n1 - n2
                    elif op == 'mul':
                        result = n1 * n2
                    elif op == 'div':
                        if n2 == 0:
                            raise ZeroDivisionError("division by zero")
                        result = n1 / n2
                    else:
                        conn.sendall(f"ERROR:Operación desconocida '{op}'. Use add, sub, mul, div\n".encode('utf-8'))
                        print(f"[ERROR] Cliente {addr}: operación desconocida -> {op}")
                        continue

                    # Responder con RESULT: (mantener formato simple)
                    # Si el resultado es entero exacto, enviamos sin decimal
                    if result.is_integer():
                        out = str(int(result))
                    else:
                        out = str(result)
                    conn.sendall(f"RESULT:{out}\n".encode('utf-8'))
                    print(f"[REQ] {addr} -> {n1} {op} {n2} = {out}")

                except ZeroDivisionError:
                    conn.sendall("ERROR:Division por cero.\n".encode('utf-8'))
                    print(f"[ERROR] Cliente {addr}: división por cero ({n1} / {n2})")

    except Exception as e:
        print(f"[EXCEPCION] Cliente {addr}: {e}")
    finally:
        print(f"[CLOSED] Conexión con {addr} cerrada.")

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        print(f"[STARTED] Servidor escuchando en {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            # crear hilo por cliente
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()

if __name__ == '__main__':
    start_server()
