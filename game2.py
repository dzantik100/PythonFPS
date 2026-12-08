<<<<<<< HEAD
from ursina import *
# from ursina.prefabs.first_person_controller import FirstPersonController
from MyFPSClass import FirstPersonController
import os
import sys
import socket
import threading
import random
import string
from collections import deque
from ursina.shaders import lit_with_shadows_shader
from direct.actor.Actor import Actor
from random import randint, uniform
from ClassCharacter import Character,LocalCharacter,RemoteCharacter
from Guns import weapon
import simplepbr
from panda3d.core import OccluderNode, LPoint3f
from panda3d.core import PointLight as PandaPointLight
from panda3d.bullet import BulletWorld, BulletPlaneShape, BulletRigidBodyNode,BulletTriangleMesh,BulletTriangleMeshShape,BulletBoxShape,BulletSphereShape
from panda3d.core import Point3, Vec3, GeomNode
# from panda3d.core import OmniBoundingVolume
from MyRaycast import my_raycast,init_bullet_map



# ________________________________Сетевые переменные__________________________________________________________

# HOST='172.20.10.1'
HOST = '127.0.0.1'

# PORT = 5555
PORT=int(sys.argv[1]) if len(sys.argv) > 1 else 5555

my_id = ''.join(random.choices(string.ascii_lowercase, k=5))

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

sock.connect((HOST, PORT))

sock.sendall(f"join:{my_id}\n".encode('utf-8'))


def ConnectToServer():
    pass




# ________________________________Сетевые переменные__________________________________________________________






remote_players = {}

recv_buffer = ""
msg_queue = deque()
Players=[]


app = Ursina()



window.borderless = False




# ________________________________________Настройки шейдеров и света__________________________________________
# Entity.default_shader = lit_with_shadows_shader
# Sky()
sky = Sky(
    # texture='sky_sunset'
    )   
sky.color = color.rgba(255, 150, 120, 255)   # тёплый кремовый оттенок
sun = DirectionalLight(
    y=60, z=60,
    rotation=(70, -45, 0),   
    # shadows=True,
    shadow_map_resolution=2048,
    color=color.white,
)
sun.look_at(Vec3(1, -1, 1))
ambient_light = AmbientLight(color=color.rgba(50, 50, 100, 255))


sun.reparent_to(scene)
ambient_light.reparent_to(scene)

pipeline = simplepbr.init(
    render_node=scene, 
    enable_shadows=False,      # Включаем тени
    # use_normal_maps=False,     # Включаем поддержку карт нормалей

    msaa_samples=2,          # количество сэмплов MSAA (антиалиасинг)

    # shadow_bias=0.000,       # больше — меньше "акне", меньше — меньше "петер-паннинг"

    exposure=-0.0,            # >0 осветлить сцену, <0 затемнить (до тонмаппинга)
    enable_fog=False,        # экспоненциальный туман

    # env_map="path/to/env.hdr",  # HDR-карта окружения для IBL-освещения
    use_emission_maps=False,     # карты свечения (по умолчанию включены)
    use_occlusion_maps=False,   # ambient occlusion из metal-roughness карты
)

# pipeline.shadow_map_resolution = 2048



gl=0.35
arena = Entity(

    model='MapFinal.glb',     
    # color=color.light_gray,   
    # color=color.rgba(100, 100, 100, 90),
    scale=(gl, gl, gl),        
    position=(0, -100, 0),       
    collider='mesh',
    # texture='white_cube',

    name='map'

)
# __________________________________________________________________Персонаж________________________________________________





moveWorld=init_bullet_map(arena)
shootWorld=init_bullet_map(arena)

player = FirstPersonController(moveWorld)
player.cursor.visible = False
player.gravity = 0.8
player.jump_height = 3
player.mouse_sensitivity = Vec2(50, 50)  
player.speed = 13
# mouse.raycast=False

camera.fov=120

player.camera_pivot.y =3.2
player.camera_pivot.z =0.4
player.height=3
# player.camera_pivot.y =5
# player.camera_pivot.z =-3

MyChar=LocalCharacter(player)
MyChar.head.visible=False
# MyChar.TorsoEntity.parent=player
# MyChar.TorsoEntity.visible=False



Ak47=weapon('Ak47','rifle',10,30,120,"AK47HANDS.glb",MyChar,(0,0,0),'ДУЛО',0.1,3,shootWorld)
Ak47.Anims={
    'IDLE':'AK47IDLE',
    'SHOOT':'AK47SHOOT',
    'RELOAD':'AK47RELOAD',
    'APPEARENCE':'AK47APPEARENCE',
    'AIM':'AK47AIM',
    'AIMIDLE':'AK47AIMIDLE',
}
Deagle=weapon('Deagle','gun',25,10,120,"DEAGLEHANDS.glb",MyChar,(0,0,0),'ДУЛО',0.13,3,shootWorld)
Deagle.Anims={
    'IDLE':'DEAGLEIDLE',
    'SHOOT':'DEAGLESHOOT',
    'RELOAD':'DEAGLERELOAD',
    'APPEARENCE':'DEAGLEAPPEARENCE'
}
BenelliM4=weapon('BenelliM4','shotgun',5,5,120,'BENELLIM4HANDS.glb',MyChar,(0,0,0),'ДУЛО',0.2,4,shootWorld)
BenelliM4.Anims={
    'IDLE':'BENELLIM4IDLE',
    'SHOOT':'BENELLIM4SHOOT',
    'RELOAD':'BENELLIM4RELOAD',
    'APPEARENCE':'BENELLIM4APPEARENCE'
}
AWP=weapon('AWP','sniper',70,5,120,'AWPHANDS.glb',MyChar,(0,0,0),'ДУЛО',1,5,shootWorld)
AWP.Anims={
    'IDLE':'AWPIDLE',
    'SHOOT':'AWPSHOOT',
    'RELOAD':'AWPRELOAD',
    'APPEARENCE':'AWPAPPEARENCE'
}

Knife=weapon('Knife','gun',70,999,3,'KNIFEHANDS.glb',MyChar,(0,0,0),'ДУЛО',0.5,0,shootWorld)
Knife.Anims={
    'IDLE':'KNIFEIDLE',
    'SHOOT':'KNIFEHIT',
    'APPEARENCE':'KNIFEAPPEARENCE'
}





#___________________________Инвентарь
MyChar.slots={
    '1':Ak47,
    '2':BenelliM4,
    '3':Deagle,
    }
CurrentSlot=None
CurrentSlotNumber=None



AmmoBg=Entity(
    color=color.gray,
    scale = (0.2,0.05),
    position=(-0.75,-0.45),
    # parent = hpBar,
    parent = camera.ui,
    model='quad'  
)
Ammo=Text(
    scale = (1,1),
    position=(-0.77,-0.44),
    parent = camera.ui,
    text="-"
)

def changeSlot(newSlotNumber,char):
    if char.CurrentSlot:
        if char.CurrentSlot.inAim==True:
            return
    newSlotNumber_=str(newSlotNumber)
    # global CurrentSlot,CurrentSlotNumber
    if not char.CurrentSlot:
        char.CurrentSlot=char.slots[newSlotNumber_]
        char.CurrentSlot.equip(Ammo)
        char.CurrentSlotNumber=newSlotNumber
        return

    char.CurrentSlot.delete()
    char.CurrentSlot=None
    char.CurrentSlot=char.slots[newSlotNumber_]
    char.CurrentSlot.equip(Ammo)
    char.CurrentSlotNumber=newSlotNumber


changeSlot(2,MyChar)





# ________________________________________________________________





hpText= Text(
    text='100',
    scale = (1.9,1.9),
    position=(-0.55,-0.375),
    parent = camera.ui,
    color=color.orange
)
# _____________________________________________________________
Redbg=Entity(
    parent=camera.ui,
    model='quad',
    texture='TakeDamage.png',
    scale=(2,1),
    position = (0,0),
    alpha = 0
)

