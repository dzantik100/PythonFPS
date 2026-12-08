<<<<<<< HEAD
import socket

def find_servers(start=5555, end=5600, host='127.0.0.1', timeout=0.2):
    servers = []
    for port in range(start, end):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(timeout)          
            s.connect((host, port))
            s.sendall(b'ping:who\n')
            data = s.recv(1024).decode('utf-8').strip()
            s.close()


            if data.startswith('info:pythonFPS'):
                parts = data.split(':')
                found_port = int(parts[2])
                name = parts[3] if len(parts) > 3 else f"Сервер {found_port}"
                servers.append({'name': name, 'port': found_port})
        except (ConnectionRefusedError, socket.timeout, OSError):
            continue   
    return servers
# print(find_servers)
=======
import socket

def find_servers(start=5555, end=5600, host='127.0.0.1', timeout=0.2):
    servers = []
    for port in range(start, end):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(timeout)          
            s.connect((host, port))
            s.sendall(b'ping:who\n')
            data = s.recv(1024).decode('utf-8').strip()
            s.close()


            if data.startswith('info:pythonFPS'):
                parts = data.split(':')
                found_port = int(parts[2])
                name = parts[3] if len(parts) > 3 else f"Сервер {found_port}"
                servers.append({'name': name, 'port': found_port})
        except (ConnectionRefusedError, socket.timeout, OSError):
            continue   
    return servers
# print(find_servers)
>>>>>>> 159ce4b17c6f0359d38ce7e10b146aac48ea933c
