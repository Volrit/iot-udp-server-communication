import json
import socket
import threading
import random
from time import sleep
from protocol import *

import validation

class Sensor:
    def __init__(self, sensor_type, sensor_id, server):
        self.sensor_type = sensor_type
        self.sensor_id = sensor_id
        self.server = server
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sending = True # True by default

    def sending_loop(self):
        while self.sending:
            try:
                self.send_data()
            except OSError:
                continue

    def send_data(self):
        while True:
            message = {"sensor_type": self.sensor_type,
                   "sensor_id": self.sensor_id,
                   "data": self.generate_data()}
            json_msg = json.dumps(message)
            self.socket.sendto(json_msg.encode(), self.server)
            sleep(5)
    def generate_data(self):
        values = {}
        for name, (var_type, low, high) in SENSORS[self.sensor_type].items():
                if var_type == "int":
                    values[name] = random.randint(low, high)
                else:
                    values[name] = round(random.uniform(low, high), 2)
        return values

class Tester:
    server_addr = ("0.0.0.0", 9999)
    sensors = []

def main():
    tester = Tester()
    while True:
        print(f"Address of the server: {tester.server_addr[0]}:{tester.server_addr[1]}")
        print("List of commands:\n",
              "\t(1) Set ip and port of the server\n",
              "\t(2) Register one sensor\n")

        try:
            op = int(input("Enter command (1-2): "))
        except ValueError:
            print("Incorrect input. Please enter a number.")
            continue

        if op == 1:

            while True:
                ip = input("Enter server ip address: ")
                if validation.is_ip_valid(ip):
                    break
                else:
                    print("Incorrect input. Please enter a valid ip address.")
            while True:
                port = 0 # Placeholder (never true)
                try:
                    port = int(input("Enter server port number: "))
                except ValueError:
                    print("Port must be a number! Try again.")
                    continue

                if validation.is_port_valid(port):
                    break
                else:
                    print("Incorrect input. Please enter a valid port number.")
                    continue
            tester.server_addr = (ip, port)

        elif op == 2:
            sensor_types = tuple(SENSORS.keys())
            while True:
                sensor_type = input(f"Enter sensor type ({', '.join(sensor_types)}): ")
                if sensor_type in sensor_types:
                    break
                print("Incorrect input. Please enter a valid sensor type.")

            sensor_id = input("Enter sensor id: ")

            sensor = Sensor(sensor_type, sensor_id, tester.server_addr)
            tester.sensors.append(sensor)
            threading.Thread(target=sensor.sending_loop).start()

if __name__ == '__main__':
    main()