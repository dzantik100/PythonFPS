<<<<<<< HEAD
import socket
import threading
import sys


def get_free_port(start=5555, end=5600):
    for port in range(start, end):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            s.bind(('0.0.0.0', port))
            return port, s   
        except OSError:
            s.close()       
            continue
    raise RuntimeError("Не удалось найти свободный порт в диапазоне")

PORT, server = get_free_port()
HOST = '0.0.0.0'
NAME=sys.argv[1] if len(sys.argv) > 1 else "Без имени"

server.listen(10)            
print(f"Сервер: {NAME} на {HOST}:{PORT}")



# ________________________________________________Основная таблица сервера______________________________________

# Игрок : [команда,  киллы]

TABLE={



}







# _________________________________________________________Глобальные переменные_______________________________________________________________


clients = {}

lock = threading.Lock()







# _____________________________________________________Рассылка сообщений___________________________________________________________________________

def broadcast(msg, sender=None):

    with lock:

        for c in list(clients.keys()):

            if c is sender:
                continue
            try:

                c.sendall(msg.encode('utf-8'))
            except:

                pass




# _____________________________________________________Обработка клиента___________________________________________________________________________
def handle(client):
    pid = None
    try:
        while True:
            data = client.recv(4096)
            if not data:
                break

            text = data.decode('utf-8').strip()

            if text == 'ping:who':
                client.sendall(f'info:pythonFPS:{PORT}:{NAME}\n'.encode('utf-8'))

            

            if text.startswith('join:'):

                pid = text[5:]

                with lock:# добавление в список клиентов на сервере
                    clients[client] = pid

                broadcast(f"join:{pid}\n", sender=client)

       

                TABLE[pid]={"team":None,"kills":0}
                

                with lock:# Рассылка другим что игрок присоединился
                    for other_c, other_id in clients.items():

                        if other_c is not client:

                            client.sendall(f"join:{other_id}\n".encode('utf-8'))

            elif text.startswith('kill:'):
                broadcast(text + '\n', sender=client)
                parts = text.split(':')
                if len(parts)==4:
                    s_id=parts[3]

                    TABLE[s_id]["kills"]+=1

            elif text.startswith('ChangeSlot:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('shoot:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('reload:'):
                broadcast(text + '\n', sender=client)
                
            elif text.startswith('hit:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('team:'):
                broadcast(text + '\n', sender=client)
    
                parts = text.split(':')
                if len(parts) == 3:
                    pid = parts[1].strip()
                    team = parts[2].strip()
                    if team == 'Team1':


                        TABLE[pid]["team"]="TEAM1"


                    elif team == 'Team2':
 

                        TABLE[pid]["team"]="TEAM2"



            else:
                broadcast(text + '\n', sender=client)
    except:
        pass
    finally:
        with lock:
            if client in clients:
                pid = clients.pop(client)

        if pid:
            broadcast(f"leave:{pid}\n")

            TABLE.pop(pid,None)

        client.close()




# _____________________________________________________Ожидание подключений___________________________________________________________

while True:

    c, addr = server.accept()

    threading.Thread(target=handle, args=(c,), daemon=True).start()

# python game2.py
# cd Final 
=======
import socket
import threading
import sys


def get_free_port(start=5555, end=5600):
    for port in range(start, end):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            s.bind(('0.0.0.0', port))
            return port, s   
        except OSError:
            s.close()       
            continue
    raise RuntimeError("Не удалось найти свободный порт в диапазоне")

PORT, server = get_free_port()
HOST = '0.0.0.0'
NAME=sys.argv[1] if len(sys.argv) > 1 else "Без имени"

server.listen(10)            
print(f"Сервер: {NAME} на {HOST}:{PORT}")



# ________________________________________________Основная таблица сервера______________________________________

# Игрок : [команда,  киллы]

TABLE={



}







# _________________________________________________________Глобальные переменные_______________________________________________________________


clients = {}

lock = threading.Lock()







# _____________________________________________________Рассылка сообщений___________________________________________________________________________

def broadcast(msg, sender=None):

    with lock:

        for c in list(clients.keys()):

            if c is sender:
                continue
            try:

                c.sendall(msg.encode('utf-8'))
            except:

                pass




# _____________________________________________________Обработка клиента___________________________________________________________________________
def handle(client):
    pid = None
    try:
        while True:
            data = client.recv(4096)
            if not data:
                break

            text = data.decode('utf-8').strip()

            if text == 'ping:who':
                client.sendall(f'info:pythonFPS:{PORT}:{NAME}\n'.encode('utf-8'))

            

            if text.startswith('join:'):

                pid = text[5:]

                with lock:# добавление в список клиентов на сервере
                    clients[client] = pid

                broadcast(f"join:{pid}\n", sender=client)

       

                TABLE[pid]={"team":None,"kills":0}
                

                with lock:# Рассылка другим что игрок присоединился
                    for other_c, other_id in clients.items():

                        if other_c is not client:

                            client.sendall(f"join:{other_id}\n".encode('utf-8'))

            elif text.startswith('kill:'):
                broadcast(text + '\n', sender=client)
                parts = text.split(':')
                if len(parts)==4:
                    s_id=parts[3]

                    TABLE[s_id]["kills"]+=1

            elif text.startswith('ChangeSlot:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('shoot:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('reload:'):
                broadcast(text + '\n', sender=client)
                
            elif text.startswith('hit:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('team:'):
                broadcast(text + '\n', sender=client)
    
                parts = text.split(':')
                if len(parts) == 3:
                    pid = parts[1].strip()
                    team = parts[2].strip()
                    if team == 'Team1':


                        TABLE[pid]["team"]="TEAM1"


                    elif team == 'Team2':
 

                        TABLE[pid]["team"]="TEAM2"



            else:
                broadcast(text + '\n', sender=client)
    except:
        pass
    finally:
        with lock:
            if client in clients:
                pid = clients.pop(client)

        if pid:
            broadcast(f"leave:{pid}\n")

            TABLE.pop(pid,None)

        client.close()




# _____________________________________________________Ожидание подключений___________________________________________________________

while True:

    c, addr = server.accept()

    threading.Thread(target=handle, args=(c,), daemon=True).start()

# python game2.py
# cd Final 
>>>>>>> 159ce4b17c6f0359d38ce7e10b146aac48ea933c
