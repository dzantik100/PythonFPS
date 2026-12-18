from panda3d.bullet import BulletWorld, BulletPlaneShape, BulletRigidBodyNode,BulletTriangleMesh,BulletTriangleMeshShape,BulletBoxShape,BulletSphereShape
import os
from ursina import Vec3,application,scene
from panda3d.core import LPoint3f
from ursina.hit_info import HitInfo
from ursina import NodePath

def init_bullet_map(map_entity):
    mesh = BulletTriangleMesh()

    for geom_np in map_entity.findAllMatches("**/+GeomNode"):
        for i in range(geom_np.node().getNumGeoms()):
            mesh.addGeom(geom_np.node().getGeom(i), True, geom_np.getNetTransform())

    body = BulletRigidBodyNode('MapCollider')
    body.addShape(BulletTriangleMeshShape(mesh, dynamic=False))
    body.setPythonTag('entity', map_entity)  # <-- Привязываем Entity к телу

    world = BulletWorld()
    world.attachRigidBody(body)
    return world

def init_bullet_hitbox(hitbox_entity,world,p_id):
    half=Vec3(hitbox_entity.world_scale)/2
    box=BulletBoxShape(Vec3(half.x,half.y,half.z))

    body=BulletRigidBodyNode(hitbox_entity.name)
    body.addShape(box)
    body.setKinematic(True)
    body.setPythonTag('entity',hitbox_entity)

    # body.setPythonTag('pid',p_id)

    np=hitbox_entity.attachNewNode(body)
    world.attachRigidBody(body)
    return np





def my_raycast(world, origin, direction=(0, 0, 1), distance=9999):
    """Пускает луч и находит Entity по дочернему узлу, возвращая стандартный HitInfo."""
    p_from = Vec3(*origin)
    p_to = p_from + Vec3(*direction).normalized() * distance

    result = world.rayTestClosest(p_from, p_to)

    if result.hasHit():
        world_point = Vec3(result.getHitPos())
        world_normal = Vec3(result.getHitNormal())





        hit_info = HitInfo(hit=True, distance=(world_point - p_from).length())

        hit_info.world_point = world_point
        hit_info.point = world_point
        hit_info.world_normal = world_normal
        hit_info.normal = world_normal
        return hit_info

    return HitInfo(hit=False, distance=distance)



def my_shoot_raycast(world, origin, direction=(0, 0, 1), distance=9999):
    p_from = Vec3(*origin)
    p_to = p_from + Vec3(*direction).normalized() * distance

    result = world.rayTestClosest(p_from, p_to)

    if not result.hasHit():
        return HitInfo(hit=False, distance=distance)

    world_point = Vec3(result.getHitPos())
    world_normal = Vec3(result.getHitNormal())
    hit_node = result.getNode()

    hit_info = HitInfo(hit=True, distance=(world_point - p_from).length())
    
    # Получаем привязанную Entity напрямую
    # if hit_node.hasPythonTag('entity'):
    #     hit_info.entity = hit_node.getPythonTag('entity')
    # else:
    #     for e in scene.entities:
    #         if any(child.node() == hit_node for child in e.getChildren()):
    #             hit_info.entity = e
    #             break
    if hit_node.hasPythonTag('entity'):
            hit_info.entity = hit_node.getPythonTag('entity')



    hit_info.world_point = world_point
    hit_info.point = world_point
    hit_info.world_normal = world_normal

    # if hit_info.entity is not None:
    #     hit_info.normal = Vec3(hit_info.entity.world_quaternion.getConjugate().xform(world_normal))
    # else:
    hit_info.normal = world_normal

    return hit_info