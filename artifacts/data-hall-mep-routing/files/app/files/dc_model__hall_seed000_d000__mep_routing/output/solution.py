#!/usr/bin/env python3
"""Deterministic IFC4 coordination model for Meridian Data Center Phase 1, Data Hall 1.

All plan data below are baked literals interpreted from the seven current
Revision 2, issued-for-construction sheets (2026-07-27). The script never opens
the drawings. A-101 controls plan position/facing; A-601 controls equipment
schedules and nonuniform bay sequences; A-602 note 1 governs pathway sizes/zones
and note 2 makes its General Construction Data the vertical-datum authority
where a section differs (its listed values agree with A-301); M-101/E-101 give
service entries and service-specific constraints; F-101 governs sprinkler
locations/coverage. Units are mm in IFC (placement Cartesian coordinates are
therefore stored in mm; translations supplied to SI-based placement-matrix
APIs would instead be in metres).
"""
import sys, os, math, json, logging, uuid
import ifcopenshell
import ifcopenshell.guid
import ifcopenshell.validate
if not ifcopenshell.version.startswith('0.8.4'):
    raise RuntimeError(f'Requires ifcopenshell 0.8.4; found {ifcopenshell.version}')

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'model.ifc')
# Project/drawing data (mm, measured from south-west internal corner at FF +/-0)
ROOM_X, ROOM_Y = 27000.0, 21000.0
FF, SLAB_TOP, SOFFIT = 0.0, -900.0, 3600.0
TILE = 600.0
CEILING_HEAD_Z, AISLE_HEAD_Z = 3575.0, 1890.0
ROW = {
 'A': {'tile_y':5, 'qty':22, 'n1':1, 'facing':'SOUTH','first':'D05','last':'AF05'},
 'B': {'tile_y':10,'qty':23, 'n1':2, 'facing':'NORTH','first':'D10','last':'AG10'},
 'C': {'tile_y':14,'qty':18, 'n1':1, 'facing':'SOUTH','first':'D14','last':'AF14'},
 'D': {'tile_y':19,'qty':23, 'n1':2, 'facing':'NORTH','first':'D19','last':'AG19'},
 'E': {'tile_y':23,'qty':22, 'n1':1, 'facing':'SOUTH','first':'D23','last':'AF23'},
 'F': {'tile_y':28,'qty':20, 'n1':2, 'facing':'NORTH','first':'D28','last':'AG28'},
}
# A-601 west-to-east sequence is encoded literally: C1/N1 rack bays, CU in-row
# cooling bay, SP empty bay, OMIT600 structural bay, and CA cross-aisle gap.
BAY_SEQUENCE={
 'A':[('C1',4),('CU',1),('C1',3),('N1',1),('C1',3),('CU',1),('CA',1),('C1',6),('SP',1),('CU',1),('C1',5)],
 'B':[('C1',4),('CU',1),('C1',5),('N1',2),('CU',1),('CA',1),('C1',7),('SP',1),('CU',1),('C1',5)],
 'C':[('C1',3),('CU',1),('C1',6),('OMIT600',2),('CU',1),('CA',1),('N1',1),('C1',4),('CU',1),('SP',1),('C1',1),('OMIT600',2),('C1',3)],
 'D':[('C1',4),('CU',1),('C1',3),('N1',2),('C1',2),('CU',1),('CA',1),('C1',7),('SP',1),('CU',1),('C1',5)],
 'E':[('C1',4),('CU',1),('C1',5),('N1',1),('C1',1),('CU',1),('CA',1),('C1',6),('SP',1),('CU',1),('C1',5)],
 'F':[('C1',4),('CU',1),('C1',5),('OMIT600',2),('CU',1),('CA',1),('N1',2),('C1',5),('SP',1),('OMIT600',1),('CU',1),('C1',4)],
}
# A-101 note 5: each row's cross-aisle east edge is common; west edge steps
# with the scheduled bay accumulation. The plan/tile endpoints resolve that edge
# to x=11,400 mm (A-601 last-tile addresses independently check the sequence).
CROSS_AISLE_EAST_X=11400.0
for r in ROW.values():
    r['y0']=(r['tile_y']-1)*TILE
    r['cy']=r['y0']+600.0
# Grid-column/tile-code conversion: A=0, ..., Z=25, AA=26, etc.
def tile_col_index(code):
    n=0
    for ch in code:
        n=n*26+(ord(ch.upper())-64)
    return n-1
def tile_col_code(index):
    n=int(index)+1; out=''
    while n:
        n,rem=divmod(n-1,26)
        out=chr(65+rem)+out
    return out
# Columns, six 600 x 600 shafts from FF to soffit (A-101/A-301/F-101).
COLS=[(8400.,8400.),(16800.,8400.),(25200.,8400.),(8400.,16800.),(16800.,16800.),(25200.,16800.)]

f=ifcopenshell.file(schema='IFC4')
# Stable IFC GlobalIds: geometry and identifiers are reproducible across runs.
_GUID_NAMESPACE=uuid.UUID('58da0329-1fb0-4d63-9c43-c95ca22ea92c')
_GUID_COUNTER=0
def guid():
    global _GUID_COUNTER
    _GUID_COUNTER+=1
    return ifcopenshell.guid.compress(uuid.uuid5(_GUID_NAMESPACE,str(_GUID_COUNTER)).hex)
def pt2(x,y): return f.createIfcCartesianPoint((float(x),float(y)))
def pt3(x,y,z): return f.createIfcCartesianPoint((float(x),float(y),float(z)))
def direction(v): return f.createIfcDirection(tuple(float(x) for x in v))
def axis2d(): return f.createIfcAxis2Placement2D(pt2(0,0), direction((1,0)))
def axis3d(loc=(0,0,0), z=(0,0,1), x=(1,0,0)):
    return f.createIfcAxis2Placement3D(pt3(*loc), direction(z), direction(x))
