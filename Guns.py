from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
from ClassCharacter import Character
from direct.actor.Actor import Actor
from collections import deque
from panda3d.core import OmniBoundingVolume
import random
from panda3d.bullet import *
# from ursina.raycast import my_raycast
# import pyautogui
# pyautogui.PAUSE = 0  
# pyautogui.FAILSAFE = False
# app = Ursina()
# Sky()
# window.borderless = False
from MyRaycast import my_shoot_raycast
from panda3d.core import LineSegs

from EventClass import *







class remoteWeapon():
    def __init__(self,name,gun_type,arms_actor,char,position,MainBoneName):
        self.char=char
        self.arms_actor=arms_actor
        self.TorsoEntity=self.char.TorsoEntity
        self.position=position

        self.ArmsEntity=None
        self.armsAnim=None

        self.name = name
        self.gun_type = gun_type   

        self.MainBoneName=MainBoneName
        
        self.inAim=False



        self.RifleShoot=Audio('RifleShoot.wav',loop=False,autoplay=False)
        self.HandgunShoot=Audio('HandgunShoot.wav',loop=False,autoplay=False)
        self.SniperShoot=Audio('SniperShoot.wav',loop=False,autoplay=False)
        self.CShoot=Audio('CShoot.wav',loop=False,autoplay=False)

        self.Anims={
        'IDLE':None,
        'SHOOT':None,
        'RELOAD':None,
        'APPEARENCE':None,
        'AIM':None,
        'AIMIDLE':None

            }
        
    def equip(self,Ammo):#Создаем только визуальные части

        

        self.ArmsEntity=Entity(position = ((0,5.6,0) if self.char.IsCrouch==False else (0,3.9,0)) +self.position,parent=self.TorsoEntity)

        self.ArmsEntity.setBin('fixed', 2)  


        self.armsAnim=Actor(self.arms_actor)
        self.armsAnim.reparent_to(self.ArmsEntity)


        self.armsAnim.play(self.Anims['APPEARENCE'])



        self.Effect=Entity(model='quad',
                    texture='ShootEffect.png',
                    # texture='FireEffect.png',
                    scale=(1.0,1.0),
                    parent=None,
                    billboard=True,
                    unlit=True,  
                    enabled=False,
                    always_on_top=False,
                    )
        



        self.armsAnim.node().setBounds(OmniBoundingVolume())
        self.armsAnim.node().setFinal(True)
        for child in self.armsAnim.findAllMatches("**"):
            child.node().setBounds(OmniBoundingVolume())
            child.node().setFinal(True)

        if self.MainBoneName:
            self.MainBone=self.armsAnim.expose_joint(None, 'modelRoot',self.MainBoneName)
            if self.MainBone:
                self.MainBonePos=self.MainBone.getNetTransform().get_pos()
                self.Effect.parent=self.MainBone
                self.Effect.setBin('fixed', 1) 
                # self.Effect.setDepthTest(False)
                self.Effect.setDepthWrite(False)
        

                self.Effect.enabled=False


        




            
        # self.BulletLight=PointLight(
        #     parent=self.MainBone, # <-- главное: привязка к игроку
        #     # position=self.MainBonePos, 
        #     # color=color.orange,
        #     color=color.black,
        #     intensity=0, # яркость
        #     radius=-10, # дальность действия

        #     shadows=False 
        #     )

        # self.BulletLight._light.set_attenuation((0, 0, 1.10))
        # # self.BulletLight.enabled=False


    def delete(self):# Удаляем только визуальные части
        
        # if self.BulletLight:
        #     for child in self.BulletLight.getChildren():
        #         if isinstance(child.node(), PandaPointLight):
        #             child.get_top().clearLight(child)   # снять регистрацию с render
        #             child.removeNode()                  # убрать узел света
        #     destroy(self.BulletLight)
        #     self.BulletLight = None

        if self.Effect:
            destroy(self.Effect)

        if self.ArmsEntity:
            destroy(self.ArmsEntity) 
            self.ArmsEntity=None

        if self.armsAnim:
            self.armsAnim.cleanup()
            self.armsAnim=None


    def remoteReload(self):
        self.armsAnim.play(self.Anims['RELOAD'])
        pass

    def remoteShoot(self):
        self.armsAnim.play(self.Anims['SHOOT'])

        if self.char.SDistance<=9:

            if self.gun_type=='sniper' or self.gun_type== 'shotgun':
                self.SniperShoot.volume= 1.0-(self.char.SDistance/10)
                self.SniperShoot.play()

            elif self.gun_type=='rifle':
                self.RifleShoot.volume= 1.0-(self.char.SDistance/10)
                self.RifleShoot.play()

            elif self.gun_type=='gun':
                self.HandgunShoot.volume= 1.0-(self.char.SDistance/10)
                self.HandgunShoot.play()
 

        Sequence(
            # Func(setattr,self.BulletLight,"color",color.orange),
            Func(setattr,self.Effect,"enabled",True),
            Wait(0.1),
            Func(setattr,self.Effect,"enabled",False),
            # Func(setattr,self.BulletLight,"color",color.black),
            ).start()
        pass

    def update(self):

        curentrAnim=self.armsAnim.getCurrentAnim()

        if self.armsAnim:
            if not curentrAnim:
                self.armsAnim.loop(self.Anims['IDLE'])
        pass

     

