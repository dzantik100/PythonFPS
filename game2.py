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
from Guns import weapon,remoteWeapon
import simplepbr
from panda3d.core import OccluderNode, LPoint3f
from panda3d.core import PointLight as PandaPointLight
from panda3d.bullet import BulletWorld, BulletPlaneShape, BulletRigidBodyNode,BulletTriangleMesh,BulletTriangleMeshShape,BulletBoxShape,BulletSphereShape
from panda3d.core import Point3, Vec3, GeomNode
# from panda3d.core import OmniBoundingVolume
from MyRaycast import *
from ParticleSystem import *
from EventClass import *

# from panda3d.bullet import BulletDebugNode
# from ursina import application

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


# from panda3d.core import loadPrcFileData

# loadPrcFileData('', 'threading-model Cull/Draw')  

# loadPrcFileData('', 'sync-video #t')              


# loadPrcFileData('', 'framebuffer-msaa 0')         
# loadPrcFileData('', 'window-type onscreen')       
# loadPrcFileData('', 'win-size 1280 720')         
# loadPrcFileData('', 'fullscreen #f')              


# loadPrcFileData('', 'preload-textures #t')    
# loadPrcFileData('', 'textures-power-2 down')   
# loadPrcFileData('', 'texture-compression #t')  

















remote_players = {}
        
recv_buffer = ""
msg_queue = deque()
Players=[]


app = Ursina()

app.enableParticles()


window.borderless = False




# ________________________________________Настройки шейдеров и света__________________________________________
# Entity.default_shader = lit_with_shadows_shader
# Sky()
sky = Sky(
    # texture='sky_sunset'
    )   
sky.color = color.rgba(255, 150, 120, 255)  
# sky.set_shader_off()
sun = DirectionalLight(
    y=60, z=60,
    rotation=(70, -45, 0),   
    # shadows=True,
    shadow_map_resolution=2,
    color=color.white*0.8,
)
sun.look_at(Vec3(1, -1, 1))
ambient_light = AmbientLight(color=color.rgba(50, 50, 100, 255)*1.0)


sun.reparent_to(scene)
ambient_light.reparent_to(scene)