def local_placement(loc, z=(0,0,1), x=(1,0,0)):
    return f.createIfcLocalPlacement(None, axis3d(loc,z,x))

# IFC project context and mm-based units.
owner=None
length_unit=f.createIfcSIUnit(None,'LENGTHUNIT','MILLI','METRE')
area_unit=f.createIfcSIUnit(None,'AREAUNIT',None,'SQUARE_METRE')
volume_unit=f.createIfcSIUnit(None,'VOLUMEUNIT',None,'CUBIC_METRE')
angle_unit=f.createIfcSIUnit(None,'PLANEANGLEUNIT',None,'RADIAN')
units=f.createIfcUnitAssignment([length_unit,area_unit,volume_unit,angle_unit])
origin=axis3d()
ctx=f.createIfcGeometricRepresentationContext('Model','Model',3,1e-5,origin,None)
bodyctx=f.createIfcGeometricRepresentationSubContext('Body','Model',None,None,None,None,ctx,None,'MODEL_VIEW',None)
project=f.createIfcProject(guid(),owner,'Meridian Data Center - Phase 1 (MDC-2026-014)',None,None,None,None,[ctx],units)
site=f.createIfcSite(guid(),owner,'Meridian Digital Infrastructure',None,None,local_placement((0,0,0)),None,None,'ELEMENT',None,None,None,None,None)
bldg=f.createIfcBuilding(guid(),owner,'Data Hall 1',None,None,local_placement((0,0,0)),None,'ELEMENT',None,None,None)
storey=f.createIfcBuildingStorey(guid(),owner,'Finished Floor Level ±0',None,None,local_placement((0,0,0)),None,None,'ELEMENT',0.0)
space=f.createIfcSpace(guid(),owner,'Data Hall 1','27000 x 21000 mm; FF ±0; soffit +3600',None,local_placement((0,0,0)),None,None,'ELEMENT','INTERNAL',0.0)
under_space=f.createIfcSpace(guid(),owner,'Underfloor Plenum','Usable below-F.F. routing zone; top of structural slab -900',None,local_placement((0,0,-900)),None,None,'ELEMENT','INTERNAL',-900.0)
plenum_space=f.createIfcSpace(guid(),owner,'Overhead MEP Plenum','Clear routing zone +2600 to sprinkler stand-off',None,local_placement((0,0,2600)),None,None,'ELEMENT','INTERNAL',2600.0)
def agg(parent, children, name):
    f.createIfcRelAggregates(guid(),owner,name,None,parent,children)
agg(project,[site],'Project Site'); agg(site,[bldg],'Site Building'); agg(bldg,[storey],'Building Levels')
agg(storey,[space,under_space,plenum_space],'Data Hall Spaces')

products=[]
# helpers for 2-D-profile, extruded-solid geometry. All profile coordinates are 2-D.
def add_pset(obj, name, props):
    hp=[]
    for key,val in props.items():
        if val is None: continue
        if isinstance(val,bool): nv=f.createIfcBoolean(val)
        elif isinstance(val,int): nv=f.createIfcInteger(val)
        elif isinstance(val,float): nv=f.createIfcReal(float(val))
        else: nv=f.createIfcLabel(str(val))
        hp.append(f.createIfcPropertySingleValue(key,None,nv,None))
    ps=f.createIfcPropertySet(guid(),owner,name,None,hp)
    f.createIfcRelDefinesByProperties(guid(),owner,None,None,[obj],ps)
    return ps

def profile_rect(w,h,name='Rect'):
    return f.createIfcRectangleProfileDef('AREA',name,axis2d(),float(w),float(h))
def profile_circle(d,name='Circle'):
    return f.createIfcCircleProfileDef('AREA',name,axis2d(),float(d)/2.0)
def make_solid(profile,depth,centered=False):
    # Box product placements are at their footprint/volume centre; offset the local
    # extrusion down by half-depth so physical z extents remain exactly z0..z1.
    pos=(0,0,-float(depth)/2.0) if centered else (0,0,0)
    return f.createIfcExtrudedAreaSolid(profile,axis3d(pos),direction((0,0,1)),float(depth))
def add_representation(obj, solids):
    rep=f.createIfcShapeRepresentation(bodyctx,'Body','SweptSolid',solids)
    obj.Representation=f.createIfcProductDefinitionShape(None,None,[rep])

def base_element(cls,name,tag,loc,placement_z=(0,0,1),placement_x=(1,0,0),predef=None,objtype=None,description=None):
    pl=local_placement(loc,placement_z,placement_x)
    # IFC4 rooted element layout uses PredefinedType as final attribute.
    obj=f.create_entity(cls,GlobalId=guid(),OwnerHistory=owner,Name=name,Description=description,
                        ObjectType=objtype,ObjectPlacement=pl,Representation=None,Tag=tag,PredefinedType=predef)
    products.append(obj)
    return obj

def box(cls,name,tag,x0,x1,y0,y1,z0,z1,predef=None,objtype=None,rotation=0.0,description=None):
    if isinstance(rotation,str):
        description=rotation; rotation=0.0
    cx=(x0+x1)/2.0; cy=(y0+y1)/2.0; cz=(z0+z1)/2.0
    ang=math.radians(rotation); rx=(math.cos(ang),math.sin(ang),0)
    o=base_element(cls,name,tag,(cx,cy,cz),predef=predef,objtype=objtype,placement_x=rx,description=description)
    add_representation(o,[make_solid(profile_rect(x1-x0,y1-y0,name),z1-z0,centered=True)])
    add_pset(o,'Pset_DCM_Model',{'Role':objtype or name,'Tag':tag,'PlanX_mm':cx,'PlanY_mm':cy,'BottomElevation_mm':z0,'TopElevation_mm':z1})
    return o

