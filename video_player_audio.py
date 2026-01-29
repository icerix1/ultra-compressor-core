#!/usr/bin/env python3
"""
Reproductor de videos con audio usando VLC
Soporta reproducción completa con audio y video sincronizados
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import json

try:
    import vlc
    VLC_AVAILABLE = True
except ImportError:
    VLC_AVAILABLE = False
    print("VLC no disponible. Instala con: pip install python-vlc")

class VideoPlayerWithAudio:
    """Reproductor de videos con audio completo usando VLC"""
    
    def __init__(self, parent):
        self.parent = parent
        self.instance = None
        self.player = None
        self.media = None
        self.is_playing = False
        self.video_path = None
        self.ffplay_process = None
        self.ffplay_exe = self._resolve_tool_exe(('ffplay.exe', 'ffplay'), os.path.join('bin', 'ffmpeg'))
        self.ffprobe_exe = self._resolve_tool_exe(('ffprobe.exe', 'ffprobe'), os.path.join('bin', 'ffmpeg'))

        # Siempre crear UI. Si VLC no está disponible, se podrá reproducir vía ffplay.
        self.create_widgets()
        if VLC_AVAILABLE:
            self.setup_vlc()
        else:
            self.instance = None
            self.player = None
            self.media = None
            self.status_label.config(
                text=self._tr("VLC no disponible: reproducción mediante ffplay (FFmpeg)"),
                foreground='gray'
            )

    def _tr(self, s):
        try:
            fn = getattr(self, 'translate', None)
            if callable(fn):
                return fn(s)
        except Exception:
            pass
        return s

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
            import shutil
            for nm in names:
                p = shutil.which(str(nm))
                if p:
                    return p
        except Exception:
            pass
        try:
            return str(names[0])
        except Exception:
            return 'ffplay'
        
    def show_vlc_error(self):
        """Muestra error cuando VLC no está disponible"""
        error_frame = ttk.Frame(self.parent)
        error_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(error_frame, text=self._tr("❌ VLC no está disponible"), 
                 font=('Arial', 16, 'bold'), foreground='red').pack(pady=20)
        
        info_text = "\n".join(
            [
                self._tr("Para reproducir videos con audio, necesitas instalar VLC:"),
                "",
                self._tr("1. Instalar VLC Media Player:"),
                self._tr("   - Descargar desde: https://www.videolan.org/vlc/"),
                self._tr("   - Instalar en tu sistema"),
                "",
                self._tr("2. Instalar python-vlc:"),
                self._tr("   pip install python-vlc"),
                "",
                self._tr("3. Reiniciar la aplicación"),
            ]
        )
        
        ttk.Label(error_frame, text=info_text, justify='left').pack(pady=10)
        
    def create_widgets(self):
        """Crea los widgets del reproductor"""
        # Frame principal
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame para video (VLC canvas)
        self.video_frame = tk.Frame(main_frame, bg='black')
        self.video_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame de controles
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Botones
        self.open_btn = ttk.Button(controls_frame, text=self._tr("Abrir Video"), command=self.open_video, style='CompressorText.TButton')
        self.open_btn.pack(side=tk.LEFT, padx=5)
        
        self.play_btn = ttk.Button(controls_frame, text="▶ Play", command=self.toggle_play, state=tk.DISABLED, style='CompressorText.TButton')
        self.play_btn.pack(side=tk.LEFT, padx=5)
        
        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Scale(controls_frame, from_=0, to=100, variable=self.progress_var,
                                      orient=tk.HORIZONTAL)
        # Bind para seek solo cuando suelta el mouse
        self.progress_bar.bind("<ButtonRelease-1>", self.on_seek_release)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        # Labels de información
        self.time_label = ttk.Label(controls_frame, text="00:00 / 00:00")
        self.time_label.pack(side=tk.LEFT, padx=5)
        
        # Label de estado
        self.status_label = ttk.Label(main_frame, text=self._tr("Sin video cargado"), foreground='gray')
        self.status_label.pack(pady=(5, 0))
        
        # Volume control
        volume_frame = ttk.Frame(controls_frame)
        volume_frame.pack(side=tk.RIGHT, padx=10)
        
        ttk.Label(volume_frame, text=self._tr("Volumen:")).pack(side=tk.LEFT)
        self.volume_var = tk.IntVar(value=100)
        volume_scale = ttk.Scale(volume_frame, from_=0, to=100, variable=self.volume_var,
                                 orient=tk.HORIZONTAL, length=100, command=self.set_volume)
        volume_scale.pack(side=tk.LEFT, padx=5)
        
    def setup_vlc(self):
        """Configura instancia de VLC"""
        try:
            if sys.platform == 'win32':
                candidates = [
                    os.environ.get('VLC_DIR'),
                    r"C:\\Program Files\\VideoLAN\\VLC",
                    r"C:\\Program Files (x86)\\VideoLAN\\VLC",
                ]
                for vlc_dir in [c for c in candidates if c]:
                    try:
                        libvlc_dll = os.path.join(vlc_dir, 'libvlc.dll')
                        plugins_dir = os.path.join(vlc_dir, 'plugins')
                        if os.path.exists(libvlc_dll):
                            os.environ['PATH'] = vlc_dir + os.pathsep + os.environ.get('PATH', '')
                            if os.path.isdir(plugins_dir):
                                os.environ.setdefault('VLC_PLUGIN_PATH', plugins_dir)
                            break
                    except:
                        pass

            # Intentar crear instancia desactivando HW decode con una opción compatible.
            # (En tu instalación, --no-hw-decoding daba warning.)
            self.instance = None
            try:
                self.instance = vlc.Instance('--avcodec-hw=none')
            except:
                self.instance = None

            if not self.instance:
                try:
                    self.instance = vlc.Instance()
                except:
                    self.instance = None

            if not self.instance:
                raise RuntimeError('VLC Instance no disponible')

            self.player = None
            try:
                self.player = self.instance.media_player_new()
            except Exception as e:
                raise RuntimeError(f'No se pudo crear MediaPlayer: {e}')

            # Obtener el handle de la ventana
            self.video_frame.update()
            self.video_frame.winfo_id()
            
            # Configurar el manejador de ventana para Windows
            if sys.platform == 'win32':
                self.player.set_hwnd(self.video_frame.winfo_id())
            else:
                # Para Linux/Mac
                self.player.set_xwindow(self.video_frame.winfo_id())
                
            # Event manager para actualizar progreso
            # python-vlc expone el event manager desde el MediaPlayer
            self.events = self.player.event_manager()
            if self.events is not None:
                self.events.event_attach(vlc.EventType.MediaPlayerTimeChanged, self.update_progress)
            
        except Exception as e:
            # Silenciar error de VLC para no interrumpir el programa
            print(f"Advertencia: No se pudo inicializar VLC: {e}")
            self.instance = None
            self.player = None
            
    def open_video(self):
        """Abre un diálogo para seleccionar video"""
        file_path = filedialog.askopenfilename(
            title=self._tr("Seleccionar video"),
            filetypes=[
                (self._tr("Todos los videos"), "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm"),
                ("MP4", "*.mp4"),
                ("AVI", "*.avi"),
                ("MOV", "*.mov"),
                (self._tr("Todos los archivos"), "*.*")
            ]
        )
        
        if file_path:
            self.load_video(file_path)
            
    def load_video(self, video_path):
        """Carga un video para reproducción"""
        # Si había un ffplay previo corriendo, cerrarlo antes de abrir otro
        self._stop_ffplay()

        # Para AV1/VP9 (especialmente MKV/WebM), VLC puede fallar según la build/salida de video.
        # En ese caso, reproducimos con ffplay (FFmpeg) desde la app.
        if self._should_use_ffplay(video_path):
            self._play_with_ffplay(video_path)
            return

        if not self.instance or not self.player:
            messagebox.showerror(
                self._tr("Error"),
                self._tr("El reproductor con audio (VLC) no se pudo inicializar.\n"
                         "1) Instala VLC Media Player (misma arquitectura que Python: 64-bit recomendado)\n"
                         "2) Instala python-vlc: pip install python-vlc\n"
                         "3) Verifica que exista: C:\\Program Files\\VideoLAN\\VLC\\libvlc.dll\n"
                         "4) Reinicia la app")
            )
            return
        try:
            # Crear media
            self.media = self.instance.media_new(video_path)

            # Desactivar HW decode a nivel media para evitar D3D11VA allocation failed / no frame
            try:
                self.media.add_option(':avcodec-hw=none')
            except:
                pass
            
            # Configurar media en el reproductor
            self.player.set_media(self.media)
            
            # Guardar ruta
            self.video_path = video_path
            
            # Actualizar UI
            self.play_btn.config(state=tk.NORMAL)
            self.status_label.config(text=f"{self._tr('Video cargado:')} {os.path.basename(video_path)}", foreground='green')
            
            # Obtener duración
            self.player.play()
            self.player.pause()
            duration = self.player.get_length() / 1000  # ms a segundos
            
            # Configurar barra de progreso
            self.progress_bar.config(to=duration)
            self.time_label.config(text=f"00:00 / {self._format_time(duration)}")
            
        except Exception as e:
            # Si VLC falla, intentar fallback con ffplay
            print(f"Advertencia: VLC falló cargando el video, usando ffplay. Error: {e}")
            self._play_with_ffplay(video_path)

    def _should_use_ffplay(self, video_path):
        """Heurística: usar ffplay para AV1/VP9 o contenedores típicos (mkv/webm)."""
        ext = os.path.splitext(video_path)[1].lower()
        # MKV/WebM: típicamente AV1/VP9 y/o Opus. En tu PC VLC mostró errores con AV1,
        # así que para estos contenedores usamos ffplay.
        if ext in ('.mkv', '.webm'):
            return True
        return False

    def _probe_video_codec(self, video_path):
        try:
            ffprobe = self.ffprobe_exe or 'ffprobe'
            cmd = [
                ffprobe, '-v', 'quiet', '-print_format', 'json',
                '-select_streams', 'v:0', '-show_streams', video_path
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=8,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            if result.returncode != 0:
                return None
            info = json.loads(result.stdout or '{}')
            streams = info.get('streams') or []
            if not streams:
                return None
            return (streams[0].get('codec_name') or '').lower() or None
        except:
            return None

    def _play_with_ffplay(self, video_path):
        """Reproduce el video usando ffplay (parte de FFmpeg) lanzado desde la app."""
        try:
            # Verificar que el archivo tenga video. Si no, ffplay mostrará espectro de audio.
            try:
                codec = self._probe_video_codec(video_path)
                if not codec:
                    messagebox.showerror(
                        "Error",
                        "El archivo no parece tener un stream de video válido (solo audio o video no detectable).\n"
                        "Vuelve a comprimir o prueba abrir el original."
                    )
                    return
            except:
                codec = None

            # Actualizar UI como "cargado" (aunque sea externo)
            self.video_path = video_path
            self.play_btn.config(state=tk.DISABLED)
            self.status_label.config(text=f"Reproduciendo (ffplay): {os.path.basename(video_path)}", foreground='green')

            # ffplay suele estar disponible si ffmpeg está instalado.
            # Desactivar hwaccel evita errores como D3D11VA allocation failed.
            ffplay = self.ffplay_exe or 'ffplay'
            cmd = [ffplay, '-autoexit', '-loglevel', 'warning', '-hwaccel', 'none', '-showmode', '0']

            cmd.append(video_path)
            self.ffplay_process = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
        except Exception as e:
            messagebox.showerror(
                "Error",
                "No se pudo reproducir el video.\n"
                "Para AV1/VP9 se recomienda tener FFmpeg (ffplay) instalado en el PATH.\n\n"
                f"Detalle: {e}"
            )

    def _stop_ffplay(self):
        """Detiene ffplay si está reproduciendo en un proceso externo."""
        try:
            if self.ffplay_process and self.ffplay_process.poll() is None:
                try:
                    self.ffplay_process.terminate()
                except:
                    pass
        finally:
            self.ffplay_process = None
            
    def toggle_play(self):
        """Inicia o pausa la reproducción"""
        if not self.player:
            return
            
        if self.is_playing:
            self.player.pause()
            self.is_playing = False
            self.play_btn.config(text="▶ Play")
        else:
            self.player.play()
            self.is_playing = True
            self.play_btn.config(text="⏸ Pausa")
            
    def on_seek_release(self, event):
        """Maneja el seek cuando el usuario suelta el mouse"""
        if not self.player or not self.media:
            return
            
        # Obtener posición del click
        click_x = event.x
        bar_width = self.progress_bar.winfo_width()
        
        if bar_width > 0:
            # Calcular posición (0-1)
            position = click_x / bar_width
            position = max(0, min(1, position))  # Limitar entre 0 y 1
            
            # Convertir a tiempo total
            total_time = self.player.get_length() / 1000  # ms a segundos
            seek_time = position * total_time
            
            # Hacer seek
            self.player.set_time(int(seek_time * 1000))  # Convertir a ms
            
            # Actualizar barra
            self.progress_var.set(seek_time)
    
    def seek_video(self, value):
        """Método antiguo - ya no se usa"""
        pass
        
    def set_volume(self, value):
        """Ajusta el volumen"""
        if self.player:
            volume = int(float(value))
            self.player.audio_set_volume(volume)
            
    def update_progress(self, event):
        """Actualiza la barra de progreso (optimizado - menos frecuente)"""
        if not self.player:
            return
            
        try:
            current_time = self.player.get_time() / 1000  # ms a segundos
            total_time = self.player.get_length() / 1000
            
            # Actualizar barra
            self.progress_var.set(current_time)
            
            # Actualizar tiempo (solo cada segundo para reducir lag)
            if int(current_time) != getattr(self, '_last_second', -1):
                self.time_label.config(text=f"{self._format_time(current_time)} / {self._format_time(total_time)}")
                self._last_second = int(current_time)
            
            # Verificar si terminó
            if current_time >= total_time - 0.5:
                self.is_playing = False
                self.play_btn.config(text="▶ Play")
                self.player.set_time(0)
                self.progress_var.set(0)
                
        except:
            pass
            
    def _format_time(self, seconds):
        """Formatea segundos a MM:SS"""
        if seconds <= 0:
            return "00:00"
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"
        
    def __del__(self):
        """Limpia recursos"""
        try:
            self._stop_ffplay()
        except:
            pass
        if self.player:
            self.player.release()
        if self.instance:
            self.instance.release()

# Función de prueba
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Reproductor de Videos con Audio")
    root.geometry("800x600")
    
    player = VideoPlayerWithAudio(root)
    
    root.mainloop()
