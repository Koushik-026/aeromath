"""Small mathematical meshes; no downloaded models or textures."""
import math
import numpy as np


def bezier(p0, p1, p2, p3, count=9):
    return [((1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+
             3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3)).tolist()
            for t in np.linspace(0, 1, count, endpoint=False)]


def build_geometry(span=3.0):
    scale = span/3
    meshes = []
    def ellipsoid(center, radii, color, rings=8, sectors=14):
        vertices=[]; faces=[]
        for i in range(rings+1):
            u=math.pi*i/rings
            for j in range(sectors):
                v=2*math.pi*j/sectors
                vertices.append([(center[0]+radii[0]*math.sin(u)*math.cos(v))*scale,
                                 (center[1]+radii[1]*math.sin(u)*math.sin(v))*scale,
                                 (center[2]+radii[2]*math.cos(u))*scale])
        for i in range(rings):
            for j in range(sectors):
                a=i*sectors+j; b=i*sectors+(j+1)%sectors
                faces.extend([[a,b,a+sectors],[b,b+sectors,a+sectors]])
        meshes.append(dict(vertices=vertices,faces=faces,part=0,color=color))
    ellipsoid([0,-.04,0],[.16,.34,.15],[41,42,76])
    ellipsoid([0,.27,.045],[.18,.18,.15],[58,58,99])
    ellipsoid([-.075,.407,.08],[.025,.024,.025],[209,241,223],4,8)
    ellipsoid([.075,.407,.08],[.025,.024,.025],[209,241,223],4,8)
    for side in [-1,1]:
        # Upright tapered ears and a small tail membrane.
        vertices=[[side*.06,.29,.13],[side*.19,.28,.10],[side*.15,.32,.40],
                  [side*.12,.19,.12]]
        meshes.append(dict(vertices=(np.array(vertices)*scale).tolist(),
                           faces=[[0,1,2],[0,2,3],[1,3,2]],part=0,color=[112,93,166]))
    meshes.append(dict(vertices=(np.array([[-.11,-.24,0],[.11,-.24,0],[0,-.59,-.025]])*scale).tolist(),
                       faces=[[0,1,2]],part=0,color=[100,80,147]))
    outline = []
    segments=[([.12,.15],[.45,.37],[1.12,.60],[1.5,.56]),
              ([1.5,.56],[1.36,.18],[1.12,.20],[.99,-.28]),
              ([.99,-.28],[.83,-.02],[.70,-.05],[.62,-.46]),
              ([.62,-.46],[.48,-.13],[.37,-.16],[.30,-.38]),
              ([.30,-.38],[.23,-.22],[.17,-.26],[.12,-.22]),
              ([.12,-.22],[.12,-.10],[.12,.08],[.12,.15])]
    for segment in segments: outline.extend(bezier(*segment))
    for side in [-1,1]:
        vertices=[[side*.14*scale,.02*scale,0]]; faces=[]
        for radius in [1/3,2/3,1]:
            for x,y in outline:
                dx=(x-.14)*radius
                z=.055*math.sin(math.pi*radius)*max(0,x-.12)
                vertices.append([side*(.14+dx)*scale,(.02+(y-.02)*radius)*scale,z*scale])
        n=len(outline)
        for j in range(n):faces.append([0,1+j,1+(j+1)%n])
        for ring in range(2):
            for j in range(n):
                a=1+ring*n+j; b=1+ring*n+(j+1)%n
                faces.extend([[a,a+n,b],[b,a+n,b+n]])
        ribs=[]
        for x,y in [[1.5,.56],[.99,-.28],[.62,-.46],[.30,-.38]]:
            ribs.append([[side*.14*scale,.02*scale,.002*scale],
                         [side*x*scale,y*scale,.002*scale]])
        meshes.append(dict(vertices=vertices,faces=faces,part=side,
                           color=[123,103,194] if side==1 else [102,92,166],ribs=ribs))
    return {"meshes":meshes,"hinge":.14*scale,"span":span}


def posed_vertices(vertices, side, angle_rad, hinge):
    v=np.array(vertices,dtype=float).copy()
    if side:
        dx=side*v[:,0]-hinge
        z=v[:,2].copy()
        v[:,0]=side*(hinge+dx*np.cos(angle_rad)-z*np.sin(angle_rad))
        v[:,2]=dx*np.sin(angle_rad)+z*np.cos(angle_rad)
    return v