RedM=Entity(
    parent=camera.ui,
    model='quad',
    texture='Mark.png',
    scale=(0.07,0.07),
    position = (0,0),
    alpha=0
)
MiniM=Entity(
    parent=camera.ui,
    model='quad',
    texture='MiniM.png',
    scale=(0.07,0.07),
    position = (0,0),
    alpha=1
)
BigM=Entity(
    parent=camera.ui,
    model='quad',
    texture='BigM.png',
    scale=(0.07,0.07),
    position = (0,0),
    alpha=0
)

# ________________________________________________________________









#____________________________МЕНЮ____________________________________

lobbyMode=False
currentStep=None
lastStep=None

a= Text(

    text = '',
    
    position=(-0.8,0.2),
    color = color.orange,
    visible =False
)
      

def LOBBY(i):
    slots = {'Team':None,"Weapon1":"Ak47","Weapon2":"Deagle","Weapon3":"Knife"}
    global lobbyMode,currentStep,lastStep,a
    steps={"1 - gun":["1 - Deagle",],
           "2 -rifle":["1 - Ak47",],
           "3 - sniper_rifle":["1 - AWP"],
           "4 - shotgun":["1 - BenelliM4"],}
    
    if i == "start"and lobbyMode==False:
        lobbyMode=True
        a.visible = True

    elif i == 'start' and lobbyMode!=False:
        lobbyMode = False
        a.visible=False

    elif i =='0':

        currentStep=None

    else: 
        if not currentStep:
            for k in steps:
                if k[0]==i:
                    print(k[4:])
                    currentStep=k

        else:
            print("внутри")
            for j in steps[currentStep]:
                if j[0]==i:
                    print(j[4:],currentStep[4:])
                    slots[currentStep[4:]]=j[4:]
                    currentStep=None

                            
    nyt=""
    for k in (steps[currentStep] if currentStep else steps):
        nyt+=k+"\n"
    nyt+='0 - back'
    a.text = nyt 

    return slots


#_____________________________________________________
LBTEXT=''
LBbg=Entity(
    parent=camera.ui,
    scale=(1.7,0.9),
    position=(0,0),
    color=color.gray,
    model='quad',
    alpha=0.7,
    visible=False
)

Team1={}
Team2={}
def ReLB():
    global Team1,Team2,LBTEXT
    global remote_players,my_id
    LBTEXT=''
    LBTEXT+='Team1:'+'\n'
    for i in Team1:
        LBTEXT+=i+ ' kills:______________________ '+str(Team1[i])+'\n'
    LBTEXT+='Team2:'+'\n'
    for i in Team2:
        LBTEXT+=i+ ' kills:______________________ '+str(Team2[i])+'\n'
    

    # for i in remote_players[:]:

    #     LBTEXT+=i+ ' kills:______________________ '+Table[i]['kills']+'cash:________________'+Table[i]['cash']'\n'
        


    return LBTEXT


LeaderBoard= Text(
    text=ReLB(),
    scale = (1/1.7,1/0.9),
    position=(-0.45,0.4),
    parent = LBbg,
)
def LBbuttot_click():
    if LBbg.visible==True:
        LBbg.visible=False
    elif LBbg.visible ==False:
        LBbg.visible=True

#_____________________________________________________










# _____________________________________Окклюдеры_____________________________________________

