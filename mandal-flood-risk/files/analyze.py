"""Reproduce the Mandal screening outputs from the included local inputs."""
import csv
import heapq
import json
import os
from pathlib import Path
from xml.etree import ElementTree as ET

import matplotlib
matplotlib.use('Agg')
import matplotlib.patheffects as pe
from matplotlib import font_manager, pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np
from pyproj import Transformer
import rasterio as rio
from rasterio.features import geometry_mask
from rasterio.plot import plotting_extent
from rasterio.warp import Resampling, reproject
from scipy.ndimage import median_filter, label, generate_binary_structure
import shapely as sh
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import nearest_points, unary_union

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
DATE = '2026-12-14'
OSM = 'https://www.openstreetmap.org'
DEM = 'https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM'
JETRO = 'https://www.jetro.go.jp/ext_images/world/asia/in/industrial_park/pdf/Mandal_202504.pdf'
SSNNL = 'https://demo.ssnnl.in/branch-canals.aspx'
WEST_CHANNEL = '西側水路（名称未確認）'
TENDER = 'https://tenders.infralens.in/tender/10-of-2026-27-348461'
JRC = 'https://source.coop/nlebovits/jrc-glofas'
UKARDI = 'https://www.mapsofindia.com/pincode/india/gujarat/ahmedabad/ukardi.html'
IMG = 'https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9'
forward = Transformer.from_crs(4326, 32643, always_xy=True).transform
reverse = Transformer.from_crs(32643, 4326, always_xy=True).transform
reference = Point(*forward(72.063992, 23.354649))
radius = reference.buffer(8000, quad_segs=96)
colors = {'estate':'#a10c57', 'canal':'#1152a4', 'river':'#07877c', 'other':'#4f7aa2',
          'water':'#78c7e7', 'section':'#333747', 'road':'#858088'}

def transform(project, geometry):
    return sh.transform(geometry, project, interleaved=False)

def get_json(path):
    return json.loads(path.read_text(encoding='utf-8'))

def georef_estate():
    c = get_json(DATA / 'estate_control.json')
    road_pdf = np.array(c['a'])
    satellite = np.array(c['b'])
    design = np.c_[road_pdf, np.ones(len(road_pdf))]
    affine = np.linalg.lstsq(design, satellite, rcond=None)[0]
    pix = np.array(c['pix'])
    img = np.c_[pix, np.ones(len(pix))] @ affine
    west,south,east,north = c['satellite_bounds']
    width,height = c['image_size']
    xy = np.c_[west+img[:,0]*(east-west)/width, north-img[:,1]*(north-south)/height]
    residual = design @ affine - satellite
    poly = transform(forward, Polygon(xy))
    assert poly.is_valid and poly.contains(reference)
    return poly, float(np.sqrt(np.mean(np.sum(residual**2, axis=1))))

def source_list(element_ids):
    return ' | '.join(f'{OSM}/way/{i}' for i in element_ids)

def read_vectors():
    snapshot = get_json(DATA / 'osm_snapshot.json')
    values = []
    roads = []
    for feature in snapshot['elements']:
        tags = feature['tags']
        if not feature.get('geometry'):
            continue
        coords = [(node['lon'],node['lat']) for node in feature['geometry']]
        ident = feature['id']
        if len(set(coords)) < 2:
            continue
        line = transform(forward, LineString(coords))
        waterway = tags.get('waterway')
        if waterway:
            orig = tags.get('name', '')
            typ = 'canal' if waterway == 'canal' else 'river' if waterway == 'river' else 'other'
            if orig.startswith('Kharaghoda'):
                key, name = 'K', 'Kharaghoda Branch Canal'
            elif orig.startswith('Zinjuwada') or orig.startswith('Zinzuwada'):
                key, name = 'Z', 'Zinzuwada Branch Canal'
            elif waterway == 'river':
                key, name = 'R', WEST_CHANNEL
            else:
                key, name = (orig or str(ident)), orig or f'無名水路 {ident} ({waterway})'
            values.append((key,name,typ,ident,line))
        elif coords[0] == coords[-1] and len(coords) >= 4 and (tags.get('natural') == 'water' or tags.get('landuse') == 'reservoir'):
            poly = transform(forward, Polygon(coords)).buffer(0)
            name = tags.get('name') or f'水面 {ident}'
            water = tags.get('water') or tags.get('landuse') or ''
            if water:
                name += f' ({water})'
            if not poly.is_empty:
                values.append((str(ident),name,'water',ident,poly))
        elif tags.get('highway') and (tags.get('ref') == 'SH7' or tags.get('highway') == 'primary'):
            roads.append((line,ident,tags))
    groups = {}
    for key,name,kind,ident,geometry in values:
        extent = reference.buffer(12000, quad_segs=96) if key=='Z' else radius
        if geometry.intersects(extent):
            groups.setdefault(key,[name,kind,[],[]])
            groups[key][2].append(ident)
            groups[key][3].append(geometry.intersection(extent))
    return {key:(name,kind,ids,unary_union(xs)) for key,(name,kind,ids,xs) in groups.items()}, roads

def native_mask(geometry, shape, affine):
    return geometry_mask([mapping(geometry)],shape,affine,invert=True)

def pixel_rect(affine, row, col):
    x0,y0 = affine*(col,row)
    x1,y1 = affine*(col+1,row+1)
    return box(x0,y1,x1,y0)

