import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os

# ==========================================
# CLASES LÓGICAS (Modelo)
# ==========================================
class Empleado:
    """Empleado de la empresa y cálculo de su salario mensual."""

    def __init__(self, nombre, apellidos, cargo, genero, salario_dia,
                 dias_trabajados, otros_ingresos, pagos_salud, aporte_pensiones):
        self.nombre = nombre
        self.apellidos = apellidos
        self.cargo = cargo
        self.genero = genero
        self.salario_dia = salario_dia
        self.dias_trabajados = dias_trabajados
        self.otros_ingresos = otros_ingresos
        self.pagos_salud = pagos_salud
        self.aporte_pensiones = aporte_pensiones

    def calcular_salario_mensual(self):
        # (días trabajados * salario por día) + otros ingresos
        #   - pagos por salud - aporte a pensiones
        return ((self.dias_trabajados * self.salario_dia) + self.otros_ingresos
                - self.pagos_salud - self.aporte_pensiones)

class Nomina:
    """Conjunto de empleados de la empresa."""

    def __init__(self):
        self.empleados = []

    def agregar(self, empleado):
        self.empleados.append(empleado)

    def calcular_total(self):
        """Suma los salarios mensuales de todos los empleados."""
        return sum(empleado.calcular_salario_mensual() for empleado in self.empleados)

    def guardar_archivo(self, carpeta):
        """Genera el archivo Nómina.txt en la carpeta indicada."""
        ruta = os.path.join(carpeta, "Nómina.txt")
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write("NÓMINA DE LA EMPRESA\n")
            archivo.write("=" * 60 + "\n\n")
            for empleado in self.empleados:
                archivo.write(f"Nombre: {empleado.nombre} {empleado.apellidos}\n")
                archivo.write(f"Cargo: {empleado.cargo}\n")
                archivo.write(f"Género: {empleado.genero}\n")
                archivo.write(f"Salario por día: ${empleado.salario_dia:,.2f}\n")
                archivo.write(f"Días trabajados: {empleado.dias_trabajados}\n")
                archivo.write(f"Otros ingresos: ${empleado.otros_ingresos:,.2f}\n")
                archivo.write(f"Pagos por salud: ${empleado.pagos_salud:,.2f}\n")
                archivo.write(f"Aporte a pensiones: ${empleado.aporte_pensiones:,.2f}\n")
                archivo.write(f"Salario mensual: ${empleado.calcular_salario_mensual():,.2f}\n")
                archivo.write("-" * 60 + "\n")
            archivo.write(f"\nTOTAL NÓMINA: ${self.calcular_total():,.2f}\n")
        return ruta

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

