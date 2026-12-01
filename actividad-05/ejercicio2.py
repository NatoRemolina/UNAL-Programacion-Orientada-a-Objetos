import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date

# ==========================================
# CLASES LÓGICAS (Modelo)
# ==========================================
class Huesped:
    """Persona que se aloja en una habitación del hotel."""

    def __init__(self, nombre, apellidos, documento):
        self.nombre = nombre
        self.apellidos = apellidos
        self.documento = documento

class Habitacion:
    """Habitación simple del hotel, con su precio por día y su estado."""

    def __init__(self, numero, precio_dia):
        self.numero = numero
        self.precio_dia = precio_dia
        self.huesped = None
        self.fecha_ingreso = None

    def esta_disponible(self):
        return self.huesped is None

    def estado(self):
        return "Disponible" if self.esta_disponible() else "No disponible"

    def ocupar(self, huesped, fecha_ingreso):
        """Registra el ingreso de un huésped a la habitación."""
        if not self.esta_disponible():
            raise ValueError(f"La habitación {self.numero} ya está ocupada")
        self.huesped = huesped
        self.fecha_ingreso = fecha_ingreso

    def calcular_dias(self, fecha_salida):
        """Días de alojamiento entre el ingreso y la salida."""
        if fecha_salida <= self.fecha_ingreso:
            raise ValueError("La fecha de salida debe ser mayor a la fecha de ingreso")
        return (fecha_salida - self.fecha_ingreso).days

    def calcular_total(self, fecha_salida):
        """Total a pagar por el alojamiento."""
        return self.calcular_dias(fecha_salida) * self.precio_dia

    def liberar(self):
        """Deja la habitación disponible de nuevo."""
        self.huesped = None
        self.fecha_ingreso = None

class Hotel:
    """Hotel con diez habitaciones simples.
    Las cinco primeras cuestan $120 000 por día y las otras cinco, $160 000."""

    PRECIO_BAJO = 120000
    PRECIO_ALTO = 160000

    def __init__(self):
        self.habitaciones = []
        for numero in range(1, 11):
            precio = self.PRECIO_BAJO if numero <= 5 else self.PRECIO_ALTO
            self.habitaciones.append(Habitacion(numero, precio))

    def buscar(self, numero):
        """Retorna la habitación con ese número."""
        for habitacion in self.habitaciones:
            if habitacion.numero == numero:
                return habitacion
        raise ValueError(f"No existe la habitación {numero}")

    def habitaciones_ocupadas(self):
        return [h for h in self.habitaciones if not h.esta_disponible()]

# ==========================================
# INTERFAZ GRÁFICA (Tkinter)
# ==========================================
COLOR_FONDO = "#e3f2fd"
COLOR_TEXTO = "#0d47a1"

def configurar_estilos(ventana):
    """Define el estilo azul de los botones.

    Se usa ttk con el tema "clam" porque los botones tk no admiten colores
    de fondo en macOS y el texto blanco quedaría ilegible.
    """
    estilo = ttk.Style(ventana)
    estilo.theme_use("clam")
    estilo.configure("Azul.TButton", background="#2196f3", foreground="white",
                     font=("Arial", 10, "bold"), borderwidth=0, focuscolor="#2196f3")
    estilo.map("Azul.TButton", background=[("active", "#1565c0")])

def leer_fecha(texto):
    """Convierte un texto con formato AAAA-MM-DD en una fecha."""
    try:
        return date.fromisoformat(texto.strip())
    except ValueError:
        raise ValueError("La fecha debe tener el formato AAAA-MM-DD")

