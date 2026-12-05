"""Build the Robotaxi campus. Generator dependencies: Shapely 2.1+, GEOS 3.10+."""
import argparse
import math
from pathlib import Path
import struct
import xml.etree.ElementTree as ET

from shapely import constrained_delaunay_triangles, orient_polygons
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union

WORLDS = Path(__file__).resolve().parents[1] / 'worlds'
STARTS = {
    'geyik_testi': (-39,36.25,0), 'cukur_yol': (17,-39.75,0),
    'dogu_otopark': (67,-17,90), 'koni_koridoru': (81,-23,90),
    'ana_halka': (-28, -39.75, 0), 'l_park': (-52, -25, 90),
    'paralel_park': (-52, -6, 90), 'capraz_park': (-52, 12, 90),
    'yolcu_cebi': (-30, 25.5, 0), 'donel_kavsak': (-28, 6.5, 0),
    'dort_yol': (-21, -19.5, 0), 't_kavsak': (1, -19.5, 0),
    'yaya_gecidi': (-30, -19.5, 0), 'tunel': (49.5, -34, 90),
    's_viraji': (49.5, -15, 90), 'serit_kaybi': (49.5, 12, 90),
    'daralma': (49.5, 21, 90), 'cikmaz': (15, -10.5, 0),
}


def ribbon(coords, width):
    return LineString(coords).buffer(width / 2, cap_style='flat', join_style='round')


def dashes(axis, exclusion):
    """Lay complete, evenly spaced dashes between actual junction mouths."""
    clipped = axis.difference(exclusion)
    parts = getattr(clipped, 'geoms', [clipped])
    strokes = []
    for part in parts:
        if part.length < 2.5:
            continue
        count = max(1, round(part.length / 4.8))
        spacing = part.length / count
        for index in range(count):
            segment = substring(part, (index+.25)*spacing, (index+.75)*spacing)
            strokes.append(segment.buffer(.075, cap_style='flat'))
    return strokes


def arrow(x, y, heading):
    shape = Polygon([(-1,-.09),(.25,-.09),(.25,-.34),(1,0),
                     (.25,.34),(.25,.09),(-1,.09)])
    return translate(rotate(shape, heading, origin=(0,0)), x, y)