class weapon():

    effectList=[]
    for i in range(2,16):
        effectList.append(f"FireEffects/00{str(i) if i>=10 else '0'+str(i)}.png")

    

    def __init__(self,name,gun_type,damage,MaxAmmo,distanse,arms_actor,char,position,MainBoneName,shootCD,reloadCD,world,sound=None,spread=1,shootAnimSpeed=1):

        self.char=char
        self.arms_actor=arms_actor
        self.TorsoEntity=self.char.TorsoEntity
        self.position=position

        self.ArmsEntity=None
        self.armsAnim=None

        
        self.name = name
        self.gun_type = gun_type   
        self.damage = damage
        self.MaxAmmo = MaxAmmo

        self.shootCD=shootCD
        self.reloadCD=reloadCD

        self.shootAnimSpeed=shootAnimSpeed

        self.MainBoneName=MainBoneName
        self.world=world

        self.spread=spread

        self.CurrentAmmo=self.MaxAmmo
        self.distanse=distanse

        self.CD=False



        self.RifleShoot=Audio('RifleShoot.wav',loop=False,autoplay=False)
        self.HandgunShoot=Audio('HandgunShoot.wav',loop=False,autoplay=False)
        self.SniperShoot=Audio('SniperShoot.wav',loop=False,autoplay=False)
        self.CShoot=Audio('CShoot.wav',loop=False,autoplay=False)

        


        



        self.Scope=Entity(
            model='quad',
            texture='Aim.png',
            parent=camera.ui,
            scale=(2, 1),          
            position=(0, 0),
            visible=False)


        # self.Dul=Entity(parent=char.TorsoEntity,
        # model = 'cube',
        # scale=(1,1,1),
        # position=(0,5.8,0),
        # visible=False
        # )
        self.inAim=False



        self.Anims={
                'IDLE':None,
                'SHOOT':None,
                'RELOAD':None,
                'APPEARENCE':None,
                'AIM':None,
                'AIMIDLE':None

            }



    def equip(self,Ammo):#Создаем только визуальные части

        

        self.ArmsEntity=Entity(position = ((0,5.6,0) if self.char.IsCrouch==False else (0,3.9,0)) +self.position,parent=self.TorsoEntity)

        self.ArmsEntity.setBin('fixed', 2)   # рисовать после всего (bin 'fixed', порядок 1000)
        # self.ArmsEntity.setDepthTest(False)     # не проверять глубину — не перекрывается стенами
        # self.ArmsEntity.setDepthWrite(False)    # не записывать глубину — не перекрывает сам свои части неправильно

        self.armsAnim=Actor(self.arms_actor)
        self.armsAnim.reparent_to(self.ArmsEntity)
        Ammo.text=self.CurrentAmmo


        self.armsAnim.play(self.Anims['APPEARENCE'])

       


        self.Effect=Entity(model='quad',
                    texture=random.choice(self.effectList),
                    # texture='FireEffect.png',
                    # color=(2.2, 1.45, 0.55, 1),
                    color=(2.5, 1.9, 0.9, 1),
                    scale=(1.0,1.0),
                    parent=None,
                    billboard=True,
                    unlit=True,  
                    enabled=False,
                    always_on_top=False,
                    )
        
        self.Effect.blend = 'add'


        self.armsAnim.node().setBounds(OmniBoundingVolume())
        self.armsAnim.node().setFinal(True)
        for child in self.armsAnim.findAllMatches("**"):
            child.node().setBounds(OmniBoundingVolume())
            child.node().setFinal(True)

        if self.MainBoneName:
            self.MainBone=self.armsAnim.expose_joint(None, 'modelRoot',self.MainBoneName)
            if self.MainBone:
                self.MainBonePos=self.MainBone.getNetTransform().get_pos()
                self.Effect.parent=self.MainBone
                self.Effect.setBin('fixed', 1) 
                # self.Effect.setDepthTest(False)
                self.Effect.setDepthWrite(False)
        

                self.Effect.enabled=False


        




            
        self.BulletLight=PointLight(
            parent=self.MainBone, # <-- главное: привязка к игроку
            # position=self.MainBonePos, 
            # color=color.orange,
            color=color.black,
            intensity=0, # яркость
            radius=-30, # дальность действия

            shadows=False 
            )

        self.BulletLight._light.set_attenuation((0, 0, 1.10))
        # self.BulletLight.enabled=False


    def delete(self):# Удаляем только визуальные части
        
        if self.BulletLight:
            for child in self.BulletLight.getChildren():
                if isinstance(child.node(), PandaPointLight):
                    child.get_top().clearLight(child)   # снять регистрацию с render
                    child.removeNode()                  # убрать узел света
            destroy(self.BulletLight)
            self.BulletLight = None

        if self.Effect:
            destroy(self.Effect)

        if self.ArmsEntity:
            destroy(self.ArmsEntity) 
            self.ArmsEntity=None

        if self.armsAnim:
            self.armsAnim.cleanup()
            self.armsAnim=None
     

    def setCD(self,value):
        
        self.CD=value

    def DrawTrace(self,start_pos,end_pos):

        line=LineSegs()

        line.setThickness(2.0)
        line.setColor(1.0,0.85,0.2,1.0)
        line.moveTo(start_pos)
        line.drawTo(end_pos)

        self.TraceNode = scene.attach_new_node(line.create())
        self.TraceNode.set_light_off()  
        self.TraceNode.set_shader_off()
        invoke(self.TraceNode.remove_node,delay=0.05)
  
    def DirectShot(self,camera):

        
        
        
        direction = camera.forward
        # b=raycast(
        b=my_shoot_raycast(
        world=self.world,
        
        origin=camera.world_position,
        direction=direction+(random.randint(-10,10)*self.spread/500,random.randint(-10,10)*self.spread/500,random.randint(-10,10)*self.spread/500),
        distance=self.distanse,
        # debug=True
        )
        self.MainBonePos=self.MainBone.getNetTransform().get_pos()
        self.DrawTrace(self.MainBonePos,b.world_point if b else direction*100+self.MainBonePos)
        if b:
            
            return b
        
        
        
    
    def InnacurateShot(self,camera):
        direction = camera.forward
        # b=raycast(
        b=my_shoot_raycast(
        world=self.world,
        origin=camera.world_position,
        direction=direction,
        distance=self.distanse,
        # debug=True
        )
        self.MainBonePos=self.MainBone.getNetTransform().get_pos()
        self.DrawTrace(self.MainBonePos,b.world_point if b else direction*100+self.MainBonePos)
        if b:
            return b
        
        


    def EffectAndLight(self):
        self.Effect.rotation_z = random.randint(0, 360)
        self.Effect.scale = random.uniform(0.7, 1.15)
        self.Effect.texture=random.choice(self.effectList)
        
        Sequence(
        Func(setattr,self.BulletLight,"color",color.orange),
        Func(setattr,self.Effect,"enabled",True),
        Wait(0.05),
        Func(setattr,self.Effect,"enabled",False),
        Func(setattr,self.BulletLight,"color",color.black),
        ).start()
    
    
    def GunShoot(self,Ammo,camera,player):# для 1 выстрела вставлять в инпут, а для очереди в апдейт





        if self.CD==True:
            return
        Sequence(
        Func(self.setCD, True),
        Wait(self.shootCD),
        Func(self.setCD, False),
        ).start()

        if  self.CurrentAmmo>0:

            
            # mouse.y+=0.02 # if self.inAim==True else 0.02
            # mouse.x+=random.uniform(-0.01,0.01)


            self.EffectAndLight()
            # Sequence(
            # Func(setattr,self.BulletLight,"color",color.orange),
            # Func(setattr,self.Effect,"enabled",True),
            # Wait(0.1),
            # Func(setattr,self.Effect,"enabled",False),
            # Func(setattr,self.BulletLight,"color",color.black),
            # ).start()

            # pyautogui.moveRel(0,-10)
            self.armsAnim.setPlayRate(self.shootAnimSpeed,self.Anims['SHOOT'])
            self.armsAnim.play(self.Anims['SHOOT'])
            camera.shake(duration=0.1, magnitude=0.4)
            self.CurrentAmmo-=1
            Ammo.text=self.CurrentAmmo



            if self.gun_type=='sniper':
                if self.inAim==True:
                    inAim=self.inAim
                    self.aim(player,inAim,camera)
                self.SniperShoot.play()
            elif self.gun_type=='rifle':
                self.RifleShoot.play()
                pass
            elif self.gun_type=='gun':
                self.HandgunShoot.play()
                pass

            if self.char.IsCrouch==False:


                return self.DirectShot(camera)
            
            else:

                return self.InnacurateShot(camera)
            

        else:
                 
            self.CShoot.play()


            

    def shotGunShootInput(self,Ammo,camera):
      
        if  self.CurrentAmmo>0:
            self.EffectAndLight()
            
            # Sequence(
            # Func(setattr,self.BulletLight,"color",color.orange),
            # Func(setattr,self.Effect,"enabled",True),
            # Wait(0.1),
            # Func(setattr,self.Effect,"enabled",False),
            # Func(setattr,self.BulletLight,"color",color.black),
            # ).start()
                                    
            self.armsAnim.play(self.Anims['SHOOT'])
            camera.shake(duration=0.2, magnitude=0.3)
            self.CurrentAmmo-=1
            Ammo.text=self.CurrentAmmo
            self.SniperShoot.play()
            return True
        else:
            return False

            
  


    def shotGunShootUpdate(self,Ammo,camera):
            self.MainBonePos=self.MainBone.getNetTransform().get_pos()
                    
            direction = camera.forward

            b=my_shoot_raycast(
            # b=raycast(
            world=self.world,
            origin=camera.world_position,
            direction=direction+(random.uniform(-0.05,0.05),random.uniform(-0.05,0.05),random.uniform(-0.05,0.05)),
            distance=self.distanse,

            # debug=True
            )
            self.DrawTrace(self.MainBonePos,b.world_point if b else direction*100+self.MainBonePos)
            if b:
                return b




            




 




    def reload(self,Ammo):

        if self.gun_type=='knife':
            return

        if self.inAim==True:
            return

        if self.CD==True:
            return
        Sequence(
        Func(self.setCD, True),
        Wait(self.reloadCD),
        Func(self.setCD, False),
        ).start()

        self.armsAnim.play(self.Anims['RELOAD'])

        Sequence(
        Func(lambda: globals().__setitem__("inStun", True)),
        Func(lambda: setattr(Ammo, 'text', 'Reload...')),
        
        Wait(self.reloadCD),

        Func(lambda: setattr(self, 'CurrentAmmo', self.MaxAmmo)),
        Func(lambda: setattr(Ammo, 'text', str(self.MaxAmmo))),
        Func(lambda: globals().__setitem__("inStun", False))
        ).start()
        pass






    def aim(self,player,inAim,camera):

        if self.gun_type=='knife':
            return


        if self.CD==True:
            return

        if self.gun_type =="sniper":
            if not inAim:
                self.inAim=True
                self.Scope.visible=True
                player.mouse_sensitivity = Vec2(10, 10)  
                camera.fov=20
                player.sensitivity = 10
                AimEvent.Fire(True)

            else:
                self.inAim=False
                self.Scope.visible=False
                camera.fov=120
                player.mouse_sensitivity = Vec2(40, 40)  
                AimEvent.Fire(False)

            pass
        else:
            if not inAim:
                camera.fov=40
                self.inAim=True
                player.mouse_sensitivity = Vec2(20, 20) 
                AimEvent.Fire(True)
            else:
                camera.fov=120
                self.inAim=False
                player.mouse_sensitivity = Vec2(40, 40)  
                AimEvent.Fire(False)
                pass

    def renew(self,ammo,player,camera):
        # ammo.text=str(self.MaxAmmo)
        self.CurrentAmmo=self.MaxAmmo
        self.aim(player,True,camera)

    def update(self):

        curentrAnim=self.armsAnim.getCurrentAnim()

        if self.armsAnim:
            if not curentrAnim:
                self.armsAnim.loop(self.Anims['IDLE'])
        pass



        
# class knifes(weapon):
#     def __init__(self):
#         super().__init__(name,gun_type,damage,distanse,arms_actor,char,position)
        

        

