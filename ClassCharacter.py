from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

from direct.actor.Actor import Actor
from EventClass import *
# app = Ursina()
# Sky()
# window.borderless = False

from MyRaycast import *

Char_Model=Actor('TORSO3.2.glb')

class Character(Entity):
    def __init__(self):
        super().__init__()
        n=0.5
  
        self.TorsoEntity=Entity(position=(0,0,0),scale=(n,n,n))
        self.dirVektor=(0,0,0)


        self.hp=100



        # self.torsoAnim=Actor('TORSO3.0.glb')
        self.torsoAnim=Actor()
        self.torsoAnim.copy_actor(Char_Model)
        self.TorsoAnims={
            'IDLE':'TORSOIDLE',
            'FORWARD':"TORSOFORWARD",
            'LEFT':'TORSOLEFT',
            'JUMP':"TORSOJUMP",
        }
        self.CrouchTorsoAnims={
            'IDLE':'TORSOCROUCHIDLE',
            'FORWARD':'TORSOCROUCHFORWARD',
            'LEFT':'TORSOCROUCHLEFT',
            'JUMP':"TORSOJUMP",    
        }
        self.CurrentAnimsPack=self.TorsoAnims



        self.StepSound=Audio('Steps2.wav',loop=True,autoplay=False)
        self.StepSound.volume=0.5
        # self.StepSound.volume=0.0
        self.isAud=False






        self.IsCrouch=False
        

        self.torsoAnim.reparent_to(self.TorsoEntity)
        self.head=Entity(model='Head.glb',parent=self.TorsoEntity,position=(0.1,6.0,0),scale=(1,1,1),origin=(0,0,0))


        self.ox=self.TorsoEntity.world_position.x
        self.oz=self.TorsoEntity.world_position.x


        self.Hitbox=None
        self.Alive=True


        self.slots={}
        self.CurrentSlot=None
        self.CurrentSlotNumber=None
        if self.CurrentSlot:
            self.CurrentSlot.parent=self.TorsoEntity


        self.target=(0,0,0)
        self.IsMoving=False

    def CrouchSwitch(self,action):
   
        if action=='crouch':
            # CrouchEvent.Fire(True)

            self.IsCrouch=True
            if self.CurrentAnimsPack!=self.CrouchTorsoAnims:
                self.CurrentAnimsPack=self.CrouchTorsoAnims
                
                self.torsoAnim.stop()

                if self.CurrentSlot.ArmsEntity:
                    self.CurrentSlot.ArmsEntity.position=(0,3.9,0)

                self.CrouchOn()
            
        else:
            # CrouchEvent.Fire(False)

            if self.CurrentAnimsPack!=self.TorsoAnims:
                self.IsCrouch=False
                self.CurrentAnimsPack=self.TorsoAnims
                self.torsoAnim.stop()
                
                if self.CurrentSlot.ArmsEntity:
                    self.CurrentSlot.ArmsEntity.position=(0,5.6,0)

                self.CrouchOf()

    def CrouchOn(self):
        pass
    def CrouchOf(self):
        pass


      



    def movementUpdate(self,viewVektor,*player):

        # if player:
        #     if player[0].grounded!=True:
        #         self.StepSound.stop()
        #         self.isAud=False
        #     pass


        currentAnim = self.torsoAnim.getCurrentAnim()

        
        x=self.TorsoEntity.world_position.x
        z= self.TorsoEntity.world_position.z

        dx=x-self.ox
        dz = z-  self.oz
        if abs(dx)+abs(dz)<0.01:
            self.IsMoving=False


            self.ox,self.oz=x,z
            if currentAnim!=self.CurrentAnimsPack["IDLE"]:
                self.torsoAnim.loop(self.CurrentAnimsPack["IDLE"])
            return
        self.IsMoving=True



        f = Vec3(viewVektor).normalized()

        r = Vec3(f.z, 0, -f.x)   
        
        side=(dx)*r.x+(dz)*r.z
        fwd=(dz)*f.z+(dx)*f.x

        if abs(side)<abs(fwd)+.05 : 
            name,rate="FORWARD",(5.0 if fwd>0 else -5.0)
        else:
            name,rate="LEFT",(-5.0 if side>0 else 5.0)
        self.targetAnim=self.CurrentAnimsPack[name]
        if currentAnim!=self.targetAnim:
            self.torsoAnim.setPlayRate(rate,self.targetAnim)
            self.torsoAnim.loop(self.targetAnim)
        elif self.torsoAnim.getPlayRate(self.targetAnim)!=rate:
            self.torsoAnim.setPlayRate(rate,self.targetAnim)





    
        self.ox=x
        self.oz=z








class LocalCharacter(Character):
    def __init__(self,player):
        super().__init__()
        self.player=player
        self.TorsoEntity.parent=player
        pass
    
    def update(self):
        if self.IsMoving and not self.IsCrouch and self.player.grounded==True:
            if not self.isAud:
                self.StepSound.play()
                self.isAud=True
        else:
            self.StepSound.stop()
            self.isAud=False
        self.movementUpdate(self.player.forward)

    

        self.last_pos=self.TorsoEntity.world_position










def setHitbox(pid,TorsoEntity):
    hitbox=Entity(
    
    name='hitbox',
    Pid=pid,
    model='cube',
    scale =(1.7,6,1.7),
    position=(0, 3, 0),
    # origin=(0,-1.5,0),
    parent =TorsoEntity,
    collider='box',
    color=color.red,
    visible=False
    )
    return hitbox

def setHeadHitbox(pid,Head):
    hitbox=Entity(
    
    name='head_hitbox',
    Pid=pid,
    model='cube',
    scale =(1.6,1.6,1.6),
    position=(0, 0.75, 0),
    # origin=(0,-1.5,0),
    parent =Head,
    collider='box',
    color=color.green,
    visible=False
    )
    return hitbox

class RemoteCharacter(Character):


    def __init__(self,pid=None):
        super().__init__()
        pass

        self.StepSound.volume=1.0

        self.IsHeard=False
        self.SDistance=0
        self.IsGrounded=True

        self.FallSound=Audio('Fall.wav',loop=False,autoplay=False)

  
        self.Hitbox=setHitbox(pid,self.TorsoEntity)
        self.head.visible=True
        self.HeadHitbox=setHeadHitbox(pid,self.head)
        



    def CrouchOf(self):
        self.head.position=(0,5.9,0)

        self.Hitbox.position_y=3

        pass
    def CrouchOn(self):
        self.head.position=(0,4.1,.1)   
        

        self.Hitbox.position_y=0
        pass
    def PlayFallSound(self):
        if self.SDistance<=9:
            self.FallSound.volume=1.0-(self.SDistance/10)
            self.FallSound.play()

    def update(self):



        if self.IsMoving and not self.IsCrouch and self.IsGrounded and self.SDistance<=9:
            self.StepSound.volume=1.0-(self.SDistance/10)
            if not self.isAud:


                self.StepSound.play()
                self.isAud=True

        else:
            self.StepSound.stop()
            self.isAud=False

        to_target_position=Vec3(self.target)-self.TorsoEntity.position
        if to_target_position.length()>0.1:
            self.TorsoEntity.position+=to_target_position*min(1,time.dt*10)
        self.movementUpdate(self.dirVektor)



            
                























