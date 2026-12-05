import socket
#TODO: Add listening (receiving) of information to this server

class Server:
    def __init__(self):
        self.sock = None
        self.running = False  # Server must be turned on manually (DO NOT CHANGE)
        self.address = ("0.0.0.0", 9999) # ip and port


    def start(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) #UDP protocol
        try:
            sock.bind(self.address)
        except OSError as e:
            sock.close()
            print(f"Can not bind to {self.address[0]}:{self.address[1]} | Error: {e}")
            return False
        self.sock = sock
        self.running = True
        print("Server started successfully.")
        return True



def main():
    server = Server()

    print("List of commands:\n"
          "\t(1) Turn on the server\n"
          "\t(2) Set ip and port of the server\n")

    while True:

        try:
            op = int(input("Enter command (1-2): "))
        except ValueError:
            print("Incorrect input. Please enter a number.")
            continue

        if op == 1:

            if server.running:
                print("Server is already running.")
            else:
                server.start()

        elif op == 2:
            if server.running:
                print("You have to turn off the server before assigning new address.")
            else:
                ip = input("Enter ip address: ")
                # TODO: Check if ip is in valid format.
                port = int(input("Enter port number: "))
                # TODO: Check if port in valid

                server.address = (ip, port)
                print(f"Server ip and port has been changed successfully. New address: {server.address[0]}:{server.address[1]}")

if __name__ == '__main__':
    main()