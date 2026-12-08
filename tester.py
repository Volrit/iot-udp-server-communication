class Tester:
    server_addr = ("0.0.0.0", 9999)

def main():
    tester = Tester()
    while True:
        print(f"Address of the server: {tester.server_addr[0]}:{tester.server_addr[1]}")
        print("List of commands:\n"
              "\t(1) Set ip and port of the server\n")

        try:
            op = int(input("Enter command (1): "))
        except ValueError:
            print("Incorrect input. Please enter a number.")
            continue

        if op == 1:
            ip = input("Enter server ip address: ")
            # TODO: Check if ip is in valid format.
            port = int(input("Enter server port number: "))
            # TODO: Check if port in valid

            tester.server_addr = (ip, port)
if __name__ == '__main__':
    main()