pipeline = simplepbr.init(
    render_node=scene, 
    enable_shadows=False,      # Включаем тени
    # use_normal_maps=False,     # Включаем поддержку карт нормалей

    msaa_samples=0,          # количество сэмплов MSAA (антиалиасинг)

    # shadow_bias=2.000,   

    exposure=-0.0,            # >0 осветлить сцену, <0 затемнить (до тонмаппинга)
    enable_fog=False,        # экспоненциальный туман

    # env_map="my_sky.hdr", 
    use_emission_maps=False,     # карты свечения
    use_occlusion_maps=False,   # ambient occlusion из metal-roughness карты
    # enable_fog = True,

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




# debug_node = BulletDebugNode('Debug')
# debug_node.set_show_wireframe(True)
# debug_node.set_show_constraints(True)
# debug_node.set_show_normals(False)
# debug_node.set_show_bounding_boxes(True)

# render_np = application.base.render
# debug_np = render_np.attach_new_node(debug_node)
# shootWorld.setDebugNode(debug_np.node())

player = FirstPersonController(moveWorld)
player.cursor.visible = False
player.gravity = 0.8
player.jump_height = 3
# player.mouse_sensitivity = Vec2(50, 50)  
# player.speed = 13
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

M4A1=weapon('M4A1','rifle',1,30,120,'M4A1HANDS.glb',MyChar,(0,0,0),'ДУЛО',0.1,3,shootWorld,spread=2)
M4A1.Anims={
    'IDLE':'M4A1IDLE',
    'SHOOT':'M4A1SHOOT',
    'RELOAD':'M4A1RELOAD',
    'APPEARENCE':'M4A1APPEARENCE',
    # 'AIM':'M4AAIM',
    # 'AIMIDLE':'M4AAIMIDLE',
}

Ak47=weapon('Ak47','rifle',10,30,120,"AK47HANDS1.glb",MyChar,(0,0,0),'ДУЛО',0.10,3,shootWorld,spread=4)
Ak47.Anims={
    'IDLE':'AK47IDLE',
    'SHOOT':'AK47SHOOT',
    'RELOAD':'AK47RELOAD',
    'APPEARENCE':'AK47APPEARENCE',
    # 'AIM':'AK47AIM',
    # 'AIMIDLE':'AK47AIMIDLE',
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

# Knife=weapon('Knife','gun',70,999,3,'KNIFEHANDS.glb',MyChar,(0,0,0),'ДУЛО',0.5,0,shootWorld)
# Knife.Anims={
#     'IDLE':'KNIFEIDLE',
#     'SHOOT':'KNIFEHIT',
#     'APPEARENCE':'KNIFEAPPEARENCE'
# }


Weapons={
    'Ak47':Ak47,
    'M4A1':M4A1,
    'AWP':AWP,
    'Deagle':Deagle,
    'BenelliM4':BenelliM4,


}


#___________________________Инвентарь
MyChar.slots={
    '1':Ak47,
    '2':M4A1,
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









#____________________________МЕНЮ______________________________________________________________________________________________


lobbyMode=False
currentStep=None
lastStep=None
My_cash=10000
Shop= Text(

    text = '',
    
    position=(-0.8,0.2),
    color = color.orange,
    visible =False
)
    
def LOBBY(i):
    slots = {"gun":"Deagle","Weapon":"Ak47","Knife":"Knife"}
    price='0$'
    global lobbyMode,currentStep,lastStep,Shop,My_cash
    steps={"1 - gun":["1 - Deagle 700$",],
           "2 - rifle":["1 - Ak47 1300$","2 - M4A1 1500$"],
           "3 - sniper_rifle":["1 - AWP 2100$"],
           "4 - shotgun":["1 - BenelliM4 1400$"],}
    
    if i == "start"and lobbyMode==False:
        lobbyMode=True
        Shop.visible = True


    elif i == 'start' and lobbyMode!=False:
        lobbyMode = False
        Shop.visible=False


    elif i =='0':

        currentStep=None

    else: 
        if not currentStep: #  Если мы еще в "главном" меню то выбипаем категорию
            for k in steps:
                if k[0]==i:
                    # print(k[4:])
                    currentStep=k


        else:
            # print("внутри")
            for j in steps[currentStep]: # уже внутри категории выбираем оружие
                if j[0]==i:
                    # print(j[4:],currentStep[4:])
                    # print(j[0],currentStep[4:],steps[currentStep],currentStep)
                    if currentStep[4:]!='gun':
                        slots["Weapon"]=j[4:].split()[0]
                        price=j[4:].split()[1]
                    else:
                        slots[currentStep[4:]]=j[4:].split()[0]
                        price=j[4:].split()[1]
                    currentStep=None

                    # print(slots)
                    # print(My_cash,price,int(price[:-1]))

                    msg = f"buy:{my_id}:slot:{j[4:].split()[0]}:MyCash:{My_cash}:price:{int(price[:-1])}\n"
                    # print(msg,'LOBBY')
                    try:
                        sock.sendall(msg.encode('utf-8'))
                    except:
                        pass

                    # return slots
                                    




                            
    nyt=""
    for k in (steps[currentStep] if currentStep else steps):
        nyt+=k+"\n"
    nyt+='0 - back'
    Shop.text = nyt 
    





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



fx_sparks,p_sparks=createSpriteParticles('Sparkle3.png')



# __________________________________________________________________Обработка входящих сообщений_______________________________
RevTimer=0
RedBgTimer=0
# Функция обработки одного целого сообщения (без \n). Вызывается для каждой строки, пришедшей от сервера
def handle_msg(line):
    global RedBgTimer,RevTimer,My_cash,shootWorld,rWeapons

    




    if line.startswith('join:'):
        pid = line[5:].strip()
        if pid != my_id and pid not in remote_players:
            remote_players[pid]=RemoteCharacter(pid)
            
            remote_players[pid].CurrentSlot=None

            remote_players[pid].h_body=init_bullet_hitbox(remote_players[pid].Hitbox,shootWorld,pid)
            remote_players[pid].hh_body=init_bullet_hitbox(remote_players[pid].HeadHitbox,shootWorld,pid)



    


                        
            rAk47=remoteWeapon('Ak47','rifle',"AK47HANDS1.glb",remote_players[pid],(0,0,0),'ДУЛО')
            rAk47.Anims={
                'IDLE':'AK47IDLE',
                'SHOOT':'AK47SHOOT',
                'RELOAD':'AK47RELOAD',
                'APPEARENCE':'AK47APPEARENCE',
                'AIM':'AK47AIM',
                'AIMIDLE':'AK47AIMIDLE',
            }
            rDeagle=remoteWeapon('Deagle','gun',"DEAGLEHANDS.glb",remote_players[pid],(0,0,0),'ДУЛО')
            rDeagle.Anims={
                'IDLE':'DEAGLEIDLE',
                'SHOOT':'DEAGLESHOOT',
                'RELOAD':'DEAGLERELOAD',
                'APPEARENCE':'DEAGLEAPPEARENCE'
            }
            rBenelliM4=remoteWeapon('BenelliM4','shotgun','BENELLIM4HANDS.glb',remote_players[pid],(0,0,0),'ДУЛО')
            rBenelliM4.Anims={
                'IDLE':'BENELLIM4IDLE',
                'SHOOT':'BENELLIM4SHOOT',
                'RELOAD':'BENELLIM4RELOAD',
                'APPEARENCE':'BENELLIM4APPEARENCE'
            }
            rAWP=remoteWeapon('AWP','sniper','AWPHANDS.glb',remote_players[pid],(0,0,0),'ДУЛО')
            rAWP.Anims={
                'IDLE':'AWPIDLE',
                'SHOOT':'AWPSHOOT',
                'RELOAD':'AWPRELOAD',
                'APPEARENCE':'AWPAPPEARENCE'
            }
            rM4A1=remoteWeapon('M4A1','sniper','M4A1HANDS.glb',remote_players[pid],(0,0,0),'ДУЛО')
            rM4A1.Anims={
                'IDLE':'M4A1IDLE',
                'SHOOT':'M4A1SHOOT',
                'RELOAD':'M4A1RELOAD',
                'APPEARENCE':'M4A1APPEARENCE'
            }

            rWeapons={
                'Ak47':rAk47,
                'M4A1':rM4A1,
                'AWP':rAWP,
                'Deagle':rDeagle,
                'BenelliM4':rBenelliM4,
                    }




            remote_players[pid].slots={
                    '1':rAk47,
                    '2':rM4A1,
                    '3':rDeagle,
                    }
            changeSlot(2,remote_players[pid])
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


                    print(MyChar.TorsoEntity.world_position-Vec3(x, y, z))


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
            

            shootWorld.removeRigidBody(k_pl.h_body.node())
            k_pl.h_body.removeNode()
            shootWorld.removeRigidBody(k_pl.hh_body.node())
            k_pl.hh_body.removeNode()




            
    elif line.startswith('revive:'):
        parts = line.split(':')
        if len(parts)==2:
            s_id=parts[1]

            remote_players[s_id].Hitbox.enabled = True
            remote_players[s_id].HeadHitbox.enabled= True

            remote_players[s_id].TorsoEntity.visible=True

            remote_players[s_id].h_body = init_bullet_hitbox(remote_players[s_id].Hitbox, shootWorld, s_id)
            remote_players[s_id].hh_body = init_bullet_hitbox(remote_players[s_id].HeadHitbox, shootWorld, s_id)

             
    elif line.startswith('s_buy:'):
        # print(line,"!!!!!!!!!!!!!!")
        parts = line.split(':')
        gun=parts[1]
        p_id=parts[5]
        if p_id==my_id:
            #cash=parts3
            My_cash=parts[3]


            MyChar.slots[str(2)]=Weapons[gun]
            Weapons[gun].renew(Ammo,player,camera)
            changeSlot(2,MyChar)

            Ammo.text=MyChar.CurrentSlot.CurrentAmmo



            # print(MyChar.slots[gun],gun,My_cash)
        else:
            remote_players[p_id].slots[str(2)]=rWeapons[gun]
            changeSlot(2,remote_players[p_id])
    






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
Spawns=[Vec3(34.653232, -95.8432, 17.866027),
Vec3(34.472625, -95.8432, -19.73507),
Vec3(-39.487297, -95.84319, -43.604675),
Vec3(-39.427974, -95.84319, 43.539264),
Vec3(-34.25414, -88.8432, 18.252704),
Vec3(-34.08104, -88.84319, -18.631246),
Vec3(2.8399212, -88.843185, -44.441947),
Vec3(28.306173, -88.84319, 37.437263),]
spwn=0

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
    global inAim,inStun,Qe,CD,Ds,STB,Spawns,spwn
    
    if i == 'tab':
        LBbuttot_click()

    if not MyChar.Alive:
        return 

    if i =='p':

        # player.position = Spawns[(spwn)%8]
        # spwn+=1
        player.position=random.choice(Spawns)

    if i=='l':
        for i in MyChar.slots.values():
            # print(i)
            i.renew(Ammo,player,camera)
            Ammo.text=MyChar.CurrentSlot.CurrentAmmo

    


    if i=="b":
        LOBBY("start")

    if i in ['1','2','3','4','5','6','7','8','9','0'] and lobbyMode==True:
        LOBBY(i)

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







    # if MyChar.TorsoEntity.enabled==True:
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
            # AimEvent.Fire(True)
        else:
            inAim=False
            # AimEvent.Fire(False)

        MyChar.CurrentSlot.aim(player,inAim,camera)
        # MyChar.speedChange(player)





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

                    # spawn_sparks(b.world_point,Vec3(0, 0, 0))
                    playEffect(fx_sparks,p_sparks,b.world_point)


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

    shootWorld.doPhysics(time.dt)

    # print(MyChar.TorsoEntity.world_position)



    if not MyChar.Alive and RevTimer>0:
        RevTimer-=time.dt
        if RevTimer<0:
            RevTimer=0

            MyChar.TorsoEntity.visible = True
            MyChar.Alive = True
            hpText.text = '100'
            player.position=random.choice(Spawns)
            for i in MyChar.slots.values():
                i.renew(Ammo,player,camera)
            # MyChar.CurrentSlot.a
            

            sock.sendall(f"revive:{my_id}\n".encode('utf-8'))
            return





     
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
                # spawn_sparks(b.world_point,Vec3(0, 0, 0))
                playEffect(fx_sparks,p_sparks,b.world_point)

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
                # spawn_sparks(b.world_point,Vec3(0, 0, 0))
                playEffect(fx_sparks,p_sparks,b.world_point)







    
    while msg_queue:
        try:
            handle_msg(msg_queue.popleft())
        except Exception as e:
            print(f"[MSG ERROR] {e}")
    if  MyChar.CurrentSlot.ArmsEntity:
        MyChar.CurrentSlot.ArmsEntity.rotation_x = player.camera_pivot.rotation_x-0
    MyChar.head.rotation_x= player.camera_pivot.rotation_x


    

    if held_keys['left shift']:

        MyChar.CrouchSwitch('crouch')


        # player.camera_pivot.y=2.5
        # CrouchEvent.Fire(True)

    else:
        MyChar.CrouchSwitch('stand')


        # CrouchEvent.Fire(False)
        # player.camera_pivot.y=3.4



    if lastState!=MyChar.IsCrouch:
        lastState=MyChar.IsCrouch

        CrouchEvent.Fire(MyChar.IsCrouch)
        player.camera_pivot.y=2.5 if MyChar.IsCrouch else 3.4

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



    # for s in sparks[:]:
    #     s.age += time.dt
    #     if s.age >= s.lifespan:
    #         s.velocity=(0,0,0)

    #         sparks.remove(s)
    #         SparksPool.append(s)

    #         s.visible=False
    #         s.enabled=False
    #         continue
    #     s.position += s.velocity * time.dt
    #     s.velocity -= Vec3(0, 5, 0) * time.dt
    #     # s.scale *= 0.96
    #     s.alpha = max(0, 1 - s.age / s.lifespan)


  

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
