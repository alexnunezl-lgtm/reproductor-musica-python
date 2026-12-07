import os
import tkinter as tk
from tkinter import filedialog, messagebox
import pygame


class ReproductorMusica:
    FORMATOS_SOPORTADOS = (".mp3", ".wav", ".ogg")

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Reproductor de Música con Python")
        self.root.geometry("560x440")
        self.root.resizable(False, False)

        # Inicializar pygame.mixer
        pygame.mixer.init()

        # Estado de la lista y reproducción
        self.carpeta_actual: str | None = None
        self.lista_canciones: list[str] = []  # Rutas completas
        self.indice_actual: int = -1
        self.pausado: bool = False
        self.reproduciendo: bool = False
        self.duracion_total: float = 0.0  # En segundos
        self.offset_tiempo: float = 0.0   # Para adelantar/retroceder dentro de la canción

        self._construir_interfaz()
        self._actualizar_tiempo()

    def _construir_interfaz(self):
        # Botón para cargar carpeta
        frame_carpeta = tk.Frame(self.root, padx=10, pady=8)
        frame_carpeta.pack(fill=tk.X)

        btn_cargar = tk.Button(
            frame_carpeta,
            text="Cargar carpeta",
            command=self.cargar_carpeta,
            width=14,
        )
        btn_cargar.pack(side=tk.LEFT)

        self.lbl_carpeta = tk.Label(
            frame_carpeta,
            text="Sin carpeta cargada",
            anchor="w",
            fg="#555555",
        )
        self.lbl_carpeta.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)

        # Título de la canción actual
        frame_titulo = tk.Frame(self.root, padx=10, pady=4)
        frame_titulo.pack(fill=tk.X)

        tk.Label(frame_titulo, text="Canción actual:", font=("Arial", 10, "bold")).pack(
            anchor="w"
        )
        self.lbl_cancion = tk.Label(
            frame_titulo,
            text="Ninguna canción seleccionada",
            font=("Arial", 11),
            fg="#1a5276",
            anchor="w",
        )
        self.lbl_cancion.pack(fill=tk.X)

        # Tiempo transcurrido / duración total
        frame_tiempo = tk.Frame(self.root, padx=10, pady=2)
        frame_tiempo.pack(fill=tk.X)

        self.lbl_tiempo = tk.Label(
            frame_tiempo,
            text="00:00 / 00:00",
            font=("Consolas", 10),
        )
        self.lbl_tiempo.pack(anchor="e")

        # Lista de reproducción (Listbox)
        frame_lista = tk.Frame(self.root, padx=10, pady=6)
        frame_lista.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(frame_lista)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(
            frame_lista,
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
            font=("Arial", 10),
            activestyle="none",
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)

        # Doble clic o selección para reproducir
        self.listbox.bind("<Double-Button-1>", self._al_doble_clic)

        # Controles de reproducción
        frame_controles = tk.Frame(self.root, padx=10, pady=8)
        frame_controles.pack(fill=tk.X)

        tk.Button(frame_controles, text="⏮ Anterior", width=9, command=self.cancion_anterior).pack(
            side=tk.LEFT, padx=2
        )
        tk.Button(frame_controles, text="▶ Reproducir", width=11, command=self.reproducir).pack(
            side=tk.LEFT, padx=2
        )
        tk.Button(frame_controles, text="⏸ Pausa", width=8, command=self.pausar).pack(
            side=tk.LEFT, padx=2
        )
        tk.Button(frame_controles, text="⏹ Detener", width=9, command=self.detener).pack(
            side=tk.LEFT, padx=2
        )
        
        tk.Button(frame_controles, text="⏭ Siguiente", width=9, command=self.cancion_siguiente).pack(
            side=tk.LEFT, padx=2
        )

        # Control de volumen
        frame_volumen = tk.Frame(self.root, padx=10, pady=(10))
        frame_volumen.pack(fill=tk.X)

        tk.Label(frame_volumen, text="Volumen:", font=("Arial", 10)).pack(side=tk.LEFT)

        self.escala_volumen = tk.Scale(
            frame_volumen,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            command=self.cambiar_volumen,
            length=220,
        )
        self.escala_volumen.set(70)
        pygame.mixer.music.set_volume(0.7)
        self.escala_volumen.pack(side=tk.LEFT, padx=8)

        self.lbl_volumen = tk.Label(frame_volumen, text="70%", width=5)
        self.lbl_volumen.pack(side=tk.LEFT)

    # --- Carga de carpeta y selección ---

    def cargar_carpeta(self):
        carpeta = filedialog.askdirectory(title="Seleccionar carpeta de música")
        if not carpeta:
            return

        archivos = sorted(
            f
            for f in os.listdir(carpeta)
            if os.path.isfile(os.path.join(carpeta, f))
            and f.lower().endswith(self.FORMATOS_SOPORTADOS)
        )

        if not archivos:
            messagebox.showwarning(
                "Sin canciones",
                "No se encontraron archivos de audio (.mp3, .wav, .ogg) en la carpeta.",
            )
            return

        self.detener()
        self.carpeta_actual = carpeta
        self.lista_canciones = [os.path.join(carpeta, f) for f in archivos]
        self.lbl_carpeta.config(text=carpeta)

        self.listbox.delete(0, tk.END)
        for archivo in archivos:
            self.listbox.insert(tk.END, archivo)

        self.indice_actual = 0
        self.listbox.selection_set(0)
        self._preparar_cancion(self.indice_actual, reproducir_ahora=False)

    def _al_doble_clic(self, _event):
        seleccion = self.listbox.curselection()
        if seleccion:
            self.indice_actual = seleccion[0]
            self._preparar_cancion(self.indice_actual, reproducir_ahora=True)

    def _obtener_indice_seleccionado(self) -> int | None:
        seleccion = self.listbox.curselection()
        if seleccion:
            return seleccion[0]
        if 0 <= self.indice_actual < len(self.lista_canciones):
            return self.indice_actual
        return None

    def _preparar_cancion(self, indice: int, reproducir_ahora: bool = True, inicio_seg: float = 0.0):
        if not (0 <= indice < len(self.lista_canciones)):
            return

        ruta = self.lista_canciones[indice]
        nombre = os.path.basename(ruta)

        try:
            pygame.mixer.music.load(ruta)
            # Obtener duración total usando pygame.mixer.Sound cuando sea posible
            try:
                sonido = pygame.mixer.Sound(ruta)
                self.duracion_total = sonido.get_length()
            except pygame.error:
                self.duracion_total = 0.0

            self.indice_actual = indice
            self.offset_tiempo = inicio_seg
            self.pausado = False
            self.reproduciendo = False

            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(indice)
            self.listbox.see(indice)
            self.lbl_cancion.config(text=nombre)

            if reproducir_ahora:
                pygame.mixer.music.play(start=inicio_seg)
                self.reproduciendo = True
            else:
                self._refrescar_etiqueta_tiempo(inicio_seg)
        except pygame.error as exc:
            messagebox.showerror("Error de audio", f"No se pudo cargar '{nombre}':\n{exc}")

    # --- Controles de reproducción ---

    def reproducir(self):
        if not self.lista_canciones:
            messagebox.showinfo("Lista vacía", "Primero carga una carpeta con canciones.")
            return

        # Continuar si estaba pausada
        if self.pausado:
            pygame.mixer.music.unpause()
            self.pausado = False
            self.reproduciendo = True
            return

        indice = self._obtener_indice_seleccionado()
        if indice is None:
            indice = 0

        # Si ya está cargada la misma canción y detenida, reproducir desde inicio
        if indice == self.indice_actual and not self.reproduciendo:
            self._preparar_cancion(indice, reproducir_ahora=True, inicio_seg=0.0)
        elif indice != self.indice_actual or not pygame.mixer.music.get_busy():
            self._preparar_cancion(indice, reproducir_ahora=True, inicio_seg=0.0)

    def pausar(self):
        if self.reproduciendo and not self.pausado:
            pygame.mixer.music.pause()
            self.pausado = True
            self.reproduciendo = False

    def detener(self):
        pygame.mixer.music.stop()
        self.pausado = False
        self.reproduciendo = False
        self.offset_tiempo = 0.0
        self._refrescar_etiqueta_tiempo(0.0)


    def cancion_siguiente(self):
        """Avanza a la siguiente canción en la lista de reproducción."""
        if not self.lista_canciones:
            return
        siguiente = (self.indice_actual + 1) % len(self.lista_canciones)
        self._preparar_cancion(siguiente, reproducir_ahora=True, inicio_seg=0.0)

    def cancion_anterior(self):
        """Devuelve a la canción anterior en la lista de reproducción."""
        if not self.lista_canciones:
            return
        anterior = (self.indice_actual - 1) % len(self.lista_canciones)
        self._preparar_cancion(anterior, reproducir_ahora=True, inicio_seg=0.0)

    def cambiar_volumen(self, valor: str):
        nivel = int(float(valor)) / 100.0
        pygame.mixer.music.set_volume(nivel)
        self.lbl_volumen.config(text=f"{int(float(valor))}%")

    # --- Tiempo y actualización periódica ---

    def _obtener_posicion_actual(self) -> float:
        pos_ms = pygame.mixer.music.get_pos()
        if pos_ms < 0:
            return self.offset_tiempo
        return self.offset_tiempo + (pos_ms / 1000.0)

    @staticmethod
    def _formatear_tiempo(segundos: float) -> str:
        segundos = max(0, int(segundos))
        minutos, seg = divmod(segundos, 60)
        return f"{minutos:02d}:{seg:02d}"

    def _refrescar_etiqueta_tiempo(self, actual: float):
        if self.duracion_total > 0:
            actual = min(actual, self.duracion_total)
        texto = f"{self._formatear_tiempo(actual)} / {self._formatear_tiempo(self.duracion_total)}"
        self.lbl_tiempo.config(text=texto)

    def _actualizar_tiempo(self):
        if self.reproduciendo and not self.pausado:
            if pygame.mixer.music.get_busy():
                pos_actual = self._obtener_posicion_actual()
                self._refrescar_etiqueta_tiempo(pos_actual)
            else:
                # Si terminó naturalmente la canción, pasar a la siguiente
                if self.lista_canciones and self.indice_actual >= 0:
                    self.cancion_siguiente()
        self.root.after(250, self._actualizar_tiempo)


def main():
    root = tk.Tk()
    ReproductorMusica(root)
    root.mainloop()


if __name__ == "__main__":
    main()