def load_occluders(obj_filename, parent):
    full_path = os.path.join(str(application.asset_folder), obj_filename)
    if not os.path.exists(full_path):
        print(f"ОШИБКА: Файл не найден: {full_path}")
        return 0

    vertices = []
    count = 0
    with open(full_path, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue

            if parts[0] == 'v':
                x, y, z = map(float, parts[1:4])
                vertices.append(LPoint3f(-x, y, z))

            elif parts[0] == 'f':
                idx = [int(p.split('/')[0]) - 1 for p in parts[1:]]
                if len(idx) != 4:      
                    continue
                occ = OccluderNode(f'occ_{count}')
                occ.set_vertices(vertices[idx[0]], vertices[idx[1]],
                                 vertices[idx[2]], vertices[idx[3]])
                occ.set_double_sided(True)
                occ_np = parent.attach_new_node(occ)
                scene.set_occluder(occ_np)
                count += 1

    print(f"Окклюдеры активированы: {count} шт.")
    return count

load_occluders('Ocl2.obj', arena)

# debug_occluder = Entity(
#     parent=arena,
#     model='Ocl2.obj',
#     color=color.rgba(0, 255, 0, 100),
#     # wireframe=True
# )













# ______________________________________________________________________________________________



BloodPool=[]
for i in range(300):
    spark = Entity(
    # texture='Sparkle3.png',  
    model='quad',
    scale=uniform(0.1, 0.3),
    billboard=True,
    position=(0,-100,0),
    unlit=True,   
    enabled=False  ,
    color=color.red          
        )
    BloodPool.append(spark)
Bloods = []


def spawn_blood(origin, normal, count=5):

    i=0
    while i<count and len(BloodPool)>0:
        vel = (
            normal

              * uniform(2, 4) +
            Vec3(uniform(-1.5, 1.5), uniform(0, 2), uniform(-1.5, 1.5))
        )
        s=BloodPool[0]

        BloodPool.remove(s)
        s.visible=True
        s.enabled=True
        s.position=origin
        s.velocity = vel
        s.lifespan = uniform(0.6, 1.2)
        s.age = 0
        Bloods.append(s)
        i+=1

# ______________________________________________________________________________________________

SparksPool=[]
for i in range(300):
    spark = Entity(
    texture='Sparkle3.png',  
    model='quad',
    scale=uniform(0.1, 0.3),
    billboard=True,
    position=(0,-100,0),
    unlit=True,   

    enabled=False            
        )
    SparksPool.append(spark)

sparks = []

def spawn_sparks(origin, normal, count=3):
    # for _ in range(count):
    i=0
    while i<count and len(SparksPool)>0:
        vel = (
            normal * uniform(2, 4) +
            Vec3(uniform(-1.5, 1.5), uniform(0, 2), uniform(-1.5, 1.5))
        )
        s=SparksPool[0]

        SparksPool.remove(s)
        s.visible=True
        s.enabled=True
        s.position=origin
        s.velocity = vel
        s.lifespan = uniform(0.6, 1.2)
        s.age = 0
        sparks.append(s)
        i+=1





# __________________________________________________________________Обработка входящих сообщений_______________________________
RevTimer=0
RedBgTimer=0
# Функция обработки одного целого сообщения (без \n). Вызывается для каждой строки, пришедшей от сервера
def handle_msg(line):
    global RedBgTimer,RevTimer

    




    if line.startswith('join:'):
        pid = line[5:].strip()
        if pid != my_id and pid not in remote_players:
            remote_players[pid]=RemoteCharacter(pid)
            remote_players[pid].CurrentSlot=None




                        
            rAk47=weapon('Ak47','rifle',10,30,120,"AK47HANDS.glb",remote_players[pid],(0,0,0),'ДУЛО',0.1,3)
            rAk47.Anims={
                'IDLE':'AK47IDLE',
                'SHOOT':'AK47SHOOT',
                'RELOAD':'AK47RELOAD',
                'APPEARENCE':'AK47APPEARENCE',
                'AIM':'AK47AIM',
                'AIMIDLE':'AK47AIMIDLE',
            }
            rDeagle=weapon('Deagle','gun',25,10,120,"DEAGLEHANDS.glb",remote_players[pid],(0,0,0),'ДУЛО',0.1,3)
            rDeagle.Anims={
                'IDLE':'DEAGLEIDLE',
                'SHOOT':'DEAGLESHOOT',
                'RELOAD':'DEAGLERELOAD',
                'APPEARENCE':'DEAGLEAPPEARENCE'
            }
            rBenelliM4=weapon('BenelliM4','shotgun',5,5,120,'BENELLIM4HANDS.glb',remote_players[pid],(0,0,0),'ДУЛО',0.2,4)
            rBenelliM4.Anims={
                'IDLE':'BENELLIM4IDLE',
                'SHOOT':'BENELLIM4SHOOT',
                'RELOAD':'BENELLIM4RELOAD',
                'APPEARENCE':'BENELLIM4APPEARENCE'
            }
            rAWP=weapon('AWP','sniper',70,5,120,'AWPHANDS.glb',remote_players[pid],(0,0,0),'ДУЛО',1,5)
            rAWP.Anims={
                'IDLE':'AWPIDLE',
                'SHOOT':'AWPSHOOT',
                'RELOAD':'AWPRELOAD',
                'APPEARENCE':'AWPAPPEARENCE'
            }


            






            remote_players[pid].slots={
                    '1':rAWP,
                    '2':rDeagle,
                    '3':rBenelliM4,
                    }
            changeSlot(1,remote_players[pid])
            print(f"[+] Игрок {pid} присоединился")



    elif  line.startswith('allPack;'):
        _,pos,rot,dirv,camRot=line.split(';')

        if pos.startswith('pos:'):
            parts = pos.split(':', 2)
            if len(parts) == 3:
                pid, coords = parts[1], parts[2].strip()
                if pid in remote_players:
                    x, y, z = map(float, coords.split(','))
                    remote_players[pid].target= Vec3(x, y, z)

        if rot.startswith('rot:'):
            parts = rot.split(':',2)
            if len(parts)==3:
                pid,rotates=parts[1],parts[2].strip()
                if pid in remote_players:
                    x, y, z = map(float, rotates.split(','))
                    remote_players[pid].TorsoEntity.rotation = Vec3(x, y, z)
        if dirv.startswith('dir:'):
                parts = dirv.split(':',2)
                if len(parts)==3:
                    pid,rotates=parts[1],parts[2].strip()
                    if pid in remote_players:
                        x, y, z = map(float, rotates.split(','))
                        remote_players[pid].dirVektor=(x,y,z)
        if camRot.startswith('camRot:'):
            parts = camRot.split(':',2)
            pid,camRotate=parts[1],parts[2].strip()
            if pid in remote_players:
                pass

                remote_players[pid].head.rotation_x=+float(camRotate)
                if remote_players[pid].CurrentSlot:
                    remote_players[pid].CurrentSlot.ArmsEntity.rotation_x=+float(camRotate)
            

    elif line.startswith('ChangeSlot:'):
        parts = line.split(':')
        if len(parts)==3:
            pid=parts[1]
            number=parts[2]
            changeSlot(number,remote_players[pid])

    elif line.startswith('changeMode:'):
        parts = line.split(':')
        if len(parts)==3:
            pid=parts[1]
            IsCrouch=parts[2]
            remote_players[pid].CrouchSwitch('stand' if IsCrouch=='False' else 'crouch')





    elif line.startswith('shoot:'):
            parts = line.split(':')
            pid=parts[1]
            remote_players[pid].CurrentSlot.remoteShoot()


    elif line.startswith('reload:'):
                parts = line.split(':')
                pid=parts[1]
                remote_players[pid].CurrentSlot.remoteReload()


    elif line.startswith('leave:'):
        pid = line[6:].strip()
        if pid in remote_players:

            destroy(remote_players[pid])
            del remote_players[pid]




    elif line.startswith('hit:'):

        parts = line.split(':')
        if len(parts) == 4:
            victim_id = parts[1].strip()
            s_id=parts[2].strip()
            damage = int(parts[3].strip())
            if victim_id == my_id:
                if MyChar.Alive==False:
                    return
            


                RedBgTimer+=0.5


                hpText.text=int(hpText.text)-damage
                if int(hpText.text)<=0:
                    sock.sendall(f"kill:{my_id}:by:{s_id}\n".encode('utf-8'))


                    MyChar.TorsoEntity.visible=False
                    MyChar.Alive=False
                    hpText.text='0'

                    RevTimer=10





    elif line.startswith('kill:'):
        parts = line.split(':')
        if len(parts)==4:
            s_id=parts[3]  

            k_id=parts[1]
            k_pl=remote_players[k_id]

            k_pl.TorsoEntity.visible=False


            k_pl.Hitbox.enabled = False
            k_pl.HeadHitbox.enabled = False





            
    elif line.startswith('revive:'):
        parts = line.split(':')
        if len(parts)==2:
            s_id=parts[1]

            remote_players[s_id].TorsoEntity.visible=True


            remote_players[s_id].Hitbox.enabled = True
            remote_players[s_id].HeadHitbox.enabled= True






# _________________________________________________Сетевой поток___________________________________________

def network_loop():

    global recv_buffer
    while True:
        try:
  
            data = sock.recv(4096)

            if not data:
                break

            recv_buffer += data.decode('utf-8')
            while '\n' in recv_buffer: 
                line, recv_buffer = recv_buffer.split('\n', 1)    
                if line.strip():
                    msg_queue.append(line)
        except Exception as e:
            print(f"[NETWORK ERROR] {e}")


threading.Thread(target=network_loop, daemon=True).start()








# _____________________________________Обработка ввода_________________________________________


CD=False

def set_CD(value):
    global CD
    CD = value

def set_Stun(value):
    global inStun
    inStun=value

send_timer = 0

SEND_INTERVAL = 0.04

inStun=False
inAim=False
Qe=False
Ds=True
STB=0
def input(i):
    global inAim,inStun,Qe,CD,Ds,STB
    
    if i == 'tab':
        LBbuttot_click()

    if not MyChar.Alive:
        return 


    


    if i=="b":
        LOBBY("start")

    if i in ['1','2','3','4','5','6','7','8','9','0'] and lobbyMode==True:
        LOBBY(int(i))

    elif i in ['1','2','3'] and not lobbyMode :
        changeSlot(int(i),MyChar)


        pid= my_id
        msg = f"ChangeSlot:{my_id}:{MyChar.CurrentSlotNumber}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass
        


    if i =='scroll up':
        if not inStun:
             Sequence(
            Func(set_Stun, True),
            Wait(0.1),
            Func(set_Stun, False),
            ).start()

        MyChar.CurrentSlotNumber+=1
        if MyChar.CurrentSlotNumber>3:
            MyChar.CurrentSlotNumber=1

        changeSlot(MyChar.CurrentSlotNumber,MyChar)

        pid= my_id
        msg = f"ChangeSlot:{my_id}:{MyChar.CurrentSlotNumber}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass


        

    elif i =="scroll down":
        MyChar.CurrentSlotNumber-=1
        if MyChar.CurrentSlotNumber<1:
            MyChar.CurrentSlotNumber=3

        changeSlot(MyChar.CurrentSlotNumber,MyChar)

        pid= my_id
        msg = f"ChangeSlot:{my_id}:{MyChar.CurrentSlotNumber}\n"

        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass







    if MyChar.TorsoEntity.enabled==True:
        if i =='r' and not inStun:
            
            MyChar.CurrentSlot.reload(Ammo)
            msg = f"reload:{my_id}\n"
            try:
                sock.sendall(msg.encode('utf-8'))
            except:
                pass
            




        if i =='right mouse down' and not inStun:
            if not inAim:
                inAim=True
            else:
                inAim=False

            MyChar.CurrentSlot.aim(player,inAim,camera)
            MyChar.speedChange(player)





        if i =='left mouse down':

  

            if MyChar.CurrentSlot.gun_type =='gun' or MyChar.CurrentSlot.gun_type =='sniper':

                b=MyChar.CurrentSlot.GunShoot(Ammo,camera,player)
                if MyChar.CurrentSlot.CurrentAmmo>0:
                    msg = f"shoot:{my_id}\n"
                    try:
                        sock.sendall(msg.encode('utf-8'))
                    except:
                        pass

                if b:

            
                    if b.entity.name=='hitbox':

                        spawn_blood(b.world_point,Vec3(0, 0, 0))
                        pid= b.entity.Pid
                        msg = f"hit:{pid}:{my_id}:{MyChar.CurrentSlot.damage}\n"
                        try:
                            sock.sendall(msg.encode('utf-8'))
                        except:
                            pass
                    elif b.entity.name=='head_hitbox':
                        spawn_blood(b.world_point,Vec3(0, 0, 0))
                        pid= b.entity.Pid
                        msg = f"hit:{pid}:{my_id}:{(MyChar.CurrentSlot.damage)*3}\n"
                        try:
                            sock.sendall(msg.encode('utf-8'))
                        except:
                            pass

                    elif b.entity.name=='map':
                        SpawnBulletHole(b.normal,b.world_point)

                        spawn_sparks(b.world_point,Vec3(0, 0, 0))


            if MyChar.CurrentSlot.gun_type =='shotgun':

                Ds=MyChar.CurrentSlot.shotGunShootInput(Ammo,camera)
                if Ds==True:
                    # STB=9
                    STB=4
                

            # if MyChar.CurrentSlot.gun_type =='rifle':
            MiniM.alpha=0
            BigM.alpha=1
            Qe=True

             
        if i =='left mouse up'and not inStun:    
            # if MyChar.CurrentSlot.gun_type =='rifle':
            MiniM.alpha=1
            BigM.alpha=0
            Qe=False



BulletPool=[]
for i in range(300):
    bef=Entity(
    texture='BulletW.png',
        model='quad',
    scale=(0.3, 0.3),                     
    billboard=False,                   
    on_cooldown=False,
    position=(0,-100,0),
    enabled=False  
    )
    BulletPool.append(bef)
bulletHoles=[]
def SpawnBulletHole(normal,world_point):
    if len(BulletPool)>0:

        bef=BulletPool[0]
        bef.enabled=True     
        bef.visible=True
        BulletPool.remove(bef)
        bef.position=world_point
        bef.lifespan = 3

        bef.look_at(world_point + normal)
        bef.position+= normal * 0.001
        bef.rotation_x += 180             
        bef.age=0
        bulletHoles.append(bef)


# # _____________________________________________Игровой цикл____________________________________________
lastState=None


def update():
    global inStun,remote_players,STB,RedBgTimer,Ds,RevTimer,lastState



    if not MyChar.Alive and RevTimer>0:
        RevTimer-=time.dt
        if RevTimer<0:
            RevTimer=0

            MyChar.TorsoEntity.visible = True
            MyChar.Alive = True
            hpText.text = '100'

            sock.sendall(f"revive:{my_id}\n".encode('utf-8'))
            return
        # print(RevTimer)
        # return
        




     
    if MyChar.CurrentSlot.gun_type=='rifle' and Qe:



        b=MyChar.CurrentSlot.GunShoot(Ammo,camera,player)

        msg = f"shoot:{my_id}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass

        if b:          
            if b.entity.name=='hitbox':
                spawn_blood(b.world_point,Vec3(0, 0, 0))
                pid= b.entity.Pid
                msg = f"hit:{pid}:{my_id}:{MyChar.CurrentSlot.damage}\n"
                try:
                    sock.sendall(msg.encode('utf-8'))
                except:
                    pass
            elif b.entity.name=='head_hitbox':
                spawn_blood(b.world_point,Vec3(0, 0, 0))
                pid= b.entity.Pid
                msg = f"hit:{pid}:{my_id}:{(MyChar.CurrentSlot.damage)*3}\n"
                try:
                    sock.sendall(msg.encode('utf-8'))
                except:
                    pass

            elif b.entity.name=='map':
                SpawnBulletHole(b.normal,b.world_point)
                spawn_sparks(b.world_point,Vec3(0, 0, 0))

    if MyChar.CurrentSlot.gun_type=='shotgun'  and STB>0:

        

        STB=STB-1
        b=MyChar.CurrentSlot.shotGunShootUpdate(Ammo,camera)
       
        msg = f"shoot:{my_id}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass

        if b:          
            if b.entity.name=='hitbox':
                spawn_blood(b.world_point,Vec3(0, 0, 0))
                pid= b.entity.Pid
                msg = f"hit:{pid}:{my_id}:{MyChar.CurrentSlot.damage}\n"
                try:
                    sock.sendall(msg.encode('utf-8'))
                except:
                    pass
            elif b.entity.name=='head_hitbox':
                spawn_blood(b.world_point,Vec3(0, 0, 0))
                pid= b.entity.Pid
                msg = f"hit:{pid}:{my_id}:{(MyChar.CurrentSlot.damage)*3}\n"
                try:
                    sock.sendall(msg.encode('utf-8'))
                except:
                    pass

            elif b.entity.name=='map':
                SpawnBulletHole(b.normal,b.world_point)
                spawn_sparks(b.world_point,Vec3(0, 0, 0))







    
    while msg_queue:
        try:
            handle_msg(msg_queue.popleft())
        except Exception as e:
            print(f"[MSG ERROR] {e}")
    if  MyChar.CurrentSlot.ArmsEntity:
        MyChar.CurrentSlot.ArmsEntity.rotation_x = player.camera_pivot.rotation_x-0
    MyChar.head.rotation_x= player.camera_pivot.rotation_x


    

    if held_keys['left shift']:
        # currentState='crouch'
        MyChar.CrouchSwitch('crouch')
        MyChar.speedChange(player)
        player.camera_pivot.y=2.5


    else:
        MyChar.CrouchSwitch('stand')
        # currentState='stand'
        MyChar.speedChange(player)
        player.camera_pivot.y=3.4



    if lastState!=MyChar.IsCrouch:
        lastState=MyChar.IsCrouch
        msg = f"changeMode:{my_id}:{MyChar.IsCrouch}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass

    





    if MyChar.CurrentSlot:
        MyChar.CurrentSlot.update()


    for i in remote_players:
        if remote_players[i]:
            # remote_players[i].remoteUpdate()
            remote_players[i].CurrentSlot.update()



    for s in sparks[:]:
        s.age += time.dt
        if s.age >= s.lifespan:
            s.velocity=(0,0,0)

            sparks.remove(s)
            SparksPool.append(s)

            s.visible=False
            s.enabled=False
            continue
        s.position += s.velocity * time.dt
        s.velocity -= Vec3(0, 5, 0) * time.dt
        # s.scale *= 0.96
        s.alpha = max(0, 1 - s.age / s.lifespan)


  

    for s in Bloods[:]:
        s.age += time.dt
        if s.age >= s.lifespan:
            s.velocity=(0,0,0)

            Bloods.remove(s)
            BloodPool.append(s)
            # s.position=(0,-100,0)
            s.visible=False
            s.enabled=False
            continue
        s.position += s.velocity * time.dt
        s.velocity -= Vec3(0, 5, 0) * time.dt
        # s.scale *= 0.96
        s.alpha = max(0, 1 - s.age / s.lifespan)
                

 
    for i in bulletHoles[:]:
        i.age+=time.dt
        if i.age>i.lifespan:
            bulletHoles.remove(i)
            BulletPool.append(i)
            i.visible=False
            i.enabled=False

    if RedBgTimer>0:
        RedBgTimer-=time.dt
        Redbg.alpha=True
    else:
        Redbg.alpha=False
            















    global send_timer
    send_timer += time.dt

    if send_timer >= SEND_INTERVAL:
        send_timer = 0

        p = MyChar.TorsoEntity.world_position
        ps = f"pos:{my_id}:{p.x:.2f},{p.y:.2f},{p.z:.2f}"

        r = MyChar.TorsoEntity.world_rotation
        rs= f"rot:{my_id}:{r.x:.2f},{r.y:.2f},{r.z:.2f}"

        forv=player.forward
        forvs=f"dir:{my_id}:{forv.x:.2f},{forv.y:.2f},{forv.z:.2f}"

        c=player.camera_pivot.rotation_x 
        cr=f"camRot:{my_id}:{c:.2f}"


        allPackage=f"allPack;{ps};{rs};{forvs};{cr}\n"

        try:

            # sock.sendall(ps.encode('utf-8'))
            # sock.sendall(rs.encode('utf-8'))
            # sock.sendall(forvs.encode('utf-8'))
            # sock.sendall(cr.encode('utf-8'))
            sock.sendall(allPackage.encode('utf-8'))

        except:

            pass





# ________________________________Очистка при выходе__________________________________________________
def on_destroy():
    try:
        sock.sendall(f"leave:{my_id}\n".encode('utf-8'))
        sock.close()
    except:
        pass

app.run()
=======
from ursina import *
# from ursina.prefabs.first_person_controller import FirstPersonController
from MyFPSClass import FirstPersonController
import os
import sys
import socket
import threading
import random
import string
from collections import deque
from ursina.shaders import lit_with_shadows_shader
from direct.actor.Actor import Actor
from random import randint, uniform
from ClassCharacter import Character,LocalCharacter,RemoteCharacter
from Guns import weapon
import simplepbr
from panda3d.core import OccluderNode, LPoint3f
from panda3d.core import PointLight as PandaPointLight

# from panda3d.core import OmniBoundingVolume

# ________________________________Сетевые переменные__________________________________________________________


# HOST='172.20.10.1'
HOST = '127.0.0.1'

# PORT = 5555
PORT=int(sys.argv[1]) if len(sys.argv) > 1 else 5555

my_id = ''.join(random.choices(string.ascii_lowercase, k=5))

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

sock.connect((HOST, PORT))

sock.sendall(f"join:{my_id}\n".encode('utf-8'))


def ConnectToServer():
    pass




# ________________________________Сетевые переменные__________________________________________________________






remote_players = {}

recv_buffer = ""
msg_queue = deque()
Players=[]


app = Ursina()



window.borderless = False




# ________________________________________Настройки шейдеров и света__________________________________________
# Entity.default_shader = lit_with_shadows_shader
# Sky()
sky = Sky(
    # texture='sky_sunset'
    )   
sky.color = color.rgba(255, 150, 120, 255)   # тёплый кремовый оттенок
sun = DirectionalLight(
    y=60, z=60,
    rotation=(70, -45, 0),   
    # shadows=True,
    shadow_map_resolution=2048,
    color=color.white,
)
sun.look_at(Vec3(1, -1, 1))
ambient_light = AmbientLight(color=color.rgba(50, 50, 100, 255))


sun.reparent_to(scene)
ambient_light.reparent_to(scene)

pipeline = simplepbr.init(
    render_node=scene, 
    enable_shadows=False,      # Включаем тени
    # use_normal_maps=False,     # Включаем поддержку карт нормалей

    msaa_samples=2,          # количество сэмплов MSAA (антиалиасинг)

    # shadow_bias=0.000,       # больше — меньше "акне", меньше — меньше "петер-паннинг"

    exposure=-0.0,            # >0 осветлить сцену, <0 затемнить (до тонмаппинга)
    enable_fog=False,        # экспоненциальный туман

    # env_map="path/to/env.hdr",  # HDR-карта окружения для IBL-освещения
    use_emission_maps=False,     # карты свечения (по умолчанию включены)
    use_occlusion_maps=False,   # ambient occlusion из metal-roughness карты
)

# pipeline.shadow_map_resolution = 2048

# __________________________________________________________________Персонаж________________________________________________

player = FirstPersonController()
player.cursor.visible = False
player.gravity = 0.8
player.jump_height = 3
player.mouse_sensitivity = Vec2(50, 50)  
player.speed = 13

camera.fov=120

player.camera_pivot.y =3.2
player.camera_pivot.z =0.4
player.height=3
# player.camera_pivot.y =5
# player.camera_pivot.z =-3

MyChar=LocalCharacter(player)
MyChar.head.visible=False
# MyChar.TorsoEntity.parent=player
# MyChar.TorsoEntity.visible=False



Ak47=weapon('Ak47','rifle',10,30,120,"AK47HANDS.glb",MyChar,(0,0,0),'ДУЛО',0.1,3)
Ak47.Anims={
    'IDLE':'AK47IDLE',
    'SHOOT':'AK47SHOOT',
    'RELOAD':'AK47RELOAD',
    'APPEARENCE':'AK47APPEARENCE',
    'AIM':'AK47AIM',
    'AIMIDLE':'AK47AIMIDLE',
}
Deagle=weapon('Deagle','gun',25,10,120,"DEAGLEHANDS.glb",MyChar,(0,0,0),'ДУЛО',0.13,3)
Deagle.Anims={
    'IDLE':'DEAGLEIDLE',
    'SHOOT':'DEAGLESHOOT',
    'RELOAD':'DEAGLERELOAD',
    'APPEARENCE':'DEAGLEAPPEARENCE'
}
BenelliM4=weapon('BenelliM4','shotgun',5,5,120,'BENELLIM4HANDS.glb',MyChar,(0,0,0),'ДУЛО',0.2,4)
BenelliM4.Anims={
    'IDLE':'BENELLIM4IDLE',
    'SHOOT':'BENELLIM4SHOOT',
    'RELOAD':'BENELLIM4RELOAD',
    'APPEARENCE':'BENELLIM4APPEARENCE'
}
AWP=weapon('AWP','sniper',70,5,120,'AWPHANDS.glb',MyChar,(0,0,0),'ДУЛО',1,5)
AWP.Anims={
    'IDLE':'AWPIDLE',
    'SHOOT':'AWPSHOOT',
    'RELOAD':'AWPRELOAD',
    'APPEARENCE':'AWPAPPEARENCE'
}

Knife=weapon('Knife','gun',70,999,3,'KNIFEHANDS.glb',MyChar,(0,0,0),'ДУЛО',0.5,0)
Knife.Anims={
    'IDLE':'KNIFEIDLE',
    'SHOOT':'KNIFEHIT',
    'APPEARENCE':'KNIFEAPPEARENCE'
}





#___________________________Инвентарь
MyChar.slots={
    '1':Ak47,
    '2':AWP,
    '3':BenelliM4,
    }
CurrentSlot=None
CurrentSlotNumber=None



AmmoBg=Entity(
    color=color.gray,
    scale = (0.2,0.05),
    position=(-0.75,-0.45),
    # parent = hpBar,
    parent = camera.ui,
    model='quad'  
)
Ammo=Text(
    scale = (1,1),
    position=(-0.77,-0.44),
    parent = camera.ui,
    text="-"
)

def changeSlot(newSlotNumber,char):
    if char.CurrentSlot:
        if char.CurrentSlot.inAim==True:
            return
    newSlotNumber_=str(newSlotNumber)
    # global CurrentSlot,CurrentSlotNumber
    if not char.CurrentSlot:
        char.CurrentSlot=char.slots[newSlotNumber_]
        char.CurrentSlot.equip(Ammo)
        char.CurrentSlotNumber=newSlotNumber
        return

    char.CurrentSlot.delete()
    char.CurrentSlot=None
    char.CurrentSlot=char.slots[newSlotNumber_]
    char.CurrentSlot.equip(Ammo)
    char.CurrentSlotNumber=newSlotNumber


changeSlot(2,MyChar)





# ________________________________________________________________





hpText= Text(
    text='100',
    scale = (1.9,1.9),
    position=(-0.55,-0.375),
    parent = camera.ui,
    color=color.orange
)
# _____________________________________________________________
Redbg=Entity(
    parent=camera.ui,
    model='quad',
    texture='TakeDamage.png',
    scale=(2,1),
    position = (0,0),
    alpha = 0
)

RedM=Entity(
    parent=camera.ui,
    model='quad',
    texture='Mark.png',
    scale=(0.07,0.07),
    position = (0,0),
    alpha=0
)
MiniM=Entity(
    parent=camera.ui,
    model='quad',
    texture='MiniM.png',
    scale=(0.07,0.07),
    position = (0,0),
    alpha=1
)
BigM=Entity(
    parent=camera.ui,
    model='quad',
    texture='BigM.png',
    scale=(0.07,0.07),
    position = (0,0),
    alpha=0
)

# ________________________________________________________________









#____________________________МЕНЮ____________________________________

lobbyMode=False
currentStep=None
lastStep=None

a= Text(

    text = '',
    
    position=(-0.8,0.2),
    color = color.orange,
    visible =False
)
      

def LOBBY(i):
    slots = {'Team':None,"Weapon1":"Ak47","Weapon2":"Deagle","Weapon3":"Knife"}
    global lobbyMode,currentStep,lastStep,a
    steps={"1 - Team":["1 - Team1","2 - Team2"],
           "2 - Weapon1":["1 - AWP","2 - Ak47"],
           "3 - Weapon2":["1 - Deagle"],
           "4 - Weapon3":["1 - Knife"],}
    
    if i == "start"and lobbyMode==False:
        lobbyMode=True
        a.visible = True

    elif i == 'start' and lobbyMode!=False:
        lobbyMode = False
        a.visible=False

    elif i =='0':

        currentStep=None

    else: 
        if not currentStep:
            for k in steps:
                if k[0]==i:
                    print(k[4:])
                    currentStep=k

        else:
            print("внутри")
            for j in steps[currentStep]:
                if j[0]==i:
                    print(j[4:],currentStep[4:])
                    slots[currentStep[4:]]=j[4:]
                    currentStep=None

                            
    nyt=""
    for k in (steps[currentStep] if currentStep else steps):
        nyt+=k+"\n"
    nyt+='0 - back'
    a.text = nyt 

    return slots


#_____________________________________________________
LBTEXT=''
LBbg=Entity(
    parent=camera.ui,
    scale=(1.7,0.9),
    position=(0,0),
    color=color.gray,
    model='quad',
    alpha=0.7,
    visible=False
)

Team1={}
Team2={}
def ReLB():
    global Team1,Team2,LBTEXT
    LBTEXT=''
    LBTEXT+='Team1:'+'\n'
    for i in Team1:
        LBTEXT+=i+ ' kills:______________________ '+str(Team1[i])+'\n'
    LBTEXT+='Team2:'+'\n'
    for i in Team2:
        LBTEXT+=i+ ' kills:______________________ '+str(Team2[i])+'\n'
    return LBTEXT

LeaderBoard= Text(
    text=ReLB(),
    scale = (1/1.7,1/0.9),
    position=(-0.45,0.4),
    parent = LBbg,
)
def LBbuttot_click():
    if LBbg.visible==True:
        LBbg.visible=False
    elif LBbg.visible ==False:
        LBbg.visible=True

#_____________________________________________________




gl=0.35
# arena = Entity(
#     # model='Map1.0.glb',           
#     model='MapFinal2.glb',      
#     # color=color.light_gray,          
#     scale=(gl, gl, gl),        
#     position=(0, -100, 0),       
#     collider='mesh',
#     # texture='white_cube',

#     name='map'

# )

arena = Entity(

    model='MapFinal2.glb',      
    # color=color.light_gray,   
    # color=color.rgba(100, 100, 100, 90),
    scale=(gl, gl, gl),        
    position=(0, -100, 0),       
    collider='mesh',
    # texture='white_cube',

    name='map'

)

# arena.node().set_final(True)

# _____________________________________Окклюдеры_____________________________________________

def load_occluders(obj_filename, parent):
    full_path = os.path.join(str(application.asset_folder), obj_filename)
    if not os.path.exists(full_path):
        print(f"ОШИБКА: Файл не найден: {full_path}")
        return 0

    vertices = []
    count = 0
    with open(full_path, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue

            if parts[0] == 'v':
                x, y, z = map(float, parts[1:4])
                vertices.append(LPoint3f(-x, y, z))

            elif parts[0] == 'f':
                idx = [int(p.split('/')[0]) - 1 for p in parts[1:]]
                if len(idx) != 4:      
                    continue
                occ = OccluderNode(f'occ_{count}')
                occ.set_vertices(vertices[idx[0]], vertices[idx[1]],
                                 vertices[idx[2]], vertices[idx[3]])
                occ.set_double_sided(True)
                occ_np = parent.attach_new_node(occ)
                scene.set_occluder(occ_np)
                count += 1

    print(f"Окклюдеры активированы: {count} шт.")
    return count

load_occluders('Ocl2.obj', arena)

# debug_occluder = Entity(
#     parent=arena,
#     model='Ocl2.obj',
#     color=color.rgba(0, 255, 0, 100),
#     # wireframe=True
# )













# ______________________________________________________________________________________________



BloodPool=[]
for i in range(300):
    spark = Entity(
    # texture='Sparkle3.png',  
    model='quad',
    scale=uniform(0.1, 0.3),
    billboard=True,
    position=(0,-100,0),
    unlit=True,   
    enabled=False  ,
    color=color.red          
        )
    BloodPool.append(spark)
Bloods = []


def spawn_blood(origin, normal, count=5):

    i=0
    while i<count and len(BloodPool)>0:
        vel = (
            normal

              * uniform(2, 4) +
            Vec3(uniform(-1.5, 1.5), uniform(0, 2), uniform(-1.5, 1.5))
        )
        s=BloodPool[0]

        BloodPool.remove(s)
        s.visible=True
        s.enabled=True
        s.position=origin
        s.velocity = vel
        s.lifespan = uniform(0.6, 1.2)
        s.age = 0
        Bloods.append(s)
        i+=1

# ______________________________________________________________________________________________

SparksPool=[]
for i in range(300):
    spark = Entity(
    texture='Sparkle3.png',  
    model='quad',
    scale=uniform(0.1, 0.3),
    billboard=True,
    position=(0,-100,0),
    unlit=True,   

    enabled=False            
        )
    SparksPool.append(spark)

sparks = []

def spawn_sparks(origin, normal, count=3):
    # for _ in range(count):
    i=0
    while i<count and len(SparksPool)>0:
        vel = (
            normal * uniform(2, 4) +
            Vec3(uniform(-1.5, 1.5), uniform(0, 2), uniform(-1.5, 1.5))
        )
        s=SparksPool[0]

        SparksPool.remove(s)
        s.visible=True
        s.enabled=True
        s.position=origin
        s.velocity = vel
        s.lifespan = uniform(0.6, 1.2)
        s.age = 0
        sparks.append(s)
        i+=1


# def setHitbox(pid):
#     hitbox=Entity(
    
#     name='hitbox',
#     Pid=pid,
#     model='cube',
#     scale =(1.5,6,1.5),
#     position=(0, 3, 0),
#     # origin=(0,-1.5,0),
#     parent =remote_players[pid].TorsoEntity,
#     collider='box',
#     color=color.red,
#     visible=False
#     )
#     return hitbox


# __________________________________________________________________Обработка входящих сообщений_______________________________
RevTimer=0
RedBgTimer=0
# Функция обработки одного целого сообщения (без \n). Вызывается для каждой строки, пришедшей от сервера
def handle_msg(line):
    global RedBgTimer,RevTimer

    




    if line.startswith('join:'):
        pid = line[5:].strip()
        if pid != my_id and pid not in remote_players:
            remote_players[pid]=RemoteCharacter(pid)
            remote_players[pid].CurrentSlot=None




                        
            rAk47=weapon('Ak47','rifle',10,30,120,"AK47HANDS.glb",remote_players[pid],(0,0,0),'ДУЛО',0.1,3)
            rAk47.Anims={
                'IDLE':'AK47IDLE',
                'SHOOT':'AK47SHOOT',
                'RELOAD':'AK47RELOAD',
                'APPEARENCE':'AK47APPEARENCE',
                'AIM':'AK47AIM',
                'AIMIDLE':'AK47AIMIDLE',
            }
            rDeagle=weapon('Deagle','gun',25,10,120,"DEAGLEHANDS.glb",remote_players[pid],(0,0,0),'ДУЛО',0.1,3)
            rDeagle.Anims={
                'IDLE':'DEAGLEIDLE',
                'SHOOT':'DEAGLESHOOT',
                'RELOAD':'DEAGLERELOAD',
                'APPEARENCE':'DEAGLEAPPEARENCE'
            }
            rBenelliM4=weapon('BenelliM4','shotgun',5,5,120,'BENELLIM4HANDS.glb',remote_players[pid],(0,0,0),'ДУЛО',0.2,4)
            rBenelliM4.Anims={
                'IDLE':'BENELLIM4IDLE',
                'SHOOT':'BENELLIM4SHOOT',
                'RELOAD':'BENELLIM4RELOAD',
                'APPEARENCE':'BENELLIM4APPEARENCE'
            }
            rAWP=weapon('AWP','sniper',70,5,120,'AWPHANDS.glb',remote_players[pid],(0,0,0),'ДУЛО',1,5)
            rAWP.Anims={
                'IDLE':'AWPIDLE',
                'SHOOT':'AWPSHOOT',
                'RELOAD':'AWPRELOAD',
                'APPEARENCE':'AWPAPPEARENCE'
            }


            






            remote_players[pid].slots={
                    '1':rAWP,
                    '2':rDeagle,
                    '3':rBenelliM4,
                    }
            changeSlot(1,remote_players[pid])
            print(f"[+] Игрок {pid} присоединился")



    elif  line.startswith('allPack;'):
        _,pos,rot,dirv,camRot=line.split(';')

        if pos.startswith('pos:'):
            parts = pos.split(':', 2)
            if len(parts) == 3:
                pid, coords = parts[1], parts[2].strip()
                if pid in remote_players:
                    x, y, z = map(float, coords.split(','))
                    remote_players[pid].target= Vec3(x, y, z)

        if rot.startswith('rot:'):
            parts = rot.split(':',2)
            if len(parts)==3:
                pid,rotates=parts[1],parts[2].strip()
                if pid in remote_players:
                    x, y, z = map(float, rotates.split(','))
                    remote_players[pid].TorsoEntity.rotation = Vec3(x, y, z)
        if dirv.startswith('dir:'):
                parts = dirv.split(':',2)
                if len(parts)==3:
                    pid,rotates=parts[1],parts[2].strip()
                    if pid in remote_players:
                        x, y, z = map(float, rotates.split(','))
                        remote_players[pid].dirVektor=(x,y,z)
        if camRot.startswith('camRot:'):
            parts = camRot.split(':',2)
            pid,camRotate=parts[1],parts[2].strip()
            if pid in remote_players:
                pass

                remote_players[pid].head.rotation_x=+float(camRotate)
                if remote_players[pid].CurrentSlot:
                    remote_players[pid].CurrentSlot.ArmsEntity.rotation_x=+float(camRotate)
            

    elif line.startswith('ChangeSlot:'):
        parts = line.split(':')
        if len(parts)==3:
            pid=parts[1]
            number=parts[2]
            changeSlot(number,remote_players[pid])

    elif line.startswith('changeMode:'):
        parts = line.split(':')
        if len(parts)==3:
            pid=parts[1]
            IsCrouch=parts[2]
            remote_players[pid].CrouchSwitch('stand' if IsCrouch=='False' else 'crouch')





    elif line.startswith('shoot:'):
            parts = line.split(':')
            pid=parts[1]
            remote_players[pid].CurrentSlot.remoteShoot()


    elif line.startswith('reload:'):
                parts = line.split(':')
                pid=parts[1]
                remote_players[pid].CurrentSlot.remoteReload()


    elif line.startswith('leave:'):
        pid = line[6:].strip()
        if pid in remote_players:

            destroy(remote_players[pid])
            del remote_players[pid]




    elif line.startswith('hit:'):

        parts = line.split(':')
        if len(parts) == 4:
            victim_id = parts[1].strip()
            s_id=parts[2].strip()
            damage = int(parts[3].strip())
            if victim_id == my_id:
                if MyChar.Alive==False:
                    return
            


                RedBgTimer+=0.5


                hpText.text=int(hpText.text)-damage
                if int(hpText.text)<=0:
                    sock.sendall(f"kill:{my_id}:by:{s_id}\n".encode('utf-8'))


                    MyChar.TorsoEntity.visible=False
                    MyChar.Alive=False
                    hpText.text='0'

                    RevTimer=10





    elif line.startswith('kill:'):
        parts = line.split(':')
        if len(parts)==4:
            s_id=parts[3]  

            k_id=parts[1]
            k_pl=remote_players[k_id]

            k_pl.TorsoEntity.visible=False


            k_pl.Hitbox.enabled = False
            k_pl.HeadHitbox.enabled = False





            
    elif line.startswith('revive:'):
        parts = line.split(':')
        if len(parts)==2:
            s_id=parts[1]

            remote_players[s_id].TorsoEntity.visible=True


            remote_players[s_id].Hitbox.enabled = True
            remote_players[s_id].HeadHitbox.enabled= True






# _________________________________________________Сетевой поток___________________________________________

def network_loop():

    global recv_buffer
    while True:
        try:
  
            data = sock.recv(4096)

            if not data:
                break

            recv_buffer += data.decode('utf-8')
            while '\n' in recv_buffer: 
                line, recv_buffer = recv_buffer.split('\n', 1)    
                if line.strip():
                    msg_queue.append(line)
        except Exception as e:
            print(f"[NETWORK ERROR] {e}")


threading.Thread(target=network_loop, daemon=True).start()








# _____________________________________Обработка ввода_________________________________________


CD=False

def set_CD(value):
    global CD
    CD = value

def set_Stun(value):
    global inStun
    inStun=value

send_timer = 0

SEND_INTERVAL = 0.02

inStun=False
inAim=False
Qe=False
Ds=True
STB=0
def input(i):
    global inAim,inStun,Qe,CD,Ds,STB
    
    if i == 'tab':
        LBbuttot_click()

    if not MyChar.Alive:
        return 


    


    if i=="b":
        LOBBY("start")

    if i in ['1','2','3','4','5','6','7','8','9','0'] and lobbyMode==True:
        LOBBY(int(i))

    elif i in ['1','2','3'] and not lobbyMode :
        changeSlot(int(i),MyChar)


        pid= my_id
        msg = f"ChangeSlot:{my_id}:{MyChar.CurrentSlotNumber}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass
        


    if i =='scroll up':
        if not inStun:
             Sequence(
            Func(set_Stun, True),
            Wait(0.1),
            Func(set_Stun, False),
            ).start()

        MyChar.CurrentSlotNumber+=1
        if MyChar.CurrentSlotNumber>3:
            MyChar.CurrentSlotNumber=1

        changeSlot(MyChar.CurrentSlotNumber,MyChar)

        pid= my_id
        msg = f"ChangeSlot:{my_id}:{MyChar.CurrentSlotNumber}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass


        

    elif i =="scroll down":
        MyChar.CurrentSlotNumber-=1
        if MyChar.CurrentSlotNumber<1:
            MyChar.CurrentSlotNumber=3

        changeSlot(MyChar.CurrentSlotNumber,MyChar)

        pid= my_id
        msg = f"ChangeSlot:{my_id}:{MyChar.CurrentSlotNumber}\n"

        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass







    if MyChar.TorsoEntity.enabled==True:
        if i =='r' and not inStun:
            
            MyChar.CurrentSlot.reload(Ammo)
            msg = f"reload:{my_id}\n"
            try:
                sock.sendall(msg.encode('utf-8'))
            except:
                pass
            




        if i =='right mouse down' and not inStun:
            if not inAim:
                inAim=True
            else:
                inAim=False

            MyChar.CurrentSlot.aim(player,inAim,camera)
            MyChar.speedChange(player)





        if i =='left mouse down':

  

            if MyChar.CurrentSlot.gun_type =='gun' or MyChar.CurrentSlot.gun_type =='sniper':

                b=MyChar.CurrentSlot.GunShoot(Ammo,camera,player)
                if MyChar.CurrentSlot.CurrentAmmo>0:
                    msg = f"shoot:{my_id}\n"
                    try:
                        sock.sendall(msg.encode('utf-8'))
                    except:
                        pass

                if b:

            
                    if b.entity.name=='hitbox':

                        spawn_blood(b.world_point,Vec3(0, 0, 0))
                        pid= b.entity.Pid
                        msg = f"hit:{pid}:{my_id}:{MyChar.CurrentSlot.damage}\n"
                        try:
                            sock.sendall(msg.encode('utf-8'))
                        except:
                            pass
                    elif b.entity.name=='head_hitbox':
                        spawn_blood(b.world_point,Vec3(0, 0, 0))
                        pid= b.entity.Pid
                        msg = f"hit:{pid}:{my_id}:{(MyChar.CurrentSlot.damage)*3}\n"
                        try:
                            sock.sendall(msg.encode('utf-8'))
                        except:
                            pass

                    elif b.entity.name=='map':
                        SpawnBulletHole(b.normal,b.world_point)

                        spawn_sparks(b.world_point,Vec3(0, 0, 0))


            if MyChar.CurrentSlot.gun_type =='shotgun':

                Ds=MyChar.CurrentSlot.shotGunShootInput(Ammo,camera)
                if Ds==True:
                    # STB=9
                    STB=4
                

            # if MyChar.CurrentSlot.gun_type =='rifle':
            MiniM.alpha=0
            BigM.alpha=1
            Qe=True

             
        if i =='left mouse up'and not inStun:    
            # if MyChar.CurrentSlot.gun_type =='rifle':
            MiniM.alpha=1
            BigM.alpha=0
            Qe=False



BulletPool=[]
for i in range(300):
    bef=Entity(
    texture='BulletW.png',
        model='quad',
    scale=(0.3, 0.3),                     
    billboard=False,                   
    on_cooldown=False,
    position=(0,-100,0),
    enabled=False  
    )
    BulletPool.append(bef)
bulletHoles=[]
def SpawnBulletHole(normal,world_point):
    if len(BulletPool)>0:

        bef=BulletPool[0]
        bef.enabled=True     
        bef.visible=True
        BulletPool.remove(bef)
        bef.position=world_point
        bef.lifespan = 3

        bef.look_at(world_point + normal)
        bef.position+= normal * 0.001
        bef.rotation_x += 180             
        bef.age=0
        bulletHoles.append(bef)


# # _____________________________________________Игровой цикл____________________________________________
lastState=None


def update():
    global inStun,remote_players,STB,RedBgTimer,Ds,RevTimer,lastState



    if not MyChar.Alive and RevTimer>0:
        RevTimer-=time.dt
        if RevTimer<0:
            RevTimer=0

            MyChar.TorsoEntity.visible = True
            MyChar.Alive = True
            hpText.text = '100'

            sock.sendall(f"revive:{my_id}\n".encode('utf-8'))
            return
        # print(RevTimer)
        # return
        




     
    if MyChar.CurrentSlot.gun_type=='rifle' and Qe:



        b=MyChar.CurrentSlot.GunShoot(Ammo,camera,player)

        msg = f"shoot:{my_id}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass

        if b:          
            if b.entity.name=='hitbox':
                spawn_blood(b.world_point,Vec3(0, 0, 0))
                pid= b.entity.Pid
                msg = f"hit:{pid}:{my_id}:{MyChar.CurrentSlot.damage}\n"
                try:
                    sock.sendall(msg.encode('utf-8'))
                except:
                    pass
            elif b.entity.name=='head_hitbox':
                spawn_blood(b.world_point,Vec3(0, 0, 0))
                pid= b.entity.Pid
                msg = f"hit:{pid}:{my_id}:{(MyChar.CurrentSlot.damage)*3}\n"
                try:
                    sock.sendall(msg.encode('utf-8'))
                except:
                    pass

            elif b.entity.name=='map':
                SpawnBulletHole(b.normal,b.world_point)
                spawn_sparks(b.world_point,Vec3(0, 0, 0))

    if MyChar.CurrentSlot.gun_type=='shotgun'  and STB>0:

        

        STB=STB-1
        b=MyChar.CurrentSlot.shotGunShootUpdate(Ammo,camera)
       
        msg = f"shoot:{my_id}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass

        if b:          
            if b.entity.name=='hitbox':
                spawn_blood(b.world_point,Vec3(0, 0, 0))
                pid= b.entity.Pid
                msg = f"hit:{pid}:{my_id}:{MyChar.CurrentSlot.damage}\n"
                try:
                    sock.sendall(msg.encode('utf-8'))
                except:
                    pass
            elif b.entity.name=='head_hitbox':
                spawn_blood(b.world_point,Vec3(0, 0, 0))
                pid= b.entity.Pid
                msg = f"hit:{pid}:{my_id}:{(MyChar.CurrentSlot.damage)*3}\n"
                try:
                    sock.sendall(msg.encode('utf-8'))
                except:
                    pass

            elif b.entity.name=='map':
                SpawnBulletHole(b.normal,b.world_point)
                spawn_sparks(b.world_point,Vec3(0, 0, 0))







    
    while msg_queue:
        try:
            handle_msg(msg_queue.popleft())
        except Exception as e:
            print(f"[MSG ERROR] {e}")
    if  MyChar.CurrentSlot.ArmsEntity:
        MyChar.CurrentSlot.ArmsEntity.rotation_x = player.camera_pivot.rotation_x-0
    MyChar.head.rotation_x= player.camera_pivot.rotation_x


    

    if held_keys['left shift']:
        currentState='crouch'
        MyChar.CrouchSwitch('crouch')
        MyChar.speedChange(player)
        player.camera_pivot.y=2.5


    else:
        MyChar.CrouchSwitch('stand')
        currentState='stand'
        MyChar.speedChange(player)
        player.camera_pivot.y=3.4



    if lastState!=MyChar.IsCrouch:
        lastState=MyChar.IsCrouch
        msg = f"changeMode:{my_id}:{MyChar.IsCrouch}\n"
        try:
            sock.sendall(msg.encode('utf-8'))
        except:
            pass

    





    if MyChar.CurrentSlot:
        MyChar.CurrentSlot.update()


    for i in remote_players:
        if remote_players[i]:
            # remote_players[i].remoteUpdate()
            remote_players[i].CurrentSlot.update()



    for s in sparks[:]:
        s.age += time.dt
        if s.age >= s.lifespan:
            s.velocity=(0,0,0)

            sparks.remove(s)
            SparksPool.append(s)

            s.visible=False
            s.enabled=False
            continue
        s.position += s.velocity * time.dt
        s.velocity -= Vec3(0, 5, 0) * time.dt
        # s.scale *= 0.96
        s.alpha = max(0, 1 - s.age / s.lifespan)


  

    for s in Bloods[:]:
        s.age += time.dt
        if s.age >= s.lifespan:
            s.velocity=(0,0,0)

            Bloods.remove(s)
            BloodPool.append(s)
            # s.position=(0,-100,0)
            s.visible=False
            s.enabled=False
            continue
        s.position += s.velocity * time.dt
        s.velocity -= Vec3(0, 5, 0) * time.dt
        # s.scale *= 0.96
        s.alpha = max(0, 1 - s.age / s.lifespan)
                

 
    for i in bulletHoles[:]:
        i.age+=time.dt
        if i.age>i.lifespan:
            bulletHoles.remove(i)
            BulletPool.append(i)
            i.visible=False
            i.enabled=False

    if RedBgTimer>0:
        RedBgTimer-=time.dt
        Redbg.alpha=True
    else:
        Redbg.alpha=False
            















    global send_timer
    send_timer += time.dt

    if send_timer >= SEND_INTERVAL:
        send_timer = 0

        p = MyChar.TorsoEntity.world_position
        ps = f"pos:{my_id}:{p.x:.2f},{p.y:.2f},{p.z:.2f}"

        r = MyChar.TorsoEntity.world_rotation
        rs= f"rot:{my_id}:{r.x:.2f},{r.y:.2f},{r.z:.2f}"

        forv=player.forward
        forvs=f"dir:{my_id}:{forv.x:.2f},{forv.y:.2f},{forv.z:.2f}"

        c=player.camera_pivot.rotation_x 
        cr=f"camRot:{my_id}:{c:.2f}"


        allPackage=f"allPack;{ps};{rs};{forvs};{cr}\n"

        try:

            # sock.sendall(ps.encode('utf-8'))
            # sock.sendall(rs.encode('utf-8'))
            # sock.sendall(forvs.encode('utf-8'))
            # sock.sendall(cr.encode('utf-8'))
            sock.sendall(allPackage.encode('utf-8'))

        except:

            pass





# ________________________________Очистка при выходе__________________________________________________
def on_destroy():
    try:
        sock.sendall(f"leave:{my_id}\n".encode('utf-8'))
        sock.close()
    except:
        pass

app.run()
>>>>>>> 159ce4b17c6f0359d38ce7e10b146aac48ea933c