def layout():
    ring = box(-55, -28, 72, 28).buffer(10).exterior
    roads = [ring.buffer(3.5)]
    axes = [(LineString(ring.coords), roads[0])]
    markings = []
    islands = []
    circles = []
    def road(coords, width=6):
        surface = ribbon(coords, width)
        roads.append(surface)
        axes.append((LineString(coords), surface))

    road([(-44,-38), (-44,38)])
    def s_x(t):
        return 48 + 2.4*math.sin(2*math.pi*t/26)**3
    road([(-44,8), (s_x(22),8)])
    road([(-44,-18), (11,-18)])
    road([(-9,-38), (-9,38)])
    road([(11,-38), (11,-9), (28,-9)])
    roads.append(Point(28,-9).buffer(4))
    road([(-44,27), (-9,27)])
    roads.append(Polygon([(-27,29),(-23,32),(-15,32),(-12,29)]))
    for cx in (-9,16):
        roads.append(Point(cx,8).buffer(10.1))
        circ = Point(cx,8).buffer(6.9).exterior
        circles.append((LineString(circ.coords), roads[-1]))
        islands.append(Point(cx,8).buffer(3.7))
    road([(16,8),(16,38)])
    # Separate parking aisle with two connections to the through road.
    road([(-44,-28),(-53,-28),(-53,28),(-44,28)], 5.6)
    # Continuous aprons avoid asphalt slivers between adjacent stalls.
    roads.append(box(-60.8,-24,-55.65,-10))
    for y in (-24,-20.5,-17,-13.5,-10):
        markings.append(ribbon([(-60.6,y),(-55.9,y)],.12))
    roads.append(box(-50.35,-5,-47.7,9))
    for y in (-5,2,9):
        markings.append(ribbon([(-50.1,y),(-47.8,y)],.12))
    # Four angled bays share separators; the aisle-facing side stays open.
    mouths = [10,13.3,16.6,19.9,23.2]
    roads.append(Polygon([(-55.65,mouths[0]),(-60.4,mouths[0]+2.9),
                          (-60.4,mouths[-1]+2.9),(-55.65,mouths[-1])]))
    for y in mouths:
        markings.append(ribbon([(-55.9,y),(-60.25,y+2.8)],.12))
    # Bars run along vehicle travel, spaced across both lanes on the pedestrian path.
    for i in range(8):
        y = -20.82 + i * 0.75
        markings.append(box(-24.65, y, -21.35, y + 0.39))

    road([(48,-38),(48,-13.95)])
    bends=[(s_x(t),-14+t) for t in [i/4 for i in range(105)]]
    road(bends)
    road([(48,11.95),(48,22)])
    # Three-metre neck with a taper at either end.
    roads.append(Polygon([(45,21),(51,21),(50,26),(50,29),(51,34),(45,34),(46,29),(46,26)]))
    road([(48,33),(48,38)])
    # Two rows of twelve stalls share a 6 m aisle and two access roads.
    road([(82,-19),(66,-19),(66,19),(82,19)])
    roads.append(box(57.5,-15,74.5,15))
    for index in range(13):
        y = -15 + 2.5*index
        for left, right in [(57.6,62.9),(69.1,74.4)]:
            markings.append(ribbon([(left,y),(right,y)],.12))
    asphalt = unary_union(roads).difference(unary_union(islands))
    edges = asphalt.boundary.buffer(.075).difference(box(44,15,52,19))
    # The narrowed section is a shared passage; resume the divider at full width.
    paint_gap = box(43,15,53,19)
    crossing = box(-25,-21,-20.7,-15)
    circle_surfaces = unary_union([surface for _, surface in circles])
    for axis, own_surface in axes:
        others = [surface for _,surface in axes if surface is not own_surface]
        exclusion = unary_union(others).union(circle_surfaces).buffer(.65)
        markings.extend(dashes(axis, exclusion.union(paint_gap).union(crossing)))
    for axis, _ in circles:
        markings.extend(dashes(axis, Polygon()))
    # Tangential arrows on each circular lane indicate counter-clockwise travel.
    for cx in (-9,16):
        for radius in (5.3,8.5):
            angle = math.radians(135)
            markings.append(arrow(cx+radius*math.cos(angle),8+radius*math.sin(angle),225))
    for x in (-31,33,61):
        markings.extend([arrow(x,-39.75,0), arrow(x,-36.25,180),
                         arrow(x,39.75,180), arrow(x,36.25,0)])
    markings.extend([arrow(83.75,0,90), arrow(80.25,0,270)])
    paint = unary_union([edges, *markings])
    return asphalt, paint, islands


def mesh_file(path, polygon):
    triangles = constrained_delaunay_triangles(polygon).geoms
    with path.open('wb') as stream:
        stream.write(b'Robotaksi campus'.ljust(80,b'\0'))
        stream.write(struct.pack('<I',len(triangles)))
        for tri in triangles:
            xy=list(orient_polygons(tri).exterior.coords)[:3]
            xyz=[v for x,y in xy for v in (x,y,0)]
            stream.write(struct.pack('<12fH',0,0,1,*xyz,0))


def material(visual, color):
    mat=ET.SubElement(visual,'material')
    for key in ('ambient','diffuse'):
        ET.SubElement(mat,key).text=color


def solid(link,name,pose,shape,dims,color):
    for tag in ('visual','collision'):
        item=ET.SubElement(link,tag,name=name)
        ET.SubElement(item,'pose').text=' '.join(map(str,pose))
        geom=ET.SubElement(ET.SubElement(item,'geometry'),shape)
        for key,value in dims.items():
            ET.SubElement(geom,key).text=value
        if tag=='visual':
            material(item,color)


SCENARIOS = ('park_araci', 'koniler', 'yaya', 'karsi_arac', 'dolu_cepler', 'tunel_isigi', 'geyik_testi', 'cukur_yol', 'trafik_isigi', 'geri_cikis')


def obstacle(world, name, x, y, heading=0, moving=False):
    model = ET.SubElement(world,'model',name=name)
    ET.SubElement(model,'pose').text=f'{x} {y} 0 0 0 {heading}'
    ET.SubElement(model,'static').text='false' if moving else 'true'
    return model, ET.SubElement(model,'link',name='govde')


