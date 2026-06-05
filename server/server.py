import socket
import threading
import json

import sys
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
if script_dir in sys.path:
    sys.path.remove(script_dir)
sys.path.insert(0, parent_dir)

from server.shared_state import nodes_data
from server.processor import process_all_nodes

HOST = "0.0.0.0"
PORT = 5000


def handle_client(conn):

    data = conn.recv(1024).decode()
    data = json.loads(data)

    nodes_data[data["node"]] = data

    conn.close()


def start_server():

    server = socket.socket()
    server.bind((HOST, PORT))
    server.listen()

    print("SERVER RUNNING...")

    while True:

        conn, addr = server.accept()

        threading.Thread(
            target=handle_client,
            args=(conn,)
        ).start()


if __name__ == "__main__":
    start_server()