def route_tier(z_mm):
    if z_mm < 0: return 'UNDERFLOOR'
    if z_mm < 2600: return 'BELOW_CLEAR_HEIGHT'
    if z_mm <= 3600: return 'CLEAR_HEIGHT_BAND'
    return 'ABOVE_SOFFIT'

def route_element(service, idx, start, end, width, height, circ=None, circuit='Main', extra=None):
    x1,y1,z1=start; x2,y2,z2=end
    dx,dy,dz=x2-x1,y2-y1,z2-z1
    L=math.sqrt(dx*dx+dy*dy+dz*dz)
    if L<1e-6: raise ValueError('zero route segment')
    # Route centerline must be one axis-aligned straight segment.
    if sum(abs(v)>1e-6 for v in (dx,dy,dz))!=1: raise ValueError((start,end))
    if abs(dx)>0: d=(1 if dx>0 else -1,0,0); ref=(0,d[0],0)
    elif abs(dy)>0: d=(0,1 if dy>0 else -1,0); ref=(-d[1],0,0)
    else: d=(0,0,1 if dz>0 else -1); ref=(1,0,0)
    # For horizontal segments local profile Y is global +Z; profile width lies across the route.
    if d[0]: zaxis=d; xaxis=ref
    elif d[1]: zaxis=d; xaxis=ref
    else: zaxis=d; xaxis=ref
    mid=(x1,y1,z1)
    if service=='CHW':
        o=base_element('IfcPipeSegment',f'CHW {circuit} Segment {idx:03d}',f'CHW-{circuit}-{idx:03d}',mid,zaxis,xaxis,'RIGIDSEGMENT','CHW Pipe',f'Underfloor insulated DN100 {circuit}')
        prof=profile_circle(width,f'DN100 jacketed OD {CHW_OUTER_OD:.1f} mm')
        section_w=width; section_h=width
    elif service=='TELECOM':
        o=base_element('IfcCableCarrierSegment',f'Telecom tray segment {idx:03d}',f'CT-{idx:03d}',mid,zaxis,xaxis,'CABLETRAYSEGMENT','Telecom Cable Tray', '683 x 127 ladder cable tray')
        prof=profile_rect(width,height,'CT-1 683 x 127'); section_w,section_h=width,height
    elif service=='POWER':
        o=base_element('IfcCableSegment',f'Power busway segment {idx:03d}',f'BW-{idx:03d}',mid,zaxis,xaxis,'BUSBARSEGMENT','Power Busway','128 x 147 busway')
        prof=profile_rect(width,height,'BW-1 128 x 147'); section_w,section_h=width,height
    add_representation(o,[make_solid(prof,L)])
    zlo=min(z1,z2); zhi=max(z1,z2)
    props={'Service':service,'Circuit':circuit,'SegmentType':'STRAIGHT','SegmentIndex':idx,
           'StartX_mm':x1,'StartY_mm':y1,'StartZ_mm':z1,
           'EndX_mm':x2,'EndY_mm':y2,'EndZ_mm':z2,'CenterlineLength_mm':L,'Elevation_mm':(z1+z2)/2,
           'SectionWidth_mm':section_w,'SectionHeight_mm':section_h,'TopElevation_mm':zhi+section_h/2 if service!='CHW' else zhi+width/2,
           'BottomElevation_mm':zlo-section_h/2 if service!='CHW' else zlo-width/2,
           'InsulationThickness_mm':CHW_INSULATION if service=='CHW' else 0.0,
           'BarePipeOD_mm':CHW_BARE_OD if service=='CHW' else 0.0,
           'JacketRadialAllowance_mm':CHW_JACKET_RADIAL_ALLOWANCE if service=='CHW' else 0.0,
           'InsulatedOuterDiameter_mm':CHW_OUTER_OD if service=='CHW' else 0.0,
           'MaxSupportSpacing_mm':1500 if service=='POWER' else 0,'RouteZone':'UNDERFLOOR' if zlo<0 else 'OVERHEAD','Tier':route_tier((z1+z2)/2.0)}
    if extra: props.update(extra)
    add_pset(o,'Pset_DCM_Service',props)
    add_pset(o,'Pset_DCM_Model',{'Role':service,'Circuit':circuit,'Tag':o.Tag,'Elevation_mm':(z1+z2)/2})
    return o

def create_system(name,typ,objs):
    s=f.createIfcDistributionSystem(guid(),owner,name,None,'MEP service network',name,typ)
    f.createIfcRelAssignsToGroup(guid(),owner,name,None,objs,None,s)
    return s

# Background: 35 mm access floor on 600 mm tile grid; 900 mm raised-floor plenum.
slab=box('IfcSlab','Structural slab','SLAB-01',0,ROOM_X,0,ROOM_Y,-1100,-900,'BASESLAB','Structural Slab','Top at -900 per A-602 General Construction Data; 200 mm thickness assumed')
add_pset(slab,'Pset_DCM_Construction',{'Role':'Structural Slab','TopElevation_mm':-900,'AssumedThickness_mm':200,'Assumption':'Bottom elevation not scheduled; 200 mm placeholder'})
# Ceiling underside at +3600; 200 mm assumed structural thickness above soffit.
ceiling=box('IfcSlab','Ceiling structural slab','CEILING-01',0,ROOM_X,0,ROOM_Y,3600,3800,'ROOF','Ceiling Slab','Soffit +3600 per A-602; thickness assumed 200 mm')
add_pset(ceiling,'Pset_DCM_Construction',{'Role':'Ceiling Slab','SoffitElevation_mm':3600,'AssumedThickness_mm':200,'Assumption':'Ceiling slab thickness not scheduled'})
for iy in range(35):
    for ix in range(45):
        box('IfcSlab',f'Access floor tile {ix+1:02d}-{iy+1:02d}',f'AF-{ix+1:02d}-{iy+1:02d}',ix*TILE,(ix+1)*TILE,iy*TILE,(iy+1)*TILE,-35,0,'FLOOR','Access Floor Tile')
