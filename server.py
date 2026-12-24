import socket
import threading
import sys


def get_free_port(start=5555, end=5565):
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

# Игрок : киллы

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
       

                

                with lock:# Загружаем тех игроков которые присоднились до нашего подключения
                    for other_c, other_id in clients.items():
                        if other_c is not client:

                            client.sendall(f"join:{other_id}\n".encode('utf-8'))


                TABLE[pid]=0
                
                TableText='TableJoinUpdate:'
                for i in TABLE:
                    TableText+=i+'_'+str(TABLE[i])+':'
                TableText+='\n'


                broadcast(TableText + '\n')


            elif text.startswith('kill:'):

                parts = text.split(':')
                if len(parts)==4:
                    s_id=parts[3]

                    TABLE[s_id]+=1

                    if TABLE[s_id]>=50:
                        vmsg=f'winner:{s_id}'
                        broadcast(vmsg + '\n',)
                    msg=f"TableKillUpdate:{s_id}:kills:{TABLE[s_id]}\n"

                    broadcast(msg + '\n',)


                    broadcast(text + '\n',sender=client)


            elif text.startswith('ChangeSlot:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('shoot:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('reload:'):
                broadcast(text + '\n', sender=client)
                
            elif text.startswith('hit:'):
                broadcast(text + '\n', sender=client)

            elif text.startswith('buy:'):
                parts=text.split(':')
                p_id=parts[1]
                gun=parts[3]
                p_cash=int(parts[5])
                price=int(parts[7])


                if p_cash>=price:
                    p_cash-=price

                    # print(p_cash,price)
                    msg = f"s_buy:{gun}:cash:{p_cash}:p_id:{p_id}\n"

                    # print(msg)


                    broadcast(msg)
                else:
                    pass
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
