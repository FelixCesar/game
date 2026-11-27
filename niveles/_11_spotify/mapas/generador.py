"""Geometría del nivel; MapBuilder y tiles compartidos."""
from general.world.map_builder import HAZARD, MapBuilder, T, TEXT


def spotify() -> MapBuilder:
    m=MapBuilder(272)
    for left,right in ((0,21),(25,67),(71,117),(121,161),(165,185),(189,209),(213,271)):
        m.ground(left,right,14,TEXT,TEXT)
    m.spawn(3,14)
    for col in (18,60,110,153,178,202):m.tile_obj('checkpoint',col,13)
    for i,left in enumerate((22,68,118,162,186,210)):
        m.obj('moving_page',(left-1)*T,192,80,8,axis='y',distance=-16-i*4,period=2.5)
        m.fill('hazards',left,15,left+2,15,HAZARD)
        if i<3:m.pickup(left+1,10,'fragment',f'f{i+1}')
    for key,gate in enumerate((45,95,145)):
        m.fill('solid',gate,0,gate,13,TEXT)
        m.obj('beat_console',(gate-5)*T,184,32,40,console_id=key,gate_col=gate)
    for col in (32,80,130,174,198,222):m.obj('equalizer',col*T,212,40,12)
    m.tile_obj('checkpoint',238,13)
    m.tile_obj('camera_lock',242,0,30,17)
    m.tile_obj('boss',264,10,3,4,kind='dj_shuffle',arena_left=242*T,arena_right=272*T,pad_x=254*T)
    m.tile_obj('exit',267,10,3,4,target='desktop')
    return m
