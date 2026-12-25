import json
import secrets
import socket
import threading

from logger import *
from protocol import *

from PySide6.QtWidgets import QApplication

import validation
from terminal import Terminal


class Session:
    def __init__(self, sensor_type, sensor_id, token, address):
        self.sensor_type = sensor_type
        self.sensor_id = sensor_id
        self.token = token
        self.address = address

class Server:
    def __init__(self, log):
        self.terminal = None
        self.sock = None
        self.running = False  # Server must be turned on manually (DO NOT CHANGE)
        self.address = ("0.0.0.0", 9999) # ip and port

        self.log = log
        self.src = "SERVER"

        self.sessions = {}

        self.state = "idle"
        self.pending_ip = None



    def start(self):
        if self.running:
            return "Server is already running."
        else:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) #UDP protocol
            try:
                sock.bind(self.address)
            except OSError as e:
                sock.close()
                self.log.log("SYSTEM", "ERROR", self.src, f"Can not bind {self.address[0]}:{self.address[1]}: {e}")
                return f"Can not bind {self.address[0]}:{self.address[1]}: {e}"

            self.sock = sock
            self.running = True
            self.log.log("SYSTEM", "INFO", self.src, f"Server listening on {self.address[0]}:{self.address[1]}")
            threading.Thread(target=self.receive_loop, daemon=True).start()
            return "Server started successfully."



    def stop(self):
        if not self.running:
            return "Server is not running."
        else:
            self.sock.close()
            self.sock = None
            self.running = False
            self.log.log("SYSTEM", "INFO", self.src, "Server stopped")
            return "Server stopped successfully."


    def receive_loop(self):
        while self.running:
            try:
                raw, addr = self.sock.recvfrom(4096)
            except OSError:
                break
            except ConnectionResetError: # Needed to work correctly on Windows
                continue

            self.handle(raw, addr)

    def handle(self, raw, addr):
        who = f"{addr[0]}:{addr[1]}"
        try:
            message = json.loads(raw.decode())
        except ValueError:
            self.log.log("SYSTEM", "WARNING", self.src, f"Malformed message from {who}")
            return

        self.log.log("MESSAGE", "INFO", self.src, f"RECV {json.dumps(message)} from {who}")
        message_type = message["type"]

        if message_type == REGISTER:
            self.on_register(message, addr)
        elif message_type == DATA:
            self.on_data(message, addr)
        else:
            print(f"Unknown message type: {message_type}")

    def on_register(self, message, addr):
        sensor_type = message["sensor_type"]
        sensor_id = message["sensor_id"]
        token = secrets.token_hex(8)
        self.sessions[(sensor_type, sensor_id)] = Session(sensor_type, sensor_id, token, addr)
        self.log.log("SYSTEM", "INFO", self.src,
                     f"Sensor {sensor_type}:{sensor_id} registered successfully, token={token}")

        self.send({"type": REGISTER_ACK, "sensor_type": sensor_type,
                   "sensor_id": sensor_id, "token": token}, addr)


    def find_session(self, token):
        for session in self.sessions.values():
            if session.token == token:
                return session
        return None


    def on_data(self, message, addr):
        session = self.find_session(message["token"])
        if not session:
            self.log.log("SYSTEM", "WARNING", self.src,
                         f"REJECT DATA from {addr[0]}:{addr[1]} invalid token={message['token']}")
            self.send({"type": REJECT, "seq": message["seq"]}, addr)
            return

        self.log.log("SYSTEM", "INFO", self.src, f"DATA from {addr} {message['data']}")
        self.send({"type": ACK, "seq": message["seq"], "token": message["token"]}, addr)

    def send(self, message, addr):
        json_msg = json.dumps(message)
        try:
            self.sock.sendto(json_msg.encode(), addr)
        except OSError as e:
            self.log.log("SYSTEM", "ERROR", self.src,
                         f"Send to {addr[0]}:{addr[1]} failed: {e}")
            return
        self.log.log("MESSAGE", "INFO", self.src,
                     f"SENT {json.dumps(message)} to {addr[0]}:{addr[1]}")

    def handle_command(self, command):

        if command == "configure" and self.state == "idle":
            if self.running:
                return "Stop the server before changing its configuration."

            self.state = "waiting_for_ip"
            return "Enter an IP address:"

        elif self.state == "waiting_for_ip":
            if not validation.is_ip_valid(command):
                return "Invalid IP address. Please try again:"

            self.pending_ip = command
            self.state = "waiting_for_port"
            return "Enter a port number:"

        elif self.state == "waiting_for_port":
            try:
                port = int(command)
            except ValueError:
                return "Invalid input. Port must be a number! Try again:"

            if not validation.is_port_valid(port):
                return "Invalid port number. Please try again:"

            if not validation.is_port_free(self.pending_ip, port):
                return "Address unavailable. Enter another port:"
            self.address = (self.pending_ip, port)
            self.state = "idle"
            self.pending_ip = None
            return (f"Configuration updated successfully.\n"
                    f"Address: {self.address[0]}:{self.address[1]}")

        elif command == "start":
            return self.start()

        elif command == "stop":
            return self.stop()

        elif command == "manual":
            self.print_manual()
            return None

        return "Invalid command."

    def get_status(self):
        return [
            f"Server status: {"Online" if self.running else "Offline"}",
            f"Server address: {self.address[0]}:{self.address[1]}",
            f"Console logging: OFF" # future implementation
        ]

    def print_manual(self):
        self.terminal.write_output(
            "Available server commands:\n"
            "  configure - Set the server's IP address and port\n"
            "  start - Start the server\n"
            "  stop - Stop the server\n"
            "  manual - Display this help message")

    def set_terminal(self, terminal):
        self.terminal = terminal

def main():
    app = QApplication([])
    log = Logger("./server.log")
    server = Server(log)
    terminal = Terminal(server, "SERVER")

    server.set_terminal(terminal)
    server.print_manual()

    terminal.show()
    app.exec()

if __name__ == '__main__':
    main()