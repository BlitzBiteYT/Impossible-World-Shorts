"""Build a rigid six-part cast member in Blender 4.3+. Import build() or run with -- output.blend."""
import bpy
import math
import sys
from math import sin, cos, pi, radians, sqrt
from pathlib import Path

PALETTE = dict(skin='ffd49d', ink='241725', hair='302239', lock='412d43', glint='51374b',
               cloth='983e29', trim='642a26', seam='d97a4e', rib='ffe3af', cuff='ff9e37',
               pants='26334c', welt='475571', shoe='202233', sole='e7d8be')
STATES = ('smile','listen','worry','shock','blink')

def build(name='Kit', colors=None, scale=1.0, hair=True):
    """Add a new character without modifying the set. Returns object handles for local controls."""
    scene = bpy.context.scene
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    name = col.name
    mat = {}
    for key, code in {**PALETTE, **(colors or {})}.items():
        rgb = [v/255 for v in bytes.fromhex(code.lstrip('#'))]
        m = bpy.data.materials.new(name+'.'+key)
        m.diffuse_color = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]+[1]
        m.use_nodes = True
        bs = m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value = m.diffuse_color
        bs.inputs['Roughness'].default_value = .64 if key not in ('hair','lock','glint') else .43
        mat[key] = m
    rig = {}
    def obj(key, data, parent, loc=(0,0,0)):
        ob = bpy.data.objects.new(name+'.'+key, data)
        col.objects.link(ob)
        ob.parent = parent
        ob.location = loc
        return ob
    def pivot(key, parent, loc):
        ob = obj(key,None,parent,loc)
        ob.empty_display_type = 'PLAIN_AXES'
        ob.empty_display_size = .19
        rig[key] = ob
        return ob
    root = pivot('Root',None,(0,0,0))
    root.scale = (scale,)*3
    body = pivot('Body',root,(0,0,3))
    neck = pivot('Neck',body,(0,0,1))
    root['design'] = 'R6 / Z up / front -Y / actor left +X'
    def mesh(key, parent, verts, faces, colors, bevel=0, smooth=False):
        data = bpy.data.meshes.new(name+'.'+key)
        data.from_pydata(verts, [], faces)
        data.update()
        ob = obj(key,data,parent)
        if isinstance(colors,str):
            colors = [colors]*len(faces)
        slots = list(dict.fromkeys(colors))
        for k in slots:
            data.materials.append(mat[k])
        for p,k in zip(data.polygons, colors):
            p.material_index = slots.index(k)
            p.use_smooth = smooth
        if bevel:
            edge = ob.modifiers.new('Grazing highlight','BEVEL')
            edge.width = bevel
            edge.segments = 3
            edge.limit_method = 'ANGLE'
            edge.harden_normals = True
            ob.modifiers.new('Planar faces','WEIGHTED_NORMAL')
        return ob
    def stack(key, parent, rings, bands, bevel=0, smooth=False):
        n = len(rings[0])
        verts = sum(rings, [])
        faces = [tuple(reversed(range(n)))]
        colors = [bands[0]]
        for i,k in enumerate(bands):
            for j in range(n):
                a,b = n*i+j,n*i+(j+1)%n
                faces.append((a,b,b+n,a+n))
                colors.append(k)
        faces.append(tuple(range(len(verts)-n,len(verts))))
        colors.append(bands[-1])
        ob = mesh(key,parent,verts,faces,colors,bevel,smooth)
        if smooth:
            ob.data.polygons[0].use_smooth = ob.data.polygons[-1].use_smooth = False
        return ob
    def block(key,parent,width,z0,bands):
        rings = [[(x*width*.5,y*.5,z0+h) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for h in [0]+[v[0] for v in bands]]
        ob = stack(key,parent,rings,[v[1] for v in bands],.017)
        ob['r6_body'] = True
        rig[key] = ob
    def print_on(key,parent,coords,shade,depth=.502):
        # Thin printed panels, coordinates clockwise or counterclockwise in front elevation.
        pts = [(x,-depth,z) for x,z in coords]
        if sum(x*zz-xx*z for (x,z),(xx,zz) in zip(coords,coords[1:]+coords[:1]))<0:
            pts.reverse()
        mesh(key,parent,pts,[tuple(range(len(pts)))],shade)
    block('Torso',body,2,-1,[(.11,'trim'),(.14,'seam'),(.19,'trim'),(2,'cloth')])
    print_on('Tee',body,[(-.45,1),(0,.38),(.45,1)],'rib')
    print_on('Seam',body,[(-.035,-.81),(.035,-.81),(.035,.44),(-.035,.44)],'trim')
    for s,side in ((1,'L'),(-1,'R')):
        sh = pivot('Shoulder.'+side,body,(s*1.5,0,.5))
        hip = pivot('Hip.'+side,body,(s*.5,0,-1))
        pivot('Grip.'+side,sh,(0,0,-1.5))
        block('Arm.'+side,sh,1,-1.5,[(.25,'skin'),(.31,'trim'),(.42,'cuff' if s==1 else 'trim'),
                                     (.46,'seam'),(1.57,'cloth'),(1.61,'seam'),(1.69,'trim'),(2,'cloth')])
        block('Leg.'+side,hip,1,-2,[(.082,'sole'),(.29,'shoe'),(.35,'welt'),(1.91,'pants'),(2,'shoe')])
        print_on('Collar.'+side,body,[(0,.38),(.4*s,1),(.61*s,1),(.55*s,.61)],'trim',.504)
        print_on('Piping.'+side,body,[(0,.38),(.4*s,1),(.46*s,1),(.06*s,.41)],'seam',.506)
        print_on('Pocket.'+side,body,[(s*.42,-.54),(s*.76,-.39),(s*.76,-.326),(s*.42,-.47)],'trim')
        print_on('Denim.'+side,hip,[(s*.09,-.12),(s*.48,-.39),(s*.48,-.34),(s*.16,-.12)],'welt')
        for i in range(2):
            z = -1.78-i*.067
            print_on('Lace.'+side+str(i),hip,[(-.24,z),(.24,z),(.24,z+.032),(-.24,z+.032)],'sole')
    for i in range(4):
        z = .2-i*.27
        print_on('Snap'+str(i),body,[(.032*cos(a*pi/6),z+.032*sin(a*pi/6)) for a in range(12)],'rib',.504)
    angles = [i*pi/32 for i in range(64)]
    # The straight central wall carries all facial art. Roll the rims, leave the top and base flat.
    profile = [(.46,0),(.525,.012),(.573,.04),(.605,.085),(.62,.15)]
    profile += [(r,1-z) for r,z in reversed(profile)]
    head = stack('Head',neck,[[(r*sin(t),-r*cos(t),z) for t in angles] for r,z in profile],
                 ['skin']*(len(profile)-1),smooth=True)
    head['r6_body'] = True
    rig['Head'] = head
    # A single enum-like integer drives all face swaps, including in the saved file.
    neck['Face'] = 0
    neck.id_properties_ui('Face').update(min=0,max=len(STATES)-1,description='0 smile, 1 listen, 2 worry, 3 shock, 4 blink')
    def decal(key,state,coords,faces):
        verts = [(x,-sqrt(.624**2-x*x),z) for x,z in coords]
        ob = mesh(key,neck,verts,faces,'ink',smooth=True)
        for i in range(3):
            driver = ob.driver_add('scale',i).driver
            v = driver.variables.new()
            v.name = 'face'
            v.targets[0].id = neck
            v.targets[0].data_path = '["Face"]'
            driver.expression = '1 if face == %d else 0'%state
    def oval(key,state,x,z,w,h):
        pts = [(x+w*cos(a),z+h*sin(a)) for a in angles]
        decal(key,state,[(x,z)]+pts,[(0,i+1,1+(i+1)%64) for i in range(64)])
    def stroke(key,state,x,z,w,bow,tilt,thickness):
        pts = []
        for i in range(25):
            t = (i-12)/12
            for b in (-1,1):
                pts.append((x+t*w,z+bow*t*t+tilt*t+b*thickness/2))
        decal(key,state,pts,[(j,j+2,j+3,j+1) for j in range(0,48,2)])
    for i,state in enumerate(STATES):
        for s in (-1,1):
            x = s*.189
            if i==4:
                stroke('Blink',i,x,.56,.077,-.019,0,.032)
            else:
                oval('Eye',i,x,.56,.054 if i!=3 else .066,.09 if i!=3 else .106)
            if i==2:
                stroke('Brow',i,x,.712,.1,-.007,-.042*s,.032)
        if i==3:
            oval('Gasp',i,0,.317,.088,.093)
        else:
            stroke('Mouth',i,0,[.278,.33,.351,.3,.278][i],[.19,.115,.153,.1,.19][i],
                   [.11,.005,-.064,0,.11][i],0,.038)
    if hair:
        # Back and temple coverage follows the skull, with a higher hairline over the eyes.
        rings = []
        for i in range(15):
            v = i/14
            ring = []
            for t in angles:
                base = .19+.67*max(0,cos(t))**1.35
                r = (.68+.013*sin(9*t+v*2))*cos(max(0,(v-.54)/.46)*pi*.49)
                z = (base+(.986-base)*v/.54 if v<=.54 else
                     .986+.22*sin((v-.54)/.46*pi*.5))
                ring.append((r*sin(t)-.073*v*v,-r*cos(t),z))
            rings.append(ring)
        stack('Crop',neck,rings,['hair']*14,smooth=True)
        def lock(idx,pts,width,depth,color):
            from mathutils import Vector
            a,b,c = map(Vector,pts)
            rings = []
            for i in range(17):
                u = i/16
                p = (1-u)**2*a+2*(1-u)*u*b+u*u*c
                tang = ((1-u)*(b-a)+u*(c-b)).normalized()
                n = tang.cross(Vector((0,1,0))).normalized()
                m = tang.cross(n)
                size = (.04+sin(pi*(.19+.81*u))**.8)*(1-.35*u)
                rings.append([tuple(p+(width*cos(j*pi/6)*n+depth*sin(j*pi/6)*m)*size) for j in range(12)])
            stack('Wave'+str(idx),neck,rings,[color]*16,smooth=True)
        locks = [
           ((.45,-.20,1.04),(.05,-.46,1.42),(-.65,-.36,.79),.19,.165,'hair'),
           ((.39,-.37,1.078),(-.13,-.73,1.18),(-.59,-.51,.58),.181,.153,'lock'),
           ((.34,-.49,1.05),(.13,-.765,.884),(-.34,-.61,.753),.123,.12,'hair'),
           ((.34,-.46,1.084),(.63,-.395,.96),(.588,-.346,.41),.153,.121,'lock'),
           ((.33,-.50,1.01),(.44,-.62,.865),(.44,-.5,.68),.094,.09,'hair'),
           ((.1,-.523,1.171),(-.21,-.665,1.10),(-.45,-.592,.862),.024,.042,'glint'),
           ((-.26,.03,1.09),(-.47,-.08,1.03),(-.701,-.177,.39),.165,.14,'lock'),
           ((.25,.14,1.12),(.711,.12,.86),(.675,.10,.25),.133,.16,'lock'),
           ((.56,-.15,.99),(.716,-.25,.71),(.66,-.145,.22),.074,.103,'hair'),
           ((-.55,-.16,.99),(-.714,-.21,.75),(-.64,-.17,.32),.09,.084,'hair')]
        for i,(a,b,c,w,d,k) in enumerate(locks):
            lock(i,[a,b,c],w,d,k)
    bpy.context.view_layer.update()
    return rig

def pose(rig,frame,arms=(0,0),legs=(0,0),spread=(0,0),lean=0,turn=0,nod=0,face='smile'):
    """Degrees. L then R. Positive swing moves the distal end forward. Root travel is independent."""
    def key(ob,x=0,y=0,z=0):
        ob.rotation_euler = list(map(radians,(x,y,z)))
        ob.keyframe_insert('rotation_euler',frame=frame)
    for j,side in enumerate(('L','R')):
        key(rig['Shoulder.'+side],-arms[j],(-1 if j==0 else 1)*spread[j])
        key(rig['Hip.'+side],-legs[j])
    key(rig['Body'],lean)
    key(rig['Neck'],nod,0,turn)
    rig['Neck']['Face'] = STATES.index(face)
    rig['Neck'].keyframe_insert(data_path='["Face"]',frame=frame)
    anim = rig['Neck'].animation_data
    curves = getattr(anim.action, 'fcurves', None)
    if curves is None:
        curves = anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
    for f in curves:
        if f.data_path=='["Face"]':
            for k in f.keyframe_points:
                k.interpolation='CONSTANT'

if __name__=='__main__' and '--' in sys.argv:
    dest = Path(sys.argv[sys.argv.index('--')+1]).resolve()
    if dest.exists() or dest.suffix!='.blend':
        raise SystemExit('Choose a new .blend path')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    build()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
