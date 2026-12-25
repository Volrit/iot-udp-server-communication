import json
import socket
import threading
import random
from time import sleep

from PySide6.QtWidgets import QApplication

from logger import *
from protocol import *

import validation
from terminal import Terminal


class Sensor:
    def __init__(self, sensor_type, sensor_id, server, log, terminal):
        self.seq = 0
        self.terminal = terminal
        self.log = log
        self.src = f"TESTER:{sensor_type}:{sensor_id}"
        self.sensor_type = sensor_type
        self.sensor_id = sensor_id
        self.server = server
        self.socket = None
        self.sending = True # True by default
        self.thread = None

        # Registration
        self.token = None
        self.registered = False


    def register(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(("0.0.0.0", 0))
        self.socket.settimeout(15)

        message = {"type": REGISTER, "sensor_type": self.sensor_type, "sensor_id": self.sensor_id}
        json_msg = json.dumps(message)

        try:
            self.socket.sendto(json_msg.encode(), self.server)
            self.log.log("MESSAGE", "INFO", self.src, f"SENT {json_msg}")
            raw, addr = self.socket.recvfrom(4096)
            reply = json.loads(raw.decode())
        except (OSError, ValueError) as e:
            self.log.log("SYSTEM", "DEBUG", self.src, f"REGISTER_FAILED {e}")
            self.socket.close()
            self.socket = None
            self.terminal.write_output("Sensor registration failed")
            return False

        self.log.log("MESSAGE", "INFO", self.src,
                        f"RECV {json.dumps(reply)} from {addr[0]}:{addr[1]}")

        if reply["type"] != REGISTER_ACK:
            self.log.log("SYSTEM", "DEBUG", self.src, "REGISTER_FAILED Unexpected reply")
            self.socket.close()
            self.socket = None
            self.terminal.write_output("Sensor registration failed. Unexpected reply.")
            return False

        self.token = reply["token"]
        self.registered = True
        self.thread = threading.Thread(target=self.sending_loop, daemon=True)
        self.thread.start()
        self.log.log("SYSTEM", "DEBUG", self.src, f"REGISTER_OK token={self.token}")
        self.terminal.write_output("Registration successful.")
        return True

    def sending_loop(self):
        while self.sending:
            try:
                self.send_data()
            except OSError:
                continue
            sleep(10)

    def send_data(self, data=None):
        if data is None:
            data = self.generate_data()

        self.seq = (self.seq + 1) % 256
        message = {"type": DATA,
                    "sensor_type": self.sensor_type,
                    "sensor_id": self.sensor_id,
                    "seq": self.seq,
                    "token": self.token,
                    "data": data}

        json_msg = json.dumps(message)
        self.socket.sendto(json_msg.encode(), self.server)
        self.log.log("MESSAGE", "INFO", self.src, f"SENT {json.dumps(message)}")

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

    def __init__(self, log):
        self.terminal = None
        self.state = "idle"
        self.pending_ip = None
        self.pending_sensor_type = None
        self.log = log

        self.active_generator = None

    def continue_input(self, command=None):
        try:
            if command is None:
                return next(self.active_generator)

            return self.active_generator.send(command)

        except StopIteration as result:
            self.active_generator = None
            return result.value

    def add(self, sensor_type, sensor_id):
        for sensor in self.sensors:
            if sensor.sensor_type == sensor_type and sensor.sensor_id == sensor_id:
                self.log.log("SYSTEM", "ERROR", f"TESTER:{sensor_type}:{sensor_id}",
                                "Failed attempt of sensor registration - Sensor already exists")
                self.terminal.write_output("Sensor already registered.")
                return
        sensor = Sensor(sensor_type, sensor_id, self.server_addr, self.log, self.terminal)
        if sensor.register():
            self.sensors.append(sensor)

    def set_custom(self):
        ids = [s.sensor_id for s in self.sensors]

        while True:
            sensor_id = yield f"Enter sensor ID ({', '.join(ids)}):"
            sensor = self.find(sensor_id)

            if sensor is not None:
                break

            self.terminal.write_output("Invalid sensor ID.")

        data = {}

        for name, (var_type, low, high) in SENSORS[sensor.sensor_type].items():
            while True:
                value = yield f"Enter {name} ({low} - {high}):"

                try:
                    value = int(value) if var_type == "int" else float(value)
                except ValueError:
                    self.terminal.write_output("Invalid number.")
                    continue

                if not low <= value <= high:
                    self.terminal.write_output("Value out of range.")
                    continue

                data[name] = value
                break

        sensor.send_data(data)
        return "Custom data sent successfully."


    def find(self, sensor_id):
        for sensor in self.sensors:
            if sensor.sensor_id == sensor_id:
                return sensor
        return None

    def handle_command(self, command):

        if self.active_generator is not None:
            return self.continue_input(command)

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
            return "Enter a sensor ID (00–99, exactly 2 digits):"

        elif self.state == "waiting_for_sensor_id":
            if not ((len(command) == 2) and (command[0:].isdigit())):
                return "Invalid sensor ID. Try again:"

            sensor_id = self.pending_sensor_type[0] + "-" + command

            self.add(self.pending_sensor_type, sensor_id)
            self.state = "idle"
            self.pending_sensor_type = None
            return None

        elif command == "manual":
            self.print_manual()
            return None

        elif command == "custom":
            if not self.sensors:
                return "You have to register at least one sensor to send custom data."

            self.active_generator = self.set_custom()
            return self.continue_input()

        return "Invalid command."


    def get_status(self):
        return [
            f"Connected server: {self.server_addr[0]}:{self.server_addr[1]}",
            f"Console logging: OFF", # future implementation
            f"Registered sensors: {len(self.sensors)}"
        ]

    def print_manual(self):
        self.terminal.write_output(
            "Available IoT tester commands:\n"
            "  configure - Set the target server's IP address and port\n"
            "  reg_one - Register a single sensor with the server\n"
            "  manual - Display this help message\n"
            "  custom - Send custom sensor data")

    def set_terminal(self, terminal):
        self.terminal = terminal

def main():
    app = QApplication([])
    log = Logger("./tester.log")
    tester = Tester(log)
    terminal = Terminal(tester, "TESTER")

    tester.set_terminal(terminal)
    tester.print_manual()

    terminal.show()
    app.exec()

if __name__ == '__main__':
    main()