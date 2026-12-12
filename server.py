import socket
import threading

import validation

#TODO: Add listening (receiving) of information to this server

class Server:
    def __init__(self):
        self.sock = None
        self.running = False  # Server must be turned on manually (DO NOT CHANGE)
        self.address = ("0.0.0.0", 9999) # ip and port


    def start(self):
        if self.running:
            print("Server is already running.")
            return False
        else:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) #UDP protocol
            try:
                sock.bind(self.address)
            except OSError as e:
                sock.close()
                print(f"Can not bind to {self.address[0]}:{self.address[1]} | Error: {e}")
                return False
            self.sock = sock
            self.running = True
            threading.Thread(target=self.receive_loop, daemon=True).start()
            print("Server started successfully.")
            return True


    def stop(self):
        if not self.running:
            print("Server is not running.")
            return False
        else:
            self.sock.close()
            self.sock = None
            self.running = False
            print("Server stopped successfully.")
            return True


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



def main():
    server = Server()

    while True:
        print(f"Server address: {server.address[0]}:{server.address[1]} | "
              f"Server is {"ON" if server.running else "OFF"}")

        print("List of commands:\n"
              "\t(1) Turn on the server\n"
              "\t(2) Turn off the server\n"
              "\t(3) Set ip and port of the server\n")

        try:
            op = int(input("Enter command (1-2): "))
        except ValueError:
            print("Incorrect input. Please enter a number.")
            continue

        if op == 1:
            server.start()

        elif op == 2:
            server.stop()

        elif op == 3:
            ip = "0.0.0.0"
            port = 9999  # Placeholders

            if server.running:
                print("You have to turn off the server before assigning new address.")
                continue

            while True:
                ip = input("Enter ip address: ")
                if validation.is_ip_valid(ip):
                    break
                else:
                    print("Incorrect input. Please enter a valid ip address.")
            while True:
                try:
                    port = int(input("Enter port number: "))
                except ValueError:
                    print("Port must be a number! Try again.")
                    continue

                if validation.is_port_valid(port) and validation.is_port_free(ip, port):
                    break
                else:
                    print("Incorrect input. Please enter a valid port number.")
            server.address = (ip, port)
            print(f"Server ip and port has been changed successfully. New address: {server.address[0]}:{server.address[1]}")

if __name__ == '__main__':
    main()