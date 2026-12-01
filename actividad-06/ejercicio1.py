import tkinter as tk
from tkinter import messagebox, ttk
import os

# ==========================================
# CLASES LÓGICAS (Modelo)
# ==========================================
class Contacto:
    """Contacto de la agenda: un nombre y un número telefónico."""

    def __init__(self, nombre, telefono):
        self.nombre = nombre
        self.telefono = telefono

    def a_linea(self):
        """Representa el contacto como una línea del archivo de texto."""
        return f"{self.nombre},{self.telefono}"

    @staticmethod
    def desde_linea(linea):
        """Construye un contacto a partir de una línea del archivo."""
        partes = linea.strip().split(",")
        if len(partes) != 2:
            raise ValueError(f"Línea con formato incorrecto: {linea.strip()}")
        return Contacto(partes[0].strip(), partes[1].strip())

class AgendaContactos:
    """Agenda guardada en un archivo de texto.
    Implementa las cuatro operaciones: crear, leer, actualizar y eliminar."""

    def __init__(self, ruta):
        self.ruta = ruta

    # ---------- READ ----------
    def leer_todos(self):
        """Retorna la lista de contactos guardados en el archivo."""
        if not os.path.exists(self.ruta):
            return []

        contactos = []
        with open(self.ruta, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                if linea.strip():
                    contactos.append(Contacto.desde_linea(linea))
        return contactos

    def buscar(self, nombre):
        """Retorna el contacto con ese nombre, o None si no existe."""
        for contacto in self.leer_todos():
            if contacto.nombre.lower() == nombre.lower():
                return contacto
        return None

    # ---------- CREATE ----------
    def crear(self, contacto):
        """Agrega un contacto nuevo al final del archivo."""
        if self.buscar(contacto.nombre) is not None:
            raise ValueError(f"El contacto {contacto.nombre} ya existe en la agenda")

        with open(self.ruta, "a", encoding="utf-8") as archivo:
            archivo.write(contacto.a_linea() + "\n")

    # ---------- UPDATE ----------
    def actualizar(self, nombre_original, contacto_nuevo):
        """Reemplaza los datos del contacto indicado."""
        contactos = self.leer_todos()
        posicion = None

        for i, contacto in enumerate(contactos):
            if contacto.nombre.lower() == nombre_original.lower():
                posicion = i
                break

        if posicion is None:
            raise ValueError(f"No existe el contacto {nombre_original}")

        # Si cambia el nombre, el nuevo no puede estar ya en uso
        if contacto_nuevo.nombre.lower() != nombre_original.lower():
            if self.buscar(contacto_nuevo.nombre) is not None:
                raise ValueError(f"Ya existe un contacto llamado {contacto_nuevo.nombre}")

        contactos[posicion] = contacto_nuevo
        self._guardar_todos(contactos)

    # ---------- DELETE ----------
    def eliminar(self, nombre):
        """Borra del archivo el contacto indicado."""
        contactos = self.leer_todos()
        restantes = [c for c in contactos if c.nombre.lower() != nombre.lower()]

        if len(restantes) == len(contactos):
            raise ValueError(f"No existe el contacto {nombre}")

        self._guardar_todos(restantes)

    def _guardar_todos(self, contactos):
        """Reescribe el archivo completo con la lista de contactos recibida."""
        with open(self.ruta, "w", encoding="utf-8") as archivo:
            for contacto in contactos:
                archivo.write(contacto.a_linea() + "\n")

# ==========================================
# INTERFAZ GRÁFICA (Tkinter)
# ==========================================
COLOR_FONDO = "#e3f2fd"
COLOR_TEXTO = "#0d47a1"

class VentanaAgenda(tk.Tk):
    """Formulario con los cuatro botones de la aplicación."""

    ARCHIVO = "contactos.txt"

    def __init__(self):
        super().__init__()
        self.title("Agenda de Contactos")
        self.geometry("560x480")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        carpeta = os.path.dirname(os.path.abspath(__file__))
        self.agenda = AgendaContactos(os.path.join(carpeta, self.ARCHIVO))

        self._crear_estilos()
        self._crear_componentes()
        self.action_read()
        self.eval('tk::PlaceWindow . center')

    def _crear_estilos(self):
        # Se usa ttk con el tema "clam" porque los botones tk no admiten
        # colores de fondo en macOS y el texto blanco quedaría ilegible.
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        colores = {"Create": "#2e7d32", "Read": "#1976d2",
                   "Update": "#ef6c00", "Delete": "#c62828"}
        for nombre, color in colores.items():
            estilo.configure(f"{nombre}.TButton", background=color, foreground="white",
                             font=("Arial", 10, "bold"), borderwidth=0, focuscolor=color)
            estilo.map(f"{nombre}.TButton", background=[("active", color)])

    def _crear_componentes(self):
        campo_style = {"bg": COLOR_FONDO, "fg": COLOR_TEXTO, "anchor": "w",
                       "font": ("Arial", 10, "bold")}

        tk.Label(self, text="Agenda de Contactos", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Arial", 15, "bold")).place(x=20, y=15, width=520, height=30)

        # --- Formulario ---
        tk.Label(self, text="Nombre:", **campo_style).place(x=20, y=65, width=90, height=25)
        self.txt_nombre = tk.Entry(self, bd=1, relief="solid")
        self.txt_nombre.place(x=115, y=65, width=425, height=25)

        tk.Label(self, text="Teléfono:", **campo_style).place(x=20, y=100, width=90, height=25)
        self.txt_telefono = tk.Entry(self, bd=1, relief="solid")
        self.txt_telefono.place(x=115, y=100, width=425, height=25)

        # --- Botones del CRUD ---
        ttk.Button(self, text="Create", command=self.action_create,
                   style="Create.TButton").place(x=20, y=145, width=125, height=35)
        ttk.Button(self, text="Read", command=self.action_read,
                   style="Read.TButton").place(x=155, y=145, width=125, height=35)
        ttk.Button(self, text="Update", command=self.action_update,
                   style="Update.TButton").place(x=290, y=145, width=125, height=35)
        ttk.Button(self, text="Delete", command=self.action_delete,
                   style="Delete.TButton").place(x=425, y=145, width=115, height=35)

        # --- Tabla de contactos ---
        self.tabla = ttk.Treeview(self, columns=("nombre", "telefono"),
                                  show="headings", height=11)
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("telefono", text="Teléfono")
        self.tabla.column("nombre", width=320)
        self.tabla.column("telefono", width=200, anchor="center")
        self.tabla.place(x=20, y=200, width=520, height=230)
        self.tabla.bind("<<TreeviewSelect>>", self.al_seleccionar)

        self.lbl_estado = tk.Label(self, text="", bg=COLOR_FONDO, fg=COLOR_TEXTO, anchor="w")
        self.lbl_estado.place(x=20, y=440, width=520, height=25)

        # El nombre seleccionado en la tabla, necesario para actualizar o borrar
        self.nombre_seleccionado = None

    # ---------- Operaciones ----------
    def action_create(self):
        """Crea un contacto nuevo con los datos del formulario."""
        datos = self.leer_formulario()
        if datos is None:
            return

        try:
            self.agenda.crear(Contacto(*datos))
        except (ValueError, OSError) as excepcion:
            messagebox.showerror("No se pudo crear", str(excepcion))
            return

        self.action_read()
        self.limpiar_formulario()
        self.lbl_estado.config(text=f"Contacto {datos[0]} creado.")

    def action_read(self):
        """Lee el archivo y muestra todos los contactos en la tabla."""
        try:
            contactos = self.agenda.leer_todos()
        except (ValueError, OSError) as excepcion:
            messagebox.showerror("No se pudo leer", str(excepcion))
            return

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for contacto in contactos:
            self.tabla.insert("", tk.END, values=(contacto.nombre, contacto.telefono))

        self.nombre_seleccionado = None
        self.lbl_estado.config(text=f"Contactos en la agenda: {len(contactos)}")

    def action_update(self):
        """Actualiza el contacto seleccionado con los datos del formulario."""
        if self.nombre_seleccionado is None:
            messagebox.showwarning("Sin selección",
                                   "Seleccione en la tabla el contacto que desea actualizar.")
            return

        datos = self.leer_formulario()
        if datos is None:
            return

        try:
            self.agenda.actualizar(self.nombre_seleccionado, Contacto(*datos))
        except (ValueError, OSError) as excepcion:
            messagebox.showerror("No se pudo actualizar", str(excepcion))
            return

        nombre_anterior = self.nombre_seleccionado
        self.action_read()
        self.limpiar_formulario()
        self.lbl_estado.config(text=f"Contacto {nombre_anterior} actualizado.")

    def action_delete(self):
        """Elimina de la agenda el contacto seleccionado."""
        if self.nombre_seleccionado is None:
            messagebox.showwarning("Sin selección",
                                   "Seleccione en la tabla el contacto que desea eliminar.")
            return

        if not messagebox.askyesno("Confirmar",
                                   f"¿Desea eliminar a {self.nombre_seleccionado} de la agenda?"):
            return

        try:
            self.agenda.eliminar(self.nombre_seleccionado)
        except (ValueError, OSError) as excepcion:
            messagebox.showerror("No se pudo eliminar", str(excepcion))
            return

        nombre_borrado = self.nombre_seleccionado
        self.action_read()
        self.limpiar_formulario()
        self.lbl_estado.config(text=f"Contacto {nombre_borrado} eliminado.")

    # ---------- Apoyo ----------
    def al_seleccionar(self, evento):
        """Lleva al formulario los datos de la fila seleccionada."""
        seleccion = self.tabla.selection()
        if not seleccion:
            return

        nombre, telefono = self.tabla.item(seleccion[0])["values"]
        self.nombre_seleccionado = str(nombre)

        self.txt_nombre.delete(0, tk.END)
        self.txt_nombre.insert(0, nombre)
        self.txt_telefono.delete(0, tk.END)
        self.txt_telefono.insert(0, telefono)

    def leer_formulario(self):
        """Valida el formulario y retorna el nombre y el teléfono."""
        nombre = self.txt_nombre.get().strip()
        telefono = self.txt_telefono.get().strip()

        if not nombre or not telefono:
            messagebox.showwarning("Datos incompletos",
                                   "El nombre y el teléfono son obligatorios.")
            return None

        if "," in nombre or "," in telefono:
            messagebox.showwarning("Dato no válido",
                                   "Los datos no pueden contener comas.")
            return None

        if not telefono.isdigit():
            messagebox.showwarning("Teléfono no válido",
                                   "El teléfono solo admite dígitos.")
            return None

        return nombre, telefono

    def limpiar_formulario(self):
        self.txt_nombre.delete(0, tk.END)
        self.txt_telefono.delete(0, tk.END)

# ==========================================
# BLOQUE PRINCIPAL
# ==========================================
if __name__ == "__main__":
    app = VentanaAgenda()
    app.mainloop()
