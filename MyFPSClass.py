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

        camera.parent = self.camera_pivot
        camera.position = (0,0,0)
        camera.rotation = (0,0,0)
        camera.fov = 90
        mouse.locked = True
        
        self.mouse_sensitivity = Vec2(40, 40)

        self.gravity = 1.5
        self.grounded = False
        self.jump_height = 3
        self.jump_up_duration = .9
        self.fall_after = .35 # will interrupt jump up
        self.jumping = False
        self.air_time = 0
        self.jump_up=False
        self.map=map

        self.inAim=False
        self.Crouch=False


        self.velocity=Vec3(0,0,0)
        
        self.accel=0

        # _=Entity()
        # mouse.traverse_target=_
        mouse.raycast=False


        self.FallSound=Audio('Fall.wav',loop=False,autoplay=False)

        AimEvent.Connect(self.aim_t)
        
        CrouchEvent.Connect(self.is_cr)

        self.camera=camera

        


        




        for key, value in kwargs.items():
            setattr(self, key ,value)




    def update(self):

        
        self.rotation_y += mouse.velocity[0] * self.mouse_sensitivity[1]

        self.camera_pivot.rotation_x -= mouse.velocity[1] * self.mouse_sensitivity[0]
        self.camera_pivot.rotation_x= clamp(self.camera_pivot.rotation_x, -90, 90)







   








    def update(self):

        
        

        
        self.rotation_y += mouse.velocity[0] * self.mouse_sensitivity[1]

        self.camera_pivot.rotation_x -= mouse.velocity[1] * self.mouse_sensitivity[0]
        self.camera_pivot.rotation_x= clamp(self.camera_pivot.rotation_x, -90, 90)

        self.direction = Vec3(
            self.forward * (held_keys['w'] - held_keys['s'])
            + self.right * (held_keys['d'] - held_keys['a'])
            ).normalized()

        f=(held_keys['w'] - held_keys['s'])
        s=(held_keys['d'] - held_keys['a'])
        
        
        wishdir=camera.forward*f+camera.right*s
        wishdir.y=0
        if wishdir.length()>0:
            wishdir=wishdir.normalized()

        
        
        if self.direction.length()>0:

            wallr_dir=(Vec3(self.direction.x, 0, self.direction.z))
            wallr_pos=(self.world_position + wallr_dir * .5)

            wall_ray = my_raycast(
            # wall_ray=raycast( # 6.7%
                world= self.map,
                origin=wallr_pos+Vec3(0,.5,0), 
                direction=Vec3(0,1,0), 
                # ignore=(self,), 
                distance=self.height - .1, 
                # traverse_target=self.map,
                # debug=False,
                # debug=True,

                )


            feet_ray = my_raycast(

                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                    direction=self.direction, 

                    distance=.5, 

                    )
            
            left_ray=my_raycast(

                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                    direction=Vec3(self.direction.z,0,-self.direction.x), 

                    distance=.5, 

                    )
            right_ray=my_raycast(

                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                    direction=Vec3(-self.direction.z,0,self.direction.x), 

                    distance=.5, 

                    )


                
            # )

            # if wall_ray.hit and wall_ray.world_normal.y<-0.5:
            #     return

            if not feet_ray.hit  and not wall_ray.hit:
                move_amount = self.direction * time.dt * self.speed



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

                self.position += move_amount



        # if not self.grounded:
        #     top_ray=my_raycast(


        #     )
                



        if self.gravity:

            ray =my_raycast( 

                world= self.map,
                origin=self.world_position+(0,self.height,0),
                direction=self.down,

                distance=self.height+1,
                
                # debug=True,
                )

            # if ray.hit:

            #     if ray.world_normal.y >.9:
            #         pass # Столкновение с полом



                
            #     elif ray.world_normal.y<-.5:

            #         self.y-=0.1
            #         self.y_animator.pause()
            #         self.jumping = False



            #         pass # Столкновение с потолком
                
            #     else:
            #         pass

            
            # ray = boxcast(self.world_position+(0,2,0), self.down, ignore=(self,))

            if ray.distance <= self.height+.1:
                if not self.grounded:
                    if self.air_time > 0.05: 
                                self.FallSound.play()     
                    self.land()
                self.grounded = True
                # make sure it's not a wall and that the point is not too far up
                if ray.world_normal.y > .7 and ray.world_point.y - self.world_y < .5: # walk up slope
                    self.y = ray.world_point[1]
                return
            else:
                self.grounded = False

            # if not on ground and not on way up in jump, fall
            self.y -= min(self.air_time, ray.distance-.05) * time.dt * 100
            self.air_time += time.dt * .25 * self.gravity


    def input(self, key):
        if key == 'space':
            self.jump()
            self.jump_up=True


    def jump(self):



        if not self.grounded:
            return

        self.grounded = False
        self.animate_y(self.y+self.jump_height, self.jump_up_duration, resolution=int(1//time.dt), curve=curve.out_expo)
        invoke(self.start_fall, delay=self.fall_after)


    def start_fall(self):
        self.y_animator.pause()
        self.jumping = False
        

    def land(self):
        # print('land')
        self.air_time = 0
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
            self.speed=1
            # player.speed-=8
            return
        if self.Crouch==True:
            self.speed=5
            # player.speed-=3
            return
        if self.inAim==True:
            self.speed=3
            # player.speed-=5
            return
        self.speed=13