# Columns are full clear height, not routed through; columns assumed 600 x 600 per plan graphic.
for i,(cx,cy) in enumerate(COLS,1):
    box('IfcColumn',f'Structural column {i:02d}',f'COL-{i:02d}',cx-300,cx+300,cy-300,cy+300,0,3600,'COLUMN','Structural Column')

# Cabinet rows. A-601 sequence is accumulated exactly; schedule widths and omitted
# bays are retained instead of being redistributed to a uniform pitch.
RACKS=[]; INROW=[]
for row,meta in ROW.items():
    y0=meta['y0']; face=meta['facing']; x=1800.0; bay=0; cu=0; n1=0
    first_addr=None; last_addr=None
    for token,count in BAY_SEQUENCE[row]:
        if token=='CA':
            gap=CROSS_AISLE_EAST_X-x
            if gap<=0: raise RuntimeError(f'Invalid CA location in row {row}: x={x}')
            x+=gap
        elif token=='CU':
            cu+=1; tag=f'CRAH-{row}{cu:02d}'
            cr=box('IfcUnitaryEquipment',f'In-row CRAH {tag}',tag,x,x+600.0,y0,y0+1200.0,0,2000,
                   'AIRCONDITIONINGUNIT','CRAH',rotation=0 if face=='NORTH' else 180)
            add_pset(cr,'Pset_DCM_CRAH',{'Placement':'IN_ROW','ServesRow':row,'Capacity_kW':50.0,
                'Airflow_m3h':9000,'Width_mm':600,'Depth_mm':1200,'Height_mm':2000,
                'FrontFacing':face,'Service':'CHILLED_WATER DN50','TileAddress':
                f'{tile_col_code(int(x//TILE))}{meta["tile_y"]:02d}'})
            INROW.append(cr); x+=600.0
        elif token in ('C1','N1'):
            w=600.0 if token=='C1' else 800.0
            if token=='N1': n1+=count
            for _ in range(count):
                bay+=1; tag=f'RACK-{row}{bay:02d}'
                if x+w>ROOM_X: raise RuntimeError(f'Row {row} rack extends beyond hall')
                rack=box('IfcFurniture',f'Server cabinet {tag}',tag,x,x+w,y0,y0+1200.0,0,2000,
                         'USERDEFINED','Rack',rotation=0 if face=='NORTH' else 180)
                address=f'{tile_col_code(int(math.floor(x/TILE+1e-9)))}{meta["tile_y"]:02d}'
                if first_addr is None: first_addr=address
                last_addr=address
                add_pset(rack,'Pset_DCM_Rack',{'Row':row,'Sequence':bay,'BayType':token,'Facing':face,
                    'TileAddress':address,'Width_mm':w,'Depth_mm':1200,'Height_mm':2000,'RU':42,
                    'Load_kg':1363,'DesignPower_kW':8.0,'FrontFaceDirection':face})
                RACKS.append(rack); x+=w
        elif token=='SP':
            x+=600.0*count
        elif token=='OMIT600':
            x+=600.0*count
        else:
            raise RuntimeError(f'Unknown A-601 sequence token {token}')
    if bay!=meta['qty'] or cu!=3 or n1!=meta['n1']:
        raise RuntimeError(f'A-601 quantity mismatch in row {row}: racks={bay}, N1={n1}, CUs={cu}')
    if len([p for p in RACKS if p.Tag.startswith(f'RACK-{row}')])!=meta['qty']:
        raise RuntimeError(f'Wrong rack count in row {row}')
    if first_addr!=meta['first'] or last_addr!=meta['last']:
        raise RuntimeError(f'A-601 endpoint mismatch in row {row}: {first_addr}/{last_addr}')

# A-601 lists PDU-01 at A05, but the A-101 plan places PDU-01 in the east
# PDU bank at the same x as PDU-03/PDU-05 (local AJ, x=21000 mm); the five
# other schedule addresses match their plan positions. A-101 controls plan
# placement, so geometry uses AJ05 and preserves the literal schedule address
# in Pset_DCM_PDU for audit. Confirm the apparent missing "J" on A-601.
PDU_SCHEDULE_TILES={'A':'A05','B':'AK10','C':'AJ14','D':'AK19','E':'AJ23','F':'AK28'}
PDU_TILES={'A':'AJ05','B':'AK10','C':'AJ14','D':'AK19','E':'AJ23','F':'AK28'}
PDUS=[]
for i,row in enumerate('ABCDEF',1):
    tilecode=PDU_TILES[row]; split=len(tilecode.rstrip('0123456789'))
    x0=tile_col_index(tilecode[:split])*TILE
    tile_row=int(tilecode[split:]); base_y=(tile_row-1)*TILE
    face=ROW[row]['facing']
    if face=='SOUTH': y0,y1=base_y,base_y+813.0
    else: y0,y1=base_y+1200.0-813.0,base_y+1200.0
    p=box('IfcElectricDistributionBoard',f'Power distribution unit PDU-{i:02d}',f'PDU-{i:02d}',
          x0,x0+762.0,y0,y1,0,1959,'USERDEFINED','PDU',rotation=0 if face=='NORTH' else 180)
    add_pset(p,'Pset_DCM_PDU',{'ServesRow':row,'TileAddress':tilecode,
        'SourceScheduleTileAddress':PDU_SCHEDULE_TILES[row],
        'TileAddressResolution':'A-101 plan placement governs; A-601 PDU-01 address A05 conflicts with plan east-bank position AJ05' if row=='A' else 'A-601 schedule address agrees with A-101 plan',
        'Rating_kVA':225,'Width_mm':762,'Depth_mm':813,'Height_mm':1959,
        'WorkingClear_mm':900,'DedicatedClearAbove_mm':1800,'FrontFacing':face})
    PDUS.append(p)
