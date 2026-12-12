import ipaddress
import socket


def is_ip_valid(ip):
    """
    Checks if the ip address is valid
    :param ip: IPv4 address to check
    :return: True - if in valid format, False - otherwise
    """
    try:
        ipaddress.IPv4Address(ip)
        return True
    except ValueError:
        return False

def is_port_valid(port):
    """
    Checks if the port is valid
    :param port: Port to check (must be integer)
    :return: True - if in valid range, False - otherwise
    """
    return 1 <= port <= 65535

def is_port_free(ip, port):
    """
    Checks if the port is free to use
    :param ip: ip address of port we want to check
    :param port: port to check (integer)
    :return: True - if port is free, False - otherwise
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind((ip, port))
        return True
    except OSError:
        return False
    finally:
        sock.close()