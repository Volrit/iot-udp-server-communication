import json
import socket
import threading
import random
from time import sleep

from PySide6.QtWidgets import QApplication

from protocol import *

import validation
from terminal import Terminal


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

    def __init__(self):
        self.state = "idle"
        self.pending_ip = None
        self.pending_sensor_type = None

    def handle_command(self, command):

        if command == "configure" and self.state == "idle":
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
            self.server_addr = (self.pending_ip, port)
            self.state = "idle"
            self.pending_ip = None
            return (f"Configuration updated successfully.\n"
                    f"Address: {self.server_addr[0]}:{self.server_addr[1]}")

        elif command == "reg_one" and self.state == "idle":
            self.state = "waiting_for_sensor_type"
            return f"Enter sensor type ({', '.join(SENSORS)}):"

        elif self.state == "waiting_for_sensor_type":
            if command not in SENSORS:
                return "Incorrect input. Please enter a valid sensor type."

            self.pending_sensor_type = command
            self.state = "waiting_for_sensor_id"
            return "Enter sensor id:"

        elif self.state == "waiting_for_sensor_id":

            sensor = Sensor(self.pending_sensor_type, command, self.server_addr)
            self.sensors.append(sensor)
            threading.Thread(target=sensor.sending_loop, daemon=True).start()

            self.state = "idle"
            self.pending_sensor_type = None

            return (
                f"Sensor registered successfully.\n"
                f"Type: {sensor.sensor_type}\n"
                f"ID: {sensor.sensor_id}\n"
                f"Destination: {sensor.server[0]}:{sensor.server[1]}"
            )

        return "Invalid command."


    def get_status(self):
        return [
            f"Connected server: {self.server_addr[0]}:{self.server_addr[1]}",
            f"Console logging: OFF", # future implementation
            f"Registered sensors: {len(self.sensors)}"
        ]

def main():
    app = QApplication([])
    tester = Tester()
    terminal = Terminal(tester, "TESTER")
    terminal.show()
    app.exec()

if __name__ == '__main__':
    main()