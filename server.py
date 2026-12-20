import socket
import threading

from PySide6.QtWidgets import QApplication

import validation
from terminal import Terminal

class Server:
    def __init__(self):
        self.sock = None
        self.running = False  # Server must be turned on manually (DO NOT CHANGE)
        self.address = ("0.0.0.0", 9999) # ip and port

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
                return f"Can not bind to {self.address[0]}:{self.address[1]} | Error: {e}"
            self.sock = sock
            self.running = True
            threading.Thread(target=self.receive_loop, daemon=True).start()
            return "Server started successfully."

    def stop(self):
        if not self.running:
            return "Server is not running."
        else:
            self.sock.close()
            self.sock = None
            self.running = False
            return "Server stopped successfully."


    def receive_loop(self):
        while self.running:
            try:
                data, addr = self.sock.recvfrom(1024)
            except ConnectionResetError: # Needed to work correctly on Windows
                continue
            except OSError:
                break
            if data:
                print(f"Received {data.decode()}")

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

        return "Invalid command."

    def get_status(self):
        return [
            f"Server status: {"Online" if self.running else "Offline"}",
            f"Server address: {self.address[0]}:{self.address[1]}",
            f"Console logging: OFF" # future implementation
        ]

def main():
    app = QApplication([])
    server = Server()
    terminal = Terminal(server, "SERVER")
    terminal.show()
    app.exec()

if __name__ == '__main__':
    main()