import socket
import threading
import traceback

def handle_client(conn, addr):
    print(f"[서버] 연결됨: {addr}")
    try:
        code = b""
        while True:
            data = conn.recv(4096)
            if not data:
                break
            code += data

        exec_code = code.decode('utf-8')
        print("받은 코드:\n", exec_code)

        exec(exec_code, globals())

        conn.sendall("✅ 코드 실행 완료\n".encode('utf-8'))
    except Exception:
        error_msg = traceback.format_exc()
        print("[에러 발생]\n", error_msg)
        conn.sendall(error_msg.encode('utf-8'))
    finally:
        conn.close()

def qgis_socket_server(host='127.0.0.1', port=5003):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(5)
    print(f"[서버] 소켓 서버 실행 중: {host}:{port}")

    while True:
        conn, addr = server.accept()
        client_thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
        client_thread.start()

def start_socket_server_in_background():
    server_thread = threading.Thread(target=qgis_socket_server, daemon=True)
    server_thread.start()
    print("[서버] 백그라운드 소켓 서버 시작 완료")

start_socket_server_in_background()
