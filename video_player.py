#!/usr/bin/env python3
"""
Reproductor de videos simple para tkinter
Usa OpenCV para decodificar y mostrar videos en un Canvas
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sys
import shutil
import cv2
import threading
import time
from PIL import Image, ImageTk
import subprocess
import io

class VideoPlayer:
    """Reproductor de videos con controles básicos"""
    
    def __init__(self, parent):
        self.parent = parent
        self.video_path = None
        self.cap = None
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 30
        self.is_playing = False
        self.video_thread = None
        self.audio_process = None
        self.audio_enabled = True
        self._last_seek_time = 0.0
        self.cap_lock = threading.Lock()
        self._is_scrubbing = False
        self._was_playing_before_scrub = False
        self._last_scrub_preview_ts = 0.0
        # Ajuste fino de sincronización A/V:
        # ffplay tarda un poco en arrancar; compensamos atrasando el video y arrancando el audio
        # levemente antes del timestamp objetivo.
        self._av_sync_delay = 0.32
        self._audio_lead_seconds = 0.18
        self._use_ffmpeg_scrub_preview = True
        self._pending_video_start = None

        self._ffmpeg_exe = self._resolve_tool_exe(('ffmpeg.exe', 'ffmpeg'), os.path.join('bin', 'ffmpeg'))
        self._ffplay_exe = self._resolve_tool_exe(('ffplay.exe', 'ffplay'), os.path.join('bin', 'ffmpeg'))

        # Target de FPS del render (máximo 60)
        self.target_fps = 60
        
        self.create_widgets()

    @staticmethod
    def _subprocess_hidden_window_kwargs():
        kw = {}
        try:
            if os.name == 'nt':
                cf = int(getattr(subprocess, 'CREATE_NO_WINDOW', 0) or 0)
                if cf:
                    kw['creationflags'] = cf
                try:
                    si = subprocess.STARTUPINFO()
                    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    kw['startupinfo'] = si
                except Exception:
                    pass
        except Exception:
            pass
        return kw

    @staticmethod
    def _resolve_tool_exe(names, rel_dir):
        try:
            if isinstance(names, (str, bytes)):
                names = (names,)
        except Exception:
            names = (names,)

        search_dirs = []
        try:
            if bool(getattr(sys, 'frozen', False)):
                try:
                    exe_dir = os.path.dirname(sys.executable)
                except Exception:
                    exe_dir = None
                if exe_dir:
                    search_dirs.append(exe_dir)
                    search_dirs.append(os.path.join(exe_dir, rel_dir))
                    search_dirs.append(os.path.join(exe_dir, '_internal', rel_dir))

                try:
                    meipass = getattr(sys, '_MEIPASS', None)
                except Exception:
                    meipass = None
                if meipass:
                    search_dirs.append(meipass)
                    search_dirs.append(os.path.join(meipass, rel_dir))
        except Exception:
            pass

        try:
            here = os.path.dirname(os.path.abspath(__file__))
        except Exception:
            here = None
        if here:
            search_dirs.append(here)
            search_dirs.append(os.path.join(here, rel_dir))
            search_dirs.append(os.path.join(os.path.dirname(here), rel_dir))

        for d in search_dirs:
            try:
                if not d:
                    continue
                for nm in names:
                    cand = os.path.join(d, nm)
                    if os.path.isfile(cand):
                        return cand
            except Exception:
                pass

        try:
            for nm in names:
                p = shutil.which(nm)
                if p and os.path.isfile(p):
                    return p
        except Exception:
            pass
        return None
        
    def create_widgets(self):
        """Crea los widgets del reproductor"""
        # Frame principal
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Canvas para mostrar video
        self.canvas = tk.Canvas(main_frame, bg='black', width=640, height=480)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Frame de controles
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Botones
        self.open_btn = ttk.Button(controls_frame, text="Abrir Video", command=self.open_video, style='CompressorText.TButton')
        self.open_btn.pack(side=tk.LEFT, padx=5)
        
        self.play_btn = ttk.Button(controls_frame, text="▶ Play", command=self.toggle_play, state=tk.DISABLED, style='CompressorText.TButton')
        self.play_btn.pack(side=tk.LEFT, padx=5)

        self.audio_var = tk.BooleanVar(value=True)
        self.audio_check = ttk.Checkbutton(controls_frame, text="Audio", variable=self.audio_var, command=self._on_toggle_audio)
        self.audio_check.pack(side=tk.LEFT, padx=5)

        self.back_btn = ttk.Button(controls_frame, text="⏪ -5s", command=lambda: self.seek_seconds(-5), state=tk.DISABLED, style='CompressorText.TButton')
        self.back_btn.pack(side=tk.LEFT, padx=5)

        self.fwd_btn = ttk.Button(controls_frame, text="+5s ⏩", command=lambda: self.seek_seconds(5), state=tk.DISABLED, style='CompressorText.TButton')
        self.fwd_btn.pack(side=tk.LEFT, padx=5)
        
        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Scale(controls_frame, from_=0, to=100, variable=self.progress_var,
                                      orient=tk.HORIZONTAL, command=self._on_scrub_move)
        self.progress_bar.bind('<ButtonPress-1>', self._on_scrub_start)
        self.progress_bar.bind('<ButtonRelease-1>', self._on_scrub_release)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        # Labels de información
        self.time_label = ttk.Label(controls_frame, text="00:00 / 00:00")
        self.time_label.pack(side=tk.LEFT, padx=5)
        
        # Label de estado
        self.status_label = ttk.Label(main_frame, text="Sin video cargado", foreground='gray')
        self.status_label.pack(pady=(5, 0))
        
    def open_video(self):
        """Abre un diálogo para seleccionar video"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar video",
            filetypes=[
                ("Todos los videos", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm"),
                ("MP4", "*.mp4"),
                ("AVI", "*.avi"),
                ("MOV", "*.mov"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if file_path:
            self.load_video(file_path)
            
    def load_video(self, video_path):
        """Carga un video para reproducción"""
        # Liberar video anterior
        if self.cap:
            self.cap.release()

        self._stop_audio()
        self.is_playing = False
            
        # Cargar nuevo video
        self.cap = cv2.VideoCapture(video_path)
        
        if not self.cap.isOpened():
            messagebox.showerror("Error", "No se pudo abrir el video")
            self.status_label.config(text="Error al cargar video", foreground='red')
            return
            
        # Obtener información del video
        self.video_path = video_path
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        self.current_frame = 0
        
        # Actualizar UI
        self.play_btn.config(state=tk.NORMAL)
        self.back_btn.config(state=tk.NORMAL)
        self.fwd_btn.config(state=tk.NORMAL)
        self.progress_bar.config(to=self.total_frames - 1)
        self.status_label.config(text=f"Video cargado: {video_path.split('/')[-1]}", foreground='green')
        
        # Mostrar primer frame
        self.show_frame(0)

        # Audio activado por defecto: si está en play, arrancará; si está pausado no.
        try:
            self.audio_var.set(True)
        except:
            pass
        self.audio_enabled = True
        
    def toggle_play(self):
        """Inicia o pausa la reproducción"""
        if self.is_playing:
            self.pause_video()
        else:
            self.play_video()
            
    def play_video(self):
        """Inicia la reproducción"""
        if not self.cap or not self.video_path:
            return

        # Cancelar arranque pendiente si el usuario spamea play/seek
        self._cancel_pending_video_start()

        self.is_playing = True
        self.play_btn.config(text="⏸ Pausa")

        # Iniciar audio externo (ffplay) si está habilitado.
        # IMPORTANTE: no usar sleep() (bloquea el UI). En vez de eso, arrancamos el
        # thread de video con un after() para compensar la latencia de ffplay.
        if self.audio_enabled:
            self._start_audio_at(self.current_frame / (self.fps or 30))
            delay_ms = int(max(0.0, float(self._av_sync_delay)) * 1000)
            try:
                self._pending_video_start = self.parent.after(delay_ms, self._start_video_thread)
            except:
                self._start_video_thread()
        else:
            self._start_video_thread()
        
    def pause_video(self):
        """Pausa la reproducción"""
        self._cancel_pending_video_start()
        self.is_playing = False
        self.play_btn.config(text="▶ Play")
        self._stop_audio()

    def _start_video_thread(self):
        self._pending_video_start = None
        if not self.is_playing:
            return
        # Evitar múltiples threads
        try:
            if self.video_thread and self.video_thread.is_alive():
                return
        except:
            pass

        self.video_thread = threading.Thread(target=self._play_loop, daemon=True)
        self.video_thread.start()

    def _cancel_pending_video_start(self):
        try:
            if self._pending_video_start is not None:
                self.parent.after_cancel(self._pending_video_start)
        except:
            pass
        self._pending_video_start = None
        
    def _play_loop(self):
        """Loop de reproducción optimizado con frame skipping"""
        last_update_time = time.time()
        target_fps = float(min(self.target_fps, self.fps or 30) or 30)
        frame_interval = 1.0 / target_fps
        
        while self.is_playing and self.cap and self.current_frame < self.total_frames - 1:
            start_time = time.time()
            
            # Leer siguiente frame (sin seek - es secuencial y rápido)
            with self.cap_lock:
                ret, frame = self.cap.read()
            if not ret:
                break
                
            # Frame skipping: si estamos atrasados, saltar frames
            elapsed_since_last = start_time - last_update_time
            frames_to_skip = int(elapsed_since_last / frame_interval)
            
            if frames_to_skip > 1:
                # Saltar frames si es necesario
                for _ in range(min(frames_to_skip - 1, 5)):  # Máximo 5 frames saltados
                    with self.cap_lock:
                        self.cap.read()
                    self.current_frame += 1
                    if self.current_frame >= self.total_frames - 1:
                        break
            
            # Mostrar frame actual
            self._display_frame(frame)
            
            # Actualizar contadores
            self.current_frame += 1
            self.progress_var.set(self.current_frame)
            
            # Actualizar tiempo (cada 5 frames para no sobrecargar)
            if self.current_frame % 5 == 0:
                current_time = self.current_frame / self.fps
                total_time = self.total_frames / self.fps
                self.time_label.config(text=f"{self._format_time(current_time)} / {self._format_time(total_time)}")
            
            # Control de tiempo adaptativo
            processing_time = time.time() - start_time
            sleep_time = max(0, frame_interval - processing_time)
            
            if sleep_time > 0:
                time.sleep(sleep_time)
            
            last_update_time = time.time()
            
        # Fin del video
        if self.current_frame >= self.total_frames - 1:
            self.is_playing = False
            self.play_btn.config(text="▶ Play")
            self._stop_audio()
            self.current_frame = 0
            self.progress_var.set(0)
            # Volver al inicio
            with self.cap_lock:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            
    def _display_frame(self, frame):
        """Muestra un frame en el canvas (optimizado para alto rendimiento)"""
        if frame is None:
            return
            
        # Convertir BGR a RGB
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Redimensionar si es necesario
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width > 1 and canvas_height > 1:
            h, w = frame.shape[:2]
            
            # Mantener aspect ratio
            aspect = w / h
            if canvas_width / canvas_height > aspect:
                new_h = canvas_height
                new_w = int(canvas_height * aspect)
            else:
                new_w = canvas_width
                new_h = int(canvas_width / aspect)
                
            frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            
        # Convertir a ImageTk
        image = Image.fromarray(frame)
        photo = ImageTk.PhotoImage(image=image)
        
        # Optimización: reutilizar item del canvas en lugar de borrar todo
        if hasattr(self, '_canvas_image_id'):
            # Actualizar imagen existente
            self.canvas.itemconfig(self._canvas_image_id, image=photo)
        else:
            # Crear nueva imagen y guardar ID
            self._canvas_image_id = self.canvas.create_image(
                canvas_width // 2, canvas_height // 2, 
                image=photo, anchor='center'
            )
        
        # Mantener referencia para evitar garbage collection
        self.canvas.image = photo
            
    def show_frame(self, frame_num):
        """Muestra un frame específico (solo para seek, no para reproducción)"""
        if not self.cap:
            return
            
        # Posicionar en el frame (solo cuando el usuario busca)
        with self.cap_lock:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        
        # Leer frame
        with self.cap_lock:
            ret, frame = self.cap.read()
        if not ret:
            return
            
        # Usar el método optimizado de display
        self._display_frame(frame)
        
        # Actualizar tiempo
        current_time = frame_num / self.fps
        total_time = self.total_frames / self.fps
        self.time_label.config(text=f"{self._format_time(current_time)} / {self._format_time(total_time)}")
        
    def seek_video(self, value):
        """Busca una posición en el video"""
        if not self.cap:
            return

        frame_num = int(float(value))

        was_playing = self.is_playing
        if was_playing:
            self.pause_video()

        self.current_frame = frame_num
        self.show_frame(frame_num)

        # Reiniciar audio desde el nuevo timestamp
        if self.audio_enabled:
            new_time = self.current_frame / (self.fps or 30)
            self._last_seek_time = new_time

        if was_playing:
            self.play_video()

    def _on_scrub_start(self, event):
        if not self.cap:
            return
        self._is_scrubbing = True
        self._was_playing_before_scrub = bool(self.is_playing)
        if self._was_playing_before_scrub:
            self.pause_video()

    def _on_scrub_move(self, value):
        """Preview mientras se arrastra (throttle para que no lagee)."""
        if not self.cap:
            return
        if not self._is_scrubbing:
            return

        now = time.time()
        if now - self._last_scrub_preview_ts < 0.05:
            return
        self._last_scrub_preview_ts = now

        try:
            frame_num = int(float(value))
        except:
            return

        frame_num = max(0, min(self.total_frames - 1, frame_num))
        self.current_frame = frame_num

        # Preview rápido para no trabar: usar ffmpeg para capturar un frame cerca del tiempo.
        if self._use_ffmpeg_scrub_preview and self.video_path:
            t = frame_num / (self.fps or 30)
            if self._preview_frame_ffmpeg(t):
                return

        # Fallback: OpenCV (puede ser más pesado)
        self.show_frame(frame_num)

    def _on_scrub_release(self, event):
        """Commit del seek al soltar el mouse (fluido)."""
        if not self.cap:
            return

        self._is_scrubbing = False
        try:
            frame_num = int(float(self.progress_var.get()))
        except:
            frame_num = self.current_frame

        frame_num = max(0, min(self.total_frames - 1, frame_num))
        self.current_frame = frame_num
        self.show_frame(frame_num)

        # Reanudar si estaba reproduciendo
        if self._was_playing_before_scrub:
            self.play_video()

    def seek_seconds(self, delta_seconds):
        """Adelanta/retrocede X segundos (funciona incluso si está pausado)."""
        if not self.cap or not self.total_frames:
            return

        current_time = self.current_frame / (self.fps or 30)
        new_time = max(0.0, current_time + float(delta_seconds))
        new_frame = int(new_time * (self.fps or 30))
        new_frame = max(0, min(self.total_frames - 1, new_frame))

        self.current_frame = new_frame
        try:
            self.progress_var.set(new_frame)
        except:
            pass
        # Si estaba reproduciendo, pausar para evitar desync durante el seek
        was_playing = self.is_playing
        if was_playing:
            self.pause_video()

        self.show_frame(new_frame)

        if self.audio_enabled:
            self._last_seek_time = new_time

        if was_playing:
            self.play_video()

    def _on_toggle_audio(self):
        self.audio_enabled = bool(self.audio_var.get())
        if not self.audio_enabled:
            self._stop_audio()
        else:
            # Si ya está reproduciendo, iniciar audio desde el tiempo actual
            if self.is_playing and self.video_path:
                self._start_audio_at(self.current_frame / (self.fps or 30))

    def _start_audio_at(self, start_seconds):
        """Inicia audio con ffplay desde un timestamp."""
        if not self.video_path:
            return
        self._stop_audio()

        if not self._ffplay_exe:
            return

        # Compensar la latencia de arranque de ffplay arrancando un poco antes
        try:
            start_seconds = max(0.0, float(start_seconds) - float(self._audio_lead_seconds))
        except:
            start_seconds = max(0.0, float(start_seconds))

        # ffplay reproduce audio+video por defecto; usamos -nodisp para audio solo.
        # -ss antes del input mejora el seek.
        cmd = [
            self._ffplay_exe,
            '-nodisp',
            '-autoexit',
            '-loglevel', 'warning',
            '-hwaccel', 'none',
            '-ss', str(max(0.0, float(start_seconds))),
            self.video_path
        ]

        try:
            self.audio_process = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
        except Exception:
            self.audio_process = None

    def _preview_frame_ffmpeg(self, seconds):
        """Preview de scrubbing usando ffmpeg -ss (más rápido en muchos casos)."""
        try:
            if not self._ffmpeg_exe:
                return False
            cmd = [
                self._ffmpeg_exe,
                '-hide_banner',
                '-loglevel', 'error',
                '-ss', str(max(0.0, float(seconds))),
                '-i', self.video_path,
                '-frames:v', '1',
                '-f', 'image2pipe',
                '-vcodec', 'png',
                '-'
            ]
            p = subprocess.run(cmd, capture_output=True, timeout=1.5, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            if p.returncode != 0 or not p.stdout:
                return False
            img = Image.open(io.BytesIO(p.stdout)).convert('RGB')
            # Resize al canvas manteniendo aspect
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            if canvas_width > 1 and canvas_height > 1:
                w, h = img.size
                aspect = w / h if h else 1.0
                if canvas_width / canvas_height > aspect:
                    new_h = canvas_height
                    new_w = int(canvas_height * aspect)
                else:
                    new_w = canvas_width
                    new_h = int(canvas_width / aspect)
                img = img.resize((max(1, new_w), max(1, new_h)))
            photo = ImageTk.PhotoImage(image=img)
            if hasattr(self, '_canvas_image_id'):
                self.canvas.itemconfig(self._canvas_image_id, image=photo)
            else:
                self._canvas_image_id = self.canvas.create_image(
                    self.canvas.winfo_width() // 2, self.canvas.winfo_height() // 2,
                    image=photo, anchor='center'
                )
            self.canvas.image = photo
            return True
        except Exception:
            return False

    def _stop_audio(self):
        try:
            if self.audio_process and self.audio_process.poll() is None:
                try:
                    self.audio_process.terminate()
                except:
                    pass
        finally:
            self.audio_process = None
        
    def _format_time(self, seconds):
        """Formatea segundos a MM:SS"""
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"
        
    def __del__(self):
        """Limpia recursos"""
        try:
            self.shutdown()
        except:
            pass

    def shutdown(self):
        """Cierra el reproductor y corta cualquier audio externo."""
        self.is_playing = False
        self._stop_audio()
        try:
            if self.cap:
                with self.cap_lock:
                    self.cap.release()
        except:
            pass
        self.cap = None

# Función de prueba
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Reproductor de Videos")
    root.geometry("800x600")
    
    player = VideoPlayer(root)
    
    root.mainloop()