# Perimeter CRAHs at scheduled A-601 southwest tile corners B01/P01/AC01/AQ01.
PERIM=[]; PERIM_TILES=('B01','P01','AC01','AQ01')
for i,address in enumerate(PERIM_TILES,1):
    split=len(address.rstrip('0123456789')); x0=tile_col_index(address[:split])*TILE
    tile_row=int(address[split:]); y0=(tile_row-1)*TILE
    h=box('IfcUnitaryEquipment',f'Perimeter CRAH CRAH-{i:02d}',f'CRAH-{i:02d}',x0,x0+1200.0,y0,y0+900.0,
          0,2000,'AIRCONDITIONINGUNIT','CRAH',rotation=0)
    add_pset(h,'Pset_DCM_CRAH',{'Placement':'PERIMETER','TileAddress':address,'ServesRow':'PERIMETER',
        'Capacity_kW':100.0,'Airflow_m3h':20000,'Width_mm':1200,'Depth_mm':900,'Height_mm':2000,
        'FrontFacing':'NORTH','Service':'CHILLED_WATER DN100'})
    PERIM.append(h)

# Cold-aisle containment. Two roof panels per aisle; 55.5 mm thick, underside +2000, width 1400.
CONTAIN=[]
for aisle,yy in [('BC',7200.0),('DE',12600.0)]:
    for j,(xa,xb) in enumerate(((1830.,11770.),(12430.,23170.)),1):
        o=box('IfcBuildingElementProxy',f'Containment roof {aisle}-{j}',f'CAC-{aisle}-{j}',xa,xb,yy-700,yy+700,2000,2055.5,'ELEMENT','Containment Roof')
        add_pset(o,'Pset_DCM_Containment',{'ContainsRows':aisle,'RoofWidth_mm':1400,'RoofThickness_mm':55.5,'RoofUnderside_mm':2000,'RoofPanel':j,'Source':'A-602','PlanExtentBasis':'Inferred from A-101; panel lengths not dimensioned'})
        CONTAIN.append(o)
    # End/section doors, confined to clear 1200 mm aisle, at the panel ends/break.
    for j,xdoor in enumerate((1800.,11800.,12400.,23200.),1):
        d=box('IfcDoor',f'Containment access door {aisle}-{j}',f'DOOR-{aisle}-{j}',xdoor-30,xdoor+30,yy-600,yy+600,0,2055.5,'USERDEFINED','Containment Door')
        add_pset(d,'Pset_DCM_Containment',{'ContainsRows':aisle,'DoorThickness_mm':60,'DoorHeight_mm':2055.5,'Source':'A-602'})