def crossing_signs(world):
    for name,x,y,yaw in [('doguya',-28.9,-22.15,0),('batiya',-20,-13.95,math.pi)]:
        _,link = obstacle(world,'yaya_gecidi_tabelasi_'+name,x,y,yaw)
        solid(link,'direk',(0,0,1.13,0,0,0),'cylinder',{'radius':'.042','length':'2.26'},'.42 .45 .47 1')
        solid(link,'levha',(0,0,2.3,0,0,0),'box',{'size':'.065 .80 .80'},'.035 .16 .60 1')
        vis=ET.SubElement(link,'visual',name='fotograf')
        ET.SubElement(vis,'pose').text='-.045 0 2.3 0 0 0'
        mesh=ET.SubElement(ET.SubElement(vis,'geometry'),'mesh')
        ET.SubElement(mesh,'uri').text='kampus/yaya_levha.obj'


def car(link, color):
    solid(link,'kaporta',(0,0,.62,0,0,0),'box',{'size':'3.8 1.65 0.72'},color)
    solid(link,'kabin',(-.15,0,1.18,0,0,0),'box',{'size':'1.9 1.4 0.52'},'0.13 0.21 0.25 1')
    for x in (-1.16,1.16):
        for y in (-.77,.77):
            solid(link,f'teker_{x}_{y}',(x,y,.32,math.pi/2,0,0),'cylinder',
                  {'radius':'.31','length':'.20'},'0.06 0.07 0.07 1')


def slider(model, axis, distance):
    joint=ET.SubElement(model,'joint',name='hareket',type='prismatic')
    ET.SubElement(joint,'parent').text='world'
    ET.SubElement(joint,'child').text='govde'
    joint_axis=ET.SubElement(joint,'axis')
    ET.SubElement(joint_axis,'xyz').text=axis
    limits=ET.SubElement(joint_axis,'limit')
    for key,val in [('lower','0'),('upper',str(distance)),('velocity','2'),('effort','1000')]:
        ET.SubElement(limits,key).text=val
    plugin=ET.SubElement(model,'plugin',filename='ignition-gazebo-joint-controller-system',
                         name='gz::sim::systems::JointController')
    ET.SubElement(plugin,'joint_name').text='hareket'
    ET.SubElement(plugin,'topic').text='/senaryo/'+model.get('name')+'/hiz'


def cone(world,name,x,y):
    _,link=obstacle(world,name,x,y)
    solid(link,'taban',(0,0,.035,0,0,0),'box',{'size':'.35 .35 .07'},'0.19 0.16 0.12 1')
    # Stacked frustums are represented by progressively narrower rings.
    for j in range(6):
        color='0.96 0.93 0.82 1' if j==3 else '1 0.23 0.035 1'
        solid(link,f'halka_{j}',(0,0,.11+.075*j,0,0,0),'cylinder',
              {'radius':str(.155-.022*j),'length':'.075'},color)


# Rectangular depressions on alternating wheel tracks (metres).
PITS = [(21,-40.375,1.15,.75,.06),(25,-39.125,1.50,.90,.10),
        (29,-40.375,1.80,1.05,.14)]


def pothole_ground(ground):
    link=ground.find('link')
    for element in list(link):
        if element.tag in ('collision','visual'):
            link.remove(element)
    terrain='0.23 0.32 0.21 1'
    def tile(name,x0,x1,y0,y1,top,color):
        thickness=top+0.5
        solid(link,name,((x0+x1)/2,(y0+y1)/2,top-thickness/2,0,0,0),
              'box',{'size':f'{x1-x0} {y1-y0} {thickness}'},color)
    previous=-95
    openings=[]
    for i,(x,y,length,width,depth) in enumerate(PITS):
        x0,x1=x-length/2,x+length/2
        y0,y1=y-width/2,y+width/2
        tile(f'zemin_{i}',previous,x0,-65,65,0,terrain)
        tile(f'kuzey_{i}',x0,x1,y1,65,0,terrain)
        tile(f'guney_{i}',x0,x1,-65,y0,0,terrain)
        openings.append(box(x0,y0,x1,y1))
        previous=x1
        # Recessed ledges ease the entry and leave a flat, measurable floor.
        for level in (1,2):
            step=.10
            prefix=f'cukur_{i}_{level}'
            z=-depth*level/3
            color='0.12 0.11 0.10 1'
            tile(prefix+'_bati',x0,x0+step,y0,y1,z,color)
            tile(prefix+'_dogu',x1-step,x1,y0,y1,z,color)
            tile(prefix+'_guney',x0+step,x1-step,y0,y0+step,z,color)
            tile(prefix+'_kuzey',x0+step,x1-step,y1-step,y1,z,color)
            x0,x1,y0,y1=x0+step,x1-step,y0+step,y1-step
        tile(f'taban_{i}',x0,x1,y0,y1,-depth,'0.065 0.06 0.055 1')
    tile('zemin_son',previous,95,-65,65,0,terrain)
    return unary_union(openings)


