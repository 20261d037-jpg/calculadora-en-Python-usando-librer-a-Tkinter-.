import tkinter as tk
from tkinter import messagebox
from decimal import Decimal, getcontext, InvalidOperation

# Configurar la precisión global a 28 dígitos significativos
getcontext().prec = 28

class CalculadoraPrecision:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Calculadora de Alta Precisión")
        self.ventana.geometry("380x500")
        self.ventana.configure(bg="#202020")
        self.ventana.resizable(False, False)

        self.expresion = ""
        self.operador_pendiente = ""
        self.primer_numero = None
        self.reiniciar_pantalla = False

        self.crear_interfaz()

    def crear_interfaz(self):
        # Pantalla de visualización
        self.pantalla = tk.Entry(
            self.ventana, 
            font=("Arial", 24, "bold"), 
            bg="#202020", 
            fg="#FFFFFF", 
            bd=0, 
            justify="right"
        )
        self.pantalla.pack(fill="both", ipadx=8, ipady=20, padx=10, pady=10)
        self.pantalla.insert(0, "0")

        # Contenedor de botones
        contenedor_botones = tk.Frame(self.ventana, bg="#202020")
        contenedor_botones.pack(fill="both", expand=True, padx=5, pady=5)

        # Configuración de la cuadrícula de botones
        botones = [
            ('C', 0, 0, '#A5A5A5', '#000000'), ('/', 0, 1, '#FE9E09', '#FFFFFF'), 
            ('*', 0, 2, '#FE9E09', '#FFFFFF'), ('-', 0, 3, '#FE9E09', '#FFFFFF'),
            ('7', 1, 0, '#333333', '#FFFFFF'), ('8', 1, 1, '#333333', '#FFFFFF'), 
            ('9', 1, 2, '#333333', '#FFFFFF'), ('+', 1, 3, '#FE9E09', '#FFFFFF'),
            ('4', 2, 0, '#333333', '#FFFFFF'), ('5', 2, 1, '#333333', '#FFFFFF'), 
            ('6', 2, 2, '#333333', '#FFFFFF'), ('^', 2, 3, '#FE9E09', '#FFFFFF'),
            ('1', 3, 0, '#333333', '#FFFFFF'), ('2', 3, 1, '#333333', '#FFFFFF'), 
            ('3', 3, 2, '#333333', '#FFFFFF'), ('=', 3, 4, '#FE9E09', '#FFFFFF'), # Expandido verticalmente
            ('0', 4, 0, '#333333', '#FFFFFF'), ('.', 4, 2, '#333333', '#FFFFFF')
        ]

        # Ajustar pesos de filas y columnas para que sean simétricas
        for i in range(5):
            contenedor_botones.rowconfigure(i, weight=1)
        for j in range(4):
            contenedor_botones.columnconfigure(j, weight=1)

        # Renderizar botones en la interfaz
        for texto, fila, col, bg_color, fg_color in botones:
            # Caso especial para el botón de igual que ocupa dos filas
            rspan = 2 if texto == '=' else 1
            cspan = 2 if texto == '0' else 1

            btn = tk.Button(
                contenedor_botones, 
                text=texto, 
                font=("Arial", 16, "bold"),
                bg=bg_color, 
                fg=fg_color, 
                bd=0,
                activebackground="#555555",
                command=lambda t=texto: self.procesar_evento(t)
            )
            btn.grid(row=fila, column=col, rowspan=rspan, columnspan=cspan, sticky="nsew", padx=2, pady=2)

    def procesar_evento(self, valor):
        contenido_actual = self.pantalla.get()

        # Limpiar pantalla
        if valor == 'C':
            self.pantalla.delete(0, tk.END)
            self.pantalla.insert(0, "0")
            self.primer_numero = None
            self.operador_pendiente = ""
            self.reiniciar_pantalla = False
            return

        # Introducción de números y punto decimal
        if valor in '0123456789.':
            if self.reiniciar_pantalla:
                self.pantalla.delete(0, tk.END)
                self.reiniciar_pantalla = False
                contenido_actual = ""

            if valor == '.' and '.' in contenido_actual:
                return
            if contenido_actual == "0" and valor != '.':
                self.pantalla.delete(0, tk.END)
            
            self.pantalla.insert(tk.END, valor)

        # Operadores aritméticos
        elif valor in '+-*/^':
            try:
                self.primer_numero = Decimal(contenido_actual)
                self.operador_pendiente = valor
                self.reiniciar_pantalla = True
            except InvalidOperation:
                self.mostrar_error()

        # Ejecución del cálculo
        elif valor == '=':
            if not self.operador_pendiente or self.primer_numero is None:
                return

            try:
                segundo_numero = Decimal(contenido_actual)
                resultado = Decimal(0)

                if self.operador_pendiente == '+':
                    resultado = self.primer_numero + segundo_numero
                elif self.operador_pendiente == '-':
                    resultado = self.primer_numero - segundo_numero
                elif self.operador_pendiente == '*':
                    resultado = self.primer_numero * segundo_numero
                elif self.operador_pendiente == '/':
                    if segundo_numero == 0:
                        messagebox.showerror("Error", "No se puede dividir entre cero.")
                        self.procesar_evento('C')
                        return
                    resultado = self.primer_numero / segundo_numero
                elif self.operador_pendiente == '^':
                    resultado = self.primer_numero ** segundo_numero

                # Eliminar ceros a la derecha innecesarios para mejorar la lectura
                resultado_formateado = f"{resultado:f}".rstrip('0').rstrip('.') if '.' in f"{resultado:f}" else f"{resultado:f}"
                
                self.pantalla.delete(0, tk.END)
                self.pantalla.insert(0, resultado_formateado)
                
                self.primer_numero = None
                self.operador_pendiente = ""
                self.reiniciar_pantalla = True

            except InvalidOperation:
                self.mostrar_error()
            except OverflowError:
                messagebox.showerror("Error", "Resultado demasiado grande para ser calculado.")
                self.procesar_evento('C')

    def mostrar_error(self):
        messagebox.showerror("Error", "Entrada inválida.")
        self.procesar_evento('C')

if __name__ == "__main__":
    ventana_principal = tk.Tk()
    app = CalculadoraPrecision(ventana_principal)
    ventana_principal.mainloop()
