<<<<<<< HEAD
from tkinter import *
import threading
from ProcessHandler import start
from GetServers import find_servers
from time import sleep

main=Tk()
main.title('pythonFPS')
main.geometry('1200x700')
main.configure(bg="#1a1a1a")



def CreateStart():
    name =NameStr.get()
    oldServers=[x['port'] for x in find_servers()]

    start("server", "server.py",name)

    for i in range(10):
        sleep(1)
        print('Проверка серверов...')


    newServers=[x['port'] for x in find_servers()]
    for i in newServers:
        if i not in oldServers:
            port=i

    start("game", "game2.py", str(port))




current_servers = []  

def CreateServerList():
    updateButton.config(state='disabled')  
    threading.Thread(target=scan_worker, daemon=True).start()

def scan_worker():
    servers = find_servers()                
    main.after(0, lambda: update_listbox(servers))   

def update_listbox(servers):
    global current_servers
    current_servers = servers
    ServerList.delete(0, END)
    if len(servers) > 0:
        for i in servers:
            ServerList.insert(END, f"{i['name']}  (порт {i['port']})")
    else:
        ServerList.insert(END, 'Нету серверов в сети')
    updateButton.config(state='normal')   



def PickServer(_):
    i=current_servers[ServerList.curselection()[0]]
    # print(i['port'])

    start("game", "game2.py",str(i['port']))
    pass







def CreateLobby():
    MainPage.pack_forget()
    CreatePage.pack()
    pass
def EnterLobby():
    MainPage.pack_forget()
    EnterPage.pack()
    pass
def Back():
    EnterPage.pack_forget()
    CreatePage.pack_forget()
    MainPage.pack()
def ChangePage(page):
    pass


MainPage=Frame(main,bg="#001E27")
bButton=Button(
    main,
    text='Back',
    font="Arial 30 bold",
    command=Back)
bButton.pack(
    side='left',
    anchor='nw')
MainPage.pack()

createButton=Button(
    MainPage,

    text='Create room',
    font="Arial 30 bold",
    
    width=10,
    height=1,
    command=CreateLobby
    
)
createButton.pack()

enterButton=Button(
    MainPage,
    text='Enter room',
    font="Arial 30 bold",
    
    width=10,
    height=1,
    command=EnterLobby
    
)
enterButton.pack()


# _____________________________________________________________________


CreatePage=Frame(main,bg="#1A7793",)
# CreatePage.pack()

CreateNameLabel=Label(
    CreatePage,
    text='Room name:',
    font="Arial 30 bold",
    
    width=10,
    height=1,

)
CreateNameLabel.pack()
NameStr=Entry(
    CreatePage,
    font="Arial 30 bold",
    justify='center',
    
)
NameStr.pack()
Create=Button(
    CreatePage,
    text='Create',
    font="Arial 30 bold",
    command=CreateStart
)
Create.pack()

# _____________________________________________________________________


EnterPage=Frame(main,bg="#501893")

RoomNameLabel=Label(
    EnterPage,
    text='Rooms:',
    font="Arial 30 bold",
    
    width=10,
    height=1,

)
RoomNameLabel.pack()

ServerList=Listbox(
    EnterPage,
    font="Arial 30 bold",
)

ServerList.pack()
updateButton=Button(
    EnterPage,
    font="Arial 30 bold",
    text='Update',
    command=CreateServerList
)
ServerList.bind('<<ListboxSelect>>',PickServer)
updateButton.pack()





















=======
from tkinter import *
import threading
from ProcessHandler import start
from GetServers import find_servers
from time import sleep

main=Tk()
main.title('pythonFPS')
main.geometry('1200x700')
main.configure(bg="#1a1a1a")



def CreateStart():
    name =NameStr.get()
    oldServers=[x['port'] for x in find_servers()]

    start("server", "server.py",name)

    for i in range(10):
        sleep(1)
        print('Проверка серверов...')


    newServers=[x['port'] for x in find_servers()]
    for i in newServers:
        if i not in oldServers:
            port=i

    start("game", "game2.py", str(port))




current_servers = []  

def CreateServerList():
    updateButton.config(state='disabled')  
    threading.Thread(target=scan_worker, daemon=True).start()

def scan_worker():
    servers = find_servers()                
    main.after(0, lambda: update_listbox(servers))   

def update_listbox(servers):
    global current_servers
    current_servers = servers
    ServerList.delete(0, END)
    if len(servers) > 0:
        for i in servers:
            ServerList.insert(END, f"{i['name']}  (порт {i['port']})")
    else:
        ServerList.insert(END, 'Нету серверов в сети')
    updateButton.config(state='normal')   



def PickServer(_):
    i=current_servers[ServerList.curselection()[0]]
    # print(i['port'])

    start("game", "game2.py",str(i['port']))
    pass







def CreateLobby():
    MainPage.pack_forget()
    CreatePage.pack()
    pass
def EnterLobby():
    MainPage.pack_forget()
    EnterPage.pack()
    pass
def Back():
    EnterPage.pack_forget()
    CreatePage.pack_forget()
    MainPage.pack()
def ChangePage(page):
    pass


MainPage=Frame(main,bg="#001E27")
bButton=Button(
    main,
    text='Back',
    font="Arial 30 bold",
    command=Back)
bButton.pack(
    side='left',
    anchor='nw')
MainPage.pack()

createButton=Button(
    MainPage,

    text='Create room',
    font="Arial 30 bold",
    
    width=10,
    height=1,
    command=CreateLobby
    
)
createButton.pack()

enterButton=Button(
    MainPage,
    text='Enter room',
    font="Arial 30 bold",
    
    width=10,
    height=1,
    command=EnterLobby
    
)
enterButton.pack()


# _____________________________________________________________________


CreatePage=Frame(main,bg="#1A7793",)
# CreatePage.pack()

CreateNameLabel=Label(
    CreatePage,
    text='Room name:',
    font="Arial 30 bold",
    
    width=10,
    height=1,

)
CreateNameLabel.pack()
NameStr=Entry(
    CreatePage,
    font="Arial 30 bold",
    justify='center',
    
)
NameStr.pack()
Create=Button(
    CreatePage,
    text='Create',
    font="Arial 30 bold",
    command=CreateStart
)
Create.pack()

# _____________________________________________________________________


EnterPage=Frame(main,bg="#501893")

RoomNameLabel=Label(
    EnterPage,
    text='Rooms:',
    font="Arial 30 bold",
    
    width=10,
    height=1,

)
RoomNameLabel.pack()

ServerList=Listbox(
    EnterPage,
    font="Arial 30 bold",
)

ServerList.pack()
updateButton=Button(
    EnterPage,
    font="Arial 30 bold",
    text='Update',
    command=CreateServerList
)
ServerList.bind('<<ListboxSelect>>',PickServer)
updateButton.pack()





















>>>>>>> 159ce4b17c6f0359d38ce7e10b146aac48ea933c
mainloop()