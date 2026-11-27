"""Geometría del nivel; MapBuilder y tiles compartidos."""
from general.world.map_builder import HAZARD, MapBuilder, T, TEXT


def recycle() -> MapBuilder:
    """Papelera: restauraciones, purgas, huecos y arena del Archivo."""
    m=MapBuilder(196)
    for left,right in ((0,24),(28,63),(67,100),(104,195)):
        m.ground(left,right,14,TEXT,TEXT)
    m.spawn(3,14)
    for col in (20,58,96,140,160):m.tile_obj('checkpoint',col,13)
    for i,left in enumerate((25,64,101)):
        m.fill('platforms',left-1,12,left+3,12,TEXT)
        m.fill('hazards',left,15,left+2,15,HAZARD)
        m.pickup(left+1,10,'fragment',f'f{i+1}')
    for index,(col,name) in enumerate(((45,'borrador.txt'),(90,'captura_final.png'),(135,'crown_quest.bak'))):
        m.fill('solid',col,0,col,13,TEXT)
        m.obj('restore_archive',(col-5)*T,192,24,32,archive_id=index,file_name=name,gate_col=col)
    for index,col in enumerate((34,74,115)):
        m.obj('purge_lane',col*T,214,48,10,offset=index*.8)
    m.tile_obj('camera_lock',164,0,30,17)
    m.tile_obj('boss',182,11,3,3,kind='corrupt_file',patrol_min=173*T,patrol_max=186*T)
    m.tile_obj('exit',191,11,3,3,target='desktop')
    return m
