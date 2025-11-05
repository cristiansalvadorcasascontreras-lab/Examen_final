# controlador.py
# Conecta vista <-> modelo (acciones y flujo de la aplicación)
from modelo import Database, UsuarioModel, InvernaderoModel, EnfermedadModel
from vista import AppView

class Controller:
    def __init__(self):
        self.db = Database()
        self.usuario_model = UsuarioModel(self.db)
        self.invernadero_model = InvernaderoModel(self.db)
        self.enfermedad_model = EnfermedadModel(self.db)
        self.view = AppView(self)
        # After initializing, show main is called on successful login

    # ---------- Login ----------
    def login(self, username, password):
        ok = self.usuario_model.authenticate(username, password)
        if ok:
            self.view.current_user = username
            self.view.alert("Bienvenido", f"Sesión iniciada como {username}")
            self.view.show_main()
        else:
            self.view.alert("Error", "Usuario o contraseña incorrectos")

    # ---------- Invernaderos ----------
    def save_invernadero(self, data):
        # very small validation
        if not data.get("nombre"):
            self.view.alert("Error", "El nombre es obligatorio")
            return
        self.invernadero_model.add_invernadero(data)
        self.view.alert("Éxito", "Invernadero guardado")
        self.refresh_invernadero_cards()
        self.view.show_main()

    def refresh_invernadero_cards(self):
        invs = self.invernadero_model.list_invernaderos()
        self.view.render_invernadero_cards(invs)

    def refresh_invernadero_list(self):
        invs = self.invernadero_model.list_invernaderos()
        self.view.render_invernadero_list(invs)

    def edit_invernadero(self, inv):
        # prefill form
        # controller asks view to show form passing inv data
        self.view.show_invernadero_form(inv_data=inv)

    def delete_invernadero(self, inv_id):
        confirm = True
        # simple confirmation
        if confirm:
            self.invernadero_model.delete_invernadero(inv_id)
            self.view.alert("Eliminado", "Invernadero eliminado")
            self.refresh_invernadero_list()
            self.refresh_invernadero_cards()

    # ---------- Enfermedades ----------
    def add_temp_enfermedad(self, nombre, sintomatologia, severidad):
        if not nombre:
            self.view.alert("Error", "El nombre de la enfermedad es obligatorio")
            return
        self.enfermedad_model.add_temp(nombre, sintomatologia, severidad)
        self.view.alert("Agregado", f"Enfermedad '{nombre}' agregada temporalmente")

    def commit_enfermedades(self):
        self.enfermedad_model.commit_all_to_db()
        self.view.alert("Guardado", "Todas las enfermedades temporales se guardaron en la base de datos")
        self.refresh_enfermedades_list()

    def refresh_enfermedades_list(self):
        rows = self.enfermedad_model.list_enfermedades()
        self.view.render_enfermedades(rows)

    # ---------- Usuarios ----------
    def add_user(self, username, password, nombre):
        if not username or not password:
            self.view.alert("Error", "Username y password son obligatorios")
            return
        ok = self.usuario_model.add_user(username, password, nombre)
        if ok:
            self.view.alert("Éxito", "Usuario agregado")
            self.refresh_users_list()
        else:
            self.view.alert("Error", "El usuario ya existe")

    def refresh_users_list(self):
        users = self.usuario_model.list_users()
        self.view.render_users(users)

    def run(self):
        self.view.mainloop()

    def close(self):
        self.db.close()
