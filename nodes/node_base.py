import socket
import json
import random
import time
from utils.config import SERVER_HOST, SERVER_PORT

class Node:

    def __init__(self, name):
        self.name = name

    def generate_data(self):

        return {
            "node": self.name,
            "signal": random.randint(20, 100),
            "bandwidth": random.randint(10, 100),
        }

    def send_data(self):

        while True:

            data = self.generate_data()

            try:
                client = socket.socket()
                client.connect((SERVER_HOST, SERVER_PORT))
                client.send(json.dumps(data).encode())
                client.close()
            except:
                pass

            time.sleep(2)