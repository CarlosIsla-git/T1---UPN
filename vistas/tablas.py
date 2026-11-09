"""Tabla Canvas compartida: cabecera oscura, bandas, etiquetas y resumen fijo."""
import tkinter as tk
from tkinter import ttk, font

class EnterpriseTable(tk.Canvas):
    def __init__(self,parent,columns,height=8,widths=None,title='Resultados'):
        frame=tk.Frame(parent,bg='white');frame.pack(fill='both',expand=True)
        self.columns=list(columns);self.rows={};self.selected=None;self.serial=0;self.rowheight=42
        self.weights=[(widths or {}).get(c,110) for c in columns]
        self.title_label=tk.Label(frame,text=title,bg='white',fg='#20252D',font=('Segoe UI',15,'bold'),anchor='w');self.title_label.pack(fill='x')
        self.count=tk.Label(frame,text='Sin registros',bg='white',fg='#808A9B',font=('Segoe UI',9),anchor='w');self.count.pack(fill='x',pady=(2,5))
        tk.Frame(frame,bg='#FFB900',height=3,width=38).pack(anchor='w',pady=(0,8))
        self.header=tk.Canvas(frame,height=43,bg='white',highlightthickness=0);self.header.pack(fill='x')
        tk.Frame(frame,bg='#FFB900',height=3).pack(fill='x')
        self.footer=tk.Canvas(frame,height=40,bg='#FFF7DE',highlightthickness=0);self.footer.pack(side='bottom',fill='x')
        tk.Frame(frame,bg='#FFB900',height=2).pack(side='bottom',fill='x')
        holder=tk.Frame(frame,bg='white');holder.pack(fill='both',expand=True)
        super().__init__(holder,height=height*42,bg='white',highlightthickness=0,takefocus=True)
        # Expose the surrounding frame for caller layout operations.
        self.container=frame
        self.scroll=ttk.Scrollbar(holder,orient='vertical',command=self.yview)
        self.pack(side='left',fill='both',expand=True)
        self.configure(yscrollcommand=self._scroll)
        self.summary=None;self.total_count=None
        self.normal=font.Font(family='Segoe UI',size=10);self.bold=font.Font(family='Segoe UI',size=10,weight='bold')
        self.bind('<Configure>',lambda e:self.redraw())
        self.bind('<Button-1>',self._click)
        self.bind('<MouseWheel>',lambda e:self.yview_scroll(-int(e.delta/120),'units'))
        self.bind('<Up>',lambda e:self._move(-1));self.bind('<Down>',lambda e:self._move(1))
        self.bind('<Destroy>',self._destroy,add='+');self.pending=None
    def _destroy(self,event):
        if event.widget is self and self.pending:
            self.after_cancel(self.pending);self.pending=None
    def _scroll(self,first,last):
        self.scroll.set(first,last)
        if float(first)>0 or float(last)<1:self.scroll.pack(side='right',fill='y')
        else:self.scroll.pack_forget()
    def insert(self,parent,index,iid=None,values=(),tags=()):
        self.serial+=1;key=str(iid if iid is not None else self.serial);self.rows[key]=tuple(values);self.refresh();return key
    def delete(self,*ids):
        for key in ids:self.rows.pop(key,None)
        if self.selected not in self.rows:self.selected=None
        self.refresh()
    def get_children(self):return tuple(self.rows)
    def selection(self):return (self.selected,) if self.selected in self.rows else ()
    def set_summary(self,values=None,total=None):self.summary=values;self.total_count=total;self.refresh()
    def refresh(self):
        if not self.pending:self.pending=self.after_idle(self.redraw)
    def _click(self,e):
        self.focus_set();i=int(self.canvasy(e.y)//self.rowheight);keys=list(self.rows)
        if 0<=i<len(keys):self.selected=keys[i];self.redraw();self.event_generate('<<TreeviewSelect>>')
    def _move(self,delta):
        keys=list(self.rows)
        if not keys:return
        i=keys.index(self.selected) if self.selected in keys else -1;i=max(0,min(len(keys)-1,i+delta));self.selected=keys[i]
        top=self.canvasy(0);bottom=top+self.winfo_height()
        if i*42<top:self.yview_moveto(i/max(1,len(keys)))
        elif (i+1)*42>bottom:self.yview_moveto(max(0,((i+1)*42-self.winfo_height())/(len(keys)*42)))
        self.redraw()
    def _text(self,canvas,x,y,text,width,anchor='w',bold=False,color='#20252D'):
        f=self.bold if bold else self.normal;text=str(text);limit=max(12,width-28)
        while text and f.measure(text)>limit:text=text[:-2]+'…' if not text.endswith('…') else text[:-2]+'…'
        canvas.create_text(x,y,text=text,font=f,fill=color,anchor=anchor)
    def redraw(self):
        if self.pending:self.after_cancel(self.pending);self.pending=None
        if not self.winfo_exists():return
        tk.Canvas.delete(self,'all');self.header.delete('all');self.footer.delete('all')
        width=max(1,self.winfo_width());hw=max(width,self.header.winfo_width());self.header.create_rectangle(12,0,hw-12,43,fill='#171B21',outline='');self.header.create_rectangle(0,12,hw,43,fill='#171B21',outline='');self.header.create_arc(0,0,24,24,start=90,extent=90,fill='#171B21',outline='');self.header.create_arc(hw-24,0,hw,24,start=0,extent=90,fill='#171B21',outline='');sizes=[width*w/sum(self.weights) for w in self.weights]
        numeric=lambda c: any(k in c for k in ['Costo','Peso','Cantidad','Subtotal','Comparaciones'])
        x=0
        for col,size in zip(self.columns,sizes):
            right=numeric(col);self._text(self.header,x+size-14 if right else x+14,22,col,size,'e' if right else 'w',True,'white');x+=size
        for i,(key,values) in enumerate(self.rows.items()):
            y=i*self.rowheight;bg='#FFF0BB' if key==self.selected else ('#F4F6F9' if i%2 else 'white')
            self.create_rectangle(0,y,width,y+42,fill=bg,outline='');self.create_line(0,y+41,width,y+41,fill='#E4E8EF');x=0
            for col,size,value in zip(self.columns,sizes,values):
                if col in ['Prioridad','Estado']:
                    palette={'Alta':('#FDE9E7','#BE3228'),'Media':('#FFF2C6','#986400'),'Baja':('#E1F4EB','#18815B'),'Activo':('#E1F4EB','#18815B'),'Inactivo':('#FDE9E7','#BE3228')}
                    fill,fg=palette.get(str(value),('#EBEEF2','#45505F'));bw=min(size-16,96);cx=x+size/2
                    self.create_oval(cx-bw/2,y+8,cx-bw/2+26,y+34,fill=fill,outline='');self.create_oval(cx+bw/2-26,y+8,cx+bw/2,y+34,fill=fill,outline='');self.create_rectangle(cx-bw/2+13,y+8,cx+bw/2-13,y+34,fill=fill,outline='')
                    self._text(self,cx,y+21,'● '+str(value),size,'center',True,fg)
                else:
                    right=numeric(col);self._text(self,x+size-14 if right else x+14,y+21,value,size,'e' if right else 'w',col in ['Código','Cliente','Costo (S/)','Subtotal'])
                x+=size
        self.configure(scrollregion=(0,0,width,max(1,len(self.rows)*42)))
        count=len(self.rows);self.count.config(text=f'Mostrando {count} de {self.total_count if self.total_count is not None else count} registros')
        if not count:self.create_text(width/2,30,text='No hay registros para mostrar',fill='#808A9B',font=self.normal)
        if self.summary:
            x=0
            for col,value,size in zip(self.columns,self.summary,sizes):
                right=numeric(col);self._text(self.footer,x+size-14 if right else x+14,21,value,size,'e' if right else 'w',bold=True);x+=size
        else:self._text(self.footer,14,21,f'Total  ·  {count} registros',width,bold=True)
