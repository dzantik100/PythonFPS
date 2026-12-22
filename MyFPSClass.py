import inspect
from ursina import *
from MyRaycast import my_raycast,init_bullet_map
from EventClass import *


class FirstPersonController(Entity):
    def __init__(self, map,**kwargs):
        self.cursor = Entity(parent=camera.ui, model='quad', color=color.pink, scale=.008, rotation_z=45)
        super().__init__()
        # self.speed = 13
        self.height = 3
        self.camera_pivot = Entity(parent=self, y=self.height)

        self.speed = 33
        self.max_speed=30

        self.wishspeed=12

        camera.parent = self.camera_pivot
        camera.position = (0,0,0)
        camera.rotation = (0,0,0)
        camera.fov = 90
        mouse.locked = True
        
        self.mouse_sensitivity = Vec2(40, 40)
        self.gravity = 32
        # self.gravity = 1.5
        self.grounded = False
        self.jump_height = 3
        self.jump_up_duration = .9
        self.fall_after = .35 # will interrupt jump up
        self.jumping = False
        self.air_time = 0
        self.jump_up=False
        self.map=map

        self.jump_force=13

        self.inAim=False
        self.Crouch=False

        self.add_speed=0


        self.friction=6
        self.accel=8


        self.velocity=Vec3(0,0,0)

        self.old_pos=(0,0,0)
        
        


        mouse.raycast=False


        self.FallSound=Audio('Fall.wav',loop=False,autoplay=False)

        AimEvent.Connect(self.aim_t)
        
        CrouchEvent.Connect(self.is_cr)

        self.camera=camera

        for key, value in kwargs.items():
            setattr(self, key ,value)










    def update(self):

        if time.dt<=0:
            return

        
        

        
        self.rotation_y += mouse.velocity[0] * self.mouse_sensitivity[1]

        self.camera_pivot.rotation_x -= mouse.velocity[1] * self.mouse_sensitivity[0]
        self.camera_pivot.rotation_x= clamp(self.camera_pivot.rotation_x, -90, 90)



        f=(held_keys['w'] - held_keys['s'])
        s=(held_keys['d'] - held_keys['a'])


        
        
        wishdir=self.forward*f+self.right*s
        wishdir.y=0 
        if wishdir.length()>0:
            wishdir=wishdir.normalized()

        if self.grounded and held_keys['space']:
            self.jump()
            self.jump_up=True


        if self.grounded:
            speed_dir=Vec3(self.velocity.x,0,self.velocity.z).length() 
            if speed_dir>0.01:
                drop=speed_dir*self.friction*time.dt
                new_speed=max(0.0,speed_dir-drop)
                self.velocity.x*=(new_speed/speed_dir)
                self.velocity.z*=(new_speed/speed_dir)
            else:
                self.velocity.x=0
                self.velocity.z=0
            wishspeed=self.wishspeed
            accel =self.accel
        else:
            wishspeed=4.5
            accel=100



        current_dir=Vec3(self.velocity.x,0,self.velocity.z)
        current_dir.y=0


        
        # if current_dir.length()>0:
        #     current_dir=current_dir.normalized()

        current_speed=current_dir.dot(wishdir)

        self.add_speed=wishspeed-current_speed

        if self.add_speed>0:
            

            accel_speed=accel*wishspeed*time.dt
            if accel_speed>self.add_speed:
                accel_speed=self.add_speed
            self.velocity.x+=wishdir.x*accel_speed
            self.velocity.z+=wishdir.z*accel_speed



        self.old_pos=self.position



        move_amount=Vec3(self.velocity.x,0,self.velocity.z)*time.dt
        
        
        if move_amount.length()>0.001:
            move_dir=move_amount.normalized()

            wallr_dir=move_dir
            wallr_pos=(self.world_position + wallr_dir * .5)

            wall_ray = my_raycast(

                world= self.map,
                origin=wallr_pos+Vec3(0,.5,0), 
                direction=Vec3(0,1,0), 
                distance=self.height - .1, 
                )


            feet_ray = my_raycast(

                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                    direction=move_dir, 

                    distance=.5, 

                    )
            
            left_ray=my_raycast(

                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                    direction=Vec3(move_dir.z,0,-move_dir.x), 

                    distance=.5, 

                    )
            right_ray=my_raycast(

                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                    direction=Vec3(-move_dir.z,0,move_dir.x), 

                    distance=.5, 

                    )

            
            if not feet_ray.hit  and not wall_ray.hit:


                if left_ray.hit:
                    n = left_ray.world_normal
                    dot = move_amount.dot(n)
                    if dot < 0:                         
                        move_amount -= n * dot     
                if right_ray.hit:
                    n = right_ray.world_normal
                    dot = move_amount.dot(n)
                    if dot < 0:
                        move_amount -= n * dot
            else:
                move_amount=Vec3(0,0,0)
                self.velocity.x=0
                self.velocity.z=0


        self.position += move_amount


                



        if self.gravity:
            if not self.grounded:

                self.velocity.y -=self.gravity*time.dt
                top_ray=my_raycast(
                    world= self.map,
                    origin=self.world_position+(0,self.height-1,0),
                    direction=self.up,
                    distance=1.1,
                )
                if top_ray.hit:
                    self.velocity.y=0
                    self.y-=0.1


            self.y+=self.velocity.y*time.dt

            ray =my_raycast( 
                world= self.map,
                origin=self.world_position+(0,self.height,0),
                direction=self.down,
                distance=self.height+1,

                )



            if ray.distance <= self.height+.1 and self.velocity.y<=0:
                if not self.grounded:
                    if self.velocity.y<-10:
                    # if self.air_time > 0.09: 
                        self.FallSound.play()  
                        FallEvent.Fire()   

                    self.land()

                self.grounded = True
                self.velocity.y=0

                # make sure it's not a wall and that the point is not too far up
                if ray.world_normal.y > .7 and ray.world_point.y - self.world_y < .5: # walk up slope
                    self.y = ray.world_point[1]
                return
            else:
                self.grounded = False

            # if not on ground and not on way up in jump, fall
            # self.y -= min(self.air_time, ray.distance-.05) * time.dt * 100
            # self.air_time += time.dt * .25 * self.gravity


    # def input(self, key):
    #     if key == 'space':
    #         self.jump()
    #         self.jump_up=True


    def jump(self):
        if not self.grounded:
            return
        self.grounded = False
        self.velocity.y = self.jump_force
        # self.animate_y(self.y+self.jump_height, self.jump_up_duration, resolution=int(1//time.dt), curve=curve.out_expo)
        # invoke(self.start_fall, delay=self.fall_after)




    def start_fall(self):
        self.y_animator.pause()
        self.jumping = False
        

    def land(self):
        # print('land')
        # self.air_time = 0
        self.grounded = True


    def on_enable(self):
        mouse.locked = True
        self.cursor.enabled = True


    def on_disable(self):
        mouse.locked = False
        self.cursor.enabled = False


    def is_cr(self,a):
        self.Crouch=a
        self.speedChange()

    def aim_t(self,b):
        self.inAim=b
        self.speedChange()
        
    
    
    def speedChange(self):
        # print('InAim:',self.inAim,'      ','Crouch:',self.Crouch)

        if self.Crouch==True and self.inAim==True:
            self.wishspeed=1
            # player.speed-=8
            return
        if self.Crouch==True:
            self.wishspeed=5
            # player.speed-=3
            return
        if self.inAim==True:
            self.wishspeed=3
            # player.speed-=5
            return
        self.wishspeed=12
