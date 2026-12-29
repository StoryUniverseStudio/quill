"""Builds the Quill node group: a feather cut to make a pen. Imported by build.py."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def build():
    g, I, S = group('Quill')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .235, .08, .5, 'DISTANCE'); S(p, 'Barrel', 'Float', .0056, .002, .015, 'DISTANCE', 'Width of the bare end'); S(p, 'Curve', 'Float', .5, 0, 1, 'FACTOR', 'How much the feather bends')
    p = I.new_panel('Nib'); S(p, 'Nib length', 'Float', .021, .005, .06, 'DISTANCE', 'The whole of the cut'); S(p, 'Nib width', 'Float', .0009, .0002, .005, 'DISTANCE', 'Of the writing tip'); S(p, 'Ink', 'Float', .6, 0, 1, 'FACTOR', 'How far up it is stained')
    p = I.new_panel('Feather'); S(p, 'Bare', 'Float', .50, .1, 1, 'FACTOR', 'How much of the shaft is stripped, so that it can be held'); S(p, 'Feather width', 'Float', .021, 0, .06, 'DISTANCE', 'From the shaft to the edge, on the wide side'); S(p, 'Splits', 'Float', .5, 0, 1, 'FACTOR', 'Gaps where the feather has come apart')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different feather for each number'); S(p, 'Handling', 'Float', .4, 0, 1, 'FACTOR', 'Scratches, and dirt from fingers')
    p = I.new_panel('Materials'); S(p, 'Shaft', 'Material'); S(p, 'Feather', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); zero = mul(lvl, 0.); L, R = gi['Length'], mul(gi['Barrel'], .5)
    def bend(x): f = div(x, L); return mul(gi['Curve'], L, add(mul(f, f, .16), mul(f, f, f, .05)))   # the shaft runs along X, and curves up towards Z
    def slope(x): f = div(x, L); return mul(gi['Curve'], add(mul(f, .32), mul(f, f, .15)))
    def thick(x): f = div(x, L); return mul(R, add(mul(sub(1., ease(f, .30, .97)), .86), .14), sub(1., mul(ease(f, .88, 1.), .4)))
    # the shaft is a hollow tube, cut away underneath to make the nib
    cy = q.N('GeometryNodeMeshCylinder', fill_type='TRIANGLE_FAN'); q.L(pick(lvl, 144., 40., 12.), cy.inputs['Vertices']); q.L(pick(lvl, 640., 90., 16.), cy.inputs['Side Segments']); cy.inputs['Radius'].default_value = 1.; cy.inputs['Depth'].default_value = 2.; x, y, z = sep(q.here()); geo, C = q.keep(cy.outputs[0], dict(t=cl(mul(add(z, 1.), .5)), a=add(.5, div(m('ARCTAN2', y, x), 6.28319)), c=q.lt(add(mul(x, x), mul(y, y)), .25))); t, c = C['t'], C['c']; a = m('FRACT', add(C['a'], .0001))
    X = mul(L, add(mul(t, .30), mul(q.pw(t, 2.2), .70))); N = gi['Nib length']; r = thick(X); f = div(X, N); half = add(mul(gi['Nib width'], .5), mul(sub(mul(R, .80), mul(gi['Nib width'], .5)), q.pw(cl(div(f, .52)), 1.7))); narrow = m('ARCSINE', cl(div(half, R), 0., 1.)); span = q.sw(q.lt(f, .52), add(narrow, mul(sub(3.1405, narrow), q.pw(cl(div(sub(f, .52), .48)), .62))), narrow); hollow = mx(sub(r, .00042), mul(r, .25))
    out = q.lt(a, .5); w = q.sw(out, sub(3., mul(a, 4.)), sub(mul(a, 4.), 1.)); rr = q.sw(out, hollow, r); slit = mul(q.gauss(div(mul(w, span, R), .00007)), q.lt(f, .62), -.0002, hero, out); scr = mul(noise((mul(X, .1), mul(w, .004), 0.), 1500., 2., 5.), .00003, gi['Handling'], hero, out); th = mul(w, span); rr = mul(add(rr, slit, scr), 1.); py, pz = mul(rr, m('SINE', th)), mul(rr, m('COSINE', th)); centre = mul(add(r, hollow), .5); py, pz = mul(py, sub(1., c)), q.sw(c, pz, centre)
    edge_ = mul(gi['Ink'], N, .85); ink = mul(sub(1., ease(add(X, mul(noise((X, mul(py, 3.), 0.), 330., 2., 7.), .0035)), mul(edge_, .80), edge_)), q.gt(gi['Ink'], .001), add(.80, mul(noise((X, py, 0.), 600., 2., 8.), .30))); ink = cl(ink); geo, F = q.keep(geo, dict(x=X, a=a, ink=ink, slit=mul(q.gauss(div(mul(w, span, R), .00012)), q.lt(f, .62), out), grime=cl(mul(gi['Handling'], add(.25, mul(q.gauss(div(sub(X, .045), .03)), .5), mul(noise((X, py, pz), 60., 3., 9.), .4)))))); sl = slope(X); geo = q.move(geo, xyz(sub(X, mul(pz, sl)), py, add(pz, bend(X)))); geo = q.store(geo, 'UVMap', xyz(F['x'], mul(F['a'], .02), 0.), 'FLOAT2', 'CORNER')
    for n, v in (('soot', F['ink']), ('cavity', F['slit']), ('grime', F['grime'])): geo = q.store(geo, n, v)
    geo = q.flip(q.paint(geo, 'Shaft'))
    # each barb is its own thin strip
    count = m('ROUND', pick(lvl, mul(div(L, .00042), sub(1., gi['Bare'])), mul(div(L, .0021), sub(1., gi['Bare'])), 9.)); ln = q.N('GeometryNodeMeshLine'); q.L(mul(count, 2.), ln.inputs['Count']); box = q.N('GeometryNodeMeshCube'); box.inputs[0].default_value = (1, 1, 1); q.L(pick(lvl, 12., 7., 4.), box.inputs[1]); box.inputs[2].default_value = 2; box.inputs[3].default_value = 2; x, y, z = sep(q.here()); bx, B = q.keep(box.outputs[0], dict(v=add(x, .5), w=y, h=z)); ins = q.N('GeometryNodeInstanceOnPoints'); q.L(ln.outputs[0], ins.inputs['Points']); q.L(bx, ins.inputs['Instance']); st = q.store(ins.outputs[0], 'barb', q.index(), 'FLOAT', 'INSTANCE'); rz = q.N('GeometryNodeRealizeInstances'); q.L(st, rz.inputs[0]); vane = rz.outputs[0]; num = q.named('barb'); v, w, h = B['v'], B['w'], B['h']
    left = q.gt(num, sub(count, .5)); n = sub(num, mul(left, count)); sd = sub(mul(left, 2.), 1.); s = div(n, count); start = mul(L, gi['Bare']); X0 = add(start, mul(s, sub(mul(L, .985), start))); pitch = div(sub(L, start), count); wide = mul(gi['Feather width'], q.sw(left, .52, 1.)); size = mul(wide, q.pw(cl(div(add(s, .01), .10)), .7), sub(1., mul(ease(s, .55, 1.02), .62)), add(1., mul(noise((X0, sd, 0.), 420., 2., 21.), .10, mid)))
    gap = mul(noise((mul(X0, 1.), mul(sd, .7), 3.), 75., 1., 23.), gi['Splits'], .28, mid); fold = m('FLOORED_MODULO', add(X0, mul(sd, .003)), .021); tear = mul(q.gt(noise((m('FLOOR', div(X0, .021)), sd, 0.), 1.7, 0., 25.), -.1), gi['Splits'], sub(div(fold, .021), .5), .22, mid); ang = add(.62, mul(s, -.18), gap, tear, mul(v, -.30)); far = mul(size, v, 1.35); bw = mul(pitch, 1.25, sub(1., mul(q.pw(v, 3.), .75))); r0 = mul(thick(X0), .55); px = add(X0, mul(far, m('COSINE', ang)), mul(w, bw, 1.15)); py = mul(sd, add(r0, mul(far, m('SINE', ang)), mul(w, bw, -.35)))
    droop = add(mul(mul(v, v), size, -.20), mul(noise((mul(X0, 1.), py, 0.), 70., 2., 27.), .0011, v, mid)); under = mul(m('MODULO', n, 2.), .00003); pz = add(bend(X0), mul(slope(X0), sub(px, X0)), mul(thick(X0), .35), droop, mul(h, .00011), under); vane, F = q.keep(vane, dict(u=px, v=py, tone=cl(add(.5, mul(noise((X0, sd, 0.), 500., 2., 29.), .5))), grime=cl(mul(gi['Handling'], add(.2, mul(v, .3), mul(noise((X0, py, 0.), 90., 2., 31.), .5)))))); vane = q.move(vane, xyz(px, mul(py, q.sw(left, 1., 1.)), pz)); vane = q.store(vane, 'UVMap', xyz(F['u'], F['v'], 0.), 'FLOAT2', 'CORNER')
    for nm, val in (('soot', zero), ('cavity', zero), ('grime', F['grime']), ('tone', F['tone'])): vane = q.store(vane, nm, val)
    gone = q.N('GeometryNodeRemoveAttribute'); gone.inputs['Name'].default_value = 'barb'; fp = q.N('GeometryNodeFlipFaces'); q.L(vane, fp.inputs[0]); q.L(q.on_face(left), fp.inputs[1]); q.L(fp.outputs[0], gone.inputs[0]); vane = q.paint(gone.outputs[0], 'Feather'); q.finish(join(q, geo, vane), q.gt(L, 0.), .8); menu.default_value = 'Hero'; return g


def materials():
    """The feather's own materials: a clear, horn-like shaft and pale barbs. Both read the soot, cavity, grime and tone attributes."""
    out = []
    for name in ('Quill shaft', 'Feather'):
        m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes.new, T.links.new; b = T.nodes['Principled BSDF']; shaft = name != 'Feather'; b.inputs['Roughness'].default_value = .30 if shaft else .62; b.inputs['Subsurface Weight'].default_value = .28 if shaft else .25; b.inputs['Subsurface Radius'].default_value = (1., .7, .4); b.inputs['Subsurface Scale'].default_value = .0018; b.inputs['Specular IOR Level'].default_value = .5 if shaft else .25; m.diffuse_color = (.7, .62, .45, 1)
        def att(n): a = N('ShaderNodeAttribute'); a.attribute_name = n; return a.outputs['Fac']
        def mix(f, a, c):
            x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(f, x.inputs[0]); x.inputs[7].default_value = (*c, 1)
            if isinstance(a, tuple): x.inputs[6].default_value = (*a, 1)
            else: L(a, x.inputs[6])
            return x.outputs[2]
        co = N('ShaderNodeTexCoord'); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 70.; no.inputs['Detail'].default_value = 4.; L(co.outputs['Object'], no.inputs['Vector']); c = mix(no.outputs[0], (.56, .43, .235) if shaft else (.60, .57, .50), (.40, .27, .12) if shaft else (.44, .405, .345))
        if not shaft: c = mix(att('tone'), c, (.34, .305, .25))
        c = mix(att('grime'), c, (.20, .15, .10)); c = mix(att('cavity'), c, (.03, .02, .012)); dark = att('soot'); c = mix(dark, c, (.006, .005, .006)); clear = N('ShaderNodeMapRange'); L(dark, clear.inputs[0]); clear.inputs[2].default_value = .6; clear.inputs[3].default_value = .28 if shaft else .25; clear.inputs[4].default_value = 0.; L(clear.outputs[0], b.inputs['Subsurface Weight']); L(c, b.inputs['Base Color']); out.append(m)
    return out