class VentanaPrincipal(tk.Tk):
    """Ventana principal con la barra de menús del programa."""

    def __init__(self):
        super().__init__()
        self.title("Gestión del Hotel")
        self.geometry("460x240")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self.hotel = Hotel()

        configurar_estilos(self)
        self._crear_menu()
        self._crear_componentes()
        self.eval('tk::PlaceWindow . center')

    def _crear_menu(self):
        barra = tk.Menu(self)

        menu_hotel = tk.Menu(barra, tearoff=0)
        menu_hotel.add_command(label="Consultar habitaciones", command=self.abrir_habitaciones)
        menu_hotel.add_command(label="Salida de huéspedes", command=self.abrir_salida)
        menu_hotel.add_separator()
        menu_hotel.add_command(label="Salir", command=self.destroy)

        barra.add_cascade(label="Hotel", menu=menu_hotel)
        self.config(menu=barra)

    def _crear_componentes(self):
        tk.Label(self, text="Gestión del Hotel", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Arial", 15, "bold")).pack(pady=20)
        tk.Label(self, text="Use el menú Hotel para consultar las habitaciones\n"
                            "y para registrar la salida de los huéspedes.",
                 bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="center").pack()

        self.lbl_estado = tk.Label(self, text="", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                                   font=("Arial", 11, "bold"))
        self.lbl_estado.pack(pady=25)
        self.actualizar_estado()

    def actualizar_estado(self):
        ocupadas = len(self.hotel.habitaciones_ocupadas())
        self.lbl_estado.config(text=f"Habitaciones ocupadas: {ocupadas} de 10")

    def abrir_habitaciones(self):
        VentanaHabitaciones(self)

    def abrir_salida(self):
        VentanaSalida(self)

class VentanaHabitaciones(tk.Toplevel):
    """Ventana que presenta las diez habitaciones y su estado."""

    def __init__(self, principal):
        super().__init__(principal)
        self.principal = principal

        self.title("Consultar habitaciones")
        self.geometry("460x370")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self._crear_componentes()

    def _crear_componentes(self):
        tk.Label(self, text="Habitaciones del hotel", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Arial", 12, "bold")).pack(pady=10)

        self.tabla = ttk.Treeview(self, columns=("numero", "precio", "estado"),
                                  show="headings", height=10)
        self.tabla.heading("numero", text="Habitación")
        self.tabla.heading("precio", text="Precio por día")
        self.tabla.heading("estado", text="Estado")
        self.tabla.column("numero", width=100, anchor="center")
        self.tabla.column("precio", width=150, anchor="e")
        self.tabla.column("estado", width=150, anchor="center")

        for habitacion in self.principal.hotel.habitaciones:
            self.tabla.insert("", tk.END, values=(
                habitacion.numero, f"${habitacion.precio_dia:,}", habitacion.estado()))

        self.tabla.pack(padx=15)

        ttk.Button(self, text="Ocupar habitación seleccionada",
                   command=self.action_ocupar, style="Azul.TButton").pack(pady=15)

    def action_ocupar(self):
        """Valida la habitación escogida y abre el registro del huésped."""
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección",
                                   "Debe seleccionar el número de la habitación a ocupar.")
            return

        numero = int(self.tabla.item(seleccion[0])["values"][0])
        habitacion = self.principal.hotel.buscar(numero)

        if not habitacion.esta_disponible():
            messagebox.showerror("Habitación ocupada",
                                 f"La habitación {numero} no está disponible.")
            return

        VentanaRegistro(self.principal, habitacion, self)

    def refrescar(self):
        """Vuelve a cargar la tabla con el estado actual de las habitaciones."""
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for habitacion in self.principal.hotel.habitaciones:
            self.tabla.insert("", tk.END, values=(
                habitacion.numero, f"${habitacion.precio_dia:,}", habitacion.estado()))

class VentanaRegistro(tk.Toplevel):
    """Ventana donde se ingresan la fecha de ingreso y los datos del huésped."""

    def __init__(self, principal, habitacion, ventana_habitaciones):
        super().__init__(principal)
        self.principal = principal
        self.habitacion = habitacion
        self.ventana_habitaciones = ventana_habitaciones

        self.title(f"Registro - Habitación {habitacion.numero}")
        self.geometry("380x290")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self._crear_componentes()

    def _crear_componentes(self):
        campo_style = {"bg": COLOR_FONDO, "fg": COLOR_TEXTO, "anchor": "w"}

        tk.Label(self, text=f"Habitación {self.habitacion.numero} · "
                            f"${self.habitacion.precio_dia:,} por día",
                 bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Arial", 11, "bold")).place(x=20, y=15, width=340, height=25)

        etiquetas = ["Fecha ingreso:", "Nombre:", "Apellidos:", "Documento:"]
        self.entradas = []
        for i, texto in enumerate(etiquetas):
            tk.Label(self, text=texto, **campo_style).place(x=20, y=60 + (i * 35), width=120, height=25)
            txt_entry = tk.Entry(self, bd=1, relief="solid")
            txt_entry.place(x=150, y=60 + (i * 35), width=210, height=25)
            self.entradas.append(txt_entry)

        # La fecha de ingreso se sugiere con la fecha de hoy
        self.entradas[0].insert(0, date.today().isoformat())

        tk.Label(self, text="Formato de fecha: AAAA-MM-DD", bg=COLOR_FONDO,
                 fg=COLOR_TEXTO).place(x=150, y=200, width=210, height=20)

        ttk.Button(self, text="Registrar ingreso", command=self.action_registrar,
                   style="Azul.TButton").place(x=90, y=235, width=200, height=35)

    def action_registrar(self):
        """Valida los campos obligatorios y ocupa la habitación."""
        fecha_texto, nombre, apellidos, documento = [e.get().strip() for e in self.entradas]

        if not fecha_texto or not nombre or not apellidos or not documento:
            messagebox.showwarning("Datos incompletos",
                                   "Todos los campos son obligatorios.")
            return

        try:
            fecha_ingreso = leer_fecha(fecha_texto)
            huesped = Huesped(nombre, apellidos, documento)
            self.habitacion.ocupar(huesped, fecha_ingreso)
        except ValueError as excepcion:
            messagebox.showerror("Error en el registro", str(excepcion))
            return

        messagebox.showinfo("Registro correcto",
                            f"{nombre} {apellidos} ocupa la habitación "
                            f"{self.habitacion.numero} desde el {fecha_ingreso}.")
        self.ventana_habitaciones.refrescar()
        self.principal.actualizar_estado()
        self.destroy()

class VentanaSalida(tk.Toplevel):
    """Ventana donde se solicita el número de habitación a entregar."""

    def __init__(self, principal):
        super().__init__(principal)
        self.principal = principal

        self.title("Salida de huéspedes")
        self.geometry("380x200")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self._crear_componentes()

    def _crear_componentes(self):
        tk.Label(self, text="Número de habitación a entregar:", bg=COLOR_FONDO,
                 fg=COLOR_TEXTO, font=("Arial", 11, "bold")
                 ).place(x=20, y=30, width=340, height=25)

        self.txt_numero = tk.Entry(self, bd=1, relief="solid", justify="center")
        self.txt_numero.place(x=130, y=70, width=120, height=30)

        ttk.Button(self, text="Continuar", command=self.action_continuar,
                   style="Azul.TButton").place(x=90, y=125, width=200, height=35)

    def action_continuar(self):
        """Valida el número ingresado y abre el cálculo de la salida."""
        try:
            numero = int(self.txt_numero.get().strip())
            habitacion = self.principal.hotel.buscar(numero)
        except ValueError as excepcion:
            mensaje = str(excepcion)
            if "invalid literal" in mensaje:
                mensaje = "Debe ingresar un número de habitación válido."
            messagebox.showerror("Dato incorrecto", mensaje)
            return

        if habitacion.esta_disponible():
            messagebox.showerror("Habitación libre",
                                 f"La habitación {numero} no está ocupada.")
            return

        VentanaCalculoSalida(self.principal, habitacion, self)

class VentanaCalculoSalida(tk.Toplevel):
    """Ventana que calcula los días de alojamiento y el total a pagar."""

    def __init__(self, principal, habitacion, ventana_salida):
        super().__init__(principal)
        self.principal = principal
        self.habitacion = habitacion
        self.ventana_salida = ventana_salida
        self.total = 0

        self.title(f"Salida - Habitación {habitacion.numero}")
        self.geometry("400x330")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self._crear_componentes()

    def _crear_componentes(self):
        huesped = self.habitacion.huesped
        datos = (f"Habitación {self.habitacion.numero}\n"
                 f"Huésped: {huesped.nombre} {huesped.apellidos}\n"
                 f"Documento: {huesped.documento}\n"
                 f"Fecha de ingreso: {self.habitacion.fecha_ingreso}\n"
                 f"Precio por día: ${self.habitacion.precio_dia:,}")

        tk.Label(self, text=datos, bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="left",
                 anchor="nw").place(x=20, y=15, width=360, height=100)

        tk.Label(self, text="Fecha de salida:", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 anchor="w").place(x=20, y=125, width=120, height=25)
        self.txt_fecha = tk.Entry(self, bd=1, relief="solid")
        self.txt_fecha.insert(0, date.today().isoformat())
        self.txt_fecha.place(x=150, y=125, width=210, height=25)

        ttk.Button(self, text="Calcular total", command=self.action_calcular,
                   style="Azul.TButton").place(x=100, y=165, width=200, height=32)

        self.lbl_resultado = tk.Label(self, text="", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                                      justify="left", anchor="nw")
        self.lbl_resultado.place(x=20, y=205, width=360, height=50)

        # El botón de registrar salida solo se habilita tras calcular el total
        self.btn_registrar = ttk.Button(self, text="Registrar salida",
                                        command=self.action_registrar, style="Azul.TButton")
        self.btn_registrar.place(x=100, y=265, width=200, height=35)
        self.btn_registrar.state(["disabled"])

    def action_calcular(self):
        """Calcula los días de alojamiento y el total a pagar."""
        try:
            fecha_salida = leer_fecha(self.txt_fecha.get())
            dias = self.habitacion.calcular_dias(fecha_salida)
            self.total = self.habitacion.calcular_total(fecha_salida)
        except ValueError as excepcion:
            self.lbl_resultado.config(text="")
            self.btn_registrar.state(["disabled"])
            messagebox.showerror("Fecha no válida", str(excepcion))
            return

        self.lbl_resultado.config(text=f"Días de alojamiento: {dias}\n"
                                       f"Total a pagar: ${self.total:,.2f}")
        self.btn_registrar.state(["!disabled"])

    def action_registrar(self):
        """Libera la habitación y cierra las ventanas de salida."""
        numero = self.habitacion.numero
        self.habitacion.liberar()
        self.principal.actualizar_estado()

        messagebox.showinfo("Salida registrada",
                            f"La habitación {numero} queda disponible.\n"
                            f"Total pagado: ${self.total:,.2f}")
        self.destroy()
        self.ventana_salida.destroy()

# ==========================================
# BLOQUE PRINCIPAL
# ==========================================
if __name__ == "__main__":
    app = VentanaPrincipal()
    app.mainloop()
