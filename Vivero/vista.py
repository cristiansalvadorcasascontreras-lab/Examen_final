# vista.py
# Interfaz gráfica (Tkinter). Se expone la clase AppView que el controlador usará.
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk
import os

# Colors: azul, rojo y blanco (tema pedido)
BG = "#f8faff"          # blanco muy suave
HEADER = "#1E6BB8"      # azul principal
ACCENT = "#C62828"      # rojo principal
CARD = "#ffffff"
TEXT = "#222222"

ASSETS_FOLDER = "assets"


class AppView(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("Vivero Vital - MVC")
        self.geometry("1000x650")
        self.configure(bg=BG)
        self.resizable(False, False)
        self._create_styles()
        self.current_user = None

        # Frames
        self.login_frame = None
        self.main_frame = None
        self.invernadero_frame = None
        self.enfermedades_frame = None
        self.users_frame = None

        self._build_header()
        self.show_login()

    def _create_styles(self):
        style = ttk.Style(self)
        style.theme_use("default")
        style.configure("TButton", font=("Helvetica", 10))
        style.configure("Accent.TButton", background=HEADER, foreground="white")
        style.map("Accent.TButton",
                  background=[('active', '#155A97')])

    def _build_header(self):
        header = tk.Frame(self, bg=HEADER, height=60)
        header.pack(fill=tk.X, side=tk.TOP)
        title = tk.Label(header, text="Vivero Vital", bg=HEADER, fg="white",
                         font=("Helvetica", 18, "bold"))
        title.place(x=12, y=12)
        # user label placeholder
        self.user_label = tk.Label(header, text="", bg=HEADER, fg="white", font=("Helvetica", 10))
        self.user_label.place(x=860, y=18)

    # ---------- Login screen ----------
    def show_login(self):
        self._destroy_frames()
        self.login_frame = tk.Frame(self, bg=BG)
        self.login_frame.pack(fill=tk.BOTH, expand=True)

        card = tk.Frame(self.login_frame, bg=CARD, bd=1, relief=tk.RIDGE)
        card.place(relx=0.5, rely=0.35, anchor=tk.CENTER, width=520, height=280)

        heading = tk.Label(card, text="Iniciar Sesión", bg=CARD, fg=HEADER, font=("Helvetica", 22))
        heading.pack(pady=(20, 10))

        user_entry = tk.Entry(card, width=30)
        user_entry.insert(0, "admin")
        user_entry.pack(pady=6)

        pass_entry = tk.Entry(card, show="*", width=30)
        pass_entry.insert(0, "admin123")
        pass_entry.pack(pady=6)

        btn = tk.Button(card, text="Confirmar", width=20, bg=HEADER, fg="white",
                        command=lambda: self.controller.login(user_entry.get(), pass_entry.get()))
        btn.pack(pady=12)

        # info
        hint = tk.Label(card, text="Usuarios pre-registrados: admin/admin123, tecnico/tec2025", bg=CARD, fg=TEXT)
        hint.pack(side=tk.BOTTOM, pady=8)

    # ---------- Main menu ----------
    def show_main(self):
        self._destroy_frames()
        self.main_frame = tk.Frame(self, bg=BG)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.user_label.config(text=f"Usuario: {self.current_user}")

        # Search bar and action buttons row
        top = tk.Frame(self.main_frame, bg=BG)
        top.pack(fill=tk.X, padx=20, pady=(20, 6))

        search = tk.Entry(top, width=60)
        search.pack(side=tk.LEFT, padx=(0, 10))

        btn_invernadero = tk.Button(top, text="Registrar Invernadero", bg=HEADER, fg="white",
                                    command=lambda: self.show_invernadero_form())
        btn_invernadero.pack(side=tk.LEFT, padx=6)

        btn_control = tk.Button(top, text="Control Invernadero", bg=ACCENT, fg="white",
                                command=lambda: self.show_invernadero_list())
        btn_control.pack(side=tk.LEFT, padx=6)

        btn_enf = tk.Button(top, text="Enfermedades", bg="#4a92ff", fg="white",
                            command=lambda: self.show_enfermedades())
        btn_enf.pack(side=tk.LEFT, padx=6)

        btn_users = tk.Button(top, text="Usuarios", bg="#6b9cff", fg="white",
                              command=lambda: self.show_users())
        btn_users.pack(side=tk.LEFT, padx=6)

        # body area
        body = tk.Frame(self.main_frame, bg=BG)
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        welcome = tk.Label(body, text="Panel principal - Selecciona una acción", bg=BG, fg=TEXT, font=("Helvetica", 14))
        welcome.pack(pady=20)

        # small cards preview of invernaderos
        frame_cards = tk.Frame(body, bg=BG)
        frame_cards.pack(fill=tk.X, padx=10)

        lbl = tk.Label(frame_cards, text="Invernaderos registrados (vista previa):", bg=BG, fg=TEXT, anchor="w")
        lbl.pack(fill=tk.X)
        # dynamic list will be filled via controlador request (controller will call view.render_invernadero_cards)
        self.cards_container = tk.Frame(body, bg=BG)
        self.cards_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # ask controller to populate cards
        self.controller.refresh_invernadero_cards()

    # ---------- Invernadero: Form & List ----------
    def show_invernadero_form(self, inv_data=None):
        self._destroy_frames(keep_main=True)
        self.invernadero_frame = tk.Frame(self.main_frame, bg=BG)
        self.invernadero_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        left = tk.Frame(self.invernadero_frame, bg=BG)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        label = tk.Label(left, text="Registrar / Editar Invernadero", bg=BG, fg=HEADER, font=("Helvetica", 16))
        label.pack(anchor="w", pady=(6, 10))

        # fields
        fields = {}
        def make_entry(label_text, default=""):
            row = tk.Frame(left, bg=BG)
            row.pack(fill=tk.X, pady=6)
            l = tk.Label(row, text=label_text + ":", width=18, anchor="w", bg=BG)
            l.pack(side=tk.LEFT)
            e = tk.Entry(row)
            e.insert(0, default)
            e.pack(side=tk.LEFT, fill=tk.X, expand=True)
            fields[label_text] = e
            return e

        make_entry("Nombre", inv_data.get("nombre") if inv_data else "")
        make_entry("Capacidad", inv_data.get("capacidad") if inv_data else "")
        make_entry("Superficie (m2)", inv_data.get("superficie") if inv_data else "")
        make_entry("Tipo de cultivo", inv_data.get("tipo_cultivo") if inv_data else "")
        make_entry("Fecha de creación", inv_data.get("fecha_creacion") if inv_data else "")
        make_entry("Responsable", inv_data.get("responsable") if inv_data else "")

        # sistema de riego (combobox)
        row = tk.Frame(left, bg=BG); row.pack(fill=tk.X, pady=6)
        tk.Label(row, text="Sistema de riego:", width=18, anchor="w", bg=BG).pack(side=tk.LEFT)
        sr = ttk.Combobox(row, values=["Manual", "Automatizado", "Por goteo"])
        sr.set(inv_data.get("sistema_riego") if inv_data else "Manual")
        sr.pack(side=tk.LEFT, fill=tk.X, expand=True)
        fields["Sistema de riego"] = sr

        # buttons
        btn_row = tk.Frame(left, bg=BG)
        btn_row.pack(pady=12)
        save_btn = tk.Button(btn_row, text="Guardar", bg=HEADER, fg="white",
                             command=lambda: self.controller.save_invernadero({
                                 "nombre": fields["Nombre"].get(),
                                 "capacidad": fields["Capacidad"].get(),
                                 "superficie": fields["Superficie (m2)"].get(),
                                 "tipo_cultivo": fields["Tipo de cultivo"].get(),
                                 "fecha_creacion": fields["Fecha de creación"].get(),
                                 "responsable": fields["Responsable"].get(),
                                 "sistema_riego": fields["Sistema de riego"].get()
                             }))
        save_btn.pack(side=tk.LEFT, padx=6)

        cancel_btn = tk.Button(btn_row, text="Cancelar", bg=ACCENT, fg="white",
                               command=lambda: self.show_main())
        cancel_btn.pack(side=tk.LEFT, padx=6)

        # right: illustration image (Label)
        right = tk.Frame(self.invernadero_frame, bg=BG)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10, pady=10)
        img_label = tk.Label(right, bg=BG)
        img_label.pack()
        # load placeholder (if PIL available)
        img_path = os.path.join(ASSETS_FOLDER, "greenhouse.png")
        if os.path.exists(img_path):
            try:
                img = Image.open(img_path).resize((320, 240))
                imgtk = ImageTk.PhotoImage(img)
                img_label.imgtk = imgtk
                img_label.config(image=imgtk)
            except Exception:
                img_label.config(text="[Imagen de invernadero]")
        else:
            img_label.config(text="[Imagen de invernadero]", font=("Helvetica", 12))

    def show_invernadero_list(self):
        self._destroy_frames(keep_main=True)
        self.invernadero_frame = tk.Frame(self.main_frame, bg=BG)
        self.invernadero_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        header = tk.Label(self.invernadero_frame, text="Control Invernadero", bg=BG, fg=HEADER, font=("Helvetica", 16))
        header.pack(anchor="w")

        list_container = tk.Frame(self.invernadero_frame, bg=BG)
        list_container.pack(fill=tk.BOTH, expand=True, pady=10)

        # controller will populate the list via render_invernadero_list
        self.controller.refresh_invernadero_list()

    def render_invernadero_list(self, invernaderos):
        # clear and render
        for w in getattr(self, "inv_list_widgets", []):
            w.destroy()
        self.inv_list_widgets = []

        parent = tk.Frame(self.invernadero_frame, bg=BG)
        parent.pack(fill=tk.BOTH, expand=True)
        for inv in invernaderos:
            row = tk.Frame(parent, bg=BG, bd=1, relief=tk.RAISED, pady=6)
            row.pack(fill=tk.X, padx=6, pady=6)
            name = tk.Label(row, text=inv['nombre'], bg=BG, font=("Helvetica", 12), width=30, anchor="w")
            name.pack(side=tk.LEFT, padx=10)
            estado = tk.Label(row, text=inv.get('estado', 'Operativo'), bg="#eaf4ff", fg=HEADER, width=12)
            estado.pack(side=tk.LEFT, padx=6)

            btn_edit = tk.Button(row, text="Editar", command=lambda i=inv: self.controller.edit_invernadero(i))
            btn_edit.pack(side=tk.LEFT, padx=6)
            btn_del = tk.Button(row, text="Eliminar", command=lambda i=inv: self.controller.delete_invernadero(i['id']))
            btn_del.pack(side=tk.LEFT, padx=6)
            btn_det = tk.Button(row, text="Detalles", command=lambda i=inv: messagebox.showinfo("Detalles", str(i)))
            btn_det.pack(side=tk.LEFT, padx=6)

            self.inv_list_widgets.append(row)

    def render_invernadero_cards(self, invernaderos):
        # remove old
        for child in self.cards_container.winfo_children():
            child.destroy()
        # show first 3 as preview
        for inv in invernaderos[:3]:
            c = tk.Frame(self.cards_container, bg=CARD, bd=1, relief=tk.SOLID, width=300, height=120)
            c.pack(side=tk.LEFT, padx=8, pady=8)
            tk.Label(c, text=inv['nombre'], bg=CARD, fg=HEADER, font=("Helvetica", 12, "bold")).pack(anchor="nw", padx=6, pady=6)
            tk.Label(c, text=f"Superficie: {inv.get('superficie','-')} m2", bg=CARD).pack(anchor="nw", padx=6)
            tk.Label(c, text=f"Sistema: {inv.get('sistema_riego','-')}", bg=CARD).pack(anchor="nw", padx=6)

    # ---------- Enfermedades ----------
    def show_enfermedades(self):
        self._destroy_frames(keep_main=True)
        self.enfermedades_frame = tk.Frame(self.main_frame, bg=BG)
        self.enfermedades_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        header = tk.Label(self.enfermedades_frame, text="Registro de enfermedades", bg=BG, fg=HEADER, font=("Helvetica", 16))
        header.pack(anchor="w")

        form = tk.Frame(self.enfermedades_frame, bg=BG)
        form.pack(pady=10, fill=tk.X)

        tk.Label(form, text="Nombre:", bg=BG).grid(row=0, column=0, sticky="w")
        nombre = tk.Entry(form); nombre.grid(row=0, column=1, padx=6, pady=6, sticky="ew")

        tk.Label(form, text="Sintomatología:", bg=BG).grid(row=1, column=0, sticky="nw")
        sint = ScrolledText(form, width=40, height=5); sint.grid(row=1, column=1, padx=6, pady=6)

        tk.Label(form, text="Severidad:", bg=BG).grid(row=2, column=0, sticky="w")
        sev = ttk.Combobox(form, values=["Baja", "Media", "Alta"]); sev.grid(row=2, column=1, padx=6, pady=6); sev.set("Media")

        btn_add = tk.Button(form, text="Agregar temporal", bg=HEADER, fg="white",
                            command=lambda: self.controller.add_temp_enfermedad(
                                nombre.get(), sint.get("1.0", tk.END).strip(), sev.get()
                            ))
        btn_add.grid(row=3, column=1, sticky="w", pady=6)

        btn_commit = tk.Button(form, text="Guardar todas en BD", bg=ACCENT, fg="white",
                               command=lambda: self.controller.commit_enfermedades())
        btn_commit.grid(row=3, column=1, sticky="e", pady=6)

        # list existing
        self.enf_list_box = tk.Listbox(self.enfermedades_frame, width=80, height=8)
        self.enf_list_box.pack(padx=10, pady=10)
        self.controller.refresh_enfermedades_list()

    def render_enfermedades(self, enfermedades):
        self.enf_list_box.delete(0, tk.END)
        for e in enfermedades:
            display = f"{e['id']} - {e['nombre']} (Severidad: {e['severidad']})"
            self.enf_list_box.insert(tk.END, display)

    # ---------- Users ----------
    def show_users(self):
        self._destroy_frames(keep_main=True)
        self.users_frame = tk.Frame(self.main_frame, bg=BG)
        self.users_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        header = tk.Label(self.users_frame, text="Gestión de usuarios", bg=BG, fg=HEADER, font=("Helvetica", 16))
        header.pack(anchor="w")

        form = tk.Frame(self.users_frame, bg=BG)
        form.pack(pady=6, fill=tk.X)
        tk.Label(form, text="Username:", bg=BG).grid(row=0, column=0, sticky="w")
        username = tk.Entry(form); username.grid(row=0, column=1, sticky="w")
        tk.Label(form, text="Password:", bg=BG).grid(row=1, column=0, sticky="w")
        password = tk.Entry(form, show="*"); password.grid(row=1, column=1, sticky="w")
        tk.Label(form, text="Nombre:", bg=BG).grid(row=2, column=0, sticky="w")
        nombre = tk.Entry(form); nombre.grid(row=2, column=1, sticky="w")

        btn_add = tk.Button(form, text="Agregar usuario", bg=HEADER, fg="white",
                            command=lambda: self.controller.add_user(username.get(), password.get(), nombre.get()))
        btn_add.grid(row=3, column=1, sticky="w", pady=6)

        # list
        self.users_listbox = tk.Listbox(self.users_frame, width=80)
        self.users_listbox.pack(padx=10, pady=10)
        self.controller.refresh_users_list()

    def render_users(self, users):
        self.users_listbox.delete(0, tk.END)
        for u in users:
            self.users_listbox.insert(tk.END, f"{u['id']} - {u['username']} ({u.get('nombre','')})")

    # ---------- Utilities ----------
    def alert(self, title, message):
        messagebox.showinfo(title, message)

    def _destroy_frames(self, keep_main=False):
        # destroy dynamic frames
        for f in [self.login_frame, self.main_frame]:
            if f and (not keep_main):
                try:
                    f.destroy()
                except Exception:
                    pass
        # if keep_main True, don't destroy main_frame
        if not keep_main:
            self.main_frame = None
        # destroy other subframes
        for f in [self.invernadero_frame, self.enfermedades_frame, self.users_frame]:
            if f:
                try:
                    f.destroy()
                except Exception:
                    pass
        self.invernadero_frame = None
        self.enfermedades_frame = None
        self.users_frame = None
