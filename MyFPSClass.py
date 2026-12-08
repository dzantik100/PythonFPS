<<<<<<< HEAD

from ursina.prefabs.first_person_controller import FirstPersonController
import inspect
from ursina import *
from MyRaycast import my_raycast,init_bullet_map



class FirstPersonController(Entity):
    def __init__(self, map,**kwargs):
        self.cursor = Entity(parent=camera.ui, model='quad', color=color.pink, scale=.008, rotation_z=45)
        super().__init__()
        self.speed = 5
        self.height = 3
        self.camera_pivot = Entity(parent=self, y=self.height)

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

        # _=Entity()
        # mouse.traverse_target=_
        mouse.raycast=False

        self.FallSound=Audio('Fall.wav',loop=False,autoplay=False)



           








        for key, value in kwargs.items():
            setattr(self, key ,value)

        # make sure we don't fall through the ground if we start inside it
        # if self.gravity:
        #     ray = raycast(self.world_position+(0,self.height,0), self.down, ignore=(self,))
        #     if ray.hit:
        #         self.y = ray.world_point.y

    def update(self):
        self.rotation_y += mouse.velocity[0] * self.mouse_sensitivity[1]

        self.camera_pivot.rotation_x -= mouse.velocity[1] * self.mouse_sensitivity[0]
        self.camera_pivot.rotation_x= clamp(self.camera_pivot.rotation_x, -90, 90)

        self.direction = Vec3(
            self.forward * (held_keys['w'] - held_keys['s'])
            + self.right * (held_keys['d'] - held_keys['a'])
            ).normalized()
        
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
            # feet_ray=raycast( # 8.0%
                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                            direction=self.direction, 
                            # ignore=(self,), 
                            # traverse_target=self.map,
                            distance=.5, 
                            # debug=False,
                            #    debug=True,
                            )
            
            left_ray=my_raycast(
            # left_ray=raycast(    # 8.9%
                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                    direction=Vec3(self.direction.z,0,-self.direction.x), 
                    # ignore=(self,), 
                    # traverse_target=self.map,
                    distance=.5, 
                    # debug=True,
                    )
            right_ray=my_raycast(
            # right_ray=raycast(  # 8.6%
                world= self.map,
                origin=self.position+Vec3(0,0.5,0), 
                    direction=Vec3(-self.direction.z,0,self.direction.x), 
                    # ignore=(self,), 
                    # traverse_target=self.map,
                    distance=.5, 
                    # debug=True,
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
            # gravity
            ray =my_raycast( 
            # ray =raycast( # 10.1%,
                world= self.map,
                origin=self.world_position+(0,self.height,0),
                direction=self.down,
                # ignore=(self,),
                # traverse_target=self.map,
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
=======

from ursina.prefabs.first_person_controller import FirstPersonController
import inspect
from ursina import *
# from ursina.raycast import my_raycast



class FirstPersonController(Entity):
    def __init__(self, **kwargs):
        self.cursor = Entity(parent=camera.ui, model='quad', color=color.pink, scale=.008, rotation_z=45)
        super().__init__()
        self.speed = 5
        self.height = 3
        self.camera_pivot = Entity(parent=self, y=self.height)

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


        self.FallSound=Audio('Fall.wav',loop=False,autoplay=False)









        for key, value in kwargs.items():
            setattr(self, key ,value)

        # make sure we don't fall through the ground if we start inside it
        # if self.gravity:
        #     ray = raycast(self.world_position+(0,self.height,0), self.down, ignore=(self,))
        #     if ray.hit:
        #         self.y = ray.world_point.y

    def update(self):
        self.rotation_y += mouse.velocity[0] * self.mouse_sensitivity[1]

        self.camera_pivot.rotation_x -= mouse.velocity[1] * self.mouse_sensitivity[0]
        self.camera_pivot.rotation_x= clamp(self.camera_pivot.rotation_x, -90, 90)

        self.direction = Vec3(
            self.forward * (held_keys['w'] - held_keys['s'])
            + self.right * (held_keys['d'] - held_keys['a'])
            ).normalized()
        
        if self.direction.length()>0:

            wallr_dir=(Vec3(self.direction.x, 0, self.direction.z))
            wallr_pos=(self.world_position + wallr_dir * .5)

            # wall_ray = my_raycast(
            wall_ray=raycast(
                wallr_pos+Vec3(0,.5,0), 
                            Vec3(0,1,0), 
                            ignore=(self,), 
                            distance=self.height - .1, 
                            # debug=False,
                            # debug=True,

                            )

            # feet_ray = my_raycast(
            feet_ray=raycast(
                self.position+Vec3(0,0.5,0), 
                            self.direction, 
                            ignore=(self,), 
                            distance=.5, 
                            debug=False,
                            #    debug=True,
                            )
            
            # left_ray=my_raycast(
            left_ray=raycast(
                self.position+Vec3(0,0.5,0), 
                    direction=Vec3(self.direction.z,0,-self.direction.x), 
                    ignore=(self,), 
                    distance=.5, 
                    # debug=True,
                    )
            # right_ray=my_raycast(
            right_ray=raycast(
                self.position+Vec3(0,0.5,0), 
                    direction=Vec3(-self.direction.z,0,self.direction.x), 
                    ignore=(self,), 
                    distance=.5, 
                    # debug=True,
                    )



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





        # if self.jump_up==True and not self.grounded==True:


        #     jump_ray=raycast(
        #         self.position+Vec3(0,self.height-.5,0),
        #         Vec3(0,1,0),
        #         .8,
        #         debug=True
        #     )
        #     if jump_ray.hit:
        #         self.y_animator.pause()
        #         self.jumping = False
        #         self.jump_up=False

                



        if self.gravity:
            # gravity
            # ray =my_raycast(
            ray =raycast(
                self.world_position+(0,self.height,0),
                           self.down,
                            ignore=(self,),
                            distance=self.height+1,
                            # debug=True,
                            )

            if ray.hit:

                if ray.world_normal.y >.9:
                    pass # Столкновение с полом



                
                elif ray.world_normal.y<-.9:
                    pass # Столкновение с потолком
                else:
                    pass
            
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
>>>>>>> 159ce4b17c6f0359d38ce7e10b146aac48ea933c
