from ursina import *
from direct.particles.Particles import Particles
from direct.particles.ParticleEffect import ParticleEffect
from direct.particles.ForceGroup import ForceGroup
from panda3d.core import Vec3, Vec4, ColorBlendAttrib
from panda3d.physics import (
    BaseParticleEmitter,
    BaseParticleRenderer,
    LinearVectorForce,
    SparkleParticleRenderer
)
from panda3d.core import NodePath


def apply_render_attrs(p, additive=True):
    rn = NodePath(p.getRenderer().getRenderNode())  
    rn.set_light_off(1)
    rn.set_shader_off(1)
    rn.set_fog_off(1)
    if additive:
        rn.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.MAdd), 1)
    else:
        rn.clearAttrib(ColorBlendAttrib)

def create_base_system(name, poolSize=300,spread_dirextion=Vec3(0,-1,0),spread_force=15):
    fx = ParticleEffect(f'{name}-fx')

    p = Particles(name)
    p.setFactory('PointParticleFactory')  
    p.setEmitter('SphereVolumeEmitter')

    p.setPoolSize(poolSize)
    p.setBirthRate(1000.0)
    p.setLitterSize(30)
    p.setLitterSpread(10)
    p.setSystemLifespan(0.0)
    p.setLocalVelocityFlag(True)

    p.factory.setLifespanBase(0.6)
    p.factory.setLifespanSpread(0.15)
    p.factory.setMassBase(10.0)
    p.factory.setTerminalVelocityBase(400.0)

    em = p.getEmitter()
    em.setEmissionType(BaseParticleEmitter.ETCUSTOM)
    em.setRadius(0.05)
    em.setAmplitude(5.0)
    em.setAmplitudeSpread(1.5)

    fg = ForceGroup('gravity')
    fg.addForce(LinearVectorForce(spread_dirextion*spread_force))

    fx.addParticles(p)
    fx.addForceGroup(fg)
    return fx, p

def createSpriteParticles(texture, color=Vec4(30, 30, 1, 1)):
    fx_sprite, p_sprite = create_base_system('sprite-sparks')
    p_sprite.setRenderer('SpriteParticleRenderer')
    spr_1 = p_sprite.getRenderer()

    tex = load_texture(texture)
    spr_1.setTexture(tex._texture)

    spr_1.setInitialXScale(0.00008)
    spr_1.setFinalXScale(0.00001)
    spr_1.setInitialYScale(0.00008)
    spr_1.setFinalYScale(0.00001)
    spr_1.setXScaleFlag(True)
    spr_1.setYScaleFlag(True)
    spr_1.setColor(color)
    spr_1.setIgnoreScale(True)
    spr_1.setAlphaMode(BaseParticleRenderer.PRALPHAOUT)

    apply_render_attrs(p_sprite)

    fx_sprite.start(parent=scene, renderParent=scene)

    p_sprite.softStop()
    return fx_sprite, p_sprite

def createLineParticle(HeadColor=Vec4(1.0, 1.0, 0.7, 1.0), TailColor=Vec4(1.0, 0.3, 0.0, 0.0), lineScale=3.8):
    fx_line, p_line = create_base_system('line-sparks')
    p_line.setRenderer('LineParticleRenderer')
    fx_line.setRenderModeThickness(2.5)

    spr_2 = p_line.getRenderer()
    spr_2.setHeadColor(HeadColor)
    spr_2.setTailColor(TailColor)
    spr_2.setLineScaleFactor(lineScale)
    spr_2.setUserAlpha(1.0)
    spr_2.setIgnoreScale(False)

    apply_render_attrs(p_line)

    fx_line.start(parent=scene, renderParent=scene)
    p_line.softStop()
    return fx_line, p_line

def createSparkleParticle():
    fx_sparkle, p_sparkle = create_base_system('sparkle-sparks')
    p_sparkle.setRenderer('SparkleParticleRenderer')
    fx_sparkle.setRenderModeThickness(2.0)

    spr_3 = p_sparkle.getRenderer()
    spr_3.setCenterColor(Vec4(1.0, 1.0, 1.0, 1.0))
    spr_3.setEdgeColor(Vec4(0.3, 0.8, 1.0, 1.0))
    spr_3.setBirthRadius(0.18)
    spr_3.setDeathRadius(0.01)
    spr_3.setLifeScale(SparkleParticleRenderer.SPSCALE)
    spr_3.setUserAlpha(1.0)
    spr_3.setIgnoreScale(False)

    apply_render_attrs(p_sparkle)

    fx_sparkle.start(parent=scene, renderParent=scene)
    p_sparkle.softStop()
    return fx_sparkle, p_sparkle

def createGeomParticle(model_name='cube', color=(0, 0, 0, 1)):
    fx_geom, p_geom = create_base_system('geom-sparks')


    p_geom.setFactory('ZSpinParticleFactory')
    p_geom.factory.setLifespanBase(0.8)
    p_geom.factory.setLifespanSpread(0.2)
    p_geom.factory.setMassBase(1.0)
    p_geom.factory.setTerminalVelocityBase(400.0)
    p_geom.factory.setInitialAngle(0.0)
    p_geom.factory.setInitialAngleSpread(180.0)
    p_geom.factory.setAngularVelocity(360.0)
    p_geom.factory.setAngularVelocitySpread(180.0)

    p_geom.setRenderer('GeomParticleRenderer')
    geom_ren = p_geom.getRenderer()

    shard_model = load_model(model_name)
    geom_ren.setGeomNode(shard_model.node())

    InScale = 0.6
    FinalScale = 0.01
    geom_ren.setInitialXScale(InScale)
    geom_ren.setInitialYScale(InScale)
    geom_ren.setInitialZScale(InScale)
    geom_ren.setFinalXScale(FinalScale)
    geom_ren.setFinalYScale(FinalScale)
    geom_ren.setFinalZScale(FinalScale)
    geom_ren.setXScaleFlag(True)
    geom_ren.setYScaleFlag(True)
    geom_ren.setZScaleFlag(True)

    geom_ren.setAlphaMode(BaseParticleRenderer.PRALPHAOUT)
    geom_ren.setUserAlpha(1.0)
    geom_ren.setIgnoreScale(False)

    apply_render_attrs(p_geom, additive=False)  

    fx_geom.start(parent=scene, renderParent=scene)
    p_geom.softStop()
    return fx_geom, p_geom

def playEffect(fx, p, pos):
    fx.set_pos(pos)
    p.induceLabor()
