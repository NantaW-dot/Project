from tkinter import *
from tkinter import filedialog
from tkinter import ttk
import tkinter as tk
from PIL import Image, ImageTk
import os

# ---------- Variabel global ----------
original_image = None   # gambar asli (Pillow)
zoom_level = 1.0        # 1.0 = 100%
ZOOM_MIN = 0.1          # minimal 10%
ZOOM_MAX = 5.0          # maksimal 500%


# ---------- Fungsi ----------
def showimage():
    global original_image, zoom_level
    filename = filedialog.askopenfilename(initialdir=os.getcwd(), title='Select Image',
                                          filetypes=(('JPG File', '*.jpg'), ('PNG File', '*.png'), ('All Files', '*.*')))
    if not filename:            # klik Cancel -> berhenti
        return
    original_image = Image.open(filename)
    zoom_level = 1.0
    tampilkan_gambar()
    canvas.xview_moveto(0)
    canvas.yview_moveto(0)


def tampilkan_gambar():
    lebar = int(original_image.width * zoom_level)
    tinggi = int(original_image.height * zoom_level)
    resized = original_image.resize((lebar, tinggi))
    image = ImageTk.PhotoImage(resized)
    canvas.delete("all")
    canvas.create_image(0, 0, image=image, anchor=NW)
    canvas.image = image                                # simpan referensi
    canvas.config(scrollregion=(0, 0, lebar, tinggi))   # area yang bisa di-scroll


def set_zoom(new_zoom, x=None, y=None):
    """Ubah zoom. (x, y) = titik di layar yang dijaga tetap (posisi cursor)."""
    global zoom_level
    if original_image is None:
        return
    new_zoom = max(ZOOM_MIN, min(new_zoom, ZOOM_MAX))
    if new_zoom == zoom_level:
        return
    if x is None:                       # kalau dari tombol, pakai titik tengah canvas
        x = canvas.winfo_width() / 2
        y = canvas.winfo_height() / 2

    # titik pada gambar asli yang ada di bawah cursor
    titik_x = canvas.canvasx(x) / zoom_level
    titik_y = canvas.canvasy(y) / zoom_level

    zoom_level = new_zoom
    tampilkan_gambar()

    # geser tampilan supaya titik tadi tetap berada di bawah cursor
    lebar = original_image.width * zoom_level
    tinggi = original_image.height * zoom_level
    canvas.xview_moveto((titik_x * zoom_level - x) / lebar)
    canvas.yview_moveto((titik_y * zoom_level - y) / tinggi)


def zoom_in():
    set_zoom(zoom_level * 1.25)


def zoom_out():
    set_zoom(zoom_level / 1.25)


def reset_zoom():
    set_zoom(1.0)


def zoom_mouse(event):
    """Zoom dengan roda mouse, berpusat di cursor (Windows/Mac)."""
    if event.delta > 0:
        set_zoom(zoom_level * 1.1, event.x, event.y)
    else:
        set_zoom(zoom_level / 1.1, event.x, event.y)


def zoom_mouse_linux(event):
    """Zoom untuk Linux (Button-4 = naik, Button-5 = turun)."""
    if event.num == 4:
        set_zoom(zoom_level * 1.1, event.x, event.y)
    else:
        set_zoom(zoom_level / 1.1, event.x, event.y)


def mulai_geser(event):
    canvas.scan_mark(event.x, event.y)


def geser(event):
    canvas.scan_dragto(event.x, event.y, gain=1)


# ---------- Jendela utama ----------
root = Tk()
root.title("Image Viewer")
root.geometry("800x600")

# ---------- Gaya scrollbar (gelap, tipis) ----------
style = ttk.Style()
style.theme_use('clam')
for arah in ('Vertical', 'Horizontal'):
    nama = f'Dark.{arah}.TScrollbar'
    style.layout(nama, [(f'{arah}.Scrollbar.trough', {
        'sticky': 'nswe',
        'children': [(f'{arah}.Scrollbar.thumb', {'expand': '1', 'sticky': 'nswe'})]
    })])
    style.configure(nama, background='#666666', troughcolor='#131416',
                    bordercolor='#131416', lightcolor='#666666', darkcolor='#666666',
                    gripcount=0, width=12)
    style.map(nama, background=[('active', '#888888')])

# ---------- Layout: canvas + 2 scrollbar + frame tombol ----------
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

canvas = Canvas(root, bg='#131416', highlightthickness=0)
canvas.grid(row=0, column=0, sticky='nsew')

scrollbar_y = ttk.Scrollbar(root, orient=VERTICAL, style='Dark.Vertical.TScrollbar',
                            command=canvas.yview)
scrollbar_y.grid(row=0, column=1, sticky='ns')          # MERAH: kanan

scrollbar_x = ttk.Scrollbar(root, orient=HORIZONTAL, style='Dark.Horizontal.TScrollbar',
                            command=canvas.xview)
scrollbar_x.grid(row=1, column=0, sticky='ew')          # HIJAU: bawah

canvas.config(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

frame = Frame(root)
frame.grid(row=2, column=0, columnspan=2, padx=15, pady=15)

# ---------- Tombol ----------
button = Button(frame, text='Select Image', command=showimage)
button.pack(side=tk.LEFT)

button_zoom_in = Button(frame, text='Zoom In (+)', command=zoom_in)
button_zoom_in.pack(side=tk.LEFT, padx=12)

button_zoom_out = Button(frame, text='Zoom Out (-)', command=zoom_out)
button_zoom_out.pack(side=tk.LEFT)

button_reset = Button(frame, text='Reset', command=reset_zoom)
button_reset.pack(side=tk.LEFT, padx=12)

button2 = Button(frame, text='Exit', command=lambda: exit())
button2.pack(side=tk.LEFT)

# ---------- Kontrol mouse & keyboard ----------
canvas.bind("<MouseWheel>", zoom_mouse)         # roda mouse = zoom di posisi cursor
canvas.bind("<Button-4>", zoom_mouse_linux)     # Linux
canvas.bind("<Button-5>", zoom_mouse_linux)     # Linux
canvas.bind("<ButtonPress-1>", mulai_geser)     # tahan klik kiri + geser = pindah gambar
canvas.bind("<B1-Motion>", geser)

root.bind("<Up>", lambda e: zoom_in())              # panah atas   = zoom in
root.bind("<Down>", lambda e: zoom_out())           # panah bawah  = zoom out
root.bind("<Left>", lambda e: canvas.xview_scroll(-1, "units"))   # geser kiri
root.bind("<Right>", lambda e: canvas.xview_scroll(1, "units"))   # geser kanan

root.mainloop()