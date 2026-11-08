#ARRANCA LA APP
# No tiene logica, solo abre la ventana

import tkinter as tk
from vistas import App

if __name__ == "__main__":
    ventana_principal = tk.Tk()
    app = App(ventana_principal)
    ventana_principal.mainloop()
