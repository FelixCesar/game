"""Geometría del nivel; MapBuilder y tiles compartidos."""
from general.world.map_builder import MapBuilder, T, TEXT


def excel() -> MapBuilder:
    """Hoja vertical: tres bloques de cálculo y ascenso por filas y gráficos."""
    m=MapBuilder(30,224)
    m.fill('solid',0,0,0,223,TEXT)
    m.fill('solid',29,0,29,223,TEXT)
    m.fill('solid',1,223,28,223,TEXT)
    m.spawn(3,223)
    for i,row in enumerate(range(221,17,-2)):
        band=(i//6)%3
        spans=(((2,14),(13,27)),((2,8),(7,23)),((7,20),(19,27)))
        left,right=(1,28) if i%6==0 else spans[band][i%2]
        m.fill('platforms',left,row,right,row,TEXT)
    for row in (176,112,48):
        m.fill('solid',1,row,28,row,TEXT)
        m.fill('platforms',1,row+2,28,row+2,TEXT)
        m.fill('platforms',1,row,28,row,TEXT)
        m.obj('sheet_gate',64,(row+1)*T,352,18,gate_row=row,a=row//16,b=3)
        m.tile_obj('checkpoint',13,row-1)
        m.pickup(14,row-1,'heart',f'h{row}')
    for i,(col,row) in enumerate(((24,206),(3,140),(24,76)),1):
        m.pickup(col,row,'fragment',f'f{i}')
    for col,row in ((7,212),(21,148),(7,84)):
        m.obj('moving_page',col*T,row*T,48,8,distance=-48,period=3.5,axis='y')
    m.tile_obj('sign',5,222,dialog_id='excel_graphs')
    m.fill('solid',1,14,28,14,TEXT)
    # Entrada lateral al área final desde la escalera inferior.
    m.fill('solid',25,14,28,14,0)
    m.fill('platforms',25,14,28,14,TEXT)
    m.fill('platforms',25,16,28,16,TEXT)
    m.fill('platforms',1,19,28,19,TEXT)
    m.tile_obj('checkpoint',26,15)
    m.tile_obj('camera_lock',0,0,30,17)
    m.tile_obj('boss',24,8,3,3,kind='ref_cell',dialog_id='excel_ref_intro')
    for index,col in enumerate((4,11,18)):
        m.obj('word_choice',col*T,206,64,18,index=index)
    m.tile_obj('exit',27,10,2,4,target='desktop')
    return m
