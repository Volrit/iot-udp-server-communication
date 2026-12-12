import socket

import validation


class Tester:
    server_addr = ("0.0.0.0", 9999)
    socket = None

def main():
    tester = Tester()
    while True:
        print(f"Address of the server: {tester.server_addr[0]}:{tester.server_addr[1]}")
        print("List of commands:\n",
              "\t(1) Set ip and port of the server\n",
              "\t(2) Send message to server (test)\n")

        try:
            op = int(input("Enter command (1-2): "))
        except ValueError:
            print("Incorrect input. Please enter a number.")
            continue

        if op == 1:
            ip = "0.0.0.0"
            port = 9999 # Placeholders

            while True:
                ip = input("Enter server ip address: ")
                if validation.is_ip_valid(ip):
                    break
                else:
                    print("Incorrect input. Please enter a valid ip address.")
            while True:
                try:
                    port = int(input("Enter server port number: "))
                except ValueError:
                    print("Port must be a number! Try again.")
                    continue

                if validation.is_port_valid(port):
                    break
                else:
                    print("Incorrect input. Please enter a valid port number.")

            tester.server_addr = (ip, port)
            tester.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        elif op == 2:
            if not tester.socket:
                print("No socket available. Please connect first.")
                return
            message = input("Enter message: ")
            message = message.encode()
            tester.socket.sendto(message, tester.server_addr)

if __name__ == '__main__':
    main()