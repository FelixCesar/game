"""El disfraz se abre; todas las poses conservan la estrella como pivote vulnerable."""
import pygame


class CursorVirusArt:
    SOURCE='art/escritorio/cursor_virus_v1.png'
    # Puntos de la estrella en cada celda de la fuente original, sin reducirla.
    CORES=((223,281),(219,305),(214,312),(220,312),
           (224,322),(261,313),(231,306),(218,344))

    def __init__(self,assets):
        sheet=assets.image(self.SOURCE);w,h=sheet.get_size()
        self.frames=[];self.cache={}
        for i,core in enumerate(self.CORES):
            col,row=i%4,i//4;x,y=round(col*w/4),round(row*h/2)
            cell=sheet.subsurface((x,y,round((col+1)*w/4)-x,round((row+1)*h/2)-y))
            bounds=cell.get_bounding_rect(min_alpha=180)
            if not bounds.w:raise ValueError('Pose vacía del virus de Cursor')
            self.frames.append((cell.subsurface(bounds),(core[0]-bounds.x,core[1]-bounds.y),cell.get_height()))

    def draw(self,surface,index,core,height,*,facing=-1,alpha=255):
        key=(index,round(height),facing)
        if key not in self.cache:
            if len(self.cache)>=96:self.cache.clear()
            source,pivot,reference=self.frames[index];ratio=height/reference
            image=pygame.transform.scale(source,(max(1,round(source.get_width()*ratio)),max(1,round(source.get_height()*ratio))))
            px=pivot[0]
            if facing>0:image=pygame.transform.flip(image,True,False);px=source.get_width()-px
            self.cache[key]=(image,(round(px*ratio),round(pivot[1]*ratio)))
        image,pivot=self.cache[key]
        if alpha<255:image=image.copy();image.set_alpha(alpha)
        rect=image.get_rect(topleft=(round(core[0]-pivot[0]),round(core[1]-pivot[1])))
        surface.blit(image,rect);return rect
