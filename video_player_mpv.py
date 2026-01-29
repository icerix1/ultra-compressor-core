#!/usr/bin/env python3
"""Reproductor de video embebido usando mpv (portable) en Tkinter.

Requisitos:
- mpv.exe disponible (idealmente en ./bin/mpv/mpv.exe)

Este reproductor lanza mpv como proceso aparte y lo embebe en un Frame
usando --wid (Windows). mpv provee audio/video/seek de forma nativa.
"""

import os
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog
import json
import time
import sys


class MpvVideoPlayer:
    def __init__(self, parent, mpv_exe_path=None):
        self.parent = parent
        self.mpv_process = None
        self.video_path = None
        self._pending_start = None
        self.ipc_path = None

        self.mpv_exe_path = mpv_exe_path or self._default_mpv_path()

        self.create_widgets()

    def _tr(self, s):
        try:
            fn = getattr(self, 'translate', None)
            if callable(fn):
                return fn(s)
        except Exception:
            pass
        return s

    @staticmethod
    def _default_mpv_path():
        candidates = []
        try:
            if bool(getattr(sys, 'frozen', False)):
                try:
                    exe_dir = os.path.dirname(sys.executable)
                except Exception:
                    exe_dir = None

                # Onedir: normalmente está al lado del exe o dentro de _internal
                if exe_dir:
                    candidates.append(os.path.join(exe_dir, 'bin', 'mpv', 'mpv.exe'))
                    candidates.append(os.path.join(exe_dir, '_internal', 'bin', 'mpv', 'mpv.exe'))

                # Onefile: datas suelen extraerse en _MEIPASS
                meipass = None
                try:
                    meipass = getattr(sys, '_MEIPASS', None)
                except Exception:
                    meipass = None
                if meipass:
                    candidates.append(os.path.join(meipass, 'bin', 'mpv', 'mpv.exe'))
        except Exception:
            pass

        # Dev / no frozen (o fallback): relativo a este archivo (y su padre por si está en _internal)
        try:
            here = os.path.dirname(os.path.abspath(__file__))
        except Exception:
            here = None
        if here:
            candidates.append(os.path.join(here, 'bin', 'mpv', 'mpv.exe'))
            candidates.append(os.path.join(os.path.dirname(here), 'bin', 'mpv', 'mpv.exe'))

        for p in candidates:
            try:
                if p and os.path.isfile(p):
                    return p
            except Exception:
                pass

        # Último fallback: devolver la ruta "esperada" al lado del exe
        try:
            exe_dir = os.path.dirname(sys.executable)
        except Exception:
            exe_dir = here or os.getcwd()
        return os.path.join(exe_dir, 'bin', 'mpv', 'mpv.exe')

    def is_available(self):
        return bool(self.mpv_exe_path) and os.path.isfile(self.mpv_exe_path)

    def create_widgets(self):
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.video_container = tk.Frame(main_frame, bg='black')
        self.video_container.pack(fill=tk.BOTH, expand=True)
        try:
            self.video_container.pack_propagate(False)
        except Exception:
            pass

        controls = ttk.Frame(main_frame)
        controls.pack(fill=tk.X, pady=(10, 0))

        self.open_btn = ttk.Button(controls, text=self._tr('Abrir Video'), command=self.open_video, style='CompressorText.TButton')
        self.open_btn.pack(side=tk.LEFT, padx=5)

        self.pause_btn = ttk.Button(controls, text=self._tr('⏸ Pausa'), command=self.toggle_pause, state=tk.DISABLED, style='CompressorText.TButton')
        self.pause_btn.pack(side=tk.LEFT, padx=5)

        self.back_btn = ttk.Button(controls, text='⏪ -5s', command=lambda: self.seek_seconds(-5), state=tk.DISABLED, style='CompressorText.TButton')
        self.back_btn.pack(side=tk.LEFT, padx=5)

        self.fwd_btn = ttk.Button(controls, text='+5s ⏩', command=lambda: self.seek_seconds(5), state=tk.DISABLED, style='CompressorText.TButton')
        self.fwd_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(controls, text=self._tr('⏹ Stop'), command=self.stop, state=tk.DISABLED, style='CompressorText.TButton')
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.status_label = ttk.Label(main_frame, text=self._tr('Sin video cargado'), foreground='gray')
        self.status_label.pack(pady=(5, 0))

        # Atajos (cuando el frame tenga foco)
        try:
            self.parent.bind_all('<space>', lambda e: self.toggle_pause())
            self.parent.bind_all('<Left>', lambda e: self.seek_seconds(-5))
            self.parent.bind_all('<Right>', lambda e: self.seek_seconds(5))
        except Exception:
            pass

    def open_video(self):
        file_path = filedialog.askopenfilename(
            title=self._tr('Seleccionar video'),
            filetypes=[
                (self._tr('Todos los videos'), '*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm'),
                ('MP4', '*.mp4'),
                ('MKV', '*.mkv'),
                ('WebM', '*.webm'),
                (self._tr('Todos los archivos'), '*.*'),
            ],
        )
        if file_path:
            self.load_video(file_path)

    def load_video(self, video_path):
        self.video_path = video_path
        if not self.is_available():
            self.status_label.config(
                text=self._tr('mpv no encontrado: coloca mpv.exe en ./bin/mpv/mpv.exe'),
                foreground='red',
            )
            return

        self.stop()

        # Asegurar que el frame tenga HWND válido y estable. En embed, arrancar mpv demasiado
        # pronto puede resultar en pantalla negra.
        try:
            self.video_container.update_idletasks()
            self.video_container.update()
        except Exception:
            pass

        try:
            self.status_label.config(text=f"{self._tr('Cargando:')} {os.path.basename(video_path)}", foreground='gray')
        except Exception:
            pass

        # Iniciar cuando el contenedor ya esté mapeado (visible) y con tamaño válido.
        self._schedule_start_when_ready(video_path)

    def _schedule_start_when_ready(self, video_path):
        try:
            if not self.video_container.winfo_ismapped():
                self._pending_start = self.parent.after(80, lambda: self._schedule_start_when_ready(video_path))
                return
            if self.video_container.winfo_width() <= 10 or self.video_container.winfo_height() <= 10:
                self._pending_start = self.parent.after(80, lambda: self._schedule_start_when_ready(video_path))
                return
        except Exception:
            pass

        try:
            self._pending_start = self.parent.after(80, lambda: self._start_mpv(video_path))
        except Exception:
            self._start_mpv(video_path)

    def _start_mpv(self, video_path):
        self._pending_start = None

        wid = int(self.video_container.winfo_id())

        base_dir = None
        try:
            if bool(getattr(sys, 'frozen', False)):
                base_dir = os.path.dirname(sys.executable)
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
        except Exception:
            base_dir = os.path.dirname(os.path.abspath(__file__))
        log_path = os.path.join(base_dir, 'bin', 'mpv', 'app_mpv.log')

        try:
            os.makedirs(os.path.dirname(log_path), exist_ok=True)
        except Exception:
            pass

        # IPC (named pipe) para controlar mpv desde la app
        pipe_name = f"ultra_mpv_{os.getpid()}_{id(self)}"
        self.ipc_path = r"\\.\pipe\\" + pipe_name

        popen_kw = {}
        try:
            if os.name == 'nt':
                popen_kw['creationflags'] = subprocess.CREATE_NO_WINDOW
        except Exception:
            popen_kw = {}

        # mpv embebido con OSC para controles (seek/volumen/etc.)
        cmd = [
            self.mpv_exe_path,
            '--no-config',
            f'--wid={wid}',
            '--input-ipc-server=' + self.ipc_path,
            '--cache=yes',
            '--cache-secs=10',
            '--cache-pause=yes',
            '--cache-pause-initial=yes',
            '--demuxer-max-bytes=256MiB',
            '--demuxer-max-back-bytes=128MiB',
            '--demuxer-thread=yes',
            '--hr-seek=yes',
            '--vo=gpu',
            '--gpu-api=d3d11',
            '--gpu-context=d3d11',
            '--hwdec=auto-safe',
            '--video-sync=display-resample',
            '--interpolation=no',
            '--vd-lavc-dr=yes',
            '--priority=high',
            '--force-window=yes',
            '--idle=yes',
            '--keep-open=yes',
            '--input-default-bindings=yes',
            '--osc=yes',
            '--terminal=no',
            '--log-file=' + log_path,
            video_path,
        ]

        try:
            self.mpv_process = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                **popen_kw,
            )
            self.stop_btn.config(state=tk.NORMAL)
            self.pause_btn.config(state=tk.NORMAL)
            self.back_btn.config(state=tk.NORMAL)
            self.fwd_btn.config(state=tk.NORMAL)
            self.status_label.config(text=f"{self._tr('Video cargado:')} {os.path.basename(video_path)}", foreground='green')

            try:
                self.video_container.lift()
                self.video_container.focus_set()
            except Exception:
                pass

            # Si mpv muere al instante, mostrar error.
            try:
                self.parent.after(300, self._check_mpv_alive)
            except Exception:
                pass
        except Exception as e:
            self.mpv_process = None
            self.ipc_path = None
            self.status_label.config(text=f"{self._tr('Error iniciando mpv:')} {e}", foreground='red')

    def _ipc_send(self, command):
        """Envía un comando JSON IPC a mpv (best-effort)."""
        if not self.ipc_path:
            return False
        if not self.mpv_process or self.mpv_process.poll() is not None:
            return False

        payload = json.dumps({'command': command}).encode('utf-8') + b'\n'

        # El pipe puede tardar un poco en estar listo.
        for _ in range(6):
            try:
                with open(self.ipc_path, 'r+b', buffering=0) as f:
                    f.write(payload)
                return True
            except Exception:
                time.sleep(0.05)
        return False

    def toggle_pause(self):
        ok = self._ipc_send(['cycle', 'pause'])
        if not ok:
            try:
                self.status_label.config(text=self._tr('No se pudo controlar mpv (IPC).'), foreground='red')
            except Exception:
                pass

    def seek_seconds(self, seconds):
        try:
            seconds = float(seconds)
        except Exception:
            seconds = 0.0
        ok = self._ipc_send(['seek', seconds, 'relative', 'exact'])
        if not ok:
            try:
                self.status_label.config(text=self._tr('No se pudo hacer seek (IPC).'), foreground='red')
            except Exception:
                pass

    def _check_mpv_alive(self):
        try:
            if not self.mpv_process:
                return
            code = self.mpv_process.poll()
            if code is None:
                return

            self.status_label.config(
                text=f"{self._tr('mpv se cerró (code')} {code}). {self._tr('Revisa bin/mpv/app_mpv.log')}",
                foreground='red'
            )
        except Exception:
            pass

    def stop(self):
        try:
            if self._pending_start is not None:
                try:
                    self.parent.after_cancel(self._pending_start)
                except Exception:
                    pass
        finally:
            self._pending_start = None

        try:
            if self.mpv_process and self.mpv_process.poll() is None:
                try:
                    self.mpv_process.terminate()
                except Exception:
                    pass
        finally:
            self.mpv_process = None
            self.ipc_path = None
            try:
                self.stop_btn.config(state=tk.DISABLED)
                self.pause_btn.config(state=tk.DISABLED)
                self.back_btn.config(state=tk.DISABLED)
                self.fwd_btn.config(state=tk.DISABLED)
            except Exception:
                pass

    def shutdown(self):
        self.stop()

    def __del__(self):
        try:
            self.shutdown()
        except Exception:
            pass