def add_scenarios(world, enabled):
    if 'park_araci' in enabled:
        _, link=obstacle(world,'yol_kenari_araci',74.5,-21.65)
        car(link,'0.68 0.15 0.08 1')
    if 'yaya' in enabled:
        model,link=obstacle(world,'yaya',-23,-21.95,moving=True)
        solid(link,'mont',(0,0,.97,0,0,0),'cylinder',{'radius':'.22','length':'.70'},'0.90 0.52 0.08 1')
        solid(link,'bas',(0,0,1.52,0,0,0),'sphere',{'radius':'.18'},'0.63 0.44 0.32 1')
        for y in (-.115,.115):
            solid(link,'bacak_'+str(y),(0,y,.34,0,0,0),'cylinder',{'radius':'.085','length':'.66'},'0.13 0.18 0.23 1')
        slider(model,'0 1 0',8.0)
    if 'karsi_arac' in enabled:
        model,link=obstacle(world,'karsi_arac',47.35,33.8,-math.pi/2,True)
        car(link,'0.12 0.34 0.65 1')
        slider(model,'1 0 0',11.6)
    if 'koniler' in enabled:
        for i in range(11):
            y=-13+2*i
            shift=1.4*(1-math.cos(2*math.pi*i/10))/2
            for side,x in enumerate((82.25,85.15)):
                cone(world,f'koni_{i}_{side}',x-shift,y)
    if 'geyik_testi' in enabled:
        # Two open transition zones between three gated corridors.
        sections = [(-35,-25,36.25),(-14,-4,39.75),(7,17,36.25)]
        for section,(start,end,center) in enumerate(sections):
            for i in range(4):
                for side in (-1,1):
                    cone(world,f'geyik_{section}_{i}_{side}',start+(end-start)*i/3,center+side*1.25)
    if 'dolu_cepler' in enabled:
        for row,indices in [(60.25,(0,3,5,8,11)),(71.75,(1,4,6,9))]:
            for index in indices:
                _,link=obstacle(world,f'park_{row}_{index}',row,-13.75+index*2.5)
                car(link,'0.18 0.42 0.46 1' if index%2 else '0.58 0.38 0.18 1')
    if 'trafik_isigi' in enabled:
        _,link=obstacle(world,'kavsak_sinyali',-13,-21.6)
        solid(link,'direk',(0,0,1.15,0,0,0),'cylinder',{'radius':'.06','length':'2.3'},'.35 .36 .36 1')
        solid(link,'govde_kutusu',(0,0,2.55,0,0,0),'box',{'size':'.28 .5 1.28'},'.04 .04 .045 1')
        for name,z,color in [('kirmizi',2.92,'1 .02 .02 1'),('sari',2.55,'1 .65 .01 1'),('yesil',2.18,'.02 .95 .06 1')]:
            lamp,lens=obstacle(world,'sinyal_'+name,-13.18,-21.6)
            lamp.find('pose').text=f'{-13.18 if name=="kirmizi" else -13} -21.6 {z} 0 0 0'
            visual=ET.SubElement(lens,'visual',name='lamba')
            ET.SubElement(visual,'pose').text=f'0 0 0 0 {math.pi/2} 0'
            cylinder=ET.SubElement(ET.SubElement(visual,'geometry'),'cylinder')
            ET.SubElement(cylinder,'radius').text='.17'
            ET.SubElement(cylinder,'length').text='.035'
            material(visual,color)
            ET.SubElement(visual.find('material'),'emissive').text=color
        model,link=obstacle(world,'kavsak_araci',-7.5,-25,math.pi/2,True)
        car(link,'.25 .48 .60 1')
        slider(model,'1 0 0',15)
    if 'geri_cikis' in enabled:
        # Bay 7 on the west row is empty in the occupied-parking scenario.
        model,link=obstacle(world,'geri_cikan_arac',60.25,3.75,math.pi,True)
        car(link,'.76 .52 .11 1')
        slider(model,'-1 0 0',8.5)
    if 'tunel_isigi' in enabled:
        for index,y in enumerate((-29,-24,-19)):
            lamp=ET.SubElement(world,'light',type='point',name=f'tunel_lambasi_{index}')
            ET.SubElement(lamp,'pose').text=f'48 {y} 3.1 0 0 0'
            ET.SubElement(lamp,'diffuse').text='1 .73 .42 1'
            atten=ET.SubElement(lamp,'attenuation')
            for key,val in [('range','5'),('constant','.6'),('linear','.2'),('quadratic','.08')]:
                ET.SubElement(atten,key).text=val