def cast(value):
    return '' if value is None or not np.isfinite(value) else round(float(value), 1)

def csv_file(name, fields, rows):
    with (ROOT / name).open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def primitives(g):
    if hasattr(g,'geoms'):
        for p in g.geoms:
            yield from primitives(p)
    elif not g.is_empty:
        yield g

def map_geometry(ax,g,**style):
    for part in primitives(g):
        if part.geom_type=='Polygon':
            ax.plot(*part.exterior.xy,**style)
        elif part.geom_type=='LineString':
            ax.plot(*part.xy,**style)

def save_vectors(catalog):
    features = []
    ns='http://www.opengis.net/kml/2.2'
    ET.register_namespace('',ns)
    kml=ET.Element(f'{{{ns}}}kml')
    def add(parent,tag,value=None):
        child=ET.SubElement(parent,f'{{{ns}}}{tag}')
        child.text=value
        return child
    doc=add(kml,'Document')
    add(doc,'name','Mandal-Ukardi | 水系と標高調査')
    add(doc,'description','水系 © OpenStreetMap contributors (ODbL) | https://www.openstreetmap.org/copyright | 暫定境界 JETRO・Esri | 標高 Copernicus GLO-30')
    styles = {**colors,'point':'#bf342b'}
    folders={}
    group_names={'estate':'暫定境界','canal':'運河','river':'河川・水路','other':'その他水路','water':'水面','section':'地形断面','point':'標高の参照地点'}
    for kind in group_names:
        s=add(doc,'Style')
        s.set('id',kind)
        v=styles[kind].lstrip('#')
        col=v[4:6]+v[2:4]+v[0:2]
        line=add(s,'LineStyle')
        add(line,'color','ff'+col)
        add(line,'width','3' if kind in ('estate','section') else '2')
        poly=add(s,'PolyStyle')
        add(poly,'color','33'+col)
        icon=add(s,'IconStyle')
        add(icon,'color','ff'+col)
    for kind,name in group_names.items():
        folder=add(doc,'Folder')
        add(folder,'name',name)
        folders[kind]=folder
    def coords(parent,points):
        add(parent,'coordinates',' '.join(f'{x:.7f},{y:.7f},0' for x,y in points))
    def geom(parent,g):
        if hasattr(g,'geoms'):
            multi=add(parent,'MultiGeometry')
            for part in g.geoms:
                geom(multi,part)
        elif g.geom_type=='Polygon':
            poly=add(parent,'Polygon')
            coords(add(add(poly,'outerBoundaryIs'),'LinearRing'),g.exterior.coords)
            for hole in g.interiors:
                coords(add(add(poly,'innerBoundaryIs'),'LinearRing'),hole.coords)
        elif g.geom_type=='LineString':
            line=add(parent,'LineString')
            add(line,'tessellate','1')
            coords(line,g.coords)
        elif g.geom_type=='Point':
            coords(add(parent,'Point'),g.coords)
    for name,kind,utmg,description in catalog:
        g=sh.orient_polygons(transform(reverse,utmg))
        pm=add(folders[kind],'Placemark')
        add(pm,'name',name)
        add(pm,'styleUrl','#'+kind)
        add(pm,'description',description)
        geom(pm,g)
        features.append({'type':'Feature','geometry':mapping(g),'properties':{'name':name,'kind':kind,'description':description}})
    (ROOT/'features.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False),encoding='utf-8')
    tree=ET.ElementTree(kml)
    ET.indent(tree)
    tree.write(ROOT/'mandal_ukardi.kml',encoding='utf-8',xml_declaration=True)

def fig_title(fig,title,subtitle,footer):
    fig.text(.055,.948,title,fontsize=23,weight='bold',color='#172c43')
    fig.text(.056,.904,subtitle,fontsize=11,color='#334c61')
    fig.text(.056,.037,footer,fontsize=8,color='#415767',linespacing=1.5)

def configure_font():
    paths=[os.environ.get('MANDAL_JP_FONT'), 'C:/Windows/Fonts/YuGothM.ttc',
           '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
           '/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc']
    for path in paths:
        if path and Path(path).exists():
            font_manager.fontManager.addfont(path)
            plt.rcParams['font.family']=font_manager.FontProperties(fname=path).get_name()
            break
    else:
        raise RuntimeError('日本語フォントのパスを環境変数 MANDAL_JP_FONT に指定してください。')
    plt.rcParams.update({'axes.unicode_minus':False,'axes.edgecolor':'#9faab5',
                         'axes.labelcolor':'#233c50','xtick.color':'#526878','ytick.color':'#526878',
                         'text.color':'#172c43'})

def map_bounds(ax,bounds,scale):
    left,right,bottom,top=bounds
    ax.set(xlim=(left,right),ylim=(bottom,top),aspect='equal',xticks=[],yticks=[])
    x=left+(right-left)*.065
    y=bottom+(top-bottom)*.065
    ax.plot([x,x+scale],[y,y],c='#152f44',lw=3,path_effects=[pe.withStroke(linewidth=5,foreground='white')],zorder=13)
    ax.text(x+scale/2,y+(top-bottom)*.018,f'{scale/1000:g} km',ha='center',fontsize=8,zorder=13,path_effects=[pe.withStroke(linewidth=2,foreground='white')])
    ax.annotate('N',(.935,.83),(.935,.94),xycoords='axes fraction',ha='center',va='center',weight='bold',
                arrowprops={'arrowstyle':'<-','color':'#172c43','lw':1.5},zorder=14,
                path_effects=[pe.withStroke(linewidth=2,foreground='white')])

def note(ax,p,text,offset=(8,6),**style):
    ax.annotate(text,p.coords[0],xytext=offset,textcoords='offset points',fontsize=8,weight='bold',zorder=15,
                path_effects=[pe.withStroke(linewidth=2.6,foreground='white')],**style)

def terrain_grid(dem_path,reference):
    cx,cy=reference.coords[0]
    size=680
    affine=rio.transform.from_origin(cx-10200,cy+10200,30,30)
    z=np.full((size,size),np.nan,dtype='float32')
    with rio.open(dem_path) as source:
        reproject(rio.band(source,1),z,dst_transform=affine,dst_crs='EPSG:32643',dst_nodata=np.nan,resampling=Resampling.bilinear)
    return z,affine

def spill_surface(z):
    """Lowest local escape elevation on the 8-neighbour DSM grid."""
    filled=z.copy()
    seen=~np.isfinite(z)
    queue=[]
    nr,nc=z.shape
    for r,c in np.argwhere(np.isfinite(z)):
        if r in (0,nr-1) or c in (0,nc-1):
            seen[r,c]=True
            heapq.heappush(queue,(float(z[r,c]),int(r),int(c)))
    while queue:
        level,r,c=heapq.heappop(queue)
        for dr,dc in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
            i,j=r+dr,c+dc
            if 0<=i<nr and 0<=j<nc and not seen[i,j]:
                seen[i,j]=True
                filled[i,j]=max(level,float(z[i,j]))
                heapq.heappush(queue,(float(filled[i,j]),i,j))
    return filled

def connect_low(z,affine,estate,channel,p,q):
    """Elevation threshold of a connected band on a three-cell median surface."""
    line=LineString([p,q])
    band=native_mask(line.buffer(600),z.shape,affine)
    corridor=z[band & np.isfinite(z)]
    start=native_mask(q.buffer(250).intersection(p.buffer(p.distance(q)-90)).difference(channel.buffer(60)),z.shape,affine)
    end=native_mask(p.buffer(250).intersection(estate),z.shape,affine)
    structure=generate_binary_structure(2,2)
    start &= band
    end &= band
    if not start.any() or not end.any():
        return None
    for height in range(int(np.floor(corridor.min())), int(np.ceil(corridor.max()))+1):
        labeled,_=label(band & (z<=height),structure)
        a=set(labeled[start])-{0}
        if a.intersection(set(labeled[end])-{0}):
            return height
    return None

def flood_stats(period,estate):
    with (rio.open(DATA/f'flood_{period}.tif') as source,
          rio.open(DATA/f'hazard-rp{period}.tif') as category,
          rio.open(DATA/'permanent-water.tif') as permanent,
          rio.open(DATA/'spurious-depths.tif') as spur):
        a=source.read(1)
        classes=category.read(1)
        affine=source.transform
        assert all(ds.transform==affine and ds.shape==source.shape and ds.crs==source.crs
                   for ds in (category,permanent,spur))
        assert source.nodata==-9999 and category.nodata==255
        assert np.all(np.isin(classes,[0,1,2,3,4,255]))
        assert np.array_equal((classes>=1) & (classes<=4),a>0)
        radius_mask=native_mask(transform(reverse,radius),source.shape,affine)
        regional_hist={str(i):int(np.sum(radius_mask & (classes==i))) for i in (0,1,2,3,4,255)}
        permanent_pixels=permanent.read(1)==1
        flagged_pixels=spur.read(1)==1
        estate_permanent=0
        estate_flagged=0
        classification={str(i):0 for i in (0,1,2,3,4,255)}
        margin=transform(reverse,estate.buffer(50))
        w=rio.windows.from_bounds(*margin.bounds,transform=affine)
        areas={'wet':0.,'missing':0.,'dry':0.,'buffer50_wet':0.}
        counts={'wet':0,'missing':0,'dry':0}
        maximum=None
        for row in range(int(w.row_off),int(np.ceil(w.row_off+w.height))):
            for col in range(int(w.col_off),int(np.ceil(w.col_off+w.width))):
                pixel=transform(forward,pixel_rect(affine,row,col))
                area=pixel.intersection(estate).area
                key='wet' if a[row,col]>0 else 'missing' if a[row,col]==source.nodata else 'dry'
                if area>0:
                    areas[key]+=area
                    counts[key]+=1
                    classification[str(classes[row,col])]+=1
                    estate_permanent+=int(permanent_pixels[row,col])
                    estate_flagged+=int(flagged_pixels[row,col])
                    if key=='wet':
                        maximum=max(maximum or 0,float(a[row,col]))
                if key=='wet':
                    areas['buffer50_wet']+=pixel.intersection(estate.buffer(50)).area
        assert abs(estate.area-areas['wet']-areas['dry']-areas['missing']) < 1.0
        wet_cells=[transform(forward,pixel_rect(affine,r,c)) for r,c in np.argwhere(a>0)]
        nearest_cell=min(wet_cells,key=estate.distance)
        nearest=estate.distance(nearest_cell)
        nearest_xy=reverse(*nearest_cell.centroid.coords[0])
        lon,lat=reverse(*reference.coords[0])
        point=float(next(source.sample([(lon,lat)]))[0])
        point_class=int(next(category.sample([(lon,lat)]))[0])
        return dict(areas=areas,counts=counts,classification=classification,
                    classification_nodata=int(category.nodata),regional_classification_8km=regional_hist,
                    estate_permanent_water_flags=estate_permanent,estate_spurious_depth_flags=estate_flagged,
                    max_depth=maximum,nearest=nearest,nearest_cell_center_lonlat=nearest_xy,
                    representative_class=point_class,representative_depth=None if point==source.nodata else point)

def main():
    configure_font()
    estate,residual=georef_estate()
    water,roads=read_vectors()
    dem_path=DATA/'dem_glo30.tif'
    z,aff=terrain_grid(dem_path,reference)
    smooth=median_filter(z,size=3)
    def heights(points):
        lon,lat=reverse([p.x for p in points],[p.y for p in points])
        with rio.open(dem_path) as source:
            return np.array([v[0] for v in source.sample(zip(lon,lat))])
    def height(pt):
        return float(heights([pt])[0])
    def approaching(g):
        return nearest_points(estate.boundary,g.boundary if g.geom_type in ('Polygon','MultiPolygon') else g)
    estates={}
    with rio.open(dem_path) as source:
        original=source.read(1)
        geom=transform(reverse,estate)
        for label_,shape in [('estate',geom),('buffer50',transform(reverse,estate.buffer(50)))]:
            mask=native_mask(shape,source.shape,source.transform)
            v=original[mask & (original!=source.nodata)]
            estates[label_]=dict(min=float(v.min()),max=float(v.max()),mean=float(v.mean()),median=float(np.median(v)),
                          p10=float(np.percentile(v,10)),p90=float(np.percentile(v,90)),cells=int(len(v)))
        index=np.unravel_index(np.argmin(np.where(native_mask(geom,source.shape,source.transform),original,np.inf)),original.shape)
        min_pt=Point(*forward(*source.xy(*index)))
    ranked=sorted(water,key=lambda k:approaching(water[k][3])[0].distance(approaching(water[k][3])[1]))
    villages={'Vithalapur':(Point(*forward(72.053884,23.364660)),OSM+'/node/617194918'),
              'Ukardi':(Point(*forward(72.08126308,23.33740621)),UKARDI)}
    catalog=[('工業団地（暫定境界）','estate',estate,JETRO+' | '+IMG)]
    fields=['種別','地点名・水系名','緯度_WGS84','経度_WGS84','暫定境界からの最短距離_m',
            'DSM標高_m_EGM2008','DSM標高差_m_団地平均比','FSL_m','MWL_m','運河底面標高_m','堤防天端標高_m','FGL_m','水位・造成高の状態',
            'JRC100年浸水重複_m2','JRC500年浸水重複_m2','情報源URL','確認日','判定区分','備考']
    rows=[]
    def row(kind,name,p=None,distance=None,value=None,source='',note='',status='推定（公開データの解析）',levels='',flood=None):
        coords=reverse(p.x,p.y) if p is not None else ('','')
        x,y=(round(a,6) if a!='' else a for a in coords)
        record=dict(zip(fields,[kind,name,y,x,round(distance) if distance is not None else '',
              cast(value),cast(value-estates['estate']['mean']) if value is not None else '',
              '','','','','',levels,
              cast(flood[100]['areas']['wet']) if flood else '',cast(flood[500]['areas']['wet']) if flood else '',
              source,DATE,status,note]))
        rows.append(record)
    flood={period:flood_stats(period,estate) for period in (100,500)}
    row('敷地','Mandal-Ukardi Industrial Estate（暫定範囲）',reference,0,estates['estate']['mean'],JETRO+' | '+IMG+' | '+DEM+' | '+JRC,
        '座標は依頼の代表点。標高は暫定境界内の面平均。FGLは未確認。JRC正値セルとの面積重複。','推定（暫定境界・DSM・洪水照合）','FGL未確認',flood)
    points={'代表点':reference,'団地内DSM最低セル':min_pt}
    points.update({name:p for name,(p,u) in villages.items()})
    for name,p in points.items():
        src=villages.get(name,(None,JETRO))[1]+' | '+DEM
        row('参照地点',name,p,p.distance(estate),height(p),src,'DSM画素。現況測量値との照合は未実施。')
        catalog.append((f'{name}  約{height(p):.0f} m','point',p,src+' | EGM2008 DSM'))
    waters={}
    for key in ranked:
        name,kind,ids,g=water[key]
        a,b=approaching(g)
        dist=a.distance(b)
        waters[key]={'name':name,'distance':dist,'latitude':reverse(b.x,b.y)[1],'longitude':reverse(b.x,b.y)[0],
                     'center_pixel':height(b),'area':g.area,'ids':ids}
        src=source_list(ids)
        if key in ('K','Z'):
            src+=' | '+SSNNL
        catalog.append((name,kind,g,src+' | 半径8 km内のOSM形状。公式名称は未確認。' if key=='R' else src))
        memo='水面外縁との最短点。標高は水域近傍の画素、地盤・水位とも未確認。' if kind=='water' else '流路中心線との最短点。中心線直上のDSMは水位・水路底・岸地盤を表さないため留保。'
        row(kind,name,b,dist,None,src,memo,'推定（OSM形状・暫定境界）','FSL・MWL・底面・天端未確認' if kind=='canal' else '')
    row('文献確認','Suraj–Dabhsar–Odhav–Solgam Drain',source=TENDER,note='Vithalapur Ch.25.450 km。最寄りの西側水路と同一と確認できる橋位置・公式線形は未確認。',
        status='ファクト（名称・入札上の測点）／未確認（座標・距離）')
    row('文献確認','GIDC 20 MLD 用水供給設備',source='https://jalaramprojects.in/water-supply/',note='施工実績はKharaghoda取水管・土堤式貯水池・ポンプ場を記載。設備座標と貯水池水位は未確認。',
        status='ファクト（施工者公表）／未確認（座標・水位）')
    sections=[]
    samples=[]
    road_union=unary_union([g for g,i,t in roads])
    for ident,k,alt in [('A','R',False),('B','K',False),('C','Z',False),('D','R',True)]:
        name,kind,ids,g=water[k]
        pa,pb=approaching(g) if not alt else nearest_points(estate.boundary,nearest_points(reference,g)[1])
        gap=pa.distance(pb)
        axis=LineString([pb,pa])
        dx,dy=(pa.x-pb.x)/gap,(pa.y-pb.y)/gap
        crossing=LineString([(pb.x-210*dx,pb.y-210*dy),(pa.x+180*dx,pa.y+180*dy)])
        d=np.unique(np.r_[np.linspace(0,crossing.length,int(crossing.length/28)+1),210,210+gap])
        pts=[crossing.interpolate(s) for s in d]
        zz=heights(pts)
        offsets=tuple(range(60,121,30)) if ident=='A' else tuple(range(90,181,30))
        bank=float(np.median(heights([axis.interpolate(s) for s in offsets])))
        bank_offset=(offsets[0]+offsets[-1])/2
        edge=height(pa)
        between=zz[(d>=270)&(d<=210+gap)]
        mask=between!=-9999
        lo,hi=float(between[mask].min()),float(between[mask].max())
        channel_crossings=[]
        for part in primitives(crossing.intersection(road_union)):
            if part.geom_type=='Point':
                s=crossing.project(part)
                if all(abs(s-t)>35 for t in channel_crossings):
                    channel_crossings.append(s)
        threshold=connect_low(smooth,aff,estate,g,pa,pb)
        for idx,(dist,point,elev) in enumerate(zip(d,pts,zz)):
            lon,lat=reverse(point.x,point.y)
            samples.append(dict(断面=ident,測点=idx,水路からの距離_m=round(dist-210,1),緯度=round(lat,7),経度=round(lon,7),
                                DSM標高_m=cast(elev),暫定敷地内=estate.covers(point)))
        rec=dict(ident=ident,key=k,short={'A':'西側水路・最短','B':'Kharaghoda・最短','C':'Zinzuwada・最短','D':'西側水路・中央部方向'}[ident],
                 gap=gap,bank=bank,bank_offset=bank_offset,bank_range=list((offsets[0],offsets[-1])),edge=edge,low=lo,high=hi,connect=threshold,road=channel_crossings,
                 px=d-210,z=zz,line=crossing,channel=pb,boundary=pa)
        sections.append(rec)
        catalog.append((f'断面 {ident} {name}','section',crossing,DEM+' | 水路から敷地方向。延長部分を含む。'))
        for short,p,v in [(f'近傍陸側（{offsets[0]}–{offsets[-1]} mの中央値）',axis.interpolate(bank_offset),bank),('境界',pa,edge)]:
            src=source_list(ids)+' | '+JETRO+' | '+DEM
            row('断面測点',f'{ident} {name}｜{short}',p,p.distance(estate.boundary),v,src,
                '標高はDSM。陸側中央値の座標は測点区間の中央。')
            catalog.append((f'{ident} {short}  約{v:.0f} m','point',p,src))
    fieldnames=['断面','測点','水路からの距離_m','緯度','経度','DSM標高_m','暫定敷地内']
    csv_file('profile_samples.csv',fieldnames,samples)
    csv_file('results.csv',fields,rows)
    save_vectors(catalog)
    screening=terrain_metrics(z,smooth,aff,estate)
    metrics=dict(date=DATE,estate_area_m2=estate.area,road_fit_residual_px=residual,estates=estates,
                 points={n:height(p) for n,p in points.items()},
                 water={k:waters[k] for k in ranked},flood=flood,terrain=screening,
                 sections=[{key:sec[key] for key in ('ident','key','short','gap','bank','bank_range','edge','low','high','connect','road')} for sec in sections])
    (ROOT/'metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
    elevation_figure(z,aff,estate,water,roads,sections,points,waters,estates['estate']['mean'])
    profile_figure(sections,estates['estate'])
    flood_figure(estate,water,flood)

def terrain_metrics(z,smooth,affine,estate):
    """Screen broad gradients and depressions in a 6 x 6 km local window."""
    x,y=reference.coords[0]
    inside=native_mask(estate,z.shape,affine)
    inner=native_mask(estate.buffer(500),z.shape,affine)
    rows,cols=np.indices(z.shape)
    xx=affine.c+(cols+.5)*affine.a
    yy=affine.f+(rows+.5)*affine.e
    masks={'北':yy>=y+abs(xx-x),'東':xx>=x+abs(yy-y),'南':yy<=y-abs(xx-x),'西':xx<=x-abs(yy-y)}
    surrounding={}
    for direction,mask in masks.items():
        v=smooth[inner & ~inside & mask]
        surrounding[direction]=dict(median=float(np.median(v)),p10=float(np.percentile(v,10)),p90=float(np.percentile(v,90)))
    row,col=rio.transform.rowcol(affine,x,y)
    local=smooth[row-100:row+100,col-100:col+100]
    deficit=spill_surface(local)-local
    candidates=deficit>=2
    connected,num=label(candidates,generate_binary_structure(2,2))
    big=np.bincount(connected.ravel())>=4
    big[0]=False
    low=np.zeros_like(z,dtype=bool)
    low[row-100:row+100,col-100:col+100]=big[connected]
    trend={}
    for distance in (1000,3000,7000):
        selected=(np.hypot(xx-x,yy-y)<=distance) & np.isfinite(smooth)
        slope=np.linalg.lstsq(np.c_[(xx[selected]-x)/1000,(yy[selected]-y)/1000,np.ones(selected.sum())],smooth[selected],rcond=None)[0]
        trend[distance]={'slope_m_per_km':float(np.hypot(*slope[:2])),
                         'downhill_deg':float(np.degrees(np.arctan2(-slope[0],-slope[1]))%360)}
    return dict(surrounding=surrounding,trend=trend,
                depression_area_inside_m2=int((low & inside).sum())*900,
                depression_area_within500m_m2=int((low & inner).sum())*900,
                max_local_inside=float(deficit[inside[row-100:row+100,col-100:col+100]].max()))

def overlays(ax,estate,water,roads=(),focus=False):
    for g,i,t in roads:
        if t.get('ref')=='SH7':
            map_geometry(ax,g,color=colors['road'],lw=.65,alpha=.7,zorder=5)
    for name,kind,ids,g in water.values():
        lw={'water':.65,'canal':1.3,'river':1.3,'other':.8}[kind]
        if focus and kind=='water':
            lw=.9
        if kind=='water':
            for poly in primitives(g):
                if poly.geom_type=='Polygon':
                    ax.fill(*poly.exterior.xy,color=colors[kind],alpha=.65,lw=0,zorder=3)
        else:
            map_geometry(ax,g,color=colors[kind],lw=lw,zorder=6,linestyle='--' if kind=='river' else '-',
                         path_effects=[pe.withStroke(linewidth=lw+1.2,foreground='#f4fbff',alpha=.85)])
    map_geometry(ax,estate,color=colors['estate'],lw=2.15,zorder=11,path_effects=[pe.withStroke(linewidth=3.65,foreground='white')])

def elevation_figure(z,aff,estate,water,roads,sections,points,waters,mean_elevation):
    fig=plt.figure(figsize=(14.4,8.1),facecolor='white')
    ax1=fig.add_axes([.055,.19,.39,.64])
    ax2=fig.add_axes([.462,.19,.30,.64])
    side=fig.add_axes([.770,.19,.208,.64])
    side.axis('off')
    cx,cy=reference.coords[0]
    levels=np.arange(26,55,2)
    cmap=ListedColormap(['#fff8e8','#fff0d5','#fde6bb','#fadba6','#f3ce8e','#eabc77','#dfa764',
                        '#d39153','#c47a46','#b0633a','#984e2f','#7f3d2a','#683126','#512722'])
    norm=BoundaryNorm(levels,cmap.N)
    for ax,bounds,scale,focus in [(ax1,(cx-8060,cx+8060,cy-8060,cy+10100),2000,False),
                                  (ax2,(cx-1850,cx+2180,cy-3250,cy+2120),500,True)]:
        m=ax.imshow(z,extent=plotting_extent(z,aff),cmap=cmap,norm=norm,interpolation='nearest')
        overlays(ax,estate,water,roads,focus)
        map_bounds(ax,bounds,scale)
        if not focus:
            map_geometry(ax,radius.boundary,color='#1c4960',lw=.65,ls=':',alpha=.65)
            boxline=box(cx-1850,cy-3250,cx+2180,cy+2120).boundary
            map_geometry(ax,boxline,color='#405263',lw=.85,ls=':',alpha=.9)
        for profile in sections:
            map_geometry(ax,profile['line'],color=colors['section'],lw=1.15,ls='-.',zorder=10,
                         path_effects=[pe.withStroke(linewidth=2,foreground='white')])
            midpoint=profile['line'].interpolate(.48,normalized=True)
            if (focus and profile['ident']!='C') or not focus:
                note(ax,midpoint,profile['ident'],(2,3))
        for name in ('代表点','Vithalapur','Ukardi'):
            p=points[name]
            r,c=rio.transform.rowcol(aff,p.x,p.y)
            v=z[r,c]
            ax.scatter(p.x,p.y,s=21,c=colors['estate'],edgecolor='white',linewidth=.7,zorder=13)
            if focus and name!='代表点':
                offset, alignment = ((-6,5),'right') if name=='Ukardi' else ((6,-8) if name=='Vithalapur' else (6,5),'left')
                note(ax,p,f'{name}  {v:.0f} m',offset,ha=alignment)
    for key,short,offset in [('K','Kharaghoda',(4,-12)),('Z','Zinzuwada',(-5,-12))]:
        item=waters[key]
        p=Point(*forward(item['longitude'],item['latitude']))
        note(ax1,p,short,offset,ha='right' if key=='Z' else 'left',color=colors['canal'])
    label_point=estate.representative_point()
    note(ax2,label_point,'団地平均 '+f'{mean_elevation:.0f} m',(12,-3),color=colors['estate'],
         arrowprops={'arrowstyle':'-','lw':.7,'color':colors['estate']})
    for sec,offset in [(sections[0],(-18,11)),(sections[1],(7,12))]:
        for point in (sec['channel'],sec['boundary']):
            ax2.scatter(point.x,point.y,s=22,color=colors['section'],edgecolor='white',linewidth=.8,zorder=16)
        gap_line=LineString([sec['channel'],sec['boundary']])
        map_geometry(ax2,gap_line,color=colors['section'],lw=1.7,zorder=14,
                     path_effects=[pe.withStroke(linewidth=3,foreground='white')])
        middle=gap_line.interpolate(.50 if sec['ident']=='A' else .63,normalized=True)
        label_='約150 m' if sec['ident']=='A' else f'約{sec["gap"]/1000:.2f} km'
        note(ax2,middle,label_,offset,ha='right' if sec['ident']=='A' else 'left',
             arrowprops={'arrowstyle':'-','lw':.7,'color':colors['section']})
    ax1.set_title('広域　8 km円と北西側の延長',loc='left',fontsize=11,pad=7,weight='bold')
    ax2.set_title('敷地周辺　断面と水系',loc='left',fontsize=11,pad=7,weight='bold')
    side.text(0,1,'工業団地の平均標高',weight='bold',fontsize=11,va='top')
    side.text(0,.927,f'{mean_elevation:.0f} m',fontsize=25,weight='bold',color=colors['estate'],va='top')
    side.text(0,.810,'水路までの距離と周辺陸地の標高',weight='bold',fontsize=10,va='center')
    labels=[WEST_CHANNEL,'Kharaghoda Branch Canal','Zinzuwada Branch Canal']
    for y,sec,label_ in zip((.735,.585,.435),sections[:3],labels):
        distance=sec['gap']
        d=f'約{round(distance/10)*10} m' if distance<1000 else f'約{distance/1000:.2f} km'
        side.text(0,y,label_,fontsize=9.5,weight='bold',va='center',
                  color=colors['river'] if sec['key']=='R' else colors['canal'])
        side.text(0,y-.054,f"{d}   ｜   陸側 約{sec['bank']:.1f} m",fontsize=9.4,va='center')
    legend=[
        Line2D([0],[0],color=colors['estate'],lw=2,label='工業団地の境界（暫定）'),
        Line2D([0],[0],color=colors['canal'],lw=2,label='運河中心線'),
        Line2D([0],[0],color=colors['river'],lw=2,ls='--',label='西側水路中心線'),
        Patch(color=colors['water'],label='OSM水面'),
        Line2D([0],[0],color=colors['road'],lw=1,label='州道SH7（OSM）'),
        Line2D([0],[0],color=colors['section'],lw=1,ls='-.',label='地形断面 A–D')]
    side.legend(handles=legend,loc='upper left',bbox_to_anchor=(-.045,.331),frameon=False,fontsize=8.7,labelspacing=.42)
    bar=fig.add_axes([.077,.136,.635,.022])
    fig.colorbar(m,cax=bar,orientation='horizontal',ticks=np.arange(26,55,4),extend='both')
    bar.set_xlabel('地表面標高（m、EGM2008）',labelpad=3,fontsize=9)
    fig_title(fig,'マンダル工業団地と周辺水系の標高',
              '距離は暫定境界から水路中心線までの最短値。陸側標高は水路から60～180 mのDSM測点の中央値（断面A–C）。',
              '水系 © OpenStreetMap contributors／境界 JETRO（2025年4月）・Esri World Imagery／距離 WGS 84 / UTM 43N\n'
              'produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.')
    fig.savefig(ROOT/'elevation.png',dpi=240)
    plt.close(fig)

def profile_figure(sections,estat):
    fig,axes=plt.subplots(2,2,figsize=(14.4,8.1),facecolor='white')
    fig.subplots_adjust(left=.08,right=.96,top=.82,bottom=.13,wspace=.18,hspace=.52)
    yy=[v for s in sections for v in s['z'] if v>-999]
    ylim=(np.floor(min(yy)/2)*2-1,np.ceil(max(yy)/2)*2+1)
    for ax,s in zip(axes.flat,sections):
        x,zz=s['px'],s['z']
        d=s['gap']
        ax.plot(x,zz,color='#114965',lw=1.65,label='地表面（DSM）')
        ax.axhline(estat['mean'],color='#a10c57',alpha=.65,linewidth=1,linestyle=':')
        ax.axvline(0,color='#1152a4',lw=1.2,label='水路中心線')
        ax.axvline(d,color='#a10c57',lw=1.2,label='暫定境界')
        for road in s['road']:
            if abs(road-210)>35:
                ax.axvline(road-210,color='#858088',lw=.9,ls='--',zorder=1)
        ax.plot(s['bank_offset'],s['bank'],'o',color='#ab6216',mec='white',mew=.65,ms=6,zorder=9,label='陸側地表面の中央値')
        ax.grid(axis='y',alpha=.25)
        ax.set(xlim=(min(x),max(x)),ylim=ylim,ylabel='地表面標高（m）')
        ax.set_title(f"{s['ident']}   {s['short']}  ／  境界まで {d/1000:.2f} km",loc='left',fontsize=11,weight='bold',pad=6)
        ax.set_xlabel('水路中心からの距離（m）　→ 団地方向',fontsize=8)
    handles=[
        Line2D([0],[0],color='#114965',label='地表面（DSM）'),
        Line2D([0],[0],color='#1152a4',label='水路中心線'),
        Line2D([0],[0],color='#a10c57',label='暫定境界'),
        Line2D([0],[0],color='#a10c57',linestyle=':',label='敷地のDSM平均'),
        Line2D([0],[0],color='#858088',linestyle='--',label='主要道路の横断（OSM）'),
        Line2D([0],[0],marker='o',color='#ab6216',lw=0,label='水路近傍陸側の中央値')]
    fig.legend(handles=handles,loc='upper left',bbox_to_anchor=(.065,.890),ncol=6,frameon=False,fontsize=8.5)
    fig_title(fig,'運河・西側水路から工業団地への地形断面',
              'A–Cは暫定境界との最短線。Dは西側水路から代表点側を確認する補足断面。全図で縦軸を統一。',
              '標高 Copernicus GLO-30（約30 m、EGM2008）／水路・道路 © OpenStreetMap contributors／境界 JETRO・Esri。\n'
              '運河水位・運河底・堤防天端は未確認。道路横断の標高差には構造物と画素の影響が含まれる。')
    fig.savefig(ROOT/'profiles.png',dpi=240)
    plt.close(fig)

def flood_figure(estate,water,flood):
    fig=plt.figure(figsize=(14.4,8.1),facecolor='white')
    cx,cy=reference.coords[0]
    for period,left in [(100,.095),(500,.530)]:
        ax=fig.add_axes([left,.205,.36,.61])
        with rio.open(DATA/f'flood_{period}.tif') as source, rio.open(DATA/'permanent-water.tif') as permanent:
            a=source.read(1)
            result=np.zeros(a.shape,dtype=np.uint8)
            wet=a>0
            result[wet]=np.digitize(a[wet],[.2,.5,1.0])+2
            result[~wet & (permanent.read(1)==1)]=1
            values=np.zeros((360,360),dtype=np.uint8)
            transform_=rio.transform.from_origin(cx-8100,cy+8100,45,45)
            reproject(result,values,src_transform=source.transform,src_crs=source.crs,dst_transform=transform_,
                      dst_crs='EPSG:32643',resampling=Resampling.nearest)
        palette=ListedColormap(['#f3f4f6','#98acbd','#a5dff0','#62bad8','#247ba8','#13406a'])
        ax.imshow(values,extent=plotting_extent(values,transform_),cmap=palette,vmin=-.5,vmax=5.5,interpolation='nearest')
        map_geometry(ax,radius.boundary,color='#748391',lw=.75,ls=':')
        for key in ('K','Z','R'):
            name,kind,ids,g=water[key]
            map_geometry(ax,g,color=colors[kind],lw=1,ls='--',alpha=.76)
        map_geometry(ax,estate,color=colors['estate'],lw=2,zorder=11,path_effects=[pe.withStroke(linewidth=3.6,foreground='white')])
        ax.scatter(reference.x,reference.y,c=colors['estate'],s=16,edgecolor='white',linewidth=.6,zorder=13)
        map_bounds(ax,(cx-8100,cx+8100,cy-8100,cy+8100),2000)
        res=flood[period]
        ax.set_title(f'{period}年確率  ／  年超過確率 約{100/period:g}%',loc='left',fontsize=13,weight='bold',pad=7)
        classification=res['classification']
        ax.text(.0,-.058,f"敷地に交差する分類セル   Class 0: {classification['0']}   ／   NoData: {classification['255']}",
                transform=ax.transAxes,fontsize=8.8,weight='bold')
        ax.text(.0,-.096,f"浸水深が正のセルとの重複 {res['areas']['wet']/10000:.2f} ha",
                transform=ax.transAxes,fontsize=8.5)
    legend=[Patch(color=c,label=l) for c,l in zip(palette.colors,
                ['深さ値なし（NoData）','恒常水域（補助層）','0–0.2 m','0.2–0.5 m','0.5–1.0 m','1.0 m以上'])]
    legend.append(Line2D([0],[0],color=colors['estate'],lw=2,label='工業団地（暫定）'))
    fig.legend(handles=legend,loc='center',bbox_to_anchor=(.50,.104),ncol=7,frameon=False,fontsize=8.5)
    fig_title(fig,'マンダル工業団地の河川洪水ハザード',
              '地図はJRC / CEMS-GloFAS v2.1.2の浸水深。下段の集計は別配布の洪水分類（約90 m）と暫定敷地を照合。',
              '出典 European Commission Joint Research Centre / CEMS（Source Cooperative配布）／水系 © OpenStreetMap contributors／境界 JETRO・Esri。\n'
              '分類値 0 = 浸水なし、255 = NoData。NoDataの区域には運河・局地的な排水路・豪雨による内水の別途評価が必要。')
    fig.savefig(ROOT/'flood_hazard.png',dpi=240)
    plt.close(fig)

if __name__=='__main__':
    main()