class VentanaPrincipal(tk.Tk):
    """Ventana principal con la barra de menús del programa."""

    def __init__(self):
        super().__init__()
        self.title("Nómina de Empleados")
        self.geometry("460x240")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self.nomina = Nomina()

        configurar_estilos(self)
        self._crear_menu()
        self._crear_componentes()
        self.eval('tk::PlaceWindow . center')

    def _crear_menu(self):
        barra = tk.Menu(self)

        menu_nomina = tk.Menu(barra, tearoff=0)
        menu_nomina.add_command(label="Agregar empleado", command=self.abrir_agregar)
        menu_nomina.add_command(label="Calcular nómina", command=self.abrir_calcular)
        menu_nomina.add_command(label="Guardar archivo", command=self.action_guardar)
        menu_nomina.add_separator()
        menu_nomina.add_command(label="Salir", command=self.destroy)

        barra.add_cascade(label="Nómina", menu=menu_nomina)
        self.config(menu=barra)

    def _crear_componentes(self):
        tk.Label(self, text="Nómina de Empleados", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Arial", 15, "bold")).pack(pady=20)
        tk.Label(self, text="Use el menú Nómina para agregar empleados,\n"
                            "calcular la nómina y guardar el archivo.",
                 bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="center").pack()

        self.lbl_estado = tk.Label(self, text="Empleados registrados: 0",
                                   bg=COLOR_FONDO, fg=COLOR_TEXTO,
                                   font=("Arial", 11, "bold"))
        self.lbl_estado.pack(pady=25)

    def abrir_agregar(self):
        VentanaAgregarEmpleado(self)

    def abrir_calcular(self):
        if not self.nomina.empleados:
            messagebox.showwarning("Sin empleados", "Primero debe agregar empleados.")
            return
        VentanaCalcularNomina(self)

    def action_guardar(self):
        """Pide una carpeta y genera en ella el archivo Nómina.txt."""
        if not self.nomina.empleados:
            messagebox.showwarning("Sin empleados", "Primero debe agregar empleados.")
            return

        carpeta = filedialog.askdirectory(title="Seleccione la carpeta donde guardar el archivo")
        if not carpeta:
            return

        try:
            ruta = self.nomina.guardar_archivo(carpeta)
            messagebox.showinfo("Archivo guardado", f"Se generó el archivo:\n{ruta}")
        except OSError:
            messagebox.showerror("Error", "No se pudo escribir el archivo en esa carpeta.")

    def actualizar_estado(self):
        self.lbl_estado.config(
            text=f"Empleados registrados: {len(self.nomina.empleados)}")

class VentanaAgregarEmpleado(tk.Toplevel):
    """Ventana con el formulario de datos de un empleado."""

    CARGOS = ["Directivo", "Estratégico", "Operativo"]

    def __init__(self, principal):
        super().__init__(principal)
        self.principal = principal

        self.title("Agregar empleado")
        self.geometry("420x480")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self._crear_componentes()

    def _crear_componentes(self):
        campo_style = {"bg": COLOR_FONDO, "fg": COLOR_TEXTO, "anchor": "w"}

        # --- Datos de texto ---
        tk.Label(self, text="Nombre:", **campo_style).place(x=20, y=20, width=150, height=25)
        self.txt_nombre = tk.Entry(self, bd=1, relief="solid")
        self.txt_nombre.place(x=180, y=20, width=215, height=25)

        tk.Label(self, text="Apellidos:", **campo_style).place(x=20, y=55, width=150, height=25)
        self.txt_apellidos = tk.Entry(self, bd=1, relief="solid")
        self.txt_apellidos.place(x=180, y=55, width=215, height=25)

        # --- Cargo: lista de selección ---
        tk.Label(self, text="Cargo:", **campo_style).place(x=20, y=90, width=150, height=25)
        self.lst_cargo = tk.Listbox(self, height=3, exportselection=False, bd=1, relief="solid")
        for cargo in self.CARGOS:
            self.lst_cargo.insert(tk.END, cargo)
        self.lst_cargo.selection_set(0)
        self.lst_cargo.place(x=180, y=90, width=215, height=60)

        # --- Género: opciones excluyentes ---
        tk.Label(self, text="Género:", **campo_style).place(x=20, y=160, width=150, height=25)
        self.genero = tk.StringVar(value="Masculino")
        tk.Radiobutton(self, text="Masculino", variable=self.genero, value="Masculino",
                       bg=COLOR_FONDO, fg=COLOR_TEXTO, selectcolor=COLOR_FONDO
                       ).place(x=180, y=160, width=100, height=25)
        tk.Radiobutton(self, text="Femenino", variable=self.genero, value="Femenino",
                       bg=COLOR_FONDO, fg=COLOR_TEXTO, selectcolor=COLOR_FONDO
                       ).place(x=290, y=160, width=100, height=25)

        # --- Días trabajados: selector numérico de 1 a 31 ---
        tk.Label(self, text="Días trabajados:", **campo_style).place(x=20, y=195, width=150, height=25)
        self.spn_dias = tk.Spinbox(self, from_=1, to=31, bd=1, relief="solid")
        self.spn_dias.place(x=180, y=195, width=215, height=25)

        # --- Valores en pesos ---
        etiquetas = ["Salario por día:", "Otros ingresos:", "Pagos por salud:", "Aporte pensiones:"]
        self.entradas_valores = []
        for i, texto in enumerate(etiquetas):
            tk.Label(self, text=texto, **campo_style).place(x=20, y=235 + (i * 35), width=150, height=25)
            txt_entry = tk.Entry(self, bd=1, relief="solid")
            txt_entry.insert(0, "0")
            txt_entry.place(x=180, y=235 + (i * 35), width=215, height=25)
            self.entradas_valores.append(txt_entry)

        ttk.Button(self, text="Agregar empleado", command=self.action_agregar,
                   style="Azul.TButton").place(x=110, y=400, width=200, height=35)

    def action_agregar(self):
        """Valida los datos y agrega el empleado a la nómina."""
        nombre = self.txt_nombre.get().strip()
        apellidos = self.txt_apellidos.get().strip()

        if not nombre or not apellidos:
            messagebox.showwarning("Datos incompletos",
                                   "El nombre y los apellidos son obligatorios.")
            return

        try:
            valores = [float(entrada.get()) for entrada in self.entradas_valores]
            dias = int(self.spn_dias.get())
        except ValueError:
            messagebox.showerror("Error", "Los valores en pesos deben ser numéricos.")
            return

        salario_dia, otros_ingresos, pagos_salud, aporte_pensiones = valores
        cargo = self.CARGOS[self.lst_cargo.curselection()[0]]

        empleado = Empleado(nombre, apellidos, cargo, self.genero.get(), salario_dia,
                            dias, otros_ingresos, pagos_salud, aporte_pensiones)
        self.principal.nomina.agregar(empleado)
        self.principal.actualizar_estado()

        messagebox.showinfo("Empleado agregado",
                            f"{nombre} {apellidos} fue agregado a la nómina.")
        self.destroy()

class VentanaCalcularNomina(tk.Toplevel):
    """Ventana que muestra la nómina en formato de tabla."""

    def __init__(self, principal):
        super().__init__(principal)
        self.principal = principal

        self.title("Calcular nómina")
        self.geometry("520x340")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self._crear_componentes()

    def _crear_componentes(self):
        tk.Label(self, text="Nómina de la empresa", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Arial", 12, "bold")).pack(pady=10)

        # Cada fila de la tabla corresponde a un empleado
        tabla = ttk.Treeview(self, columns=("nombres", "apellidos", "sueldo"),
                             show="headings", height=9)
        tabla.heading("nombres", text="Nombres")
        tabla.heading("apellidos", text="Apellidos")
        tabla.heading("sueldo", text="Sueldo mensual")
        tabla.column("nombres", width=150)
        tabla.column("apellidos", width=170)
        tabla.column("sueldo", width=150, anchor="e")

        for empleado in self.principal.nomina.empleados:
            tabla.insert("", tk.END, values=(
                empleado.nombre, empleado.apellidos,
                f"${empleado.calcular_salario_mensual():,.2f}"))

        tabla.pack(padx=15)

        total = self.principal.nomina.calcular_total()
        tk.Label(self, text=f"Total nómina de la empresa: ${total:,.2f}",
                 bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Arial", 11, "bold")).pack(pady=15)

# ==========================================
# BLOQUE PRINCIPAL
# ==========================================
if __name__ == "__main__":
    app = VentanaPrincipal()
    app.mainloop()
