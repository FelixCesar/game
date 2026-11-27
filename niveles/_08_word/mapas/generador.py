"""Geometría del nivel; MapBuilder y tiles compartidos."""
from general.world.map_builder import MapBuilder, T, TEXT


def word() -> MapBuilder:
    """Word: travesía editorial, tres revisiones obligatorias y Autocorrector."""
    m=MapBuilder(300)
    for left,right in ((0,19),(31,49),(63,159),(171,209),(223,299)):
        m.ground(left,right,14,TEXT,TEXT)
    m.spawn(3,14)
    for col in (18,48,95,151,195,251):
        m.tile_obj('checkpoint',col,13)
    for col,width,distance,period in ((20,48,112,4),(50,56,144,5),(160,48,144,4),(210,48,176,5)):
        m.obj('moving_page',col*T,192,width,8,distance=distance,period=period,axis='x')
    m.fill('platforms',70,12,74,12,TEXT)
    m.obj('moving_page',75*T,176,64,8,distance=-32,period=4,axis='y')
    for i,(col,row) in enumerate(((15,11),(77,8),(237,11)),1):
        m.pickup(col,row,'fragment',f'f{i}')
    m.tile_obj('sign',16,13,dialog_id='word_pages')
    for index,col in enumerate((105,185,245)):
        m.fill('solid',col,0,col,13,TEXT)
        m.obj('revision_seal',(col-4)*T,202,48,20,gate_col=col,seal_id=index)
    for col in (38,81,125,141,181,233):
        m.obj('enemy',col*T,214,56,10,kind='correction_stamp')
    for col in (118,136,228,238):
        m.fill('platforms',col,12,col+3,12,TEXT)
    for col in (146,230):
        m.pickup(col,13,'heart',f'h{col}')
    m.tile_obj('camera_lock',268,0,30,17)
    m.tile_obj('boss',290,11,3,3,kind='autocorrector',dialog_id='autocorrector_intro')
    for index,col in enumerate((272,279,286)):
        m.obj('word_choice',col*T,206,64,18,index=index)
    m.tile_obj('exit',296,10,2,4,target='desktop')
    m.fill('solid',298,0,299,13,TEXT)
    return m