def generate(start, scenarios=()):
    base=ET.parse(WORLDS/'test_alani.sdf',parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    world=base.find('world')
    world.remove(world.find("model[@name='yer_parkuru']"))
    ground=world.find("model[@name='ground_plane']")
    for size in ground.findall('.//plane/size'):
        size.text='190 130'
    for key in ('ambient','diffuse'):
        ground.find('.//material/'+key).text='0.23 0.32 0.21 1'
    x,y,yaw=STARTS[start]
    world.find("model[@name='robotaksi']/pose").text=f'{x} {y} 0.325 0 0 {math.radians(yaw)}'
    campus=ET.SubElement(world,'model',name='moduler_alan')
    ET.SubElement(campus,'static').text='true'
    link=ET.SubElement(campus,'link',name='altyapi')
    mesh_dir=WORLDS/'kampus'
    mesh_dir.mkdir(exist_ok=True)
    asphalt,paint,islands=layout()
    for key,(x,y,_) in STARTS.items():
        if not asphalt.covers(Point(x,y)):
            raise ValueError(f'Başlangıç yol dışında: {key}')
    if asphalt.geom_type != 'Polygon':
        raise ValueError('Yol ağı bağlı değil.')
    asphalt_name='asfalt'
    if 'cukur_yol' in scenarios:
        asphalt=asphalt.difference(pothole_ground(ground))
        asphalt_name='asfalt_cukurlu'
    for name,poly,height,color in [(asphalt_name,asphalt,.005,'0.095 0.105 0.12 1'),('boya',paint,.012,'0.95 0.95 0.90 1')]:
        mesh_file(mesh_dir/(name+'.stl'),poly)
        item=ET.SubElement(link,'visual',name=name)
        ET.SubElement(item,'pose').text=f'0 0 {height} 0 0 0'
        mesh=ET.SubElement(ET.SubElement(item,'geometry'),'mesh')
        ET.SubElement(mesh,'uri').text='kampus/'+name+'.stl'
        material(item,color)
    for i,poly in enumerate(islands):
        c=poly.centroid
        solid(link,f'ada_{i}',(c.x,c.y,.14,0,0,0),'cylinder',{'radius':'3.65','length':'0.28'},'0.37 0.43 0.29 1')
    for x in (44.65,51.35):
        solid(link,'tunel_duvar_'+str(x),(x,-24,1.65,0,0,0),'box',{'size':'0.35 14 3.3'},'0.49 0.51 0.52 1')
    solid(link,'tunel_tavan',(48,-24,3.45,0,0,0),'box',{'size':'7.05 14 0.3'},'0.36 0.40 0.42 1')
    crossing_signs(world)
    add_scenarios(world, scenarios)
    ET.indent(base)
    output=WORLDS/('moduler_alan.sdf' if start=='ana_halka' else f'moduler_{start}.sdf')
    if scenarios:
        suffix = 'tum_senaryolar' if set(scenarios)==set(SCENARIOS) else '_'.join(sorted(set(scenarios)))
        output = output.with_stem(output.stem+'_'+suffix)
    base.write(output,encoding='utf-8',xml_declaration=True)
    print(output)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',choices=STARTS,default='ana_halka')
    parser.add_argument('--scenarios', nargs='+', choices=(*SCENARIOS,'all'),default=[])
    args=parser.parse_args()
    generate(args.start, SCENARIOS if 'all' in args.scenarios else args.scenarios)