# Ceiling sprinkler heads: 9 x 7 grid = 63; shifted at structural keep-outs (F-101).
# 1500 mm structural keep-out, ceiling deflector +3575, max grid spacing 4600.
xs=[1500.,4500.,7500.,10500.,13500.,16500.,19500.,22500.,25500.]
ys=[1500.,4500.,7500.,10500.,13500.,16500.,19500.]
head_xy=[]
for y in ys:
    for x in xs:
        hx,hy=x,y
        # F-101 requires interrupted heads to move clear, not disappear. Nearest 600-mm tile clear
        # location is used where the 1500-mm structural keep-out would be violated.
        near=[(cx,cy) for cx,cy in COLS if math.hypot(hx-cx,hy-cy)<1500.0]
        if near:
            cx,cy=near[0]
            # Preserve the nominal y-grid; shift along the row so relocation cannot
            # create an oversized horizontal sprinkler gap.
            candidates=[(hx+d,hy) for d in (600,-600,1200,-1200,1800,-1800)]
            candidates=[(a,b) for a,b in candidates if 1200<=a<=25800 and 1200<=b<=19800 and all(math.hypot(a-u,b-v)>=1500 for u,v in COLS)]
            if candidates: hx,hy=min(candidates,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
        head_xy.append((hx,hy))
# If a relocation duplicates another grid point, preserve 63 and shift to nearest clear 600 mm point.
for i,p in enumerate(head_xy):
    if head_xy.index(p)!=i:
        x,y=xs[i%len(xs)],ys[i//len(xs)]
        for dxy in ((600,0),(-600,0),(0,600),(0,-600),(1200,0),(-1200,0),(0,1200),(0,-1200)):
            q=(x+dxy[0],y+dxy[1])
            if 1200<=q[0]<=25800 and 1200<=q[1]<=19800 and q not in head_xy and all(math.hypot(q[0]-u,q[1]-v)>=1500 for u,v in COLS):
                head_xy[i]=q; break
assert len(set(head_xy))==63
for yy in ys:
    row_x=sorted(x for x,y in head_xy if y==yy)
    assert len(row_x)==9 and max(b-a for a,b in zip(row_x,row_x[1:]))<=4600
SPRINKLERS=[]
for i,(x,y) in enumerate(head_xy,1):
    s=box('IfcFireSuppressionTerminal',f'Ceiling sprinkler head {i:02d}',f'SPR-C-{i:02d}',x-25,x+25,y-25,y+25,3575,3600,'SPRINKLER','Sprinkler Head')
    add_pset(s,'Pset_DCM_Sprinkler',{'HeadType':'CEILING','DeflectorElevation_mm':3575,'SourceSheet':'F-101','CoverageArea_m2':20.9,'MaximumSpacing_mm':4600,'HeadCount':63})
    SPRINKLERS.append(s)
# 16 in-aisle heads: eight under each containment roof, deflector +1890.
AISLE_HEADS=[]
for aisle,yy in [('BC',7200.),('DE',12600.)]:
    for j,x in enumerate((2500.,5200.,7900.,10600.,13300.,16000.,18700.,21400.),1):
        s=box('IfcFireSuppressionTerminal',f'In-aisle sprinkler {aisle}-{j:02d}',f'SPR-I-{aisle}-{j:02d}',x-25,x+25,yy-25,yy+25,1875,1890,'SPRINKLER','In-aisle Sprinkler')
        add_pset(s,'Pset_DCM_Sprinkler',{'HeadType':'IN_AISLE','DeflectorElevation_mm':1890,'SourceSheet':'F-101','CoverageRule':'NFPA 13 10.2.7.4.2','ContainmentAisle':aisle})
        AISLE_HEADS.append(s)
SPRINKLERS+=AISLE_HEADS
assert len(RACKS)==128 and len(INROW)==18 and len(PERIM)==4 and len(PDUS)==6
assert len(SPRINKLERS)==79 and len(head_xy)==63 and len(AISLE_HEADS)==16

# Route coordinates. Telecom is overhead; the E-101 busway is placed in the usable underfloor
# plenum to maintain 300 mm separation from CT-1 at unavoidable plan crossings. CT-1 bottom/top
# +2740/+2867; busway bottom/top -833.5/-686.5; both remain clear of slab and access panels.
TRAY_Z=2803.5; BUS_Z=-760.0
# Plan entry marker on M-101/E-101 is at the west wall, tile row 17 centre.
SERVICE_ENTRY_X=0.0; SERVICE_ENTRY_Y=9900.0
# Keep the vertical service drop in the west service strip but off the
# serpentine's left return rail; sharing that rail would retrace and clash.
ENTRY_RISER_X=600.0
CHW_BARE_OD=114.3; CHW_INSULATION=25.4; CHW_OUTER_OD=168.3
CHW_JACKET_RADIAL_ALLOWANCE=(CHW_OUTER_OD-CHW_BARE_OD-2*CHW_INSULATION)/2.0
CHW_SUPPLY_Z=-250.0; CHW_RETURN_Z=-500.0
# Hard design-budget checks: A-602/A-301 overhead headroom and standoff,
# underfloor-panel separation, E-101 tray/busway separation, and the task's
# insulation allowance are verified from actual outside dimensions.
assert TRAY_Z-127.0/2.0 >= 2600.0
assert 3575.0-(TRAY_Z+127.0/2.0) >= 460.0
assert (TRAY_Z-127.0/2.0)-(BUS_Z+147.0/2.0) >= 300.0
assert CHW_OUTER_OD >= CHW_BARE_OD+2*CHW_INSULATION
assert (-35.0)-(CHW_SUPPLY_Z+CHW_OUTER_OD/2.0) >= 20.0
assert (-35.0)-(BUS_Z+147.0/2.0) >= 20.0
# M-101 calls for the next ASTM C585 jacketed size, OD 168.3 mm. This
# includes >=25.4 mm radial insulation plus 1.6 mm radial jacket allowance.
# ROW-service tracks remain within 2500 mm of each row; special y offsets clear full-height columns.
tray_y={'A':2400.,'B':5400.,'C':7200.,'D':10800.,'E':13200.,'F':15600.}

def route_points_tray():
    # Enter at the west-wall marker and rise to the south side of row F, then
    # serpentinely serve the six drawn rows only between their required endpoints.
    left,right=1800.0,20200.0
    pts=[(SERVICE_ENTRY_X,SERVICE_ENTRY_Y,TRAY_Z),(ENTRY_RISER_X,SERVICE_ENTRY_Y,TRAY_Z),
         (ENTRY_RISER_X,tray_y['F'],TRAY_Z),(left,tray_y['F'],TRAY_Z)]
    order=list('FEDCBA')
    for k,row in enumerate(order):
        endx=right if k%2==0 else left
        pts.append((endx,tray_y[row],TRAY_Z))
        if k<len(order)-1:
            nxt=order[k+1]
            pts.append((endx,tray_y[nxt],TRAY_Z))
            pts.append((left if k%2==0 else right,tray_y[nxt],TRAY_Z))
    return pts

def route_points_bus():
    # Busway runs below the raised floor: A-602 permits this zone. Its row
    # centreline passes under each PDU footprint, linking all six units/rows.
    left,right=1800.0,22400.0
    pts=[(SERVICE_ENTRY_X,SERVICE_ENTRY_Y,BUS_Z),(ENTRY_RISER_X,SERVICE_ENTRY_Y,BUS_Z),
         (ENTRY_RISER_X,ROW['F']['cy'],BUS_Z),(left,ROW['F']['cy'],BUS_Z)]
    order=list('FEDCBA')
    for k,row in enumerate(order):
        endx=right if k%2==0 else left
        pts.append((endx,ROW[row]['cy'],BUS_Z))
        if k<len(order)-1:
            nxt=order[k+1]
            pts.append((endx,ROW[nxt]['cy'],BUS_Z))
            pts.append((left if k%2==0 else right,ROW[nxt]['cy'],BUS_Z))
    return pts

def create_route(service, points, width, height=0.0, circuit='Main'):
    # Collapse redundant collinear points so each straight direction change has one elbow.
    clean=[]
    for p in points:
        if clean and math.dist(clean[-1],p)<1e-6: continue
        clean.append(tuple(float(v) for v in p))
        while len(clean)>=3:
            a,b,c=clean[-3:]
            u=tuple(b[j]-a[j] for j in range(3)); v=tuple(c[j]-b[j] for j in range(3))
            cross=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
            if math.sqrt(sum(q*q for q in cross))<1e-6 and sum(u[j]*v[j] for j in range(3))>0:
                clean.pop(-2)
            else: break
    if len(clean)<2: return []
    directions=[]
    for a,b in zip(clean,clean[1:]):
        d=tuple((b[j]-a[j])/math.dist(a,b) for j in range(3)); directions.append(d)
    turns=[i for i in range(1,len(clean)-1) if sum(abs(directions[i-1][j]-directions[i][j]) for j in range(3))>1e-6]
    objs=[]; segs=[]; fittings=[]
    for i,(a,b) in enumerate(zip(clean,clean[1:]),1):
        d=directions[i-1]; start=list(a); end=list(b)
        if i-1 in turns: start=[a[j]+d[j]*width/2 for j in range(3)]
        if i in turns: end=[b[j]-d[j]*width/2 for j in range(3)]
        nominal_len=math.dist(a,b)
        if math.dist(start,end)<1.0: raise RuntimeError('route segment too short after elbow mitres')
        seg=route_element(service,i,tuple(start),tuple(end),width,height,circuit=circuit,
            extra={'NominalStartX_mm':a[0],'NominalStartY_mm':a[1],'NominalStartZ_mm':a[2],
                   'NominalEndX_mm':b[0],'NominalEndY_mm':b[1],'NominalEndZ_mm':b[2],
                   'NominalCenterlineLength_mm':nominal_len})
        segs.append(seg); objs.append(seg)
        if i in turns:
            p=clean[i]; cz=p[2]
            if service=='TELECOM': cls='IfcCableCarrierFitting'; pre='BEND'; ot='Cable Tray 90 Degree Elbow'
            elif service=='POWER': cls='IfcCableFitting'; pre='USERDEFINED'; ot='Busway 90 Degree Elbow'
            else: cls='IfcPipeFitting'; pre='BEND'; ot='Insulated CHW 90 Degree Elbow'
            bend=base_element(cls,f'{service} {circuit} elbow {i:02d}',f'{service}-{circuit}-ELB-{i:02d}',p,
                              predef=pre,objtype=ot,description='Non-overlapping square-plan bend fitting')
            bend_height=height if service!='CHW' else width
            add_representation(bend,[make_solid(profile_rect(width,width,'Elbow plan profile'),bend_height,centered=True)])
            add_pset(bend,'Pset_DCM_Service',{'Service':service,'Circuit':circuit,'SegmentType':'90_DEGREE_FITTING',
                'CenterlineX_mm':p[0],'CenterlineY_mm':p[1],'Elevation_mm':p[2],
                'CenterlineLength_mm':width,'FittingPathAllowance_mm':width,
                'SectionWidth_mm':width,'SectionHeight_mm':height if service!='CHW' else width,
                'TopElevation_mm':p[2]+(height if service!='CHW' else width)/2.0,
                'BottomElevation_mm':p[2]-(height if service!='CHW' else width)/2.0,
                'InsulationThickness_mm':CHW_INSULATION if service=='CHW' else 0.0,
                'BarePipeOD_mm':CHW_BARE_OD if service=='CHW' else 0.0,
                'JacketRadialAllowance_mm':CHW_JACKET_RADIAL_ALLOWANCE if service=='CHW' else 0.0,
                'InsulatedOuterDiameter_mm':CHW_OUTER_OD if service=='CHW' else 0.0,
                'RouteZone':'UNDERFLOOR' if p[2]<0 else 'OVERHEAD','Tier':route_tier(p[2])})
            add_pset(bend,'Pset_DCM_Model',{'Role':ot,'Circuit':circuit,'Tag':bend.Tag,'Elevation_mm':p[2]})
            fittings.append(bend); objs.append(bend)
    # Explicit IFC connectivity relationships for butt-connected straight segments/fittings.
    for a,b in zip(objs,objs[1:]):
        f.createIfcRelConnectsElements(guid(),owner,'MEP physical route joint',None,None,a,b)
    return objs
TRAY=create_route('TELECOM',route_points_tray(),683.,127.)
BUS=create_route('POWER',route_points_bus(),128.,147.)
TRAY_BUSWAY_CLEARANCE= (TRAY_Z-127.0/2.0) - (BUS_Z+147.0/2.0)
for obj in TRAY+BUS:
    add_pset(obj,'Pset_DCM_Clearance',{'TrayBuswayVerticalClearance_mm':TRAY_BUSWAY_CLEARANCE,
        'ClearanceAxis':'Z','ClearanceBasis':'Solid surface to solid surface'})

# Twin DN100 CHW supply/return, underfloor only (A-602 permits; M-101 says 2 x DN100).
# Use the 168.3 mm M-101 jacketed OD for clash geometry: 114.3 mm bare pipe,
# 25.4 mm required insulation, and 1.6 mm radial jacket allowance. The two
# vertical tiers remain physically separate.
def chw_points(offset_z):
    # Row headers serve the complete scheduled cabinet runs (x=1800..20200).
    # The row limits cover all racks and in-row CRAHs without continuing the
    # mains unnecessarily beyond the equipment; PDU clearance is audited to
    # the nearest pipe in plan and elevation.
    ys={r:ROW[r]['cy'] for r in ROW}
    pts=[(SERVICE_ENTRY_X,SERVICE_ENTRY_Y,offset_z),(ENTRY_RISER_X,SERVICE_ENTRY_Y,offset_z),
         (ENTRY_RISER_X,ys['F'],offset_z),(1800.,ys['F'],offset_z)]
    order=list('FEDCBA')
    for k,row in enumerate(order):
        endx=20200. if k%2==0 else 1800.
        pts.append((endx,ys[row],offset_z))
        if k<len(order)-1:
            nxt=order[k+1]; xnext=1800. if k%2==0 else 20200.
            pts.append((endx,ys[nxt],offset_z)); pts.append((xnext,ys[nxt],offset_z))
    # Pick up four perimeter CRAHs; endpoints are their scheduled exterior extents.
    pts.append((1800.,1500.,offset_z)); pts.append((26400.,1500.,offset_z))
    return pts
CHW_S=create_route('CHW',chw_points(CHW_SUPPLY_Z),CHW_OUTER_OD,circuit='Supply')
CHW_R=create_route('CHW',chw_points(CHW_RETURN_Z),CHW_OUTER_OD,circuit='Return')
# Each circuit is a single connected route from its own marked 2xDN100 entry.
SYS_T=create_system('Telecom Cable Tray CT-1','COMMUNICATION',TRAY)
SYS_B=create_system('Power Busway BW-1','ELECTRICAL',BUS)
# One logical CHW distribution system contains two separate, individually
# connected hydraulic circuits, as required by the 2 x DN100 entry on M-101.
SYS_CHW=create_system('Chilled Water DN100 Supply and Return','CHILLEDWATER',CHW_S+CHW_R)

# Diagnostic clearances are properties on every head/PDU, and geometry itself carries exact elevations.
def point_seg_xy_dist(px,py,a,b):
    ax,ay,_=a; bx,by,_=b
    vx,vy=bx-ax,by-ay; den=vx*vx+vy*vy
    if den<1e-9: return math.hypot(px-ax,py-ay)
    t=max(0.,min(1.,((px-ax)*vx+(py-ay)*vy)/den))
    return math.hypot(px-(ax+t*vx),py-(ay+t*vy))
def route_min_distance_xy(points,px,py): return min(point_seg_xy_dist(px,py,a,b) for a,b in zip(points,points[1:]))
for i,s in enumerate(SPRINKLERS):
    x,y,z=(s.ObjectPlacement.RelativePlacement.Location.Coordinates)
    # sprinkler centered at 3575 for ceiling or 1890 for aisle; stored top of service below it.
    ceiling_head=(i<63); defl=3575. if ceiling_head else 1890.
    near_tray=route_min_distance_xy(route_points_tray(),x,y)<=683./2+25 and defl>2867.
    near_bus=route_min_distance_xy(route_points_bus(),x,y)<=128./2+25 and defl>(BUS_Z+147./2)
    near_chw=min(route_min_distance_xy(chw_points(CHW_SUPPLY_Z),x,y),route_min_distance_xy(chw_points(CHW_RETURN_Z),x,y))<=CHW_OUTER_OD/2+25
    add_pset(s,'Pset_DCM_Clearance',{'DeflectorElevation_mm':defl,
       'TrayVerticalClearance_mm':defl-2867. if near_tray else -1.0,
       'BuswayVerticalClearance_mm':defl-(BUS_Z+147./2) if near_bus else -1.0,
       'CHWSupplyVerticalClearance_mm':defl-(CHW_SUPPLY_Z+CHW_OUTER_OD/2) if near_chw else -1.0,
       'CHWReturnVerticalClearance_mm':defl-(CHW_RETURN_Z+CHW_OUTER_OD/2) if near_chw else -1.0,
       'PassesBelowTray':near_tray,'PassesBelowBusway':near_bus,'PassesBelowCHW':near_chw})
for p in PDUS:
    x,y,z=p.ObjectPlacement.RelativePlacement.Location.Coordinates
    d=min(route_min_distance_xy(chw_points(CHW_SUPPLY_Z),x,y),route_min_distance_xy(chw_points(CHW_RETURN_Z),x,y))
    # Nearest pipe is the upper supply in the same row; its plan offset is
    # retained explicitly while the vertical surface-to-surface gap is reported.
    pipe_top=CHW_SUPPLY_Z+CHW_OUTER_OD/2.0
    clearance=1959.0-pipe_top
    add_pset(p,'Pset_DCM_Clearance',{'PDU_TopElevation_mm':1959,'NearestCHWPipeTop_mm':pipe_top,
        'PDU_to_CHW_VerticalClearance_mm':clearance,'PlanDistanceToCHW_mm':d,
        'DedicatedClearAbove_mm':1800})

# Spatial containment in the finished-floor storey (spaces are non-geometric classification volumes).
f.createIfcRelContainedInSpatialStructure(guid(),owner,'Hall physical elements',None,products,storey)

# Explicit row/coverage/source reconciliation metadata on spatial container.
add_pset(space,'Pset_DCM_Hall',{'Length_mm':ROOM_X,'Width_mm':ROOM_Y,'SoffitElevation_mm':SOFFIT,'MinimumClearHeight_mm':2600,'AccessFloorTile_mm':600,'AccessFloorPanelThickness_mm':35,'CabinetCount':len(RACKS),'InRowCRAHCount':len(INROW),'PerimeterCRAHCount':len(PERIM),'PDUCount':len(PDUS),'CeilingHeadCount':63,'InAisleHeadCount':16})

# Write then run express rule validation. Any logged issue aborts rather than silently submitting.
os.makedirs(os.path.dirname(os.path.abspath(OUT)),exist_ok=True)
# Freeze the Part-21 header timestamp too, making repeated builds byte-identical.
f.header.file_name.time_stamp='1970-01-01T00:00:00'
f.write(OUT)
logger=logging.getLogger('ifc_validate'); logger.setLevel(logging.ERROR)
class Capture(logging.Handler):
    def __init__(self): super().__init__(); self.records=[]
    def emit(self,rec): self.records.append(self.format(rec))
cap=Capture(); logger.addHandler(cap)
ifcopenshell.validate.validate(f,logger,express_rules=True)
if cap.records:
    raise RuntimeError('IFC validation errors:\n'+'\n'.join(cap.records[:80]))
print(f'Wrote {OUT}: {len(products)} physical elements; racks={len(RACKS)}, tray={len(TRAY)}, busway={len(BUS)}, CHW supply/return={len(CHW_S)}/{len(CHW_R)}, sprinkler heads={len(SPRINKLERS)}')
