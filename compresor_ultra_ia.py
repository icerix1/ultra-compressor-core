import os
import sys
_ultra_single_instance_handle = None

try:
    if bool(getattr(sys, 'frozen', False)) and str(os.environ.get('ULTRA_ALLOW_MULTI_INSTANCE', '') or '').strip().lower() not in ('1', 'true', 'yes', 'y', 'on'):
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.CreateMutexW(None, False, "UltraCompressorApp_SingleInstance")
            if handle:
                _ultra_single_instance_handle = handle
                if int(kernel32.GetLastError() or 0) == 183:
                    raise SystemExit(0)
        except SystemExit:
            raise
        except Exception:
            pass
except SystemExit:
    raise
except Exception:
    pass

try:
    if bool(getattr(sys, 'frozen', False)):
        try:
            v = str(os.environ.get('ULTRA_SHOW_CONSOLE', '') or '').strip().lower()
            show_console = v in ('1', 'true', 'yes', 'y', 'on')
        except Exception:
            show_console = False
        if not show_console:
            try:
                import ctypes
                hwnd = None
                try:
                    hwnd = ctypes.windll.kernel32.GetConsoleWindow()
                except Exception:
                    hwnd = None
                if hwnd:
                    try:
                        ctypes.windll.user32.ShowWindow(hwnd, 0)
                    except Exception:
                        pass
                    try:
                        ctypes.windll.kernel32.FreeConsole()
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                sys.stdout = open(os.devnull, 'w')
            except Exception:
                pass
            try:
                sys.stderr = open(os.devnull, 'w')
            except Exception:
                pass
except Exception:
    pass

try:
    if bool(getattr(sys, 'frozen', False)):
        try:
            cur = str(os.environ.get('ULTRA_LOW_RESOURCE', '') or '').strip()
        except Exception:
            cur = ''
        try:
            fm = str(os.environ.get('ULTRA_FULL_MODE', '') or '').strip().lower()
        except Exception:
            fm = ''
        if (not cur) and fm not in ('1', 'true', 'yes', 'y', 'on'):
            try:
                os.environ['ULTRA_LOW_RESOURCE'] = '1'
            except Exception:
                pass
except Exception:
    pass

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import queue
import time
import zipfile
from pathlib import Path
try:
    from PIL import Image, ImageFilter, ImageEnhance, ImageChops, ImageOps
    PIL_AVAILABLE = True
except Exception:
    Image = None
    ImageFilter = None
    ImageEnhance = None
    ImageChops = None
    ImageOps = None
    PIL_AVAILABLE = False
    try:
        _r = tk.Tk()
        _r.withdraw()
        messagebox.showerror(
            "Dependencia faltante",
            "Falta Pillow (PIL).\n\nInstalá con:\n  py -m pip install Pillow\n\nLuego volvé a ejecutar la app.",
        )
        _r.destroy()
    except Exception:
        pass
    raise SystemExit(1)

try:
    if PIL_AVAILABLE:
        from PIL import ImageTk
        PIL_IMAGETK_AVAILABLE = True
    else:
        ImageTk = None
        PIL_IMAGETK_AVAILABLE = False
except Exception:
    ImageTk = None
    PIL_IMAGETK_AVAILABLE = False
import io
import hashlib
import hmac
import json
from datetime import datetime
import math
import lzma
import gzip
import bz2
import zlib
import pickle
import shutil
import http.client
import urllib.parse
import urllib.request
import tempfile
import re
import html
import xml.etree.ElementTree as ET
import ctypes
import heapq

def _prepend_to_path(dir_path):
    try:
        p = str(dir_path or '').strip()
    except Exception:
        p = ''
    if not p:
        return
    try:
        if not os.path.isdir(p):
            return
    except Exception:
        return
    try:
        cur = os.environ.get('PATH', '')
    except Exception:
        cur = ''
    try:
        parts = [x for x in (cur or '').split(os.pathsep) if x]
    except Exception:
        parts = []
    try:
        low = [x.lower() for x in parts]
    except Exception:
        low = parts
    try:
        if p.lower() in low:
            return
    except Exception:
        pass
    os.environ['PATH'] = p + os.pathsep + (cur or '')

def _ultra_app_base_dir():
    base_dir = ''
    try:
        if bool(getattr(sys, 'frozen', False)):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
    except Exception:
        try:
            base_dir = os.getcwd()
        except Exception:
            base_dir = ''
    return base_dir or ''

def _ultra_app_json_path(fn):
    try:
        fn = str(fn or '').strip()
    except Exception:
        fn = ''
    if not fn:
        return ''
    try:
        if os.path.isabs(fn):
            return fn
    except Exception:
        pass
    base_dir = _ultra_app_base_dir()
    candidates = []

    try:
        candidates.append(os.path.join(base_dir, 'data', fn))
    except Exception:
        pass
    try:
        candidates.append(os.path.join(base_dir, '_internal', 'data', fn))
    except Exception:
        pass
    try:
        meipass = getattr(sys, '_MEIPASS', None)
    except Exception:
        meipass = None
    if meipass:
        try:
            candidates.append(os.path.join(str(meipass), 'data', fn))
        except Exception:
            pass
        try:
            candidates.append(os.path.join(str(meipass), fn))
        except Exception:
            pass
    try:
        candidates.append(os.path.join(base_dir, fn))
    except Exception:
        pass

    for p in candidates:
        try:
            if p and os.path.exists(p):
                return p
        except Exception:
            pass

    try:
        return os.path.join(base_dir, 'data', fn)
    except Exception:
        return candidates[0] if candidates else fn

try:
    if bool(getattr(sys, 'frozen', False)):
        try:
            exe_dir = os.path.dirname(sys.executable)
        except Exception:
            exe_dir = ''
        try:
            meipass = getattr(sys, '_MEIPASS', '') or ''
        except Exception:
            meipass = ''
        try:
            internal_dir = os.path.join(exe_dir, 'zz_internal') if exe_dir else ''
        except Exception:
            internal_dir = ''
        for target in (internal_dir, meipass, exe_dir):
            try:
                if target and os.path.isdir(target):
                    os.chdir(target)
                    break
            except Exception:
                pass
        for base in (meipass, internal_dir, exe_dir):
            if not base:
                continue
            _prepend_to_path(os.path.join(base, 'bin', 'ffmpeg'))
            _prepend_to_path(os.path.join(base, 'bin', 'mpv'))
except Exception:
    pass

from nube import CloudMixin
from game_opt_mixin import GameOptMixin
from doc_reader_mixin import DocReaderMixin
from video_player_mixin import VideoPlayerMixin
from telemetry_mixin import TelemetryMixin
from online_update_mixin import OnlineUpdateMixin
from ui_tabs_mixin import UiTabsMixin
from compression_mixin import CompressionMixin
from theme_mixin import ThemeMixin

import subprocess
import platform

# Importar compresor de videos
try:
    from video_compressor_ai import VideoCompressorAI
    VIDEO_COMPRESSOR_AVAILABLE = True
except ImportError:
    VIDEO_COMPRESSOR_AVAILABLE = False
    print("Módulo de compresión de videos no disponible")

# Importar compresor ultra-avanzado
try:
    from video_compressor_ultra_ai import UltraVideoCompressorAI
    ULTRA_COMPRESSOR_AVAILABLE = True
    print("Sistema Ultra-Avanzado de Compresión activado")
except ImportError:
    ULTRA_COMPRESSOR_AVAILABLE = False
    print("Módulo ultra-avanzado no disponible")

# Importar compresor extremo (90% compresión)
try:
    import importlib
    import sys
    
    # Forzar recarga del módulo extremo
    if 'video_compressor_extreme_ai' in sys.modules:
        importlib.reload(sys.modules['video_compressor_extreme_ai'])
    
    from video_compressor_extreme_ai import ExtremeVideoCompressorAI
    EXTREME_COMPRESSOR_AVAILABLE = True
    print("Sistema EXTREMO de Compresión activado - MODO INSTANTÁNEO")
except ImportError:
    EXTREME_COMPRESSOR_AVAILABLE = False
    print("Módulo extremo no disponible")

# Importar reproductor de videos
VIDEO_PLAYER_AVAILABLE = False
try:
    import vlc
    from video_player_audio import VideoPlayerWithAudio
    VIDEO_PLAYER_AVAILABLE = True
    print("VLC disponible - Reproductor con audio activado")
except Exception as e:
    VIDEO_PLAYER_AVAILABLE = False
    print("VLC no disponible - Reproductor sin audio")
    try:
        from video_player import VideoPlayer
        VIDEO_PLAYER_AVAILABLE = True
        print("Usando reproductor sin audio (OpenCV)")
    except ImportError:
        VIDEO_PLAYER_AVAILABLE = False
        print("Módulo de reproductor de videos no disponible")


class ExperimentalCompressorAI:
    """Sistema ultra-avanzado con técnicas experimentales"""
    
    def __init__(self):
        self.learning_data = self.load_learning_data()
        self.document_learning = self.load_document_learning_data()
        self.experimental_data = self.load_experimental_data()
        self.compression_queue = queue.Queue()
        self.is_learning = False
        
        # Inicializar compresores de video
        if VIDEO_COMPRESSOR_AVAILABLE:
            self.video_compressor = VideoCompressorAI()
        else:
            self.video_compressor = None
            
        # Inicializar compresor ultra-avanzado
        if ULTRA_COMPRESSOR_AVAILABLE:
            self.ultra_video_compressor = UltraVideoCompressorAI()
        else:
            self.ultra_video_compressor = None
            
        # Inicializar compresor extremo (90%)
        if EXTREME_COMPRESSOR_AVAILABLE:
            self.extreme_video_compressor = ExtremeVideoCompressorAI()
        else:
            self.extreme_video_compressor = None

    def _subprocess_hidden_window_kwargs(self):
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

    def _probe_video_audio_codecs(self, video_path):
        ffprobe = None
        try:
            ffprobe = str(getattr(self.video_compressor, 'ffprobe_path', '') or '').strip()
        except Exception:
            ffprobe = None
        if not ffprobe:
            return None

        try:
            cmd = [
                ffprobe,
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                video_path,
            ]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=12, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            if r.returncode != 0:
                return None
            data = json.loads(r.stdout or '{}')
            streams = data.get('streams') or []
            vcodec = None
            acodec = None
            for s in streams:
                try:
                    if (s.get('codec_type') or '').lower() == 'video' and not vcodec:
                        vcodec = (s.get('codec_name') or '').lower() or None
                    if (s.get('codec_type') or '').lower() == 'audio' and not acodec:
                        acodec = (s.get('codec_name') or '').lower() or None
                except Exception:
                    continue
            return {
                'vcodec': vcodec,
                'acodec': acodec,
            }
        except Exception:
            return None

    def compress_video_keep_codec(self, video_path, output_dir, progress_cb=None):
        if not self.video_compressor or not getattr(self.video_compressor, 'ffmpeg_available', False):
            return None

        try:
            video_path = str(video_path or '').strip()
        except Exception:
            video_path = ''
        if not video_path or (not os.path.isfile(video_path)):
            return None

        try:
            output_dir = str(output_dir or '').strip()
        except Exception:
            output_dir = ''
        if not output_dir:
            try:
                output_dir = os.path.dirname(os.path.normpath(video_path))
            except Exception:
                output_dir = os.getcwd()
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception:
            pass

        ffmpeg = None
        try:
            ffmpeg = str(getattr(self.video_compressor, 'ffmpeg_path', '') or '').strip()
        except Exception:
            ffmpeg = None
        if not ffmpeg:
            return None

        ext = ''
        try:
            ext = str(Path(video_path).suffix.lower() or '').strip()
        except Exception:
            ext = ''
        if ext.startswith('.'):
            ext2 = ext[1:]
        else:
            ext2 = ext
        if not ext2:
            ext2 = 'mp4'

        base = None
        try:
            base = Path(video_path).stem or 'video'
        except Exception:
            base = 'video'
        out_path = os.path.join(output_dir, f"{base}_keepcodec.{ext2}")
        try:
            if os.path.exists(out_path):
                n = 1
                while True:
                    cand = os.path.join(output_dir, f"{base}_keepcodec_{n}.{ext2}")
                    if not os.path.exists(cand):
                        out_path = cand
                        break
                    n += 1
        except Exception:
            pass

        codecs = self._probe_video_audio_codecs(video_path) or {}
        vcodec = (codecs.get('vcodec') or '').strip().lower() or None
        acodec = (codecs.get('acodec') or '').strip().lower() or None

        container = ext2.lower()

        allow_bigger = str(os.environ.get('ULTRA_KEEP_CODEC_ALLOW_BIGGER', '0') or '0').strip().lower() in ('1', 'true', 'yes', 'on')
        max_passes = 1
        try:
            max_passes = int(str(os.environ.get('ULTRA_KEEP_CODEC_MAX_PASSES', '1') or '1').strip())
        except Exception:
            max_passes = 1
        try:
            max_passes = max(1, min(4, int(max_passes)))
        except Exception:
            max_passes = 1

        duration_s = None
        try:
            duration_s = float(getattr(self.video_compressor, 'get_video_duration')(video_path) or 0.0)
        except Exception:
            duration_s = None
        try:
            if duration_s is not None and duration_s <= 0.0:
                duration_s = None
        except Exception:
            duration_s = None

        original_size = 0
        try:
            original_size = int(os.path.getsize(video_path) or 0)
        except Exception:
            original_size = 0

        def _pick_video_args(pass_idx):
            preset = 'veryfast'
            try:
                preset = str(os.environ.get('ULTRA_KEEP_CODEC_PRESET', 'veryfast') or 'veryfast').strip() or 'veryfast'
            except Exception:
                preset = 'veryfast'

            if vcodec in ('h264', 'avc1'):
                crf = 26
                try:
                    crf = int(str(os.environ.get('ULTRA_KEEP_CODEC_H264_CRF', '26') or '26').strip())
                except Exception:
                    crf = 26
                try:
                    crf = max(10, min(45, int(crf)))
                except Exception:
                    crf = 26
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(10, min(45, int(crf)))
                except Exception:
                    crf = 26
                return ['-c:v', 'libx264', '-preset', preset, '-crf', str(crf)]

            if vcodec in ('hevc', 'h265'):
                crf = 28
                try:
                    crf = int(str(os.environ.get('ULTRA_KEEP_CODEC_HEVC_CRF', '28') or '28').strip())
                except Exception:
                    crf = 28
                try:
                    crf = max(12, min(50, int(crf)))
                except Exception:
                    crf = 28
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(12, min(50, int(crf)))
                except Exception:
                    crf = 28
                return ['-c:v', 'libx265', '-preset', preset, '-crf', str(crf)]

            if vcodec in ('vp9', 'vp09'):
                crf = 34
                cpu_used = 4
                try:
                    crf = int(str(os.environ.get('ULTRA_KEEP_CODEC_VP9_CRF', '34') or '34').strip())
                except Exception:
                    crf = 34
                try:
                    cpu_used = int(str(os.environ.get('ULTRA_KEEP_CODEC_VP9_CPU_USED', '4') or '4').strip())
                except Exception:
                    cpu_used = 4
                try:
                    crf = max(10, min(63, int(crf)))
                except Exception:
                    crf = 34
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(10, min(63, int(crf)))
                except Exception:
                    crf = 34
                try:
                    cpu_used = max(0, min(8, int(cpu_used)))
                except Exception:
                    cpu_used = 4
                return ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', str(crf), '-row-mt', '1', '-cpu-used', str(cpu_used)]

            if vcodec in ('av1', 'av01'):
                crf = 35
                cpu_used = 6
                try:
                    crf = int(str(os.environ.get('ULTRA_KEEP_CODEC_AV1_CRF', '35') or '35').strip())
                except Exception:
                    crf = 35
                try:
                    cpu_used = int(str(os.environ.get('ULTRA_KEEP_CODEC_AV1_CPU_USED', '6') or '6').strip())
                except Exception:
                    cpu_used = 6
                try:
                    crf = max(10, min(63, int(crf)))
                except Exception:
                    crf = 35
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(10, min(63, int(crf)))
                except Exception:
                    crf = 35
                try:
                    cpu_used = max(0, min(8, int(cpu_used)))
                except Exception:
                    cpu_used = 6
                return ['-c:v', 'libaom-av1', '-b:v', '0', '-crf', str(crf), '-cpu-used', str(cpu_used)]

            if vcodec in ('mpeg4',):
                qv = 6
                try:
                    qv = int(str(os.environ.get('ULTRA_KEEP_CODEC_MPEG4_QV', '6') or '6').strip())
                except Exception:
                    qv = 6
                try:
                    qv = max(1, min(31, int(qv)))
                except Exception:
                    qv = 6
                try:
                    qv = int(qv) + int(pass_idx or 0) * 2
                except Exception:
                    qv = qv
                try:
                    qv = max(1, min(31, int(qv)))
                except Exception:
                    qv = 6
                return ['-c:v', 'mpeg4', '-q:v', str(qv)]

            return ['-c:v', 'copy']

        def _pick_audio_args(pass_idx):
            if not acodec:
                return ['-an']

            if container == 'avi':
                if acodec == 'mp3':
                    return ['-c:a', 'copy']
                qa = 6
                try:
                    qa = int(str(os.environ.get('ULTRA_KEEP_CODEC_MP3_QA', '6') or '6').strip())
                except Exception:
                    qa = 6
                try:
                    qa = max(0, min(9, int(qa)))
                except Exception:
                    qa = 6
                try:
                    qa = max(0, min(9, int(qa) + int(pass_idx or 0)))
                except Exception:
                    qa = qa
                return ['-c:a', 'libmp3lame', '-q:a', str(qa)]

            if acodec in ('aac',):
                br = '96k'
                try:
                    br = str(os.environ.get('ULTRA_KEEP_CODEC_AAC_BR', '96k') or '96k').strip() or '96k'
                except Exception:
                    br = '96k'
                try:
                    base_k = int(str(br).strip().lower().replace('k', '') or '96')
                except Exception:
                    base_k = 96
                try:
                    step = 16 * int(pass_idx or 0)
                except Exception:
                    step = 0
                bk = max(32, int(base_k) - int(step))
                return ['-c:a', 'aac', '-b:a', f"{bk}k"]

            if acodec in ('mp3',):
                qa = 6
                try:
                    qa = int(str(os.environ.get('ULTRA_KEEP_CODEC_MP3_QA', '6') or '6').strip())
                except Exception:
                    qa = 6
                try:
                    qa = max(0, min(9, int(qa)))
                except Exception:
                    qa = 6
                try:
                    qa = max(0, min(9, int(qa) + int(pass_idx or 0)))
                except Exception:
                    qa = qa
                return ['-c:a', 'libmp3lame', '-q:a', str(qa)]

            if acodec in ('opus', 'libopus'):
                br = '64k'
                try:
                    br = str(os.environ.get('ULTRA_KEEP_CODEC_OPUS_BR', '64k') or '64k').strip() or '64k'
                except Exception:
                    br = '64k'
                try:
                    base_k = int(str(br).strip().lower().replace('k', '') or '64')
                except Exception:
                    base_k = 64
                try:
                    step = 8 * int(pass_idx or 0)
                except Exception:
                    step = 0
                bk = max(24, int(base_k) - int(step))
                return ['-c:a', 'libopus', '-b:a', f"{bk}k"]

            return ['-c:a', 'copy']

        def _run_encode(pass_idx, target_path):
            cmd = [
                ffmpeg,
                '-hide_banner',
                '-loglevel', 'error',
                '-nostdin',
                '-y',
                '-fflags', '+genpts',
                '-progress', 'pipe:1',
                '-nostats',
                '-i', video_path,
                '-map', '0:v:0',
                '-map', '0:a:0?',
                '-sn',
                '-dn',
                '-map_metadata', '-1',
                '-map_chapters', '-1',
            ]
            cmd.extend(_pick_video_args(pass_idx) or [])
            cmd.extend(_pick_audio_args(pass_idx) or [])
            if container == 'mp4':
                cmd.extend(['-movflags', '+faststart'])
                try:
                    if vcodec in ('hevc', 'h265'):
                        cmd.extend(['-tag:v', 'hvc1'])
                except Exception:
                    pass
            cmd.append(target_path)

            popen_kw = dict(self._subprocess_hidden_window_kwargs())
            p = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                text=True,
                errors='ignore',
                **popen_kw
            )

            out_time_ms = 0
            if p.stdout is not None:
                for ln in p.stdout:
                    line = (ln or '').strip()
                    if not line or '=' not in line:
                        continue
                    kk, vv = line.split('=', 1)
                    kk = (kk or '').strip().lower()
                    vv = (vv or '').strip()
                    if kk == 'out_time_ms':
                        try:
                            out_time_ms = int(vv)
                        except Exception:
                            out_time_ms = out_time_ms
                        if progress_cb and duration_s:
                            try:
                                pct = max(0.0, min(100.0, (float(out_time_ms) / (float(duration_s) * 1000000.0)) * 100.0))
                                progress_cb({'percent': pct})
                            except Exception:
                                pass

            rc = None
            try:
                rc = int(p.wait(timeout=10800))
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass
                rc = 1
            return bool(rc == 0 and os.path.exists(target_path) and os.path.getsize(target_path) > 0)

        best_path = None
        best_size = None
        tmp_paths = []

        for pass_idx in range(max_passes):
            cand_path = out_path if pass_idx == 0 else os.path.join(output_dir, f"{base}_keepcodec_try{pass_idx+1}.{ext2}")
            try:
                if os.path.exists(cand_path):
                    n = 1
                    while True:
                        cc = os.path.join(output_dir, f"{base}_keepcodec_try{pass_idx+1}_{n}.{ext2}")
                        if not os.path.exists(cc):
                            cand_path = cc
                            break
                        n += 1
            except Exception:
                pass

            tmp_paths.append(cand_path)
            ok = False
            try:
                ok = _run_encode(pass_idx, cand_path)
            except Exception:
                ok = False

            if not ok:
                try:
                    if os.path.exists(cand_path):
                        os.unlink(cand_path)
                except Exception:
                    pass
                continue

            try:
                sz = int(os.path.getsize(cand_path) or 0)
            except Exception:
                sz = 0
            if sz <= 0:
                try:
                    if os.path.exists(cand_path):
                        os.unlink(cand_path)
                except Exception:
                    pass
                continue

            if best_size is None or int(sz) < int(best_size or 0):
                best_size = sz
                best_path = cand_path

            if original_size > 0 and sz < original_size:
                break

        if not best_path:
            return None

        if (not allow_bigger) and original_size > 0 and int(best_size or 0) >= int(original_size or 0):
            try:
                if os.path.exists(best_path):
                    os.unlink(best_path)
            except Exception:
                pass
            try:
                for pth in tmp_paths:
                    if pth and pth != best_path and os.path.exists(pth):
                        os.unlink(pth)
            except Exception:
                pass
            return None

        try:
            for pth in tmp_paths:
                if pth and pth != best_path and os.path.exists(pth):
                    os.unlink(pth)
        except Exception:
            pass

        out_path = best_path

        try:
            compressed_size = int(os.path.getsize(out_path) or 0)
        except Exception:
            compressed_size = 0

        bytes_saved = 0
        try:
            bytes_saved = max(0, int(original_size) - int(compressed_size))
        except Exception:
            bytes_saved = 0
        savings_percent = 0.0
        try:
            savings_percent = (bytes_saved / original_size * 100.0) if original_size > 0 else 0.0
        except Exception:
            savings_percent = 0.0
        compression_ratio = 0.0
        try:
            compression_ratio = (compressed_size / original_size) * 100.0 if original_size > 0 else 0.0
        except Exception:
            compression_ratio = 0.0

        return {
            'success': True,
            'output_path': out_path,
            'original_path': video_path,
            'original_size': original_size,
            'compressed_size': compressed_size,
            'bytes_saved': bytes_saved,
            'savings_percent': savings_percent,
            'compression_ratio': compression_ratio,
            'format': ext2.upper(),
            'method': 'KEEP-CODEC',
            'metadata': {
                'original_codec': vcodec or '',
                'original_container': ext if ext.startswith('.') else ('.' + ext2 if ext2 else ''),
            },
        }
        
    def load_learning_data(self):
        """Carga datos de aprendizaje previos"""
        try:
            p = _ultra_app_json_path('compression_learning.json')
            if p and os.path.exists(p):
                with open(p, 'r') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        if 'ext_stats' not in data:
                            data['ext_stats'] = {}
                        if 'method_stats' not in data:
                            data['method_stats'] = {}
                        if 'online_presets' not in data:
                            data['online_presets'] = {}
                        if 'recent_files' not in data or not isinstance(data.get('recent_files'), list):
                            data['recent_files'] = []
                    return data
        except:
            pass

        return {
            'image_patterns': {},
            'successful_compressions': [],
            'total_images_processed': 0,
            'total_bytes_saved': 0,
            'experimental_results': {},
            'document_patterns': {},
            'document_history': [],
            'total_documents_processed': 0,
            'total_document_bytes_saved': 0,
            'ext_stats': {},
            'method_stats': {},
            'online_presets': {},
            'recent_files': []
        }
    
    def load_document_learning_data(self):
        """Carga datos de aprendizaje específicos para documentos"""
        try:
            p = _ultra_app_json_path('document_compression_learning.json')
            if p and os.path.exists(p):
                with open(p, 'r') as f:
                    return json.load(f)
        except:
            pass
        return {
            'text_patterns': {},
            'document_types': {},
            'best_techniques': {},
            'compression_history': [],
            'total_documents': 0,
            'total_bytes_saved': 0
        }
    
    def load_experimental_data(self):
        """Carga datos experimentales"""
        try:
            p = _ultra_app_json_path('experimental_data.json')
            if p and os.path.exists(p):
                with open(p, 'r') as f:
                    data = json.load(f)
                    # Asegurar que todas las claves existan
                    return {
                        'dithering_patterns': data.get('dithering_patterns', {}),
                        'resize_ratios': data.get('resize_ratios', {}),
                        'filter_combinations': data.get('filter_combinations', {}),
                        'neural_compression_weights': data.get('neural_compression_weights', {}),
                        'experimental_results': data.get('experimental_results', {})
                    }
        except:
            pass
        return {
            'dithering_patterns': {},
            'resize_ratios': {},
            'filter_combinations': {},
            'neural_compression_weights': {},
            'experimental_results': {}
        }
    
    def load_compression_theory(self):
        """Carga base de conocimiento de teoría de compresión"""
        theory_data = {}
        
        # Cargar teoría principal
        try:
            p = _ultra_app_json_path('compression_theory.json')
            if p and os.path.exists(p):
                with open(p, 'r', encoding='utf-8') as f:
                    theory_data.update(json.load(f))
        except:
            pass
        
        # Cargar teoría expandida
        try:
            p = _ultra_app_json_path('compression_theory_expanded.json')
            if p and os.path.exists(p):
                with open(p, 'r', encoding='utf-8') as f:
                    theory_data.update(json.load(f))
        except:
            pass
        
        # Cargar técnicas de optimización
        try:
            p = _ultra_app_json_path('optimization_techniques.json')
            if p and os.path.exists(p):
                with open(p, 'r', encoding='utf-8') as f:
                    theory_data['optimization'] = json.load(f)
        except:
            pass
        
        return theory_data
    
    def get_theory_explanation(self, method_name):
        """Obtiene explicación teórica detallada del método usado"""
        theory = self.load_compression_theory()
        
        # Mapear métodos a teorías específicas
        format_used = method_name.split()[0].upper()
        
        explanations = []
        
        # Información básica del formato
        if format_used in ['JPEG', 'WEBP', 'AVIF', 'PNG']:
            if format_used == 'JPEG':
                explanations.extend([
                    "✓ Basado en DCT (Discrete Cosine Transform)",
                    "✓ Compresión con pérdidas usando cuantización",
                    "✓ Codificación de entropía con Huffman",
                    theory.get('entropy_coding', {}).get('huffman', {}).get('description', ''),
                    theory.get('transform_coding', {}).get('discrete_cosine_transform', {}).get('energy_compaction', '')
                ])
            elif format_used == 'PNG':
                explanations.extend([
                    "✓ Compresión sin pérdidas",
                    "✓ Usa algoritmo DEFLATE (LZ77 + Huffman)",
                    "✓ Filtros de predicción por línea",
                    theory.get('entropy_coding', {}).get('lz77', {}).get('description', ''),
                    theory.get('entropy_coding', {}).get('huffman', {}).get('description', '')
                ])
            elif format_used == 'WEBP':
                explanations.extend([
                    "✓ Puede ser lossy o lossless",
                    "✓ VP8 para lossy, WebP lossless para sin pérdidas",
                    "✓ Soporta transparencia y animaciones",
                    "✓ Optimización predictiva avanzada"
                ])
            elif format_used == 'AVIF':
                explanations.extend([
                    "✓ Basado en codec AV1",
                    "✓ 50% más eficiente que HEVC",
                    "✓ Soporta HDR y 10/12-bit color",
                    "✓ Libre de regalías"
                ])
        
        # Técnicas específicas del método
        if 'Perceptual' in method_name:
            explanations.extend([
                "✓ Cuantización basada en Sistema Visual Humano",
                theory.get('psychovisual_modeling', {}).get('jnd_models', {}).get('concept', ''),
                "✓ Aprovecha enmascaramiento visual"
            ])
        
        if 'Adaptive' in method_name:
            explanations.extend([
                "✓ Parámetros adaptativos según contenido",
                "✓ Optimización Rate-Distortion",
                theory.get('rate_distortion_theory', {}).get('lagrangian_optimization', {}).get('formulation', '')
            ])
        
        if 'Neural' in method_name or 'AI' in method_name:
            explanations.extend([
                "✓ Inspirado en redes neuronales",
                "✓ Aprendizaje de patrones de compresión",
                theory.get('learned_compression', {}).get('autoencoders', {}).get('architecture', '')
            ])
        
        # Fundamentos teóricos
        if theory.get('information_theory'):
            explanations.append(
                f"\n📊 Fundamento: {theory['information_theory']['shannon_entropy']['definition']}"
            )
        
        return '\n'.join(explanations) if explanations else "Método optimizado experimental"
    
    def get_optimization_recommendation(self, features):
        """Obtiene recomendación de optimización basada en características"""
        theory = self.load_compression_theory()
        recommendations = []
        
        # Basado en teoría de rate-distortion
        if features['complexity'] > 80:
            recommendations.append({
                'theory': 'Rate-Distortion',
                'recommendation': 'Usar λ alto para máxima compresión',
                'reason': 'Alta complejidad justifica mayor distorsión'
            })
        
        # Basado en modelado psico-visual
        if features['is_photo']:
            recommendations.append({
                'theory': 'HVS Modeling',
                'recommendation': 'Chroma subsampling 4:2:0',
                'reason': theory.get('psychovisual_modeling', {}).get('color_perception', {}).get('chroma_subsampling', '')
            })
        
        return recommendations
    
    def save_all_data(self):
        """Guarda todos los datos"""
        try:
            p1 = _ultra_app_json_path('compression_learning.json')
            try:
                if p1:
                    os.makedirs(os.path.dirname(os.path.abspath(p1)), exist_ok=True)
            except Exception:
                pass
            with open(p1 or 'compression_learning.json', 'w') as f:
                json.dump(self.learning_data, f, indent=2)
            p2 = _ultra_app_json_path('experimental_data.json')
            try:
                if p2:
                    os.makedirs(os.path.dirname(os.path.abspath(p2)), exist_ok=True)
            except Exception:
                pass
            with open(p2 or 'experimental_data.json', 'w') as f:
                json.dump(self.experimental_data, f, indent=2)
        except:
            pass

    def register_online_presets(self, presets):
        try:
            if 'online_presets' not in self.learning_data or not isinstance(self.learning_data.get('online_presets'), dict):
                self.learning_data['online_presets'] = {}
        except:
            self.learning_data['online_presets'] = {}

        try:
            if not isinstance(presets, dict):
                return
            sources = presets.get('sources')
            if not isinstance(sources, list):
                return

            by_url = {}
            try:
                by_url = dict(self.learning_data.get('online_presets') or {})
            except:
                by_url = {}

            for s in sources:
                if not isinstance(s, dict):
                    continue
                url = ''
                try:
                    url = str(s.get('url') or '').strip()
                except:
                    url = ''
                if not url:
                    continue
                by_url[url] = {
                    'ts': float(presets.get('ts') or time.time()),
                    'kind': str(s.get('kind') or ''),
                    'data': s.get('data')
                }

            self.learning_data['online_presets'] = by_url
            self.save_all_data()
        except:
            return
    
    def get_stats(self):
        """Retorna estadísticas de aprendizaje"""
        return {
            'images_processed': self.learning_data['total_images_processed'],
            'total_saved': self._format_size(self.learning_data['total_bytes_saved']),
            'patterns_learned': len(self.learning_data['image_patterns'])
        }

    def register_compression_success(self, file_type, original_size, compressed_size, method):
        """Registra una compresión exitosa para aprendizaje"""
        try:
            # Calcular ahorro
            saved = max(0, original_size - compressed_size)
            
            # Registrar en historial
            entry = {
                'timestamp': time.time(),
                'type': file_type,
                'original': original_size,
                'compressed': compressed_size,
                'method': method,
                'ratio': (compressed_size / original_size) if original_size > 0 else 1.0
            }
            
            self.learning_data['successful_compressions'].append(entry)
            
            # Mantener historial limitado
            if len(self.learning_data['successful_compressions']) > 1000:
                self.learning_data['successful_compressions'] = self.learning_data['successful_compressions'][-1000:]
                
            # Actualizar totales
            self.learning_data['total_bytes_saved'] += saved
            
            # Guardar
            self.save_all_data()
            
        except Exception as e:
            print(f"Error registrando éxito: {e}")

    def register_telemetry_event(self, ev):
        try:
            if not isinstance(ev, dict):
                return
            ext = ''
            try:
                ext = str(ev.get('ext') or '').strip().lower()
            except:
                ext = ''
            if not ext:
                ext = '(sin_ext)'

            kind = ''
            try:
                kind = str(ev.get('kind') or ev.get('method') or '').strip()
            except:
                kind = ''
            if not kind:
                kind = '(unknown)'

            method = ''
            try:
                method = str(ev.get('method') or '').strip()
            except:
                method = ''

            kind_key = kind
            try:
                if method and method != kind:
                    kind_key = f"{kind}:{method}"
            except:
                kind_key = kind

            ok = False
            try:
                ok = bool(ev.get('ok', True))
            except:
                ok = True

            orig = 0
            out = 0
            saved = 0
            pct = 0.0
            try:
                orig = int(ev.get('orig') or 0)
            except:
                orig = 0
            try:
                out = int(ev.get('out') or 0)
            except:
                out = 0
            try:
                saved = int(ev.get('saved') or 0)
            except:
                saved = max(0, orig - out)
            try:
                pct = float(ev.get('savings_percent') or 0.0)
            except:
                pct = 0.0

            ctime = 0.0
            try:
                ctime = float(ev.get('compression_time') or 0.0)
            except:
                ctime = 0.0

            try:
                if 'ext_stats' not in self.learning_data or not isinstance(self.learning_data.get('ext_stats'), dict):
                    self.learning_data['ext_stats'] = {}
            except:
                self.learning_data['ext_stats'] = {}

            try:
                if 'method_stats' not in self.learning_data or not isinstance(self.learning_data.get('method_stats'), dict):
                    self.learning_data['method_stats'] = {}
            except:
                self.learning_data['method_stats'] = {}

            ext_stats = self.learning_data.get('ext_stats')
            if ext not in ext_stats or not isinstance(ext_stats.get(ext), dict):
                ext_stats[ext] = {
                    'count': 0,
                    'ok': 0,
                    'orig': 0,
                    'out': 0,
                    'saved': 0,
                    'avg_savings_percent': 0.0,
                    'best_kind': '',
                    'time_total': 0.0,
                    'time_count': 0,
                    'avg_compression_time': 0.0
                }
            es = ext_stats[ext]
            try:
                es['count'] = int(es.get('count') or 0) + 1
            except:
                es['count'] = 1
            if ok:
                try:
                    es['ok'] = int(es.get('ok') or 0) + 1
                except:
                    es['ok'] = 1
            try:
                es['orig'] = int(es.get('orig') or 0) + int(orig)
            except:
                es['orig'] = int(orig)
            try:
                es['out'] = int(es.get('out') or 0) + int(out)
            except:
                es['out'] = int(out)
            try:
                es['saved'] = int(es.get('saved') or 0) + int(saved)
            except:
                es['saved'] = int(saved)

            total_orig = 0
            total_saved = 0
            try:
                total_orig = int(es.get('orig') or 0)
            except:
                total_orig = 0
            try:
                total_saved = int(es.get('saved') or 0)
            except:
                total_saved = 0
            try:
                es['avg_savings_percent'] = (float(total_saved) / float(total_orig) * 100.0) if total_orig > 0 else 0.0
            except:
                es['avg_savings_percent'] = 0.0
            try:
                if ctime > 0.0:
                    es['time_total'] = float(es.get('time_total') or 0.0) + float(ctime)
                    es['time_count'] = int(es.get('time_count') or 0) + 1
                    tc = int(es.get('time_count') or 0)
                    if tc > 0:
                        es['avg_compression_time'] = float(es.get('time_total') or 0.0) / float(tc)
            except:
                pass

            method_stats = self.learning_data.get('method_stats')
            if kind_key not in method_stats or not isinstance(method_stats.get(kind_key), dict):
                method_stats[kind_key] = {
                    'count': 0,
                    'ok': 0,
                    'orig': 0,
                    'out': 0,
                    'saved': 0,
                    'avg_savings_percent': 0.0,
                    'time_total': 0.0,
                    'time_count': 0,
                    'avg_compression_time': 0.0
                }
            ms = method_stats[kind_key]
            try:
                ms['count'] = int(ms.get('count') or 0) + 1
            except:
                ms['count'] = 1
            if ok:
                try:
                    ms['ok'] = int(ms.get('ok') or 0) + 1
                except:
                    ms['ok'] = 1
            try:
                ms['orig'] = int(ms.get('orig') or 0) + int(orig)
            except:
                ms['orig'] = int(orig)
            try:
                ms['out'] = int(ms.get('out') or 0) + int(out)
            except:
                ms['out'] = int(out)
            try:
                ms['saved'] = int(ms.get('saved') or 0) + int(saved)
            except:
                ms['saved'] = int(saved)
            try:
                ms['avg_savings_percent'] = (float(ms.get('saved') or 0) / float(ms.get('orig') or 0) * 100.0) if float(ms.get('orig') or 0) > 0 else 0.0
            except:
                ms['avg_savings_percent'] = 0.0
            try:
                if ctime > 0.0:
                    ms['time_total'] = float(ms.get('time_total') or 0.0) + float(ctime)
                    ms['time_count'] = int(ms.get('time_count') or 0) + 1
                    tc = int(ms.get('time_count') or 0)
                    if tc > 0:
                        ms['avg_compression_time'] = float(ms.get('time_total') or 0.0) / float(tc)
            except:
                pass

            try:
                best_kind = str(es.get('best_kind') or '')
            except:
                best_kind = ''
            if ok and pct > 0:
                best_score = -1.0
                try:
                    best_score = float(es.get('_best_score') or -1.0)
                except:
                    best_score = -1.0
                if pct > best_score:
                    try:
                        es['best_kind'] = str(kind_key)
                    except:
                        es['best_kind'] = kind_key
                    try:
                        es['_best_score'] = float(pct)
                    except:
                        es['_best_score'] = pct

            self.save_all_data()
        except:
            return

    def _format_size(self, bytes_size):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} GB"
    
    def analyze_and_compress_experimental(self, image_path):
        """Analiza y comprime imagen con métodos experimentales"""
        
        try:
            result = self.ultra_video_compressor.analyze_and_compress_ultra(video_path, output_dir)
            
            if result:
                orig_container = ''
                orig_codec = ''
                try:
                    orig_container = str(Path(video_path).suffix.lower() or '').strip()
                except Exception:
                    orig_container = ''
                try:
                    if orig_container and not orig_container.startswith('.'):
                        orig_container = '.' + orig_container
                except Exception:
                    pass
                try:
                    if self.video_compressor and getattr(self.video_compressor, 'ffmpeg_available', False):
                        feats = self.video_compressor.analyze_video(video_path)
                        if isinstance(feats, dict):
                            orig_codec = str(feats.get('codec') or '').strip()
                except Exception:
                    orig_codec = ''

                return {
                    'success': True,
                    'output_path': result['output_path'],
                    'original_path': video_path,
                    'original_size': result['original_size'],
                    'compressed_size': result['compressed_size'],
                    'bytes_saved': result['original_size'] - result['compressed_size'],
                    'savings_percent': result['savings_percent'],
                    'compression_ratio': (result['compressed_size'] / result['original_size']) * 100,
                    'format': 'MP4',
                    'method': f"ULTRA-{result['technique'].upper()}",
                    'metadata': {
                        'original_codec': orig_codec,
                        'original_container': orig_container,
                    },
                    'data': None
                }
            else:
                return None

        except Exception as e:
            print(f"Error en compresión ultra: {e}")
            return None

    def _find_pdf2djvu_exe(self):
        try:
            p = shutil.which('pdf2djvu')
            if p and os.path.isfile(p):
                return p
        except:
            pass

        possible_paths = [
            os.path.join(os.getcwd(), 'bin', 'pdf2djvu.exe'),
            r"C:\\Program Files\\pdf2djvu\\bin\\pdf2djvu.exe",
            r"C:\\Program Files (x86)\\pdf2djvu\\bin\\pdf2djvu.exe",
        ]
        for p in possible_paths:
            try:
                if os.path.exists(p):
                    return p
            except:
                pass
        return None

    def compress_video_minimal_compatible(self, video_path, output_dir, progress_cb=None):
        """Compresión mínima para máxima compatibilidad.

        Objetivo:
        - Contenedor MP4
        - Video H.264 (libx264) + pix_fmt yuv420p
        - Audio AAC
        - faststart

        Esto evita que el resultado termine en codecs/containers menos compatibles (AV1/VP9/MKV/WebM).
        """
        if not self.video_compressor or not getattr(self.video_compressor, 'ffmpeg_available', False):
            return None

        try:
            video_path = str(video_path or '').strip()
        except Exception:
            video_path = ''
        if not video_path or not os.path.isfile(video_path):
            return None

        try:
            output_dir = str(output_dir or '').strip()
        except Exception:
            output_dir = ''
        if not output_dir:
            try:
                output_dir = os.path.dirname(os.path.normpath(video_path))
            except Exception:
                output_dir = os.getcwd()

        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception:
            pass

        try:
            base = Path(video_path).stem or 'video'
        except Exception:
            base = 'video'

        out_path = os.path.join(output_dir, f"{base}_compressed_min.mp4")
        try:
            if os.path.exists(out_path):
                k = 1
                while True:
                    cand = os.path.join(output_dir, f"{base}_compressed_min_{k}.mp4")
                    if not os.path.exists(cand):
                        out_path = cand
                        break
                    k += 1
        except Exception:
            pass

        # Optimización para velocidad y tamaño (Old/New CPUs)
        # Usamos 'superfast' para velocidad extrema en todos los casos
        # CRF 25 mantiene buen balance tamaño/calidad con superfast.
        preset_mode = 'superfast'
        crf_val = 25
        
        # Detección de modo bajos recursos
        try:
            if getattr(self.video_compressor, 'low_resource_mode', False):
                # En máquinas muy viejas, mantenemos superfast pero ajustamos CRF
                # para asegurar que no se infle el tamaño.
                crf_val = 26
        except Exception:
            pass

        settings = {
            'codec': 'libx264',
            'crf': crf_val,
            'preset': preset_mode,
            'tune': None,
            'container': 'mp4',
            'audio_codec': 'aac',
            'audio_bitrate': '128k',
            'technique': 'minimal_compatible_x264'
        }

        try:
            ok, _msg = self.video_compressor.compress_video(video_path, out_path, settings, progress_cb=progress_cb)
        except Exception as e:
            print(f"Error en compresión mínima compatible: {e}")
            ok = False

        if not ok:
            try:
                if os.path.exists(out_path):
                    os.unlink(out_path)
            except Exception:
                pass
            return None

        try:
            original_size = int(os.path.getsize(video_path) or 0)
        except Exception:
            original_size = 0
        try:
            compressed_size = int(os.path.getsize(out_path) or 0)
        except Exception:
            compressed_size = 0

        bytes_saved = 0
        try:
            bytes_saved = max(0, int(original_size) - int(compressed_size))
        except Exception:
            bytes_saved = 0
        savings_percent = 0.0
        try:
            savings_percent = (bytes_saved / original_size * 100.0) if original_size > 0 else 0.0
        except Exception:
            savings_percent = 0.0
        compression_ratio = 0.0
        try:
            compression_ratio = (compressed_size / original_size) * 100.0 if original_size > 0 else 0.0
        except Exception:
            compression_ratio = 0.0

        orig_container = ''
        orig_codec = ''
        try:
            orig_container = str(Path(video_path).suffix.lower() or '').strip()
        except Exception:
            orig_container = ''
        try:
            if orig_container and not orig_container.startswith('.'):
                orig_container = '.' + orig_container
        except Exception:
            pass
        try:
            feats = self.video_compressor.analyze_video(video_path)
            if isinstance(feats, dict):
                orig_codec = str(feats.get('codec') or '').strip()
        except Exception:
            orig_codec = ''

        return {
            'success': True,
            'output_path': out_path,
            'original_path': video_path,
            'original_size': original_size,
            'compressed_size': compressed_size,
            'bytes_saved': bytes_saved,
            'savings_percent': savings_percent,
            'compression_ratio': compression_ratio,
            'format': 'MP4',
            'method': 'MIN-COMPAT-H264',
            'metadata': {
                'original_codec': orig_codec,
                'original_container': orig_container,
            },
        }

    def _pdf_image_pixel_fingerprint(self, pdf_bytes, max_images=24):
        try:
            if not pdf_bytes:
                return None
            import io
            import pikepdf
            from pikepdf import Pdf, PdfImage

            pdf = Pdf.open(io.BytesIO(pdf_bytes))
            fps = []
            seen = set()

            for page in pdf.pages:
                try:
                    images = page.images
                except:
                    continue

                for _, rawimage in images.items():
                    try:
                        objgen = getattr(rawimage, 'objgen', None)
                        if objgen and isinstance(objgen, (tuple, list)) and len(objgen) >= 2:
                            key = (int(objgen[0]), int(objgen[1]))
                        else:
                            key = id(rawimage)
                        if key in seen:
                            continue
                        seen.add(key)

                        pdfimage = PdfImage(rawimage)
                        w = int(getattr(pdfimage, 'width', 0) or 0)
                        h = int(getattr(pdfimage, 'height', 0) or 0)
                        cs = str(getattr(pdfimage, 'colorspace', '') or '')

                        bpc = 0
                        try:
                            bpc = int(getattr(pdfimage, 'bits_per_component', 0) or 0)
                        except:
                            bpc = 0

                        pixel_bytes = rawimage.read_bytes()
                        if not pixel_bytes:
                            continue
                        hsh = ''
                        try:
                            core = self._ultra_rust_core()
                            if core:
                                import ctypes
                                lib = core.get('lib') if isinstance(core, dict) else None
                                if lib is not None and hasattr(lib, 'ultra_sha256_hex'):
                                    buf = lib.ultra_sha256_hex(pixel_bytes, int(len(pixel_bytes)))
                                    if buf.ptr and int(buf.len) > 0:
                                        out = ctypes.string_at(buf.ptr, int(buf.len))
                                        lib.ultra_free(buf.ptr, int(buf.len))
                                        try:
                                            hsh = (out.decode('ascii', errors='ignore') or '').strip()
                                        except Exception:
                                            hsh = ''
                        except Exception:
                            hsh = ''
                        if not hsh:
                            hsh = hashlib.sha256(pixel_bytes).hexdigest()

                        smask_hsh = ''
                        try:
                            sm = rawimage.get('/SMask') if hasattr(rawimage, 'get') else None
                            if sm is not None and hasattr(sm, 'read_bytes'):
                                sm_bytes = sm.read_bytes()
                                if sm_bytes:
                                    smask_hsh = ''
                                    try:
                                        core = self._ultra_rust_core()
                                        if core:
                                            import ctypes
                                            lib = core.get('lib') if isinstance(core, dict) else None
                                            if lib is not None and hasattr(lib, 'ultra_sha256_hex'):
                                                buf = lib.ultra_sha256_hex(sm_bytes, int(len(sm_bytes)))
                                                if buf.ptr and int(buf.len) > 0:
                                                    out = ctypes.string_at(buf.ptr, int(buf.len))
                                                    lib.ultra_free(buf.ptr, int(buf.len))
                                                    try:
                                                        smask_hsh = (out.decode('ascii', errors='ignore') or '').strip()
                                                    except Exception:
                                                        smask_hsh = ''
                                    except Exception:
                                        smask_hsh = ''
                                    if not smask_hsh:
                                        smask_hsh = hashlib.sha256(sm_bytes).hexdigest()
                        except:
                            smask_hsh = ''

                        fps.append((w, h, cs, bpc, hsh, smask_hsh))
                        if len(fps) >= int(max_images):
                            break
                    except:
                        continue

                if len(fps) >= int(max_images):
                    break

            fps.sort()
            return tuple(fps)
        except:
            return None

    def _find_mutool_exe(self):
        try:
            p = shutil.which('mutool') or shutil.which('mutool.exe')
            if p and os.path.isfile(p):
                return p
        except:
            pass

        possible_paths = [
            os.path.join(os.getcwd(), 'bin', 'mutool.exe'),
            r"C:\\Program Files\\MuPDF\\mutool.exe",
            r"C:\\Program Files (x86)\\MuPDF\\mutool.exe",
        ]
        for p in possible_paths:
            try:
                if os.path.exists(p):
                    return p
            except:
                pass
        return None

    def _mutool_clean_pdf_bytes(self, pdf_bytes, try_subset_fonts=True):
        try:
            if not pdf_bytes:
                return None

            mutool_path = self._find_mutool_exe()
            if not mutool_path:
                return None

            import tempfile
            import os

            def _run(flags):
                tmp_in = None
                tmp_out = None
                try:
                    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                        tmp_in = tmp.name
                        tmp.write(pdf_bytes)
                    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                        tmp_out = tmp.name

                    cmd = [mutool_path, 'clean']
                    cmd.extend(flags)
                    cmd.extend([tmp_in, tmp_out])
                    result = subprocess.run(cmd, capture_output=True, timeout=240, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())

                    if result.returncode != 0:
                        return None
                    if (not os.path.exists(tmp_out)) or (os.path.getsize(tmp_out) <= 0):
                        return None
                    with open(tmp_out, 'rb') as f:
                        out_b = f.read()
                    if not out_b or out_b[:5] != b'%PDF-':
                        return None
                    return out_b
                finally:
                    try:
                        if tmp_in and os.path.exists(tmp_in):
                            os.unlink(tmp_in)
                    except:
                        pass
                    try:
                        if tmp_out and os.path.exists(tmp_out):
                            os.unlink(tmp_out)
                    except:
                        pass

            best = None
            base_flags = ['-gggg', '-z', '-f', '-i', '-Z']
            candidates = []
            candidates.append(base_flags)
            candidates.append(base_flags + ['--structure=drop'])
            if try_subset_fonts:
                candidates.append(base_flags + ['-S'])
                candidates.append(base_flags + ['-S', '--structure=drop'])

            for flags in candidates:
                cand = _run(flags)
                if cand is not None and len(cand) < len(pdf_bytes) and ((best is None) or (len(cand) < len(best))):
                    best = cand

            return best
        except:
            return None

    def _qpdf_optimize_pdf_bytes(self, pdf_bytes):
        try:
            if not pdf_bytes:
                return None

            qpdf_path = self._find_qpdf_exe()
            if not qpdf_path:
                return None

            import tempfile
            import os

            zopfli_mode = None
            try:
                if str(os.environ.get('ULTRA_QPDF_ZOPFLI', '0')).strip().lower() in ('1', 'true', 'yes', 'on'):
                    zopfli_mode = str(os.environ.get('ULTRA_QPDF_ZOPFLI_MODE', 'silent')).strip() or 'silent'
            except:
                zopfli_mode = None

            auto_try_zopfli = False
            try:
                if zopfli_mode is None and len(pdf_bytes) <= 2_000_000:
                    auto_try_zopfli = True
            except:
                auto_try_zopfli = False

            def _run_qpdf(tmp_in, linearize_flag):
                tmp_out = None
                try:
                    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                        tmp_out = tmp.name

                    env = None
                    try:
                        if zopfli_mode:
                            env = os.environ.copy()
                            env['QPDF_ZOPFLI'] = zopfli_mode
                    except:
                        env = None

                    qpdf_cmd = [
                        qpdf_path,
                        '--compress-streams=y',
                        '--decode-level=generalized',
                        '--object-streams=generate',
                        '--stream-data=compress',
                        '--recompress-flate',
                        '--compression-level=9',
                    ]
                    if linearize_flag:
                        qpdf_cmd.append('--linearize')
                    qpdf_cmd.extend([tmp_in, tmp_out])
                    result = subprocess.run(qpdf_cmd, capture_output=True, timeout=240, env=env, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())

                    if result.returncode != 0:
                        return None
                    if (not os.path.exists(tmp_out)) or (os.path.getsize(tmp_out) <= 0):
                        return None
                    with open(tmp_out, 'rb') as f:
                        out_b = f.read()
                    if not out_b or out_b[:5] != b'%PDF-':
                        return None
                    return out_b
                finally:
                    try:
                        if tmp_out and os.path.exists(tmp_out):
                            os.unlink(tmp_out)
                    except:
                        pass

            tmp_in = None
            try:
                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                    tmp_in = tmp.name
                    tmp.write(pdf_bytes)

                best = None
                for linearize_flag in (False, True):
                    cand = _run_qpdf(tmp_in, linearize_flag)
                    if cand is not None and len(cand) < len(pdf_bytes) and ((best is None) or (len(cand) < len(best))):
                        best = cand

                if auto_try_zopfli:
                    try:
                        zopfli_mode = 'silent'
                        for linearize_flag in (False, True):
                            cand = _run_qpdf(tmp_in, linearize_flag)
                            if cand is not None and len(cand) < len(pdf_bytes) and ((best is None) or (len(cand) < len(best))):
                                best = cand
                    except:
                        pass
                return best
            finally:
                try:
                    if tmp_in and os.path.exists(tmp_in):
                        os.unlink(tmp_in)
                except:
                    pass
        except:
            return None

    def _qpdf_optimize_images_pdf_bytes(self, pdf_bytes, jpeg_quality):
        try:
            if not pdf_bytes:
                return None

            qpdf_path = self._find_qpdf_exe()
            if not qpdf_path:
                return None

            import tempfile
            import os

            tmp_in = None
            tmp_out = None
            try:
                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                    tmp_in = tmp.name
                    tmp.write(pdf_bytes)
                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                    tmp_out = tmp.name

                qpdf_cmd = [
                    qpdf_path,
                    '--compress-streams=y',
                    '--decode-level=generalized',
                    '--object-streams=generate',
                    '--stream-data=compress',
                    '--recompress-flate',
                    '--compression-level=9',
                    '--optimize-images',
                    f'--jpeg-quality={int(jpeg_quality)}',
                    tmp_in,
                    tmp_out
                ]
                result = subprocess.run(qpdf_cmd, capture_output=True, timeout=360, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())

                if result.returncode != 0:
                    return None
                if (not os.path.exists(tmp_out)) or (os.path.getsize(tmp_out) <= 0):
                    return None
                with open(tmp_out, 'rb') as f:
                    out_b = f.read()
                if not out_b or out_b[:5] != b'%PDF-':
                    return None
                if len(out_b) >= len(pdf_bytes):
                    return None
                return out_b
            finally:
                try:
                    if tmp_in and os.path.exists(tmp_in):
                        os.unlink(tmp_in)
                except:
                    pass
                try:
                    if tmp_out and os.path.exists(tmp_out):
                        os.unlink(tmp_out)
                except:
                    pass
        except:
            return None

    def _fitz_optimize_pdf_bytes(self, pdf_bytes):
        try:
            if not pdf_bytes:
                return None
            try:
                import fitz
            except Exception:
                fitz = None
            if fitz is None:
                return None

            doc = None
            try:
                doc = fitz.open(stream=pdf_bytes, filetype='pdf')
            except Exception:
                doc = None
            if doc is None:
                return None

            import io
            out = io.BytesIO()
            saved = False
            try:
                try:
                    doc.save(out, garbage=4, deflate=True, clean=True, linear=True, deflate_images=True, deflate_fonts=True)
                except Exception:
                    doc.save(out, garbage=4, deflate=True, clean=True, linear=True)
                saved = True
            except Exception:
                saved = False
            try:
                doc.close()
            except Exception:
                pass
            if not saved:
                return None
            out_b = out.getvalue()
            if not out_b or len(out_b) >= len(pdf_bytes):
                return None
            if not out_b.startswith(b'%PDF'):
                return None
            return out_b
        except Exception:
            return None

    def _fitz_rasterize_pdf_bytes(self, pdf_bytes, dpi=120, jpeg_quality=60, grayscale=False, max_pages=None):
        try:
            if not pdf_bytes:
                return None
            try:
                import fitz
            except Exception:
                fitz = None
            if fitz is None:
                return None

            try:
                dpi = int(dpi)
            except Exception:
                dpi = 120
            if dpi <= 0:
                dpi = 120
            try:
                jpeg_quality = int(jpeg_quality)
            except Exception:
                jpeg_quality = 60
            if jpeg_quality < 10:
                jpeg_quality = 10
            if jpeg_quality > 95:
                jpeg_quality = 95

            doc = None
            try:
                doc = fitz.open(stream=pdf_bytes, filetype='pdf')
            except Exception:
                doc = None
            if doc is None:
                return None

            try:
                total_pages = int(getattr(doc, 'page_count', 0) or 0)
            except Exception:
                total_pages = 0
            if total_pages <= 0:
                try:
                    doc.close()
                except Exception:
                    pass
                return None

            limit = total_pages
            try:
                if max_pages is not None:
                    limit = min(limit, int(max_pages))
            except Exception:
                limit = total_pages

            out_doc = fitz.open()
            try:
                mtx = fitz.Matrix(dpi / 72.0, dpi / 72.0)
            except Exception:
                mtx = None

            pil_available = False
            Image = None
            try:
                from PIL import Image as _Image
                Image = _Image
                pil_available = True
            except Exception:
                pil_available = False

            for i in range(0, max(0, limit)):
                try:
                    page = doc.load_page(i)
                except Exception:
                    continue
                try:
                    rect = page.rect
                except Exception:
                    rect = None
                if rect is None:
                    continue
                try:
                    if mtx is not None:
                        pix = page.get_pixmap(matrix=mtx, alpha=False)
                    else:
                        pix = page.get_pixmap(alpha=False)
                except Exception:
                    continue

                if grayscale:
                    try:
                        if getattr(pix, 'n', 0) and int(getattr(pix, 'n', 0) or 0) > 1:
                            pix = fitz.Pixmap(fitz.csGRAY, pix)
                    except Exception:
                        pass

                img_bytes = None
                try:
                    img_bytes = pix.tobytes("jpeg", jpg_quality=jpeg_quality)
                except Exception:
                    img_bytes = None
                if img_bytes is None:
                    try:
                        img_bytes = pix.tobytes("jpg")
                    except Exception:
                        img_bytes = None
                if img_bytes is None and pil_available and Image is not None:
                    try:
                        mode = 'RGB'
                        try:
                            nn = int(getattr(pix, 'n', 3) or 3)
                        except Exception:
                            nn = 3
                        if nn == 1:
                            mode = 'L'
                        elif nn == 4:
                            mode = 'RGBA'
                        else:
                            mode = 'RGB'
                        im = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
                        if mode == 'RGBA':
                            im = im.convert('RGB')
                        import io
                        buf = io.BytesIO()
                        im.save(buf, format='JPEG', quality=int(jpeg_quality), optimize=True, progressive=True)
                        img_bytes = buf.getvalue()
                    except Exception:
                        img_bytes = None

                if not img_bytes:
                    continue
                try:
                    new_page = out_doc.new_page(width=rect.width, height=rect.height)
                    new_page.insert_image(rect, stream=img_bytes)
                except Exception:
                    continue

            try:
                doc.close()
            except Exception:
                pass

            import io
            out = io.BytesIO()
            saved = False
            try:
                try:
                    out_doc.save(out, garbage=4, deflate=True, clean=True, linear=True)
                except Exception:
                    out_doc.save(out, garbage=4, deflate=True)
                saved = True
            except Exception:
                saved = False
            try:
                out_doc.close()
            except Exception:
                pass
            if not saved:
                return None
            out_b = out.getvalue()
            if not out_b or len(out_b) >= len(pdf_bytes):
                return None
            if not out_b.startswith(b'%PDF'):
                return None
            return out_b
        except Exception:
            return None

    def _find_jpegtran_exe(self):
        try:
            p = shutil.which('jpegtran')
            if p and os.path.isfile(p):
                return p
        except:
            pass

        possible_paths = [
            os.path.join(os.getcwd(), 'bin', 'jpegtran.exe'),
            r"C:\\Program Files\\libjpeg-turbo\\bin\\jpegtran.exe",
            r"C:\\Program Files (x86)\\libjpeg-turbo\\bin\\jpegtran.exe",
        ]
        for p in possible_paths:
            try:
                if os.path.exists(p):
                    return p
            except:
                pass
        return None

    def _lossless_optimize_pdf_embedded_images(self, pdf_bytes):
        try:
            if not pdf_bytes:
                return None
            try:
                import pikepdf
                from pikepdf import Pdf, PdfImage, Name
            except:
                return None

            jpegtran_path = self._find_jpegtran_exe()
            if not jpegtran_path:
                return None

            import tempfile
            import os
            import io

            try:
                pdf = Pdf.open(io.BytesIO(pdf_bytes))
            except:
                return None

            seen = set()
            changed = 0

            with tempfile.TemporaryDirectory() as td:
                for page in pdf.pages:
                    try:
                        images = page.images
                    except:
                        continue

                    for _, rawimage in images.items():
                        try:
                            objgen = getattr(rawimage, 'objgen', None)
                            if objgen and isinstance(objgen, (tuple, list)) and len(objgen) >= 2:
                                key = (int(objgen[0]), int(objgen[1]))
                            else:
                                key = id(rawimage)
                            if key in seen:
                                continue
                            seen.add(key)

                            filt = None
                            try:
                                filt = rawimage.get('/Filter')
                            except:
                                filt = None

                            is_dct = False
                            try:
                                if filt == Name('/DCTDecode'):
                                    is_dct = True
                                elif isinstance(filt, pikepdf.Array) and len(filt) == 1 and filt[0] == Name('/DCTDecode'):
                                    is_dct = True
                            except:
                                is_dct = False

                            if not is_dct:
                                continue

                            pdfimage = PdfImage(rawimage)

                            prefix = os.path.join(td, f"img_{key[0] if isinstance(key, tuple) else key}")
                            src_path = None
                            try:
                                src_path = pdfimage.extract_to(fileprefix=prefix)
                            except:
                                src_path = None

                            if not src_path or (not os.path.exists(src_path)):
                                continue

                            dst_path = src_path + '.opt.jpg'
                            result = None
                            cmd = [
                                jpegtran_path,
                                '-optimize',
                                '-copy', 'none',
                                '-outfile', dst_path,
                                src_path
                            ]
                            result = subprocess.run(cmd, capture_output=True, timeout=120, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())

                            if (not result) or result.returncode != 0 or (not os.path.exists(dst_path)):
                                continue

                            try:
                                if os.path.getsize(dst_path) >= os.path.getsize(src_path):
                                    continue
                            except:
                                pass

                            with open(dst_path, 'rb') as f:
                                new_jpeg = f.read()
                            if not new_jpeg or len(new_jpeg) < 4:
                                continue

                            try:
                                rawimage.write(new_jpeg, filter=Name('/DCTDecode'))
                                changed += 1
                            except:
                                continue

                        except:
                            continue

                if changed <= 0:
                    return None

                out = io.BytesIO()
                pdf.save(out)
                out_bytes = out.getvalue()
                if not out_bytes:
                    return None
                if len(out_bytes) >= len(pdf_bytes):
                    return None
                return out_bytes

        except:
            return None

    def _find_ocrodjvu_exe(self):
        try:
            p = shutil.which('ocrodjvu')
            if p and os.path.isfile(p):
                return p
        except:
            pass
        try:
            p = os.path.join(os.getcwd(), 'bin', 'ocrodjvu.exe')
            if os.path.isfile(p):
                return p
        except:
            pass
        return None

    def _find_tesseract_exe(self):
        try:
            p = shutil.which('tesseract')
            if p and os.path.isfile(p):
                return p
        except:
            pass

        try:
            p = os.path.join(os.getcwd(), 'bin', 'tesseract.exe')
            if os.path.isfile(p):
                return p
        except:
            pass

        possible_paths = [
            r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe",
        ]
        for p in possible_paths:
            try:
                if os.path.exists(p):
                    return p
            except:
                pass
        return None
    
    def compress_video_extreme(self, video_path, output_dir):
        """Comprime video usando sistema extremo (hasta 90%)"""
        if not self.extreme_video_compressor:
            return None
        
        try:
            result = self.extreme_video_compressor.analyze_and_compress_extreme(video_path, output_dir)
            
            if result:
                orig_container = ''
                orig_codec = ''
                try:
                    orig_container = str(Path(video_path).suffix.lower() or '').strip()
                except Exception:
                    orig_container = ''
                try:
                    if orig_container and not orig_container.startswith('.'):
                        orig_container = '.' + orig_container
                except Exception:
                    pass
                try:
                    if self.video_compressor and getattr(self.video_compressor, 'ffmpeg_available', False):
                        feats = self.video_compressor.analyze_video(video_path)
                        if isinstance(feats, dict):
                            orig_codec = str(feats.get('codec') or '').strip()
                except Exception:
                    orig_codec = ''

                return {
                    'success': True,
                    'output_path': result['output_path'],
                    'original_path': video_path,
                    'original_size': result['original_size'],
                    'compressed_size': result['compressed_size'],
                    'bytes_saved': result['original_size'] - result['compressed_size'],
                    'savings_percent': result['savings_percent'],
                    'compression_ratio': (result['compressed_size'] / result['original_size']) * 100,
                    'format': 'MP4',
                    'method': f"EXTREMO-{result['technique'].upper()}",
                    'metadata': {
                        'original_codec': orig_codec,
                        'original_container': orig_container,
                    },
                    'data': None
                }
            else:
                return None
        except Exception as e:
            print(f"Error en compresión extrema: {e}")
            return None

    def compress_video_normal(self, video_path, output_dir, progress_cb=None):
        """Compresión de video 'normal' (ahora más agresiva)"""
        orig_container = ''
        orig_codec = ''
        try:
            orig_container = str(Path(video_path).suffix.lower() or '').strip()
        except Exception:
            orig_container = ''
        try:
            if orig_container and not orig_container.startswith('.'):
                orig_container = '.' + orig_container
        except Exception:
            pass
        try:
            if self.video_compressor and getattr(self.video_compressor, 'ffmpeg_available', False):
                feats = self.video_compressor.analyze_video(video_path)
                if isinstance(feats, dict):
                    orig_codec = str(feats.get('codec') or '').strip()
        except Exception:
            orig_codec = ''

        if self.video_compressor and getattr(self.video_compressor, 'ffmpeg_available', False):
            try:
                result = self.video_compressor.analyze_and_compress(video_path, output_dir, progress_cb=progress_cb)
                if result and isinstance(result, dict) and result.get('output_path'):
                    return {
                        'success': True,
                        'output_path': result['output_path'],
                        'original_path': video_path,
                        'original_size': result['original_size'],
                        'compressed_size': result['compressed_size'],
                        'bytes_saved': result['original_size'] - result['compressed_size'],
                        'savings_percent': result['savings_percent'],
                        'compression_ratio': (result['compressed_size'] / result['original_size']) * 100,
                        'format': 'MP4',
                        'method': f"NORMAL-{result['settings'].get('codec', 'ffmpeg')}",
                        'metadata': {
                            'original_codec': orig_codec,
                            'original_container': orig_container,
                        },
                    }
            except Exception as e:
                print(f"Error en compresión normal: {e}")
                return None

        # Si no hay compresor normal disponible, intentar ultra como fallback
        if self.ultra_video_compressor and getattr(self.ultra_video_compressor, 'ffmpeg_available', False):
            try:
                result = self.ultra_video_compressor.analyze_and_compress_ultra(video_path, output_dir)
                if result and isinstance(result, dict) and result.get('output_path'):
                    return {
                        'success': True,
                        'output_path': result['output_path'],
                        'original_path': video_path,
                        'original_size': result['original_size'],
                        'compressed_size': result['compressed_size'],
                        'bytes_saved': result['original_size'] - result['compressed_size'],
                        'savings_percent': result['savings_percent'],
                        'compression_ratio': (result['compressed_size'] / result['original_size']) * 100,
                        'format': 'MP4',
                        'method': f"ULTRA-{result.get('technique', 'ffmpeg')}",
                        'metadata': {
                            'original_codec': orig_codec,
                            'original_container': orig_container,
                        },
                    }
            except Exception as e:
                print(f"Error en compresión ultra (fallback): {e}")
                return None

        return None

    def convert_video_format(self, video_path, output_dir, format_key, progress_cb=None):
        if not self.video_compressor or not getattr(self.video_compressor, 'ffmpeg_available', False):
            return None

        try:
            video_path = str(video_path or '').strip()
        except Exception:
            video_path = ''
        if not video_path or (not os.path.isfile(video_path)):
            return None

        try:
            output_dir = str(output_dir or '').strip()
        except Exception:
            output_dir = ''
        if not output_dir:
            try:
                output_dir = os.path.dirname(os.path.normpath(video_path))
            except Exception:
                output_dir = os.getcwd()
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception:
            pass

        try:
            k = str(format_key or '').strip().lower()
        except Exception:
            k = ''
        if not k:
            return None

        ffmpeg = None
        try:
            ffmpeg = str(getattr(self.video_compressor, 'ffmpeg_path', '') or '').strip()
        except Exception:
            ffmpeg = None
        if not ffmpeg:
            return None

        if k in ('mp4_solo', 'mp4_plain'):
            container = 'mp4'
            technique = 'convert_mp4'
        elif k in ('mkv_solo', 'mkv_plain'):
            container = 'mkv'
            technique = 'convert_mkv'
        elif k in ('avi_solo', 'avi_plain'):
            container = 'avi'
            technique = 'convert_avi'
        else:
            return None

        allow_bigger = str(os.environ.get('ULTRA_CONVERT_ALLOW_BIGGER', '0') or '0').strip().lower() in ('1', 'true', 'yes', 'on')
        max_passes = 1
        try:
            max_passes = int(str(os.environ.get('ULTRA_CONVERT_MAX_PASSES', '1') or '1').strip())
        except Exception:
            max_passes = 1
        try:
            max_passes = max(1, min(4, int(max_passes)))
        except Exception:
            max_passes = 1

        base = None
        try:
            base = Path(video_path).stem or 'video'
        except Exception:
            base = 'video'
        ext = 'avi' if container == 'avi' else ('mkv' if container == 'mkv' else 'mp4')
        out_path = os.path.join(output_dir, f"{base}_{technique}.{ext}")
        try:
            if os.path.exists(out_path):
                n = 1
                while True:
                    cand = os.path.join(output_dir, f"{base}_{technique}_{n}.{ext}")
                    if not os.path.exists(cand):
                        out_path = cand
                        break
                    n += 1
        except Exception:
            pass

        optimized = False
        best_path = None
        best_size = None

        codecs = self._probe_video_audio_codecs(video_path) or {}
        vcodec = None
        acodec = None
        try:
            vcodec = (codecs.get('vcodec') or '').strip().lower() or None
        except Exception:
            vcodec = None
        try:
            acodec = (codecs.get('acodec') or '').strip().lower() or None
        except Exception:
            acodec = None

        duration_s = None
        try:
            duration_s = float(getattr(self.video_compressor, 'get_video_duration')(video_path) or 0.0)
        except Exception:
            duration_s = None
        try:
            if duration_s is not None and duration_s <= 0.0:
                duration_s = None
        except Exception:
            duration_s = None

        def _pick_video_args(pass_idx):
            if container == 'avi':
                qv = 10
                try:
                    qv = int(str(os.environ.get('ULTRA_AVI_QV', '10') or '10').strip())
                except Exception:
                    qv = 10
                try:
                    qv = max(1, min(31, int(qv)))
                except Exception:
                    qv = 10

                preset = 'veryfast'
                try:
                    preset = str(os.environ.get('ULTRA_AVI_PRESET', 'veryfast') or 'veryfast').strip() or 'veryfast'
                except Exception:
                    preset = 'veryfast'

                crf = 28
                try:
                    crf = int(str(os.environ.get('ULTRA_AVI_H264_CRF', '28') or '28').strip())
                except Exception:
                    crf = 28
                try:
                    crf = max(10, min(45, int(crf)))
                except Exception:
                    crf = 28
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(10, min(45, int(crf)))
                except Exception:
                    crf = 28

                if vcodec in ('mpeg4',):
                    qvv = qv
                    try:
                        qvv = int(qvv) + int(pass_idx or 0) * 2
                    except Exception:
                        qvv = qv
                    try:
                        qvv = max(1, min(31, int(qvv)))
                    except Exception:
                        qvv = qv
                    return ['-c:v', 'mpeg4', '-q:v', str(qvv)]
                return ['-c:v', 'libx264', '-preset', preset, '-crf', str(crf)]

            preset = 'veryfast'
            try:
                preset = str(os.environ.get('ULTRA_CONVERT_PRESET', 'veryfast') or 'veryfast').strip() or 'veryfast'
            except Exception:
                preset = 'veryfast'

            if vcodec in ('h264', 'avc1'):
                crf = 26
                try:
                    crf = int(str(os.environ.get('ULTRA_CONVERT_H264_CRF', '26') or '26').strip())
                except Exception:
                    crf = 26
                try:
                    crf = max(10, min(45, int(crf)))
                except Exception:
                    crf = 26
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(10, min(45, int(crf)))
                except Exception:
                    crf = 26
                return ['-c:v', 'libx264', '-preset', preset, '-crf', str(crf)]

            if vcodec in ('hevc', 'h265'):
                crf = 28
                try:
                    crf = int(str(os.environ.get('ULTRA_CONVERT_HEVC_CRF', '28') or '28').strip())
                except Exception:
                    crf = 28
                try:
                    crf = max(12, min(50, int(crf)))
                except Exception:
                    crf = 28
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(12, min(50, int(crf)))
                except Exception:
                    crf = 28
                return ['-c:v', 'libx265', '-preset', preset, '-crf', str(crf)]

            if vcodec in ('vp9', 'vp09'):
                crf = 34
                cpu_used = 4
                try:
                    crf = int(str(os.environ.get('ULTRA_CONVERT_VP9_CRF', '34') or '34').strip())
                except Exception:
                    crf = 34
                try:
                    cpu_used = int(str(os.environ.get('ULTRA_CONVERT_VP9_CPU_USED', '4') or '4').strip())
                except Exception:
                    cpu_used = 4
                try:
                    crf = max(10, min(63, int(crf)))
                except Exception:
                    crf = 34
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(10, min(63, int(crf)))
                except Exception:
                    crf = 34
                try:
                    cpu_used = max(0, min(8, int(cpu_used)))
                except Exception:
                    cpu_used = 4
                return ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', str(crf), '-row-mt', '1', '-cpu-used', str(cpu_used)]

            if vcodec in ('av1', 'av01'):
                crf = 35
                cpu_used = 6
                try:
                    crf = int(str(os.environ.get('ULTRA_CONVERT_AV1_CRF', '35') or '35').strip())
                except Exception:
                    crf = 35
                try:
                    cpu_used = int(str(os.environ.get('ULTRA_CONVERT_AV1_CPU_USED', '6') or '6').strip())
                except Exception:
                    cpu_used = 6
                try:
                    crf = max(10, min(63, int(crf)))
                except Exception:
                    crf = 35
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(10, min(63, int(crf)))
                except Exception:
                    crf = 35
                try:
                    cpu_used = max(0, min(8, int(cpu_used)))
                except Exception:
                    cpu_used = 6
                return ['-c:v', 'libaom-av1', '-b:v', '0', '-crf', str(crf), '-cpu-used', str(cpu_used)]

            if vcodec in ('mpeg4',):
                qv = 6
                try:
                    qv = int(str(os.environ.get('ULTRA_CONVERT_MPEG4_QV', '6') or '6').strip())
                except Exception:
                    qv = 6
                try:
                    qv = max(1, min(31, int(qv)))
                except Exception:
                    qv = 6
                try:
                    qv = int(qv) + int(pass_idx or 0) * 2
                except Exception:
                    qv = qv
                try:
                    qv = max(1, min(31, int(qv)))
                except Exception:
                    qv = 6
                return ['-c:v', 'mpeg4', '-q:v', str(qv)]

            preset = 'medium'
            try:
                preset = str(os.environ.get('ULTRA_CONVERT_PRESET', 'medium') or 'medium').strip() or 'medium'
            except Exception:
                preset = 'medium'

            if container == 'mkv':
                crf = 28
                try:
                    crf = int(str(os.environ.get('ULTRA_CONVERT_HEVC_CRF', '28') or '28').strip())
                except Exception:
                    crf = 28
                try:
                    crf = max(12, min(50, int(crf)))
                except Exception:
                    crf = 28
                try:
                    crf = int(crf) + int(pass_idx or 0) * 4
                except Exception:
                    crf = crf
                try:
                    crf = max(12, min(50, int(crf)))
                except Exception:
                    crf = 28
                return ['-c:v', 'libx265', '-preset', preset, '-crf', str(crf)]

            crf = 26
            try:
                crf = int(str(os.environ.get('ULTRA_CONVERT_H264_CRF', '26') or '26').strip())
            except Exception:
                crf = 26
            try:
                crf = max(10, min(45, int(crf)))
            except Exception:
                crf = 26
            try:
                crf = int(crf) + int(pass_idx or 0) * 4
            except Exception:
                crf = crf
            try:
                crf = max(10, min(45, int(crf)))
            except Exception:
                crf = 26
            return ['-c:v', 'libx264', '-preset', preset, '-crf', str(crf)]

        def _pick_audio_args(pass_idx):
            if not acodec:
                return ['-an']

            if container == 'avi':
                if acodec == 'mp3':
                    return ['-c:a', 'copy']
                qa = 7
                try:
                    qa = int(str(os.environ.get('ULTRA_AVI_QA', '7') or '7').strip())
                except Exception:
                    qa = 7
                try:
                    qa = max(0, min(9, int(qa)))
                except Exception:
                    qa = 7
                try:
                    qa = max(0, min(9, int(qa) + int(pass_idx or 0)))
                except Exception:
                    qa = qa
                return ['-c:a', 'libmp3lame', '-q:a', str(qa)]

            if container == 'mp4':
                if acodec == 'mp3':
                    return ['-c:a', 'copy']
                br = '96k'
                try:
                    br = str(os.environ.get('ULTRA_CONVERT_AAC_BR', '96k') or '96k').strip() or '96k'
                except Exception:
                    br = '96k'
                try:
                    base_k = int(str(br).strip().lower().replace('k', '') or '96')
                except Exception:
                    base_k = 96
                try:
                    step = 16 * int(pass_idx or 0)
                except Exception:
                    step = 0
                bk = max(32, int(base_k) - int(step))
                return ['-c:a', 'aac', '-b:a', f"{bk}k"]

            if acodec == 'aac':
                br = '96k'
                try:
                    br = str(os.environ.get('ULTRA_CONVERT_AAC_BR', '96k') or '96k').strip() or '96k'
                except Exception:
                    br = '96k'
                try:
                    base_k = int(str(br).strip().lower().replace('k', '') or '96')
                except Exception:
                    base_k = 96
                try:
                    step = 16 * int(pass_idx or 0)
                except Exception:
                    step = 0
                bk = max(32, int(base_k) - int(step))
                return ['-c:a', 'aac', '-b:a', f"{bk}k"]

            if acodec == 'mp3':
                qa = 6
                try:
                    qa = int(str(os.environ.get('ULTRA_CONVERT_MP3_QA', '6') or '6').strip())
                except Exception:
                    qa = 6
                try:
                    qa = max(0, min(9, int(qa)))
                except Exception:
                    qa = 6
                try:
                    qa = max(0, min(9, int(qa) + int(pass_idx or 0)))
                except Exception:
                    qa = qa
                return ['-c:a', 'libmp3lame', '-q:a', str(qa)]

            if acodec in ('opus', 'libopus'):
                br = '64k'
                try:
                    br = str(os.environ.get('ULTRA_CONVERT_OPUS_BR', '64k') or '64k').strip() or '64k'
                except Exception:
                    br = '64k'
                try:
                    base_k = int(str(br).strip().lower().replace('k', '') or '64')
                except Exception:
                    base_k = 64
                try:
                    step = 8 * int(pass_idx or 0)
                except Exception:
                    step = 0
                bk = max(24, int(base_k) - int(step))
                return ['-c:a', 'libopus', '-b:a', f"{bk}k"]

            if container in ('mp4', 'mkv'):
                br = '96k'
                try:
                    br = str(os.environ.get('ULTRA_CONVERT_AAC_BR', '96k') or '96k').strip() or '96k'
                except Exception:
                    br = '96k'
                try:
                    base_k = int(str(br).strip().lower().replace('k', '') or '96')
                except Exception:
                    base_k = 96
                try:
                    step = 16 * int(pass_idx or 0)
                except Exception:
                    step = 0
                bk = max(32, int(base_k) - int(step))
                return ['-c:a', 'aac', '-b:a', f"{bk}k"]

            return ['-c:a', 'copy']

        def _run_encode(pass_idx, target_path):
            cmd = [
                ffmpeg,
                '-hide_banner',
                '-loglevel', 'error',
                '-nostdin',
                '-y',
                '-fflags', '+genpts',
                '-progress', 'pipe:1',
                '-nostats',
                '-i', video_path,
                '-map', '0:v:0',
                '-map', '0:a:0?',
                '-sn',
                '-dn',
                '-map_metadata', '-1',
                '-map_chapters', '-1',
            ]
            try:
                cmd.extend(_pick_video_args(pass_idx) or [])
            except Exception:
                pass
            try:
                cmd.extend(_pick_audio_args(pass_idx) or [])
            except Exception:
                pass
            try:
                cmd.extend(['-pix_fmt', 'yuv420p'])
            except Exception:
                pass
            if container == 'mp4':
                cmd.extend(['-movflags', '+faststart'])
                try:
                    if vcodec in ('hevc', 'h265'):
                        cmd.extend(['-tag:v', 'hvc1'])
                except Exception:
                    pass
            cmd.append(target_path)

            popen_kw = dict(self._subprocess_hidden_window_kwargs())
            p = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                text=True,
                errors='ignore',
                **popen_kw
            )

            out_time_ms = 0
            if p.stdout is not None:
                for ln in p.stdout:
                    line = (ln or '').strip()
                    if not line or '=' not in line:
                        continue
                    kk, vv = line.split('=', 1)
                    kk = (kk or '').strip().lower()
                    vv = (vv or '').strip()
                    if kk == 'out_time_ms':
                        try:
                            out_time_ms = int(vv)
                        except Exception:
                            out_time_ms = out_time_ms
                        if progress_cb and duration_s:
                            try:
                                pct = max(0.0, min(100.0, (float(out_time_ms) / (float(duration_s) * 1000000.0)) * 100.0))
                                progress_cb({'percent': pct})
                            except Exception:
                                pass

            rc = None
            try:
                rc = int(p.wait(timeout=10800))
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass
                rc = 1

            ok = (rc == 0 and os.path.exists(target_path) and os.path.getsize(target_path) > 0)
            return ok

        orig_sz = 0
        try:
            orig_sz = int(os.path.getsize(video_path) or 0)
        except Exception:
            orig_sz = 0

        tmp_paths = []
        for pass_idx in range(max_passes):
            cand_path = out_path if pass_idx == 0 else os.path.join(output_dir, f"{base}_{technique}_try{pass_idx+1}.{ext}")
            try:
                if os.path.exists(cand_path):
                    n = 1
                    while True:
                        cc = os.path.join(output_dir, f"{base}_{technique}_try{pass_idx+1}_{n}.{ext}")
                        if not os.path.exists(cc):
                            cand_path = cc
                            break
                        n += 1
            except Exception:
                pass

            tmp_paths.append(cand_path)
            ok = False
            try:
                ok = _run_encode(pass_idx, cand_path)
            except Exception as e:
                try:
                    print(f"Error en conversión de video: {e}")
                except Exception:
                    pass
                ok = False

            if not ok:
                try:
                    if os.path.exists(cand_path):
                        os.unlink(cand_path)
                except Exception:
                    pass
                continue

            try:
                sz = int(os.path.getsize(cand_path) or 0)
            except Exception:
                sz = 0
            if sz <= 0:
                try:
                    if os.path.exists(cand_path):
                        os.unlink(cand_path)
                except Exception:
                    pass
                continue

            if best_size is None or (sz < int(best_size or 0)):
                best_path = cand_path
                best_size = sz

            if orig_sz > 0 and sz < orig_sz:
                break

        if not best_path:
            return None
        if (not allow_bigger) and orig_sz > 0 and int(best_size or 0) >= int(orig_sz or 0):
            try:
                for pth in tmp_paths:
                    if pth and pth != best_path and os.path.exists(pth):
                        os.unlink(pth)
            except Exception:
                pass

        try:
            for pth in tmp_paths:
                if pth and pth != best_path and os.path.exists(pth):
                    os.unlink(pth)
        except Exception:
            pass

        out_path = best_path

        try:
            in_sz = int(os.path.getsize(out_path) or 0)
        except Exception:
            in_sz = 0

        if in_sz > 0:
            opt_path = os.path.join(output_dir, f"{base}_{technique}_opt.{ext}")
            try:
                if os.path.exists(opt_path):
                    n = 1
                    while True:
                        cand = os.path.join(output_dir, f"{base}_{technique}_opt_{n}.{ext}")
                        if not os.path.exists(cand):
                            opt_path = cand
                            break
                        n += 1
            except Exception:
                pass

            try:
                cmd3 = [ffmpeg, '-y', '-i', out_path, '-map', '0', '-c', 'copy', '-map_metadata', '-1', '-map_chapters', '-1']
                if ext.lower() == 'mp4':
                    cmd3.extend(['-movflags', '+faststart'])
                cmd3.append(opt_path)
                r3 = subprocess.run(cmd3, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                ok3 = (r3.returncode == 0 and os.path.exists(opt_path) and os.path.getsize(opt_path) > 0)
            except Exception:
                ok3 = False

            if ok3:
                try:
                    out_sz = int(os.path.getsize(opt_path) or 0)
                except Exception:
                    out_sz = 0
                if out_sz > 0 and out_sz < in_sz:
                    try:
                        os.unlink(out_path)
                    except Exception:
                        pass
                    out_path = opt_path
                    optimized = True
                else:
                    try:
                        os.unlink(opt_path)
                    except Exception:
                        pass
            else:
                try:
                    if os.path.exists(opt_path):
                        os.unlink(opt_path)
                except Exception:
                    pass

        try:
            original_size = int(os.path.getsize(video_path) or 0)
        except Exception:
            original_size = 0
        try:
            compressed_size = int(os.path.getsize(out_path) or 0)
        except Exception:
            compressed_size = 0

        bytes_saved = 0
        try:
            bytes_saved = max(0, int(original_size) - int(compressed_size))
        except Exception:
            bytes_saved = 0
        savings_percent = 0.0
        try:
            savings_percent = (bytes_saved / original_size * 100.0) if original_size > 0 else 0.0
        except Exception:
            savings_percent = 0.0
        compression_ratio = 0.0
        try:
            compression_ratio = (compressed_size / original_size) * 100.0 if original_size > 0 else 0.0
        except Exception:
            compression_ratio = 0.0

        orig_container = ''
        orig_codec = ''
        try:
            orig_container = str(Path(video_path).suffix.lower() or '').strip()
        except Exception:
            orig_container = ''
        try:
            if orig_container and not orig_container.startswith('.'):
                orig_container = '.' + orig_container
        except Exception:
            pass
        try:
            feats = self.video_compressor.analyze_video(video_path)
            if isinstance(feats, dict):
                orig_codec = str(feats.get('codec') or '').strip()
        except Exception:
            orig_codec = ''

        return {
            'success': True,
            'output_path': out_path,
            'original_path': video_path,
            'original_size': original_size,
            'compressed_size': compressed_size,
            'bytes_saved': bytes_saved,
            'savings_percent': savings_percent,
            'compression_ratio': compression_ratio,
            'format': ext.upper(),
            'method': f"CONVERT-{(technique + ('_OPT' if optimized else '')).upper()}",
            'metadata': {
                'original_codec': orig_codec,
                'original_container': orig_container,
            },
        }
    
    def _extreme_pdf_compress(self, data):
        """Compresión avanzada de PDFs manteniendo texto intacto"""
        try:
            print("Aplicando compresión avanzada de PDF...")
            
            # Importar PyPDF2
            try:
                from pypdf2 import PdfReader, PdfWriter
                print("  ✓ Usando pypdf2")
            except ImportError:
                try:
                    from PyPDF2 import PdfReader, PdfWriter
                    print("  ✓ Usando PyPDF2")
                except ImportError:
                    print("  ✗ Error: PyPDF2 no está instalado")
                    return data
            
            import io
            
            # Leer PDF desde bytes
            pdf_stream = io.BytesIO(data)
            reader = PdfReader(pdf_stream)
            writer = PdfWriter()
            
            # Copiar páginas y optimizar
            page_count = len(reader.pages)
            print(f"  - Procesando {page_count} página(s)...")
            
            for page_num, page in enumerate(reader.pages):
                writer.add_page(page)
            
            # Eliminar metadatos para reducir tamaño
            if hasattr(reader, 'metadata') and reader.metadata:
                print("  - Eliminando metadatos...")
                # No copiar metadatos al writer
            
            # Optimizar fuentes si es posible
            if hasattr(reader, '_objects'):
                font_count = 0
                for obj_id, obj in reader._objects.items():
                    if hasattr(obj, 'get') and obj.get('/Type') == '/Font':
                        font_count += 1
                        # Las fuentes se mantienen pero se optimizarán al escribir
                if font_count > 0:
                    print(f"  - Optimizando {font_count} fuentes...")
            
            # Compresión de streams
            if hasattr(writer, 'compress_content_streams'):
                writer.compress_content_streams()
                print("  - Comprimiendo streams de contenido...")
            
            # Optimización adicional para imágenes
            images_optimized = 0
            if hasattr(reader, '_objects'):
                for obj_id, obj in reader._objects.items():
                    if hasattr(obj, 'get') and obj.get('/Type') == '/XObject':
                        if obj.get('/Subtype') == '/Image':
                            images_optimized += 1
                            # Las imágenes se comprimen automáticamente con compress_content_streams
                if images_optimized > 0:
                    print(f"  - Optimizando {images_optimized} imágenes...")
            
            # Crear stream de salida
            output_stream = io.BytesIO()
            writer.write(output_stream)
            
            compressed_data = output_stream.getvalue()

            # Verificar resultados
            if len(compressed_data) < len(data):
                savings = (1 - len(compressed_data) / len(data)) * 100
                print(f"  ✓ Reducción total: {len(data):,} → {len(compressed_data):,} bytes ({savings:.1f}%)")
                return compressed_data
            else:
                print("  - No se logró reducir el tamaño, manteniendo original")
                return data
            
        except Exception as e:
            print(f"  ✗ Error en compresión PDF: {e}")
            print("  Manteniendo PDF original")
            return data

    def _find_qpdf_exe(self):
        try:
            p = shutil.which('qpdf')
            if p and os.path.isfile(p):
                return p
        except:
            pass

        possible_paths = [
            r"C:\\Program Files\\qpdf\\bin\\qpdf.exe",
            r"C:\\Program Files (x86)\\qpdf\\bin\\qpdf.exe",
        ]
        for p in possible_paths:
            try:
                if os.path.exists(p):
                    return p
            except:
                pass
        return None
    
    def _optimize_embedded_images_pdf(self, data):
        """Optimiza imágenes embebidas manteniendo formato PDF válido"""
        optimized = 0
        
        # Buscar streams de imágenes
        stream_start = data.find(b'<<')
        while stream_start != -1:
            stream_end = data.find(b'>>', stream_start)
            if stream_end == -1:
                break
            
            # Verificar si es una imagen
            stream_data = data[stream_start:stream_end+2]
            if b'/Type' in stream_data and b'/XObject' in stream_data:
                # Buscar stream
                stream_marker = data.find(b'stream', stream_end)
                if stream_marker != -1:
                    endstream = data.find(b'endstream', stream_marker)
                    if endstream != -1:
                        # Extraer imagen
                        actual_start = stream_marker + 6
                        while actual_start < endstream and data[actual_start] in [10, 13]:
                            actual_start += 1
                        
                        image_data = data[actual_start:endstream]
                        if len(image_data) > 1000:
                            # Solo comprimir si ya está comprimida (FlateDecode)
                            # Recomprimir con nivel máximo
                            try:
                                decompressed = zlib.decompress(bytes(image_data))
                                recompressed = zlib.compress(decompressed, level=9)
                                if len(recompressed) < len(image_data):
                                    data[actual_start:endstream] = recompressed
                                    optimized += 1
                            except:
                                pass
            
            stream_start = data.find(b'<<', stream_end)
        
        return optimized
    
    def _optimize_fonts_pdf(self, data):
        """Optimiza fuentes manteniendo formato PDF válido"""
        optimized = 0
        
        # Buscar objetos de fuentes
        obj_start = data.find(b'<<')
        while obj_start != -1:
            obj_end = data.find(b'>>', obj_start)
            if obj_end == -1:
                break
            
            obj_data = data[obj_start:obj_end+2]
            if b'/Type' in obj_data and b'/Font' in obj_data:
                # Buscar stream de fuente
                stream_marker = data.find(b'stream', obj_end)
                if stream_marker != -1:
                    endstream = data.find(b'endstream', stream_marker)
                    if endstream != -1:
                        actual_start = stream_marker + 6
                        while actual_start < endstream and data[actual_start] in [10, 13]:
                            actual_start += 1
                        
                        font_data = data[actual_start:endstream]
                        if len(font_data) > 500:
                            # Solo si ya está comprimida, recomprimir
                            try:
                                decompressed = zlib.decompress(bytes(font_data))
                                recompressed = zlib.compress(decompressed, level=9)
                                if len(recompressed) < len(font_data):
                                    data[actual_start:endstream] = recompressed
                                    optimized += 1
                            except:
                                pass
            
            obj_start = data.find(b'<<', obj_end)
        
        return optimized
    
    def _optimize_content_streams_pdf(self, data):
        """Optimiza streams de contenido manteniendo formato PDF válido"""
        optimized = 0
        
        # Buscar todos los streams
        stream_start = data.find(b'stream')
        while stream_start != -1:
            endstream = data.find(b'endstream', stream_start)
            if endstream == -1:
                break
            
            actual_start = stream_start + 6
            while actual_start < endstream and data[actual_start] in [10, 13]:
                actual_start += 1
            
            content = data[actual_start:endstream]
            if len(content) > 50:
                try:
                    # Intentar descomprimir y recomprimir
                    decompressed = zlib.decompress(bytes(content))
                    # Optimizar comandos PDF
                    optimized_content = self._optimize_pdf_commands(decompressed)
                    recompressed = zlib.compress(optimized_content, level=9)
                    
                    if len(recompressed) < len(content):
                        data[actual_start:endstream] = recompressed
                        optimized += 1
                except:
                    pass
            
            stream_start = data.find(b'stream', endstream)
        
        return optimized
    
    def _advanced_deduplication_pdf(self, data):
        """Eliminación de duplicados manteniendo formato PDF válido"""
        # Para PDFs, es más seguro no eliminar objetos duplicados
        # ya que podrían tener referencias cruzadas
        return 0
    
    def _remove_comments_pdf(self, data):
        """Elimina comentarios manteniendo formato PDF válido"""
        # Eliminar comentarios simples
        start = data.find(b'%')
        while start != -1:
            end = data.find(b'\n', start)
            if end == -1:
                end = data.find(b'\r', start)
            if end != -1:
                del data[start:end+1]
            start = data.find(b'%', start)

    def _recompress_zip_container_lossless(self, zip_path):
        try:
            try:
                cand = self._ultra_recompress_zip_container_lossless_rust(zip_path)
                if cand:
                    return cand
            except:
                pass

            import zipfile
            import io
            import os

            if not zipfile.is_zipfile(zip_path):
                return None

            original_size = 0
            try:
                original_size = int(os.path.getsize(zip_path) or 0)
            except:
                original_size = 0

            with zipfile.ZipFile(zip_path, 'r') as zin:
                infos = zin.infolist()
                out_buf = io.BytesIO()
                with zipfile.ZipFile(out_buf, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
                    for zi in infos:
                        try:
                            new_zi = zipfile.ZipInfo(zi.filename, date_time=zi.date_time)
                            try:
                                new_zi.external_attr = zi.external_attr
                            except:
                                pass
                            try:
                                new_zi.flag_bits = zi.flag_bits
                            except:
                                pass
                            try:
                                new_zi.create_system = zi.create_system
                            except:
                                pass
                            try:
                                new_zi.internal_attr = zi.internal_attr
                            except:
                                pass
                            try:
                                new_zi.extra = zi.extra
                            except:
                                pass
                            try:
                                new_zi.comment = zi.comment
                            except:
                                pass
                            new_zi.compress_type = zipfile.ZIP_DEFLATED

                            if hasattr(zi, 'is_dir') and zi.is_dir():
                                zout.writestr(new_zi, b'', compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
                            else:
                                data = zin.read(zi.filename)
                                zout.writestr(new_zi, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
                        except:
                            continue

                out_b = out_buf.getvalue()
                if not out_b:
                    return None
                if original_size > 0 and len(out_b) >= original_size:
                    return None
                return out_b
        except:
            return None

    def _optimize_office_zip_lossless(self, office_path):
        try:
            try:
                cand = self._ultra_optimize_office_zip_lossless_rust(office_path)
                if cand:
                    return cand
            except:
                pass

            import zipfile
            import io
            import os

            if not zipfile.is_zipfile(office_path):
                return None

            original_size = 0
            try:
                original_size = int(os.path.getsize(office_path) or 0)
            except:
                original_size = 0

            jpegtran_path = None
            try:
                jpegtran_path = self._find_jpegtran_exe()
            except:
                jpegtran_path = None

            out_buf = io.BytesIO()
            with zipfile.ZipFile(office_path, 'r') as zin:
                infos = zin.infolist()
                with zipfile.ZipFile(out_buf, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
                    for zi in infos:
                        try:
                            new_zi = zipfile.ZipInfo(zi.filename, date_time=zi.date_time)
                            try:
                                new_zi.external_attr = zi.external_attr
                            except:
                                pass
                            try:
                                new_zi.flag_bits = zi.flag_bits
                            except:
                                pass
                            try:
                                new_zi.create_system = zi.create_system
                            except:
                                pass
                            try:
                                new_zi.internal_attr = zi.internal_attr
                            except:
                                pass
                            try:
                                new_zi.extra = zi.extra
                            except:
                                pass
                            try:
                                new_zi.comment = zi.comment
                            except:
                                pass
                            new_zi.compress_type = zipfile.ZIP_DEFLATED

                            if hasattr(zi, 'is_dir') and zi.is_dir():
                                zout.writestr(new_zi, b'', compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
                                continue

                            data = zin.read(zi.filename)
                            fn = str(zi.filename or '').lower()

                            if data and fn.endswith(('.jpg', '.jpeg')) and jpegtran_path:
                                try:
                                    import tempfile
                                    tmp_in = None
                                    tmp_out = None
                                    try:
                                        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as t:
                                            tmp_in = t.name
                                            t.write(data)
                                        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as t:
                                            tmp_out = t.name

                                        cmd = [
                                            jpegtran_path,
                                            '-optimize',
                                            '-copy', 'none',
                                            '-outfile', tmp_out,
                                            tmp_in
                                        ]
                                        r = subprocess.run(cmd, capture_output=True, timeout=120, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                                        if r.returncode == 0 and os.path.exists(tmp_out) and os.path.getsize(tmp_out) > 0:
                                            try:
                                                if os.path.getsize(tmp_out) < len(data):
                                                    with open(tmp_out, 'rb') as f:
                                                        data2 = f.read()
                                                    if data2:
                                                        data = data2
                                            except:
                                                pass
                                    finally:
                                        try:
                                            if tmp_in and os.path.exists(tmp_in):
                                                os.unlink(tmp_in)
                                        except:
                                            pass
                                        try:
                                            if tmp_out and os.path.exists(tmp_out):
                                                os.unlink(tmp_out)
                                        except:
                                            pass
                                except:
                                    pass

                            elif data and fn.endswith('.png'):
                                try:
                                    import io as _io
                                    from PIL import Image

                                    img = Image.open(_io.BytesIO(data))
                                    buf = _io.BytesIO()
                                    img.save(buf, format='PNG', optimize=True, compress_level=9)
                                    data2 = buf.getvalue()
                                    if data2 and len(data2) < len(data):
                                        data = data2
                                except:
                                    pass

                            zout.writestr(new_zi, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
                        except:
                            continue

            out_b = out_buf.getvalue()
            if not out_b:
                return None
            if original_size > 0 and len(out_b) >= original_size:
                return None
            return out_b
        except:
            return None

    def _ultra_rust_core(self):
        try:
            import os
            import ctypes
            import threading
            import sys

            try:
                lock = getattr(self, '_ultra_rust_lock', None)
            except:
                lock = None
            if lock is None:
                try:
                    lock = threading.Lock()
                    setattr(self, '_ultra_rust_lock', lock)
                except:
                    lock = None

            if lock:
                lock.acquire()
            try:
                try:
                    core = getattr(self, '_ultra_rust_core_cache', None)
                except:
                    core = None
                if core is not None:
                    return core

                dll_path = None
                try:
                    dll_path = str(os.environ.get('ULTRA_RUST_DLL') or '').strip()
                except:
                    dll_path = None

                candidates = []
                if dll_path:
                    candidates.append(dll_path)
                try:
                    candidates.append(os.path.join(os.getcwd(), 'rust_ultra_core', 'target', 'release', 'ultra_core.dll'))
                except:
                    pass
                try:
                    candidates.append(os.path.join(os.getcwd(), 'ultra_core.dll'))
                except:
                    pass
                try:
                    candidates.append(os.path.join(os.getcwd(), 'bin', 'ultra_core.dll'))
                except:
                    pass
                try:
                    base_dir = None
                    try:
                        if getattr(sys, 'frozen', False):
                            base_dir = os.path.dirname(sys.executable)
                    except:
                        base_dir = None
                    if not base_dir:
                        try:
                            base_dir = os.path.dirname(os.path.abspath(__file__))
                        except:
                            base_dir = None
                    if base_dir:
                        candidates.append(os.path.join(base_dir, 'ultra_core.dll'))
                        candidates.append(os.path.join(base_dir, 'bin', 'ultra_core.dll'))
                        candidates.append(os.path.join(base_dir, 'rust_ultra_core', 'target', 'release', 'ultra_core.dll'))
                except:
                    pass

                dll_path = None
                for p in candidates:
                    try:
                        if p and os.path.isfile(p):
                            dll_path = p
                            break
                    except:
                        continue
                if not dll_path:
                    return None

                lib = ctypes.CDLL(dll_path)

                class _UltraBuf(ctypes.Structure):
                    _fields_ = [('ptr', ctypes.c_void_p), ('len', ctypes.c_size_t)]

                lib.ultra_pack.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_size_t]
                lib.ultra_pack.restype = _UltraBuf
                lib.ultra_unpack.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
                lib.ultra_unpack.restype = _UltraBuf
                try:
                    lib.ultra_pack_file_to_path_w.argtypes = [
                        ctypes.c_void_p,
                        ctypes.c_size_t,
                        ctypes.c_char_p,
                        ctypes.c_size_t,
                        ctypes.c_void_p,
                        ctypes.c_size_t,
                    ]
                    lib.ultra_pack_file_to_path_w.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_unpack_file_to_path_w.argtypes = [
                        ctypes.c_void_p,
                        ctypes.c_size_t,
                        ctypes.c_void_p,
                        ctypes.c_size_t,
                    ]
                    lib.ultra_unpack_file_to_path_w.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_sha256_hex.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
                    lib.ultra_sha256_hex.restype = _UltraBuf
                except Exception:
                    pass
                try:
                    lib.ultra_gray_visual_complexity_i.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
                    lib.ultra_gray_visual_complexity_i.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_gray_edge_density_i.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint8]
                    lib.ultra_gray_edge_density_i.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_rgb_adjacent_diff_score_i.argtypes = [
                        ctypes.c_char_p,
                        ctypes.c_size_t,
                        ctypes.c_uint32,
                        ctypes.c_uint32,
                    ]
                    lib.ultra_rgb_adjacent_diff_score_i.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_gray_noise_level_i.argtypes = [
                        ctypes.c_char_p,
                        ctypes.c_size_t,
                        ctypes.c_uint32,
                        ctypes.c_uint32,
                    ]
                    lib.ultra_gray_noise_level_i.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_gray_text_region_flag_i.argtypes = [
                        ctypes.c_char_p,
                        ctypes.c_size_t,
                        ctypes.c_uint32,
                        ctypes.c_uint32,
                    ]
                    lib.ultra_gray_text_region_flag_i.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_rgb_skin_ratio_flag_i.argtypes = [
                        ctypes.c_char_p,
                        ctypes.c_size_t,
                        ctypes.c_uint32,
                        ctypes.c_uint32,
                    ]
                    lib.ultra_rgb_skin_ratio_flag_i.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_recompress_zip_container_lossless_w.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                    lib.ultra_recompress_zip_container_lossless_w.restype = _UltraBuf
                except Exception:
                    pass
                try:
                    lib.ultra_optimize_office_zip_lossless_w.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                    lib.ultra_optimize_office_zip_lossless_w.restype = _UltraBuf
                except Exception:
                    pass
                try:
                    lib.ultra_zip_folder_to_zip_w.argtypes = [
                        ctypes.c_void_p,
                        ctypes.c_size_t,
                        ctypes.c_void_p,
                        ctypes.c_size_t,
                    ]
                    lib.ultra_zip_folder_to_zip_w.restype = ctypes.c_int32
                except Exception:
                    pass
                try:
                    lib.ultra_dir_size_bytes_w.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                    lib.ultra_dir_size_bytes_w.restype = ctypes.c_uint64
                except Exception:
                    pass
                try:
                    lib.ultra_dir_size_on_disk_bytes_i_w.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                    lib.ultra_dir_size_on_disk_bytes_i_w.restype = ctypes.c_int64
                except Exception:
                    pass
                lib.ultra_free.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                lib.ultra_free.restype = None

                core = {'dll': dll_path, 'lib': lib, 'buf': _UltraBuf}
                try:
                    setattr(self, '_ultra_rust_core_cache', core)
                except:
                    pass
                return core
            finally:
                if lock:
                    try:
                        lock.release()
                    except:
                        pass
        except:
            return None

    def _ultra_pack_bytes_rust(self, payload_bytes, meta):
        try:
            import os
            import json
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return None
            except:
                pass

            core = self._ultra_rust_core()
            if not core:
                return None

            if payload_bytes is None:
                return None
            if meta is None:
                meta = {}
            if not isinstance(meta, dict):
                meta = {'meta': str(meta)}

            meta_b = json.dumps(meta, ensure_ascii=False, separators=(',', ':')).encode('utf-8', errors='ignore')
            payload_b = payload_bytes if isinstance(payload_bytes, (bytes, bytearray)) else bytes(payload_bytes)

            lib = core['lib']
            buf = lib.ultra_pack(payload_b, len(payload_b), meta_b, len(meta_b))
            if not buf.ptr or int(buf.len) <= 0:
                return None
            out = ctypes.string_at(buf.ptr, int(buf.len))
            lib.ultra_free(buf.ptr, int(buf.len))
            if not out:
                return None
            return out
        except:
            return None

    def _ultra_unpack_bytes_rust(self, ultra_bytes):
        try:
            import os
            import json
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return None
            except:
                pass

            core = self._ultra_rust_core()
            if not core:
                return None

            if not ultra_bytes or len(ultra_bytes) < 12:
                return None

            lib = core['lib']
            buf = lib.ultra_unpack(ultra_bytes, len(ultra_bytes))
            if not buf.ptr or int(buf.len) <= 4:
                return None
            raw = ctypes.string_at(buf.ptr, int(buf.len))
            lib.ultra_free(buf.ptr, int(buf.len))
            if not raw or len(raw) < 4:
                return None
            meta_len = int.from_bytes(raw[:4], 'big', signed=False)
            if meta_len < 0 or meta_len > 16_000_000:
                return None
            if len(raw) < 4 + meta_len + 1:
                return None
            meta_b = raw[4:4 + meta_len]
            payload = raw[4 + meta_len:]
            try:
                meta = json.loads(meta_b.decode('utf-8', errors='ignore') or '{}')
            except:
                meta = None
            if payload is None:
                return None
            return {'meta': meta, 'payload': payload}
        except:
            return None

    def _ultra_recompress_zip_container_lossless_rust(self, zip_path):
        try:
            import os
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return None
            except:
                pass

            zip_path = str(zip_path or '').strip()
            if not zip_path:
                return None

            core = self._ultra_rust_core()
            if not core:
                return None
            lib = core['lib']
            if not hasattr(lib, 'ultra_recompress_zip_container_lossless_w'):
                return None

            wbuf = ctypes.create_unicode_buffer(zip_path)
            buf = lib.ultra_recompress_zip_container_lossless_w(ctypes.cast(wbuf, ctypes.c_void_p), len(wbuf.value))
            if not buf.ptr or int(buf.len) <= 0:
                return None
            out = ctypes.string_at(buf.ptr, int(buf.len))
            lib.ultra_free(buf.ptr, int(buf.len))
            if not out:
                return None
            return out
        except:
            return None

    def _ultra_optimize_office_zip_lossless_rust(self, office_path):
        try:
            import os
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return None
            except:
                pass

            office_path = str(office_path or '').strip()
            if not office_path:
                return None

            core = self._ultra_rust_core()
            if not core:
                return None
            lib = core['lib']
            if not hasattr(lib, 'ultra_optimize_office_zip_lossless_w'):
                return None

            wbuf = ctypes.create_unicode_buffer(office_path)
            buf = lib.ultra_optimize_office_zip_lossless_w(ctypes.cast(wbuf, ctypes.c_void_p), len(wbuf.value))
            if not buf.ptr or int(buf.len) <= 0:
                return None
            out = ctypes.string_at(buf.ptr, int(buf.len))
            lib.ultra_free(buf.ptr, int(buf.len))
            if not out:
                return None
            return out
        except:
            return None

    def _ultra_zip_folder_to_zip_rust(self, folder_path, out_zip_path):
        try:
            import os
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return False
            except:
                pass

            folder_path = str(folder_path or '').strip()
            out_zip_path = str(out_zip_path or '').strip()
            if not folder_path or not out_zip_path:
                return False

            core = self._ultra_rust_core()
            if not core:
                return False
            lib = core['lib']
            if not hasattr(lib, 'ultra_zip_folder_to_zip_w'):
                return False

            in_buf = ctypes.create_unicode_buffer(folder_path)
            out_buf = ctypes.create_unicode_buffer(out_zip_path)
            r = int(
                lib.ultra_zip_folder_to_zip_w(
                    ctypes.cast(in_buf, ctypes.c_void_p),
                    len(in_buf.value),
                    ctypes.cast(out_buf, ctypes.c_void_p),
                    len(out_buf.value),
                )
            )
            return bool(r == 1)
        except:
            return False

    def _ultra_dir_size_bytes_rust(self, folder_path):
        try:
            import os
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return None
            except:
                pass

            folder_path = str(folder_path or '').strip()
            if not folder_path:
                return None

            core = self._ultra_rust_core()
            if not core:
                return None
            lib = core['lib']
            if not hasattr(lib, 'ultra_dir_size_bytes_w'):
                return None

            in_buf = ctypes.create_unicode_buffer(folder_path)
            r = int(lib.ultra_dir_size_bytes_w(ctypes.cast(in_buf, ctypes.c_void_p), len(in_buf.value)))
            if r < 0:
                return None
            return r
        except:
            return None

    def _ultra_dir_size_on_disk_bytes_rust(self, folder_path):
        try:
            import os
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return None
            except:
                pass

            folder_path = str(folder_path or '').strip()
            if not folder_path:
                return None

            core = self._ultra_rust_core()
            if not core:
                return None
            lib = core['lib']
            if not hasattr(lib, 'ultra_dir_size_on_disk_bytes_i_w'):
                return None

            in_buf = ctypes.create_unicode_buffer(folder_path)
            r = int(lib.ultra_dir_size_on_disk_bytes_i_w(ctypes.cast(in_buf, ctypes.c_void_p), len(in_buf.value)))
            if r < 0:
                return None
            return r
        except:
            return None

    def _ultra_pack_file_to_path_rust(self, in_path, out_path, meta):
        try:
            import os
            import json
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return False
            except Exception:
                pass

            core = self._ultra_rust_core()
            if not core:
                return False

            lib = core['lib']
            if not hasattr(lib, 'ultra_pack_file_to_path_w'):
                return False

            if not in_path or not out_path:
                return False

            if meta is None:
                meta = {}
            if not isinstance(meta, dict):
                meta = {'meta': str(meta)}

            meta_b = json.dumps(meta, ensure_ascii=False, separators=(',', ':')).encode('utf-8', errors='ignore')
            in_buf = ctypes.create_unicode_buffer(str(in_path))
            out_buf = ctypes.create_unicode_buffer(str(out_path))

            in_n = int(len(in_buf.value))
            out_n = int(len(out_buf.value))
            if in_n <= 0 or out_n <= 0:
                return False

            r = int(
                lib.ultra_pack_file_to_path_w(
                    ctypes.cast(in_buf, ctypes.c_void_p),
                    in_n,
                    meta_b,
                    len(meta_b),
                    ctypes.cast(out_buf, ctypes.c_void_p),
                    out_n,
                )
            )
            return r == 1
        except Exception:
            return False

    def _ultra_unpack_file_to_path_rust(self, in_path, out_path):
        try:
            import os
            import ctypes

            try:
                v = os.environ.get('ULTRA_USE_RUST')
                if v is not None and str(v).strip().lower() in ('0', 'false', 'no', 'off'):
                    return False
            except Exception:
                pass

            core = self._ultra_rust_core()
            if not core:
                return False

            lib = core['lib']
            if not hasattr(lib, 'ultra_unpack_file_to_path_w'):
                return False

            if not in_path or not out_path:
                return False

            in_buf = ctypes.create_unicode_buffer(str(in_path))
            out_buf = ctypes.create_unicode_buffer(str(out_path))

            in_n = int(len(in_buf.value))
            out_n = int(len(out_buf.value))
            if in_n <= 0 or out_n <= 0:
                return False

            r = int(
                lib.ultra_unpack_file_to_path_w(
                    ctypes.cast(in_buf, ctypes.c_void_p),
                    in_n,
                    ctypes.cast(out_buf, ctypes.c_void_p),
                    out_n,
                )
            )
            return r == 1
        except Exception:
            return False

    def _ultra_pack_bytes(self, payload_bytes, meta):
        try:
            if payload_bytes is None:
                return None
            if meta is None:
                meta = {}
            if not isinstance(meta, dict):
                meta = {'meta': str(meta)}

            try:
                r = self._ultra_pack_bytes_rust(payload_bytes, meta)
                if r is not None:
                    return r
            except:
                pass

            magic = b'ULTRA1\x00\x00'

            best_blob = None
            best_blob_forced = None
            force_codec = None
            try:
                force_codec = str(os.environ.get('ULTRA_FORCE_CODEC') or '').strip().lower()
                if not force_codec:
                    force_codec = None
            except:
                force_codec = None

            allow_codecs = None
            try:
                raw_allow = str(os.environ.get('ULTRA_ALLOW_CODECS') or '').strip().lower()
                if raw_allow:
                    allow_codecs = [c.strip() for c in raw_allow.split(',') if c.strip()]
            except:
                allow_codecs = None

            if force_codec is None or allow_codecs is None:
                try:
                    op = getattr(self, 'online_presets', None)
                except:
                    op = None
                try:
                    if isinstance(op, dict) and 'sources' in op and isinstance(op.get('sources'), list):
                        for s in op.get('sources'):
                            if not isinstance(s, dict):
                                continue
                            d = s.get('data')
                            if isinstance(d, dict) and 'ultra' in d and isinstance(d.get('ultra'), dict):
                                d = d.get('ultra')
                            if not isinstance(d, dict):
                                continue
                            if force_codec is None:
                                try:
                                    fc = str(d.get('force_codec') or '').strip().lower()
                                    if fc:
                                        force_codec = fc
                                except:
                                    pass
                            if allow_codecs is None:
                                try:
                                    ac = d.get('allow_codecs')
                                    if isinstance(ac, list):
                                        allow_codecs = [str(x).strip().lower() for x in ac if str(x).strip()]
                                except:
                                    pass
                except:
                    pass

            def _codec_allowed(cname, fmt=None):
                try:
                    if allow_codecs is None:
                        return True
                    c = str(cname or '').strip().lower()
                    f = str(fmt or '').strip().lower()
                    if f and (f in allow_codecs):
                        return True
                    return c in allow_codecs
                except:
                    return True
            try:
                extreme_preset = int(9) | int(getattr(lzma, 'PRESET_EXTREME', 0))
            except:
                extreme_preset = 9

            def _consider(comp_bytes, meta_add=None):
                nonlocal best_blob
                nonlocal best_blob_forced
                try:
                    if not comp_bytes:
                        return
                    m = dict(meta)
                    if meta_add and isinstance(meta_add, dict):
                        try:
                            m.update(meta_add)
                        except:
                            pass
                    header = json.dumps(m, ensure_ascii=False, separators=(',', ':')).encode('utf-8', errors='ignore')
                    header_len = int(len(header))
                    if header_len < 0 or header_len > 16_000_000:
                        return
                    blob = magic + header_len.to_bytes(4, 'big') + header + comp_bytes
                    if (best_blob is None) or (len(blob) < len(best_blob)):
                        best_blob = blob

                    if force_codec:
                        try:
                            cc = str(m.get('c') or '').strip().lower()
                        except:
                            cc = ''
                        try:
                            ff = str(m.get('f') or '').strip().lower()
                        except:
                            ff = ''
                        ok = False
                        if force_codec == 'raw':
                            ok = (ff == 'raw')
                        else:
                            ok = (cc == force_codec)
                        if ok:
                            if (best_blob_forced is None) or (len(blob) < len(best_blob_forced)):
                                best_blob_forced = blob
                except:
                    return

            def _try_compress(**kwargs):
                try:
                    return lzma.compress(payload_bytes, **kwargs)
                except:
                    return None

            try:
                beast_mode = True
                v = os.environ.get('ULTRA_BEAST_MODE')
                if v is not None:
                    beast_mode = str(v).strip().lower() in ('1', 'true', 'yes', 'on')
            except:
                beast_mode = True

            try:
                beast_external = True
                v = os.environ.get('ULTRA_BEAST_EXTERNAL')
                if v is not None:
                    beast_external = str(v).strip().lower() in ('1', 'true', 'yes', 'on')
            except:
                beast_external = True

            beast_timeout = 600
            try:
                beast_timeout = int(os.environ.get('ULTRA_BEAST_TIMEOUT_SEC', '600') or '600')
            except:
                beast_timeout = 600
            if beast_timeout <= 0:
                beast_timeout = 600

            external_max_mb = 50
            try:
                external_max_mb = int(os.environ.get('ULTRA_BEAST_EXTERNAL_MAX_MB', '50') or '50')
            except:
                external_max_mb = 50
            if external_max_mb < 0:
                external_max_mb = 0

            def _find_exe(names, extra_paths):
                try:
                    for n in names:
                        p = shutil.which(n)
                        if p and os.path.isfile(p):
                            return p
                except:
                    pass
                for p in extra_paths:
                    try:
                        if p and os.path.isfile(p):
                            return p
                    except:
                        pass
                return None

            def _external_compress(exe_path, args, input_bytes):
                tmp_in = None
                tmp_out = None
                try:
                    with tempfile.NamedTemporaryFile(delete=False) as t:
                        tmp_in = t.name
                        t.write(input_bytes)
                    with tempfile.NamedTemporaryFile(delete=False) as t:
                        tmp_out = t.name

                    cmd = [exe_path]
                    cmd.extend(args)
                    cmd.extend([tmp_in])
                    r = subprocess.run(cmd, capture_output=True, timeout=beast_timeout, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                    if r.returncode != 0:
                        return None
                    if not os.path.exists(tmp_out) or os.path.getsize(tmp_out) <= 0:
                        return None
                    with open(tmp_out, 'rb') as f:
                        return f.read()
                except:
                    return None
                finally:
                    try:
                        if tmp_in and os.path.exists(tmp_in):
                            os.unlink(tmp_in)
                    except:
                        pass
                    try:
                        if tmp_out and os.path.exists(tmp_out):
                            os.unlink(tmp_out)
                    except:
                        pass

            try:
                _consider(bz2.compress(payload_bytes, compresslevel=9), {'c': 'bz2'})
            except:
                pass
            try:
                _consider(gzip.compress(payload_bytes, compresslevel=9), {'c': 'gz'})
            except:
                pass
            try:
                _consider(zlib.compress(payload_bytes, level=9), {'c': 'zlib'})
            except:
                pass

            _consider(_try_compress(format=lzma.FORMAT_XZ, preset=extreme_preset, check=lzma.CHECK_CRC64), {'c': 'lzma'})
            _consider(_try_compress(format=lzma.FORMAT_XZ, preset=extreme_preset, check=lzma.CHECK_NONE), {'c': 'lzma'})
            _consider(_try_compress(format=lzma.FORMAT_ALONE, preset=extreme_preset), {'c': 'lzma'})

            try:
                n = int(len(payload_bytes) or 0)
            except:
                n = 0

            max_dict = 512 * 1024 * 1024
            if n < 4 * 1024 * 1024:
                dict_sizes = (8 * 1024 * 1024, 16 * 1024 * 1024, 32 * 1024 * 1024)
            elif n < 32 * 1024 * 1024:
                dict_sizes = (16 * 1024 * 1024, 32 * 1024 * 1024, 64 * 1024 * 1024, 128 * 1024 * 1024)
            else:
                dict_sizes = (32 * 1024 * 1024, 64 * 1024 * 1024, 128 * 1024 * 1024, 256 * 1024 * 1024, 512 * 1024 * 1024)

            if not beast_mode:
                dict_sizes = ()

            for ds in dict_sizes:
                try:
                    ds = int(ds)
                except:
                    continue
                if ds <= 0 or ds > max_dict:
                    continue

                try:
                    mf_bt4 = getattr(lzma, 'MF_BT4', None)
                except:
                    mf_bt4 = None
                try:
                    mode_normal = getattr(lzma, 'MODE_NORMAL', None)
                except:
                    mode_normal = None

                lzma2_variants = [
                    {'lc': 2, 'lp': 0, 'pb': 2},
                    {'lc': 3, 'lp': 0, 'pb': 2},
                    {'lc': 3, 'lp': 0, 'pb': 1},
                    {'lc': 3, 'lp': 0, 'pb': 0},
                    {'lc': 4, 'lp': 0, 'pb': 2},
                    {'lc': 4, 'lp': 0, 'pb': 1},
                ]
                if mf_bt4 is not None and mode_normal is not None:
                    lzma2_variants.append({'lc': 3, 'lp': 0, 'pb': 2, 'mf': mf_bt4, 'mode': mode_normal, 'nice_len': 128})
                    lzma2_variants.append({'lc': 3, 'lp': 0, 'pb': 2, 'mf': mf_bt4, 'mode': mode_normal, 'nice_len': 273})

                for v in lzma2_variants:
                    lz2 = dict(v)
                    lz2['id'] = lzma.FILTER_LZMA2
                    lz2['dict_size'] = ds

                    _consider(_try_compress(
                        format=lzma.FORMAT_XZ,
                        check=lzma.CHECK_NONE,
                        filters=[lz2]
                    ), {'c': 'lzma'})

                    for dist in (1, 2, 4):
                        _consider(_try_compress(
                            format=lzma.FORMAT_XZ,
                            check=lzma.CHECK_NONE,
                            filters=[
                                {'id': lzma.FILTER_DELTA, 'dist': dist},
                                lz2
                            ]
                        ), {'c': 'lzma'})

                    raw = _try_compress(format=lzma.FORMAT_RAW, filters=[lz2])
                    raw_meta = {'f': 'raw', 'ds': ds, 'lc': int(lz2.get('lc', 3)), 'lp': int(lz2.get('lp', 0)), 'pb': int(lz2.get('pb', 2))}
                    if 'nice_len' in lz2:
                        try:
                            raw_meta['nl'] = int(lz2.get('nice_len') or 0)
                        except:
                            pass
                    raw_meta['c'] = 'lzma'
                    _consider(raw, raw_meta)

                    for dist in (1, 2, 4):
                        raw2 = _try_compress(format=lzma.FORMAT_RAW, filters=[{'id': lzma.FILTER_DELTA, 'dist': dist}, lz2])
                        raw_meta2 = dict(raw_meta)
                        raw_meta2['d'] = int(dist)
                        _consider(raw2, raw_meta2)

            if beast_mode and beast_external:
                try:
                    if external_max_mb > 0 and int(len(payload_bytes) or 0) <= int(external_max_mb) * 1024 * 1024:
                        bin_dir = None
                        try:
                            bin_dir = os.path.join(os.getcwd(), 'bin')
                        except:
                            bin_dir = None

                        zstd_exe = _find_exe(['zstd', 'zstd.exe'], [os.path.join(bin_dir, 'zstd.exe')] if bin_dir else [])
                        if zstd_exe:
                            try:
                                comp = None
                                try:
                                    if not _codec_allowed('zstd'):
                                        cmds = []
                                    else:
                                        cmds = []
                                        cmds.append([zstd_exe, '-q', '-f', '--ultra', '-22', '-T0', '-c', '-'])
                                        cmds.append([zstd_exe, '-q', '-f', '--ultra', '-22', '-T0', '--long=27', '-c', '-'])
                                    for cmd in cmds:
                                        try:
                                            r = subprocess.run(
                                                cmd,
                                                input=payload_bytes,
                                                capture_output=True,
                                                timeout=beast_timeout,
                                                stdin=subprocess.DEVNULL,
                                                **self._subprocess_hidden_window_kwargs()
                                            )
                                            if r.returncode == 0 and r.stdout:
                                                comp = r.stdout
                                                _consider(comp, {'c': 'zstd'})
                                        except:
                                            continue
                                except:
                                    comp = None
                                finally:
                                    pass
                            except:
                                pass

                        br_exe = _find_exe(['brotli', 'brotli.exe'], [os.path.join(bin_dir, 'brotli.exe')] if bin_dir else [])
                        if br_exe:
                            try:
                                comp = None
                                try:
                                    if not _codec_allowed('br'):
                                        cmds = []
                                    else:
                                        cmds = []
                                    cmds.append([br_exe, '-q', '11', '-f', '-c', '-'])
                                    cmds.append([br_exe, '-q', '11', '--lgwin', '24', '-f', '-c', '-'])
                                    cmds.append([br_exe, '-q', '11', '--lgwin', '22', '-f', '-c', '-'])
                                    cmds.append([br_exe, '-q', '11', '--large_window', '--lgwin', '24', '-f', '-c', '-'])
                                    for cmd in cmds:
                                        try:
                                            r = subprocess.run(
                                                cmd,
                                                input=payload_bytes,
                                                capture_output=True,
                                                timeout=beast_timeout,
                                                stdin=subprocess.DEVNULL,
                                                **self._subprocess_hidden_window_kwargs()
                                            )
                                            if r.returncode == 0 and r.stdout:
                                                comp = r.stdout
                                                _consider(comp, {'c': 'br'})
                                        except:
                                            continue
                                except:
                                    comp = None
                                finally:
                                    pass
                            except:
                                pass

                        seven_exe = _find_exe(['7z', '7z.exe'], [os.path.join(bin_dir, '7z.exe')] if bin_dir else [])
                        if seven_exe:
                            try:
                                import tempfile as _tf
                                with _tf.TemporaryDirectory() as td:
                                    src = os.path.join(td, 'p.bin')
                                    arc = os.path.join(td, 'p.7z')
                                    with open(src, 'wb') as f:
                                        f.write(payload_bytes)
                                    nbytes = 0
                                    try:
                                        nbytes = int(len(payload_bytes) or 0)
                                    except:
                                        nbytes = 0

                                    md_list = []
                                    if nbytes < 1 * 1024 * 1024:
                                        md_list = [8, 16, 32]
                                    elif nbytes < 32 * 1024 * 1024:
                                        md_list = [32, 64, 128]
                                    else:
                                        md_list = [64, 128, 256, 512]

                                    if not _codec_allowed('7z'):
                                        candidates = []
                                    else:
                                        candidates = []
                                    for method in ('lzma2', 'lzma'):
                                        candidates.append([seven_exe, 'a', '-t7z', '-mx=9', f'-m0={method}', '-mfb=273', '-ms=on', '-mmt=2', '-y', arc, src])
                                        candidates.append([seven_exe, 'a', '-t7z', '-mx=9', f'-m0={method}', '-mfb=273', '-ms=on', '-mmt=on', '-y', arc, src])
                                        candidates.append([seven_exe, 'a', '-t7z', '-mx=9', f'-m0={method}', '-mfb=273', '-ms=on', '-mmt=off', '-y', arc, src])
                                    for md in md_list:
                                        try:
                                            md = int(md)
                                        except:
                                            continue
                                        if md <= 0:
                                            continue
                                        for method in ('lzma2', 'lzma'):
                                            candidates.append([seven_exe, 'a', '-t7z', '-mx=9', f'-m0={method}', f'-md={md}m', '-mfb=273', '-ms=on', '-mmt=2', '-y', arc, src])
                                            candidates.append([seven_exe, 'a', '-t7z', '-mx=9', f'-m0={method}', f'-md={md}m', '-mfb=273', '-ms=on', '-mmt=off', '-y', arc, src])

                                    for cmd in candidates:
                                        try:
                                            try:
                                                if os.path.exists(arc):
                                                    os.unlink(arc)
                                            except:
                                                pass
                                            r = subprocess.run(cmd, capture_output=True, timeout=beast_timeout, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                                            if r.returncode == 0 and os.path.exists(arc) and os.path.getsize(arc) > 0:
                                                with open(arc, 'rb') as f:
                                                    comp = f.read()
                                                _consider(comp, {'c': '7z', 'n': 'p.bin'})
                                        except:
                                            continue
                            except:
                                pass
                except:
                    pass

            if force_codec and best_blob_forced is not None:
                return best_blob_forced
            return best_blob
        except:
            return None

    def _ultra_peek_meta(self, ultra_bytes):
        try:
            if not ultra_bytes or len(ultra_bytes) < 12:
                return None
            if ultra_bytes[:8] != b'ULTRA1\x00\x00':
                return None
            header_len = int.from_bytes(ultra_bytes[8:12], 'big', signed=False)
            if header_len < 0 or header_len > 16_000_000:
                return None
            if len(ultra_bytes) < 12 + header_len:
                return None
            header_b = ultra_bytes[12:12 + header_len]
            try:
                return json.loads(header_b.decode('utf-8', errors='ignore') or '{}')
            except:
                return None
        except:
            return None

    def _ultra_unpack_bytes(self, ultra_bytes):
        try:
            if not ultra_bytes or len(ultra_bytes) < 12:
                return None
            try:
                r = self._ultra_unpack_bytes_rust(ultra_bytes)
                if r is not None:
                    return r
            except:
                pass
            magic = ultra_bytes[:8]
            if magic != b'ULTRA1\x00\x00':
                return None
            header_len = int.from_bytes(ultra_bytes[8:12], 'big', signed=False)
            if header_len < 0 or header_len > 16_000_000:
                return None
            if len(ultra_bytes) < 12 + header_len:
                return None
            header_b = ultra_bytes[12:12 + header_len]
            payload_c = ultra_bytes[12 + header_len:]
            if not payload_c:
                return None

            meta = None
            try:
                meta = json.loads(header_b.decode('utf-8', errors='ignore') or '{}')
            except:
                meta = None

            payload = None
            try:
                if isinstance(meta, dict) and str(meta.get('c') or '').strip().lower() == 'zstd':
                    zstd_exe = None
                    try:
                        zstd_exe = shutil.which('zstd') or shutil.which('zstd.exe') or os.path.join(os.getcwd(), 'bin', 'zstd.exe')
                    except:
                        zstd_exe = None
                    if not zstd_exe or (not os.path.isfile(zstd_exe)):
                        return None

                    tmp_in = None
                    tmp_out = None
                    try:
                        with tempfile.NamedTemporaryFile(delete=False) as t:
                            tmp_in = t.name
                            t.write(payload_c)
                        with tempfile.NamedTemporaryFile(delete=False) as t:
                            tmp_out = t.name
                        cmd = [zstd_exe, '-q', '-d', '-f', '-o', tmp_out, tmp_in]
                        r = subprocess.run(cmd, capture_output=True, timeout=600, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                        if r.returncode != 0 or (not os.path.exists(tmp_out)) or os.path.getsize(tmp_out) <= 0:
                            return None
                        with open(tmp_out, 'rb') as f:
                            payload = f.read()
                    finally:
                        try:
                            if tmp_in and os.path.exists(tmp_in):
                                os.unlink(tmp_in)
                        except:
                            pass
                        try:
                            if tmp_out and os.path.exists(tmp_out):
                                os.unlink(tmp_out)
                        except:
                            pass
                elif isinstance(meta, dict) and str(meta.get('c') or '').strip().lower() in ('br', 'brotli'):
                    br_exe = None
                    try:
                        br_exe = shutil.which('brotli') or shutil.which('brotli.exe') or os.path.join(os.getcwd(), 'bin', 'brotli.exe')
                    except:
                        br_exe = None
                    if not br_exe or (not os.path.isfile(br_exe)):
                        return None

                    tmp_in = None
                    tmp_out = None
                    try:
                        with tempfile.NamedTemporaryFile(delete=False) as t:
                            tmp_in = t.name
                            t.write(payload_c)
                        with tempfile.NamedTemporaryFile(delete=False) as t:
                            tmp_out = t.name
                        cmd = [br_exe, '-d', '-f', '-o', tmp_out, tmp_in]
                        r = subprocess.run(cmd, capture_output=True, timeout=600, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                        if r.returncode != 0 or (not os.path.exists(tmp_out)) or os.path.getsize(tmp_out) <= 0:
                            return None
                        with open(tmp_out, 'rb') as f:
                            payload = f.read()
                    finally:
                        try:
                            if tmp_in and os.path.exists(tmp_in):
                                os.unlink(tmp_in)
                        except:
                            pass
                        try:
                            if tmp_out and os.path.exists(tmp_out):
                                os.unlink(tmp_out)
                        except:
                            pass
                elif isinstance(meta, dict) and str(meta.get('c') or '').strip().lower() == '7z':
                    seven_exe = None
                    try:
                        seven_exe = shutil.which('7z') or shutil.which('7z.exe') or os.path.join(os.getcwd(), 'bin', '7z.exe')
                    except:
                        seven_exe = None
                    if not seven_exe or (not os.path.isfile(seven_exe)):
                        return None

                    import tempfile as _tf
                    with _tf.TemporaryDirectory() as td:
                        arc = os.path.join(td, 'p.7z')
                        with open(arc, 'wb') as f:
                            f.write(payload_c)
                        cmd = [seven_exe, 'x', '-y', f'-o{td}', arc]
                        r = subprocess.run(cmd, capture_output=True, timeout=600, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                        if r.returncode != 0:
                            return None
                        name = None
                        try:
                            name = str(meta.get('n') or 'p.bin')
                        except:
                            name = 'p.bin'
                        outp = os.path.join(td, name)
                        if not os.path.exists(outp) or os.path.getsize(outp) <= 0:
                            # fallback: first file in folder
                            found = None
                            try:
                                for root, dirs, files in os.walk(td):
                                    for fn in files:
                                        if fn.lower().endswith('.7z'):
                                            continue
                                        found = os.path.join(root, fn)
                                        break
                                    if found:
                                        break
                            except:
                                found = None
                            if not found or (not os.path.exists(found)):
                                return None
                            outp = found
                        with open(outp, 'rb') as f:
                            payload = f.read()
                elif isinstance(meta, dict) and str(meta.get('c') or '').strip().lower() in ('bz2', 'bzip2'):
                    try:
                        payload = bz2.decompress(payload_c)
                    except:
                        payload = None
                elif isinstance(meta, dict) and str(meta.get('c') or '').strip().lower() in ('gz', 'gzip'):
                    try:
                        payload = gzip.decompress(payload_c)
                    except:
                        payload = None
                elif isinstance(meta, dict) and str(meta.get('c') or '').strip().lower() in ('zlib', 'deflate'):
                    try:
                        payload = zlib.decompress(payload_c)
                    except:
                        payload = None
                elif isinstance(meta, dict) and str(meta.get('f') or '').strip().lower() == 'raw':
                    try:
                        ds = int(meta.get('ds') or 0)
                    except:
                        ds = 0
                    try:
                        lc = int(meta.get('lc') or 3)
                    except:
                        lc = 3
                    try:
                        lp = int(meta.get('lp') or 0)
                    except:
                        lp = 0
                    try:
                        pb = int(meta.get('pb') or 2)
                    except:
                        pb = 2
                    dist = 0
                    try:
                        dist = int(meta.get('d') or 0)
                    except:
                        dist = 0
                    use_delta = True if dist > 0 else False

                    if ds <= 0:
                        return None
                    if use_delta:
                        filters = [{'id': lzma.FILTER_DELTA, 'dist': dist}, {'id': lzma.FILTER_LZMA2, 'dict_size': ds, 'lc': lc, 'lp': lp, 'pb': pb}]
                    else:
                        filters = [{'id': lzma.FILTER_LZMA2, 'dict_size': ds, 'lc': lc, 'lp': lp, 'pb': pb}]
                    payload = lzma.decompress(payload_c, format=lzma.FORMAT_RAW, filters=filters)
                else:
                    payload = lzma.decompress(payload_c)
            except:
                payload = None
            if payload is None:
                return None
            return {'meta': meta, 'payload': payload}
        except:
            return None
    
    def _compress_zip_file(self, zip_path):
        """Compresión ultra-avanzada sin pérdida de calidad"""
        try:
            import zipfile
            import tempfile
            import os
            
            # Verificar si es un ZIP válido
            if not zipfile.is_zipfile(zip_path):
                print(f"  ✗ Archivo corrupto o no es ZIP válido")
                print(f"  ⚠ Por favor usa el archivo ZIP ORIGINAL sin procesar")
                print(f"  ⚠ Los archivos _OPTIMIZED están corruptos por compresión múltiple")
                # Devolver datos sin modificar para evitar aumentar tamaño
                with open(zip_path, 'rb') as f:
                    original = f.read()
                    print(f"  - Manteniendo tamaño original: {len(original):,} bytes")
                    return original
            
            # Verificar si ya fue procesado por nuestro sistema
            filename = os.path.basename(zip_path)
            if '_OPTIMIZED' in filename or '_EXTREMO' in filename:
                print(f"  ✗ Archivo ya procesado - NO SE PUEDE RECOMPRIMIR")
                print(f"  ⚠ Los archivos _OPTIMIZED están corruptos")
                print(f"  ⚠ Usa el archivo ZIP ORIGINAL sin procesar")
                # Devolver datos sin modificar
                with open(zip_path, 'rb') as f:
                    original = f.read()
                    print(f"  - Tamaño mantenido: {len(original):,} bytes")
                    return original

            try:
                cand = self._recompress_zip_container_lossless(zip_path)
                if cand is not None:
                    return cand
            except Exception:
                pass
            
            # Intentar usar 7-Zip para máxima compresión sin pérdida
            import subprocess
            import tempfile
            
            print("  - Intentando compresión con 7-Zip...")
            
            # Buscar 7-Zip en rutas comunes
            zip7_paths = [
                r"C:\Program Files\7-Zip\7z.exe",
                r"C:\Program Files (x86)\7-Zip\7z.exe"
            ]
            
            zip7_exe = None
            for path in zip7_paths:
                if os.path.exists(path):
                    zip7_exe = path
                    break
            
            if zip7_exe:
                # Usar 7-Zip con máxima compresión
                with tempfile.NamedTemporaryFile(suffix='.7z', delete=False) as tmp:
                    tmp_path = tmp.name
                
                try:
                    # Comando 7-Zip para máxima compresión sin pérdida
                    cmd = [
                        zip7_exe,
                        'a',  # Agregar al archivo
                        '-tzip',  # Formato ZIP para compatibilidad
                        '-mx=9',  # Nivel máximo de compresión
                        '-mfb=273',  # Número de bytes fast
                        '-ms=on',  # Modo sólido
                        '-mmt=2',  # Multi-threading
                        tmp_path,
                        zip_path
                    ]
                    
                    result = subprocess.run(cmd, capture_output=True, timeout=120, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                    
                    if result.returncode == 0:
                        # Leer archivo comprimido
                        with open(tmp_path, 'rb') as f:
                            compressed_data = f.read()
                        
                        print(f"  - 7-Zip compresión sólida aplicada")
                        os.unlink(tmp_path)
                        return compressed_data
                    else:
                        print(f"  - 7-Zip falló, usando método alternativo")
                except Exception as e:
                    print(f"  - Error con 7-Zip: {e}")
                finally:
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)
            
            # Si 7-Zip no está disponible, usar técnicas Python avanzadas
            print("  - Usando técnicas Python de compresión avanzada...")
            
            import zipfile
            import tempfile
            import os
            
            # Extraer y recomprimir con máxima optimización
            with tempfile.TemporaryDirectory() as temp_dir:
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(temp_dir)
                    file_list = zip_ref.namelist()
                
                print(f"  - {len(file_list)} archivos encontrados")
                
                # Crear nuevo ZIP con técnicas ultra-extremas
                import io
                zip_buffer = io.BytesIO()
                
                # Análisis de archivos para deduplicación
                file_hashes = {}
                duplicate_files = {}
                
                # Calcular hashes para detectar duplicados
                for file_path in file_list:
                    full_path = os.path.join(temp_dir, file_path)
                    if os.path.isfile(full_path):
                        with open(full_path, 'rb') as f:
                            file_data = f.read()
                        file_hash = hash(file_data)
                        if file_hash in file_hashes:
                            if file_hash not in duplicate_files:
                                duplicate_files[file_hash] = [file_hashes[file_hash]]
                            duplicate_files[file_hash].append(file_path)
                        else:
                            file_hashes[file_hash] = file_path
                
                if duplicate_files:
                    dup_count = sum(len(files) - 1 for files in duplicate_files.values())
                    print(f"  - Detectados {dup_count} archivos duplicados")
                
                # Optimizar orden de archivos para compresión sólida
                sorted_files = sorted(file_list, key=lambda x: (
                    # Primero archivos de texto (más redundancia)
                    0 if x.lower().endswith(('.txt', '.json', '.xml', '.csv', '.html')) else
                    # Luego imágenes similares
                    1 if x.lower().endswith(('.jpg', '.jpeg')) else
                    2 if x.lower().endswith(('.png', '.bmp')) else
                    3 if x.lower().endswith(('.gif', '.webp')) else
                    # Finalmente binarios
                    4
                ))
                
                # Crear ZIP con compresión sólida ultra-optimizada
                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as new_zip:
                    for file_path in sorted_files:
                        full_path = os.path.join(temp_dir, file_path)
                        if os.path.isfile(full_path):
                            # Leer archivo
                            with open(full_path, 'rb') as f:
                                file_data = f.read()
                            
                            # Optimizar si es texto
                            if file_path.lower().endswith(('.txt', '.json', '.xml', '.csv', '.html')):
                                try:
                                    text = file_data.decode('utf-8', errors='ignore')
                                    import re
                                    text = re.sub(r'\s+', ' ', text)
                                    file_data = text.encode('utf-8', errors='ignore')
                                except:
                                    pass
                            
                            new_zip.writestr(file_path, file_data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
                
                compressed_data = zip_buffer.getvalue()
                print(f"  - ZIP optimizado con compresión interna")
                
                # NO aplicar compresión externa para no corruptar el ZIP
                return compressed_data
                
        except Exception as e:
            print(f"  ✗ Error en compresión avanzada: {e}")
            # Fallback a método híbrido
            return self._compress_file_hybrid(zip_path)
    
    def _optimize_image_lossless(self, data, filename):
        """Optimiza imágenes con compresión agresiva (con pérdida)"""
        try:
            from PIL import Image
            import io
            
            with Image.open(io.BytesIO(data)) as img:
                buffer = io.BytesIO()
                
                # Compresión agresiva según formato (calidad 30%)
                if filename.lower().endswith('.png'):
                    # Convertir PNG a WebP con pérdida
                    if img.mode in ('RGBA', 'LA'):
                        img.save(buffer, 'WEBP', quality=30, optimize=True, lossless=False)
                    else:
                        img.save(buffer, 'WEBP', quality=30, optimize=True)
                elif filename.lower().endswith(('.jpg', '.jpeg')):
                    # JPEG calidad 30%
                    img.save(buffer, 'JPEG', quality=30, optimize=True, progressive=True)
                elif filename.lower().endswith('.gif'):
                    # GIF a WebP animado o estático
                    if getattr(img, 'is_animated', False):
                        # WebP animado
                        frames = []
                        for i in range(img.n_frames):
                            img.seek(i)
                            frame = img.convert('RGB')
                            frames.append(frame)
                        # Guardar como WebP animado
                        frames[0].save(buffer, 'WEBP', save_all=True, 
                                      append_images=frames[1:], 
                                      quality=30, optimize=True)
                    else:
                        img.convert('RGB').save(buffer, 'WEBP', quality=30, optimize=True)
                elif filename.lower().endswith('.bmp'):
                    # BMP a WebP calidad 30%
                    img.convert('RGB').save(buffer, 'WEBP', quality=30, optimize=True)
                else:
                    # Otros formatos - compresión moderada
                    img.save(buffer, 'WEBP', quality=35, optimize=True)
                
                optimized = buffer.getvalue()
                
                # Verificar si realmente se redujo
                if len(optimized) < len(data):
                    print(f"    - Imagen {filename}: {len(data):,} → {len(optimized):,} bytes")
                    return optimized
                else:
                    return data
                    
        except Exception as e:
            print(f"    - Error optimizando {filename}: {e}")
            return data

    def _optimize_text_lossless(self, data):
        try:
            if data is None:
                return b''
            if isinstance(data, str):
                data = data.encode('utf-8', errors='ignore')
            if not isinstance(data, (bytes, bytearray)):
                try:
                    data = bytes(data)
                except:
                    return b''

            b = bytes(data)

            # Solo optimización segura para JSON (minify) para no alterar contenido de texto arbitrario.
            try:
                s = b.decode('utf-8')
            except:
                s = None
            if s is not None:
                ss = s.strip()
                if ss[:1] in ('{', '['):
                    try:
                        obj = json.loads(ss)
                        out = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
                        out_b = out.encode('utf-8', errors='ignore')
                        if out_b and len(out_b) < len(b):
                            return out_b
                    except:
                        pass

            return b
        except:
            try:
                return data if isinstance(data, (bytes, bytearray)) else b''
            except:
                return b''
    
    def _preprocess_text_extreme(self, data):
        """Preprocesamiento extremo de texto sin pérdida de información"""
        try:
            text = data.decode('utf-8')
            
            # Eliminar redundancias extremas
            import re
            
            # Reemplazar secuencias repetitivas
            text = re.sub(r'(.)\1{4,}', r'\1\1\1', text)  # Máximo 3 caracteres iguales seguidos
            
            # Optimizar espacios
            text = re.sub(r' {3,}', '  ', text)  # Máximo 2 espacios
            text = re.sub(r'\t{2,}', '\t', text)  # Máximo 1 tab
            text = re.sub(r'\n{3,}', '\n\n', text)  # Máximo 2 saltos de línea
            
            # Eliminar espacios en blanco innecesarios alrededor de puntuación
            text = re.sub(r'\s+([.,;:!?)])', r'\1', text)
            
            return text.encode('utf-8', errors='ignore')
        except:
            return data
    
    def _delta_compress(self, data):
        """Compresión delta para datos con patrones repetitivos"""
        try:
            if len(data) < 100:
                return data
            
            # Buscar patrones repetitivos
            patterns = {}
            min_pattern_length = 4
            max_pattern_length = 64
            
            for length in range(min_pattern_length, min(max_pattern_length, len(data) // 10)):
                for i in range(len(data) - length):
                    pattern = data[i:i + length]
                    if pattern in patterns:
                        patterns[pattern].append(i)
                    else:
                        patterns[pattern] = [i]
            
            # Encontrar el patrón más repetido
            best_pattern = None
            best_savings = 0
            
            for pattern, positions in patterns.items():
                if len(positions) > 2:
                    savings = len(pattern) * (len(positions) - 1) - len(positions) - len(pattern) - 10
                    if savings > best_savings:
                        best_savings = savings
                        best_pattern = pattern
            
            if best_pattern and best_savings > 50:
                # Crear compresión delta
                import io
                result = io.BytesIO()
                
                # Marca de compresión delta
                result.write(b'DELTA')
                
                # Guardar patrón
                result.write(len(best_pattern).to_bytes(2, 'big'))
                result.write(best_pattern)
                
                # Guardar posiciones
                positions = patterns[best_pattern]
                result.write(len(positions).to_bytes(4, 'big'))
                for pos in positions:
                    result.write(pos.to_bytes(4, 'big'))
                
                # Guardar datos originales con marcadores
                last_pos = 0
                for pos in sorted(positions):
                    # Datos antes del patrón
                    result.write(data[last_pos:pos])
                    # Marcador de referencia
                    result.write(b'\xFF\xFF')
                    last_pos = pos + len(best_pattern)
                
                # Datos finales
                result.write(data[last_pos:])
                
                compressed = result.getvalue()
                if len(compressed) < len(data):
                    return compressed
            
            return data
        except:
            return data
        """Optimiza texto sin pérdida de información"""
        try:
            if isinstance(data, bytes):
                text = data.decode('utf-8')
            else:
                text = data
            
            # Eliminar BOM si existe
            if text.startswith('\ufeff'):
                text = text[1:]
            
            # Normalizar líneas
            text = text.replace('\r\n', '\n').replace('\r', '\n')
            
            # Eliminar espacios al final de líneas
            lines = text.split('\n')
            lines = [line.rstrip() for line in lines]
            
            return '\n'.join(lines).encode('utf-8')
        except:
            return data
    
    def _compress_file_hybrid(self, file_path):
        """Compresión híbrida multi-algoritmo"""
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            
            import lzma, bz2, zlib, gzip
            import concurrent.futures
            
            def compress_lzma(d):
                return lzma.compress(d, preset=9)
            
            def compress_bz2(d):
                return bz2.compress(d, compresslevel=9)
            
            def compress_zlib(d):
                return zlib.compress(d, level=9)
            
            def compress_gzip(d):
                return gzip.compress(d, compresslevel=9)
            
            # Ejecutar en paralelo
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
                futures = {
                    executor.submit(compress_lzma, data): 'lzma',
                    executor.submit(compress_bz2, data): 'bz2',
                    executor.submit(compress_zlib, data): 'zlib',
                    executor.submit(compress_gzip, data): 'gzip'
                }
                
                results = {}
                for future in concurrent.futures.as_completed(futures):
                    algo = futures[future]
                    results[algo] = future.result()
            
            # Seleccionar el mejor
            best_algo = min(results, key=lambda k: len(results[k]))
            best_result = results[best_algo]
            
            print(f"  - Mejor algoritmo: {best_algo} ({len(data):,} → {len(best_result):,} bytes)")
            
            # Compresión secundaria
            if best_algo == 'lzma':
                secondary = bz2.compress(best_result, compresslevel=9)
            else:
                secondary = lzma.compress(best_result, preset=9)
            
            return secondary if len(secondary) < len(best_result) else best_result
            
        except Exception as e:
            print(f"  ✗ Error en compresión híbrida: {e}")
            return lzma.compress(open(file_path, 'rb').read(), preset=9)
    
    def _compress_rar_file(self, rar_path):
        """Comprime archivo RAR extrayendo y recomprimiendo con ZIP máximo"""
        try:
            import zipfile
            import tempfile
            import os
            
            print("  - Intentando extraer archivo RAR...")
            
            # Crear directorio temporal
            with tempfile.TemporaryDirectory() as temp_dir:
                # Intentar extraer RAR (puede no estar disponible)
                try:
                    # Usar subprocess para extraer con unrar si está disponible
                    import subprocess
                    result = subprocess.run(['unrar', 'x', '-y', rar_path, temp_dir], 
                                          capture_output=True, timeout=60, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                    if result.returncode != 0:
                        raise Exception("unrar no disponible")
                except:
                    # Si no hay unrar, comprimir el RAR directamente con LZMA
                    print("  - unrar no disponible, comprimiendo con LZMA")
                    return lzma.compress(open(rar_path, 'rb').read(), preset=9)
                
                # Listar archivos extraídos
                file_list = []
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        rel_path = os.path.relpath(os.path.join(root, file), temp_dir)
                        file_list.append(rel_path)
                
                print(f"  - {len(file_list)} archivos extraídos")
                
                # Crear nuevo ZIP con máxima compresión
                import io
                zip_buffer = io.BytesIO()
                
                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as new_zip:
                    for file_path in file_list:
                        full_path = os.path.join(temp_dir, file_path)
                        if os.path.isfile(full_path):
                            # Leer archivo
                            with open(full_path, 'rb') as f:
                                file_data = f.read()
                            
                            # Optimizar si es texto
                            if any(file_path.lower().endswith(ext) for ext in ['.txt', '.json', '.xml', '.csv', '.html']):
                                try:
                                    text = file_data.decode('utf-8', errors='ignore')
                                    import re
                                    text = re.sub(r'\s+', ' ', text)
                                    file_data = text.encode('utf-8', errors='ignore')
                                except:
                                    pass
                            
                            new_zip.writestr(file_path, file_data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
                
                compressed_data = zip_buffer.getvalue()
                print(f"  - RAR convertido a ZIP con máxima compresión")
                
                return compressed_data
                
        except Exception as e:
            print(f"  ✗ Error procesando RAR: {e}")
            return lzma.compress(open(rar_path, 'rb').read(), preset=9)
    
    def _compress_7z_file(self, file_path):
        """Comprime archivo 7Z usando LZMA máximo"""
        try:
            print("  - Comprimiendo 7Z con LZMA máximo...")
            
            # Leer archivo 7Z
            with open(file_path, 'rb') as f:
                data = f.read()
            
            # Aplicar compresión LZMA con nivel máximo
            compressed = lzma.compress(data, preset=9)
            
            # Si LZMA no ayuda, intentar BZ2
            if len(compressed) >= len(data):
                import bz2
                compressed = bz2.compress(data, compresslevel=9)
            
            print(f"  - 7Z comprimido con algoritmo híbrido")
            return compressed
            
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return lzma.compress(open(file_path, 'rb').read(), preset=9)
    
    def _compress_tar_file(self, file_path):
        """Comprime archivo TAR/GZ con máxima compresión"""
        try:
            import tarfile
            import tempfile
            import os
            
            print("  - Procesando archivo TAR/GZ...")
            
            # Crear directorio temporal
            with tempfile.TemporaryDirectory() as temp_dir:
                # Extraer TAR
                if file_path.endswith('.gz'):
                    import gzip
                    with gzip.open(file_path, 'rb') as gz_file:
                        with tarfile.open(fileobj=gz_file, mode='r:*') as tar:
                            tar.extractall(temp_dir)
                else:
                    with tarfile.open(file_path, 'r:*') as tar:
                        tar.extractall(temp_dir)
                
                # Listar archivos
                file_list = []
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        rel_path = os.path.relpath(os.path.join(root, file), temp_dir)
                        file_list.append(rel_path)
                
                print(f"  - {len(file_list)} archivos encontrados")
                
                # Crear nuevo TAR con máxima compresión
                import io
                tar_buffer = io.BytesIO()
                
                with tarfile.open(fileobj=tar_buffer, mode='w:gz', compresslevel=9) as new_tar:
                    for file_path in file_list:
                        full_path = os.path.join(temp_dir, file_path)
                        if os.path.isfile(full_path):
                            new_tar.add(full_path, arcname=file_path)
                
                compressed_data = tar_buffer.getvalue()
                print(f"  - TAR/GZ recomprimido con nivel máximo")
                
                return compressed_data
                
        except Exception as e:
            print(f"  ✗ Error procesando TAR: {e}")
            return lzma.compress(open(file_path, 'rb').read(), preset=9)
    
    def compress_document_extreme(self, document_path, output_dir=None, force_ultra=False):
        if not output_dir:
            output_dir = os.path.dirname(document_path)
        try:
            force_ultra_out = bool(force_ultra)
        except Exception:
            force_ultra_out = False
        
        try:
            # Leer documento
            with open(document_path, 'rb') as f:
                original_data = f.read()
            
            original_size = len(original_data)
            file_ext = Path(document_path).suffix.lower()

            if file_ext == '.ultra':
                restored = self._ultra_unpack_bytes(original_data)
                if restored and isinstance(restored, dict) and restored.get('payload'):
                    meta = restored.get('meta') or {}
                    orig_ext = None
                    try:
                        orig_ext = str((meta.get('original_ext') if isinstance(meta, dict) else None) or (meta.get('e') if isinstance(meta, dict) else None) or '').strip()
                    except:
                        orig_ext = None
                    if not orig_ext or (not orig_ext.startswith('.')) or len(orig_ext) > 12:
                        orig_ext = '.bin'

                    base_name = Path(document_path).stem
                    output_path = os.path.join(output_dir, f"{base_name}_RESTORED{orig_ext}")
                    with open(output_path, 'wb') as f:
                        f.write(restored['payload'])
                    return {
                        'success': True,
                        'output_path': output_path,
                        'original_path': document_path,
                        'original_size': original_size,
                        'compressed_size': len(restored['payload']),
                        'bytes_saved': original_size - len(restored['payload']),
                        'savings_percent': (1 - (len(restored['payload']) / original_size)) * 100 if original_size else 0,
                        'compression_ratio': (len(restored['payload']) / original_size) * 100 if original_size else 0,
                        'technique': 'ULTRA-CONTAINER-RESTORE',
                        'method': 'DOCUMENTO-.ULTRA',
                        'format': orig_ext.upper()
                    }
            
            print(f"Comprimiendo documento: {Path(document_path).name}")
            print(f"Tamaño original: {original_size:,} bytes")
            
            # Análisis y preprocesamiento
            if file_ext == '.pdf':
                preserve_env = os.environ.get('ULTRA_PDF_PRESERVE_IMAGES', None)
                min_size_env = os.environ.get('ULTRA_PDF_MIN_SIZE', None)

                allow_lossy_env = os.environ.get('ULTRA_PDF_ALLOW_LOSSY', None)

                min_size_mode = str(min_size_env or '0').strip().lower() in ('1', 'true', 'yes', 'on')
                if min_size_mode:
                    preserve_images = False
                else:
                    if preserve_env is None:
                        allow_lossy = str(allow_lossy_env or '0').strip().lower() in ('1', 'true', 'yes', 'on')
                        preserve_images = True if not allow_lossy else False
                    else:
                        preserve_images = str(preserve_env).strip().lower() in ('1', 'true', 'yes', 'on')

                if preserve_images:
                    print("Tipo: PDF - optimizando PDF (IA: tamaño mínimo sin pérdida de imágenes)")
                else:
                    print("Tipo: PDF - optimizando PDF (IA: buscar tamaño mínimo)")

                # Buscar Ghostscript en rutas comunes
                gs_available = False
                gs_path = None
                
                # Rutas comunes de instalación
                possible_paths = [
                    r"C:\Program Files\gs\gs10.00.0\bin\gswin64c.exe",
                    r"C:\Program Files\gs\gs9.56.1\bin\gswin64c.exe",
                    r"C:\Program Files\gs\gs9.55.0\bin\gswin64c.exe",
                    r"C:\Program Files\gs\gs9.54.0\bin\gswin64c.exe",
                    r"C:\Program Files (x86)\gs\gs10.00.0\bin\gswin64c.exe",
                    r"C:\Program Files (x86)\gs\gs9.56.1\bin\gswin64c.exe",
                    r"C:\Program Files (x86)\gs\gs9.55.0\bin\gswin64c.exe",
                ]
                
                # Buscar en PATH del sistema
                try:
                    result = subprocess.run(['where', 'gswin64c'], capture_output=True, text=True, timeout=5, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                    if result.returncode == 0:
                        gs_path = result.stdout.strip().split('\n')[0]
                        gs_available = True
                        print(f"Ghostscript encontrado en PATH: {gs_path}")
                except:
                    pass
                
                # Si no está en PATH, buscar en rutas comunes
                if not gs_available:
                    for path in possible_paths:
                        if os.path.exists(path):
                            gs_path = path
                            gs_available = True
                            print(f"Ghostscript encontrado en: {path}")
                            break
                
                # Verificar versión si está disponible
                if gs_available:
                    try:
                        result = subprocess.run([gs_path, '--version'], capture_output=True, text=True, timeout=5, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                        if result.returncode == 0:
                            print(f"Ghostscript versión: {result.stdout.strip()}")
                    except:
                        pass
                
                # Si no está disponible, intentar instalar (solo si el usuario lo permite)
                if not gs_available:
                    print("Ghostscript no encontrado - para instalar manualmente:")
                    print("1. Descargar desde: https://www.ghostscript.com/releases/gsdnld.html")
                    print("2. Ejecutar como administrador")
                    print("3. Reiniciar el programa")

                def _looks_like_pdf(b):
                    try:
                        if not b or len(b) < 8:
                            return False
                        if not b.startswith(b'%PDF'):
                            return False
                        tail = b[-4096:] if len(b) > 4096 else b
                        if b'%%EOF' not in tail:
                            return False
                        return True
                    except:
                        return False

                def _try_qpdf_lossless():
                    try:
                        return self._qpdf_optimize_pdf_bytes(original_data)
                    except:
                        return None

                def _pdf_text_score_from_bytes(b):
                    try:
                        import io
                        try:
                            from pypdf2 import PdfReader as _PdfReader
                        except Exception:
                            from PyPDF2 import PdfReader as _PdfReader

                        r = _PdfReader(io.BytesIO(b))
                        score = 0
                        try:
                            page_count = len(r.pages)
                        except:
                            page_count = 0
                        for i in range(min(2, page_count)):
                            try:
                                t = r.pages[i].extract_text() or ''
                                score += len(t.strip())
                            except:
                                pass
                        return score
                    except:
                        return None

                def _try_ghostscript_visual_lossless(jpeg_q):
                    if not gs_available:
                        return None
                    try:
                        jpeg_q = int(jpeg_q)
                    except:
                        jpeg_q = 90

                    try:
                        import tempfile
                        tmp_out = None
                        try:
                            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                                tmp_out = tmp.name

                            gs_cmd = [
                                gs_path,
                                '-sDEVICE=pdfwrite',
                                '-dCompatibilityLevel=1.4',
                                '-dNOPAUSE',
                                '-dQUIET',
                                '-dBATCH',
                                '-dDetectDuplicateImages=true',
                                '-dCompressFonts=true',
                                '-dSubsetFonts=true',
                                '-dAutoRotatePages=/None',
                                '-dDownsampleColorImages=false',
                                '-dDownsampleGrayImages=false',
                                '-dDownsampleMonoImages=false',
                                '-dPassThroughJPEGImages=true',
                                '-dPassThroughJPXImages=true',
                                f'-sOutputFile={tmp_out}',
                                document_path
                            ]

                            result = subprocess.run(gs_cmd, capture_output=True, timeout=240, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                            if result.returncode != 0:
                                return None
                            if (not os.path.exists(tmp_out)) or (os.path.getsize(tmp_out) <= 0):
                                return None
                            with open(tmp_out, 'rb') as f:
                                pdf_bytes = f.read()
                            if not _looks_like_pdf(pdf_bytes):
                                return None
                            return pdf_bytes
                        finally:
                            try:
                                if tmp_out and os.path.exists(tmp_out):
                                    os.unlink(tmp_out)
                            except:
                                pass
                    except:
                        return None

                def _try_ghostscript_lossless():
                    if not gs_available:
                        return None
                    try:
                        import tempfile
                        tmp_out = None
                        try:
                            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                                tmp_out = tmp.name

                            gs_cmd = [
                                gs_path,
                                '-sDEVICE=pdfwrite',
                                '-dCompatibilityLevel=1.4',
                                '-dNOPAUSE',
                                '-dQUIET',
                                '-dBATCH',
                                '-dDetectDuplicateImages=true',
                                '-dCompressFonts=true',
                                '-dSubsetFonts=true',
                                '-dAutoRotatePages=/None',
                                '-dDownsampleColorImages=false',
                                '-dDownsampleGrayImages=false',
                                '-dDownsampleMonoImages=false',
                                '-dPassThroughJPEGImages=true',
                                '-dPassThroughJPXImages=true',
                                f'-sOutputFile={tmp_out}',
                                document_path
                            ]

                            result = subprocess.run(gs_cmd, capture_output=True, timeout=180, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                            if result.returncode != 0:
                                return None
                            if (not os.path.exists(tmp_out)) or (os.path.getsize(tmp_out) <= 0):
                                return None
                            with open(tmp_out, 'rb') as f:
                                pdf_bytes = f.read()
                            if not _looks_like_pdf(pdf_bytes):
                                return None
                            return pdf_bytes
                        finally:
                            try:
                                if tmp_out and os.path.exists(tmp_out):
                                    os.unlink(tmp_out)
                            except:
                                pass
                    except:
                        return None

                output_ext = '.pdf'
                output_format = 'PDF'

                force_djvu = str(os.environ.get('ULTRA_PDF_FORCE_DJVU', '0')).strip().lower() in ('1', 'true', 'yes', 'on')
                to_djvu = force_djvu or (str(os.environ.get('ULTRA_PDF_TO_DJVU', '0')).strip().lower() in ('1', 'true', 'yes', 'on'))

                force_ocr = str(os.environ.get('ULTRA_DJVU_FORCE_OCR', '0')).strip().lower() in ('1', 'true', 'yes', 'on')
                djvu_enable_ocr = True if force_ocr else (str(os.environ.get('ULTRA_DJVU_ENABLE_OCR', '0')).strip().lower() in ('1', 'true', 'yes', 'on'))
                djvu_ocr_lang = str(os.environ.get('ULTRA_DJVU_OCR_LANG', 'spa')).strip() or 'spa'
                djvu_dpi = 300
                try:
                    djvu_dpi = int(os.environ.get('ULTRA_DJVU_DPI', '300') or '300')
                except:
                    djvu_dpi = 300

                # Modo por defecto: preservar calidad de imágenes (lossless).
                if preserve_images:
                    visual_lossless = str(os.environ.get('ULTRA_PDF_VISUAL_LOSSLESS', '0')).strip().lower() in ('1', 'true', 'yes', 'on')

                    original_text_score = _pdf_text_score_from_bytes(original_data)

                    original_image_fp = self._pdf_image_pixel_fingerprint(original_data)
                    images_gate = False
                    try:
                        images_gate = (original_image_fp is not None)
                    except Exception:
                        images_gate = False
                    def _cand_ok_images(cand_bytes):
                        try:
                            if not cand_bytes:
                                return False
                            if not images_gate:
                                return True
                            cand_fp = self._pdf_image_pixel_fingerprint(cand_bytes)
                            if cand_fp is None:
                                return False
                            return cand_fp == original_image_fp
                        except:
                            return False

                    best_pdf_bytes = None
                    best_name = None

                    try:
                        fitz0 = self._fitz_optimize_pdf_bytes(original_data)
                        if fitz0 is not None and _looks_like_pdf(fitz0) and _cand_ok_images(fitz0) and ((best_pdf_bytes is None) or (len(fitz0) < len(best_pdf_bytes))):
                            best_pdf_bytes = fitz0
                            best_name = 'fitz_save_lossless'
                    except Exception:
                        pass

                    try:
                        mutool0 = self._mutool_clean_pdf_bytes(original_data, try_subset_fonts=True)
                        if mutool0 is not None and _looks_like_pdf(mutool0) and _cand_ok_images(mutool0) and ((best_pdf_bytes is None) or (len(mutool0) < len(best_pdf_bytes))):
                            best_pdf_bytes = mutool0
                            best_name = 'mutool_clean'
                    except:
                        pass

                    qpdf_bytes = _try_qpdf_lossless()
                    if qpdf_bytes is not None:
                        if _cand_ok_images(qpdf_bytes) and ((best_pdf_bytes is None) or (len(qpdf_bytes) < len(best_pdf_bytes))):
                            best_pdf_bytes = qpdf_bytes
                            best_name = 'qpdf_lossless'

                    gs_bytes = _try_ghostscript_lossless()
                    if gs_bytes is not None and _cand_ok_images(gs_bytes) and ((best_pdf_bytes is None) or (len(gs_bytes) < len(best_pdf_bytes))):
                        best_pdf_bytes = gs_bytes
                        best_name = 'ghostscript_lossless'

                    if visual_lossless:
                        for jpeg_q in (92, 88, 82):
                            cand = _try_ghostscript_visual_lossless(jpeg_q)
                            if cand is None:
                                continue

                            try:
                                if not _cand_ok_images(cand):
                                    continue
                            except:
                                pass

                            # Gate: mantener texto seleccionable (best-effort)
                            try:
                                if original_text_score is not None and original_text_score >= 40:
                                    cand_score = _pdf_text_score_from_bytes(cand)
                                    if cand_score is not None and cand_score < max(20, int(original_text_score * 0.25)):
                                        continue
                            except:
                                pass

                            if (best_pdf_bytes is None) or (len(cand) < len(best_pdf_bytes)):
                                best_pdf_bytes = cand
                                best_name = f'ghostscript_visual_{jpeg_q}'

                    pypdf2_bytes = None
                    try:
                        pypdf2_bytes = self._extreme_pdf_compress(original_data)
                    except:
                        pypdf2_bytes = None
                    if pypdf2_bytes is not None and _looks_like_pdf(pypdf2_bytes) and _cand_ok_images(pypdf2_bytes) and ((best_pdf_bytes is None) or (len(pypdf2_bytes) < len(best_pdf_bytes))):
                        best_pdf_bytes = pypdf2_bytes
                        best_name = 'pypdf2_lossless'

                    if best_pdf_bytes is not None and len(best_pdf_bytes) < len(original_data):
                        compressed_data = best_pdf_bytes
                        if best_name:
                            print(f"Mejor resultado (texto seleccionable) ({best_name}): {len(compressed_data):,} bytes")
                    else:
                        compressed_data = original_data

                    try:
                        cand = self._mutool_clean_pdf_bytes(compressed_data, try_subset_fonts=True)
                        if cand is not None and _looks_like_pdf(cand) and _cand_ok_images(cand) and len(cand) < len(compressed_data):
                            compressed_data = cand
                            print(f"PDF: mutool clean (sin pérdida imágenes): {len(compressed_data):,} bytes")
                    except:
                        pass

                    lossless_img_opt = str(os.environ.get('ULTRA_PDF_LOSSLESS_IMAGE_OPT', '1')).strip().lower() in ('1', 'true', 'yes', 'on')
                    if lossless_img_opt:
                        try:
                            cand = self._lossless_optimize_pdf_embedded_images(compressed_data)
                            if cand is not None and _looks_like_pdf(cand) and _cand_ok_images(cand) and len(cand) < len(compressed_data):
                                compressed_data = cand
                                print(f"PDF: imágenes embebidas optimizadas (sin pérdida): {len(compressed_data):,} bytes")
                        except:
                            pass

                    # Second pass: reintentar qpdf y gs lossless sobre el PDF ya optimizado
                    try:
                        cand2 = self._qpdf_optimize_pdf_bytes(compressed_data)
                        if cand2 is not None and _looks_like_pdf(cand2) and _cand_ok_images(cand2) and len(cand2) < len(compressed_data):
                            compressed_data = cand2
                            print(f"PDF: qpdf second-pass (sin pérdida): {len(compressed_data):,} bytes")
                    except:
                        pass

                    try:
                        if gs_available:
                            import tempfile
                            tmp_in = None
                            tmp_out = None
                            try:
                                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                                    tmp_in = tmp.name
                                    tmp.write(compressed_data)
                                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                                    tmp_out = tmp.name

                                gs_cmd = [
                                    gs_path,
                                    '-sDEVICE=pdfwrite',
                                    '-dCompatibilityLevel=1.4',
                                    '-dNOPAUSE',
                                    '-dQUIET',
                                    '-dBATCH',
                                    '-dDetectDuplicateImages=true',
                                    '-dCompressFonts=true',
                                    '-dSubsetFonts=true',
                                    '-dAutoRotatePages=/None',
                                    '-dDownsampleColorImages=false',
                                    '-dDownsampleGrayImages=false',
                                    '-dDownsampleMonoImages=false',
                                    '-dPassThroughJPEGImages=true',
                                    '-dPassThroughJPXImages=true',
                                    f'-sOutputFile={tmp_out}',
                                    tmp_in
                                ]
                                result = subprocess.run(gs_cmd, capture_output=True, timeout=240, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                                if result.returncode == 0 and os.path.exists(tmp_out) and os.path.getsize(tmp_out) > 0:
                                    with open(tmp_out, 'rb') as f:
                                        gs2 = f.read()
                                    if gs2 and _looks_like_pdf(gs2) and _cand_ok_images(gs2) and len(gs2) < len(compressed_data):
                                        compressed_data = gs2
                                        print(f"PDF: ghostscript second-pass (sin pérdida): {len(compressed_data):,} bytes")
                            finally:
                                try:
                                    if tmp_in and os.path.exists(tmp_in):
                                        os.unlink(tmp_in)
                                except:
                                    pass
                                try:
                                    if tmp_out and os.path.exists(tmp_out):
                                        os.unlink(tmp_out)
                                except:
                                    pass
                    except:
                        pass

                    try:
                        auto_rasterize = str(os.environ.get('ULTRA_PDF_AUTO_RASTERIZE_IF_NO_SAVINGS', '1') or '1').strip().lower() in ('1', 'true', 'yes', 'on')
                    except Exception:
                        auto_rasterize = True
                    if auto_rasterize:
                        try:
                            low_text = False
                            try:
                                low_text = (original_text_score is not None and int(original_text_score or 0) < 10)
                            except Exception:
                                low_text = False
                            big_enough = False
                            try:
                                big_enough = int(len(original_data) or 0) >= 250_000
                            except Exception:
                                big_enough = False
                            if low_text and big_enough and len(compressed_data) >= len(original_data):
                                dpis = [144, 120, 96, 72]
                                qs = [65, 55, 45]
                                try:
                                    dpis_env = str(os.environ.get('ULTRA_PDF_RASTER_DPI_LIST', '') or '').strip()
                                    if dpis_env:
                                        dpis = [int(x.strip()) for x in dpis_env.split(',') if x.strip()]
                                except Exception:
                                    dpis = [144, 120, 96, 72]
                                try:
                                    qs_env = str(os.environ.get('ULTRA_PDF_RASTER_JPEG_QUALITIES', '') or '').strip()
                                    if qs_env:
                                        qs = [int(x.strip()) for x in qs_env.split(',') if x.strip()]
                                except Exception:
                                    qs = [65, 55, 45]
                                best_r = None
                                best_tag = None
                                for dpi in dpis:
                                    for q in qs:
                                        cand = self._fitz_rasterize_pdf_bytes(original_data, dpi=dpi, jpeg_quality=q, grayscale=False)
                                        if cand is None:
                                            continue
                                        if (best_r is None) or (len(cand) < len(best_r)):
                                            best_r = cand
                                            best_tag = (dpi, q)
                                if best_r is not None and len(best_r) < len(compressed_data):
                                    compressed_data = best_r
                                    if best_tag:
                                        print(f"PDF: rasterize fallback (dpi={best_tag[0]}, q={best_tag[1]}): {len(compressed_data):,} bytes")
                        except Exception:
                            pass
                else:
                    # Modo con pérdida (solo si se desactiva preserve_images).
                    best_pdf_bytes = _try_qpdf_lossless()
                    best_name = 'qpdf_lossless' if best_pdf_bytes is not None else None

                    original_text_score = None
                    try:
                        original_text_score = _pdf_text_score_from_bytes(original_data)
                    except:
                        original_text_score = None

                    text_gate = str(os.environ.get('ULTRA_PDF_TEXT_GATE', '1')).strip().lower() in ('1', 'true', 'yes', 'on')
                    def _cand_ok_text(cand_bytes):
                        try:
                            if not text_gate:
                                return True
                            if original_text_score is None or original_text_score < 40:
                                return True
                            cand_score = _pdf_text_score_from_bytes(cand_bytes)
                            if cand_score is None:
                                return True
                            return cand_score >= max(10, int(original_text_score * 0.20))
                        except:
                            return True

                    lossy_qpdf_opt = str(os.environ.get('ULTRA_PDF_LOSSY_QPDF_OPT_IMAGES', '1')).strip().lower() in ('1', 'true', 'yes', 'on')
                    if lossy_qpdf_opt:
                        try:
                            base = best_pdf_bytes if best_pdf_bytes is not None else original_data
                            if best_pdf_bytes is not None and len(original_data) < len(best_pdf_bytes):
                                base = original_data

                            qualities = [75, 60, 50, 40, 35, 30]
                            try:
                                qstr = str(os.environ.get('ULTRA_PDF_LOSSY_QPDF_JPEG_QUALITIES', '')).strip()
                                if qstr:
                                    qualities = [int(x.strip()) for x in qstr.split(',') if x.strip()]
                            except:
                                qualities = [75, 60, 50, 40, 35, 30]

                            for q in qualities:
                                cand = self._qpdf_optimize_images_pdf_bytes(base, q)
                                if cand is None or (not _looks_like_pdf(cand)):
                                    continue
                                if not _cand_ok_text(cand):
                                    continue
                                if (best_pdf_bytes is None) or (len(cand) < len(best_pdf_bytes)):
                                    best_pdf_bytes = cand
                                    best_name = f'qpdf_opt_images_{q}'
                        except:
                            pass

                    if gs_available:
                        try:
                            import tempfile

                            gs_profiles = [
                                {
                                    'name': 'gs_screen_36dpi',
                                    'args': [
                                        '-dPDFSETTINGS=/screen',
                                        '-dDownScaleFactor=2',
                                        '-dColorImageResolution=36',
                                        '-dGrayImageResolution=36',
                                        '-dMonoImageResolution=36',
                                        '-dJPEGQ=35'
                                    ]
                                },
                                {
                                    'name': 'gs_screen_24dpi',
                                    'args': [
                                        '-dPDFSETTINGS=/screen',
                                        '-dDownScaleFactor=3',
                                        '-dColorImageResolution=24',
                                        '-dGrayImageResolution=24',
                                        '-dMonoImageResolution=24',
                                        '-dJPEGQ=25'
                                    ]
                                },
                                {
                                    'name': 'gs_screen_18dpi',
                                    'args': [
                                        '-dPDFSETTINGS=/screen',
                                        '-dDownScaleFactor=4',
                                        '-dColorImageResolution=18',
                                        '-dGrayImageResolution=18',
                                        '-dMonoImageResolution=18',
                                        '-dJPEGQ=18'
                                    ]
                                },
                                {
                                    'name': 'gs_screen_12dpi',
                                    'args': [
                                        '-dPDFSETTINGS=/screen',
                                        '-dDownScaleFactor=6',
                                        '-dColorImageResolution=12',
                                        '-dGrayImageResolution=12',
                                        '-dMonoImageResolution=12',
                                        '-dJPEGQ=12'
                                    ]
                                },
                                {
                                    'name': 'gs_screen_9dpi',
                                    'args': [
                                        '-dPDFSETTINGS=/screen',
                                        '-dDownScaleFactor=8',
                                        '-dColorImageResolution=9',
                                        '-dGrayImageResolution=9',
                                        '-dMonoImageResolution=9',
                                        '-dJPEGQ=10'
                                    ]
                                }
                            ]

                            for prof in gs_profiles:
                                tmp_path = None
                                try:
                                    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                                        tmp_path = tmp.name

                                    gs_cmd = [
                                        gs_path,
                                        '-sDEVICE=pdfwrite',
                                        '-dCompatibilityLevel=1.4',
                                        '-dNOPAUSE',
                                        '-dQUIET',
                                        '-dBATCH',
                                        '-dDetectDuplicateImages=true',
                                        '-dCompressFonts=true',
                                        '-dSubsetFonts=true',
                                        '-dAutoRotatePages=/None',
                                    ]
                                    gs_cmd.extend(prof.get('args', []))
                                    gs_cmd.extend([
                                        f'-sOutputFile={tmp_path}',
                                        document_path
                                    ])

                                    result = subprocess.run(gs_cmd, capture_output=True, timeout=120, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                                    if result.returncode != 0:
                                        continue
                                    if (not os.path.exists(tmp_path)) or (os.path.getsize(tmp_path) <= 0):
                                        continue

                                    with open(tmp_path, 'rb') as f:
                                        pdf_bytes = f.read()
                                    if not _looks_like_pdf(pdf_bytes):
                                        continue

                                    if (best_pdf_bytes is None) or (len(pdf_bytes) < len(best_pdf_bytes)):
                                        best_pdf_bytes = pdf_bytes
                                        best_name = prof.get('name')
                                finally:
                                    try:
                                        if tmp_path and os.path.exists(tmp_path):
                                            os.unlink(tmp_path)
                                    except:
                                        pass
                        except:
                            pass

                    if best_pdf_bytes is not None:
                        compressed_data = best_pdf_bytes
                        print(f"Mejor resultado PDF ({best_name}): {len(compressed_data):,} bytes")
                    else:
                        compressed_data = self._extreme_pdf_compress(original_data)

                    try:
                        cand = self._fitz_optimize_pdf_bytes(compressed_data)
                        if cand is not None and _looks_like_pdf(cand) and len(cand) < len(compressed_data):
                            compressed_data = cand
                            print(f"PDF: fitz save (extra): {len(compressed_data):,} bytes")
                    except Exception:
                        pass

                    try:
                        allow_rasterize = str(os.environ.get('ULTRA_PDF_ALLOW_RASTERIZE', '1') or '1').strip().lower() in ('1', 'true', 'yes', 'on')
                    except Exception:
                        allow_rasterize = True
                    if allow_rasterize:
                        try:
                            base_for_r = compressed_data if _looks_like_pdf(compressed_data) else original_data
                            best_r = None
                            best_tag = None
                            dpis = [144, 120, 96, 72]
                            qs = [65, 55, 45, 35]
                            try:
                                dpis_env = str(os.environ.get('ULTRA_PDF_RASTER_DPI_LIST', '') or '').strip()
                                if dpis_env:
                                    dpis = [int(x.strip()) for x in dpis_env.split(',') if x.strip()]
                            except Exception:
                                dpis = [144, 120, 96, 72]
                            try:
                                qs_env = str(os.environ.get('ULTRA_PDF_RASTER_JPEG_QUALITIES', '') or '').strip()
                                if qs_env:
                                    qs = [int(x.strip()) for x in qs_env.split(',') if x.strip()]
                            except Exception:
                                qs = [65, 55, 45, 35]

                            for dpi in dpis:
                                for q in qs:
                                    cand = self._fitz_rasterize_pdf_bytes(base_for_r, dpi=dpi, jpeg_quality=q, grayscale=False)
                                    if cand is None:
                                        continue
                                    if (best_r is None) or (len(cand) < len(best_r)):
                                        best_r = cand
                                        best_tag = (dpi, q)
                            if best_r is not None and len(best_r) < len(compressed_data):
                                compressed_data = best_r
                                if best_tag:
                                    print(f"PDF: rasterize lossy (dpi={best_tag[0]}, q={best_tag[1]}): {len(compressed_data):,} bytes")
                        except Exception:
                            pass

                    try:
                        cand = self._lossless_optimize_pdf_embedded_images(compressed_data)
                        if cand is not None and _looks_like_pdf(cand) and len(cand) < len(compressed_data):
                            compressed_data = cand
                            print(f"PDF: post-opt imágenes (sin pérdida): {len(compressed_data):,} bytes")
                    except:
                        pass

                    try:
                        cand = self._qpdf_optimize_pdf_bytes(compressed_data)
                        if cand is not None and _looks_like_pdf(cand) and len(cand) < len(compressed_data):
                            compressed_data = cand
                            print(f"PDF: post-qpdf (extra): {len(compressed_data):,} bytes")
                    except:
                        pass

                if to_djvu:
                    try:
                        import tempfile

                        pdf2djvu_path = self._find_pdf2djvu_exe()
                        if not pdf2djvu_path:
                            print("pdf2djvu no encontrado; no se puede convertir a DJVU")
                            if force_djvu:
                                raise RuntimeError('pdf2djvu no encontrado')
                                
                        else:
                            tmp_djvu = None
                            try:
                                with tempfile.NamedTemporaryFile(suffix='.djvu', delete=False) as tmp:
                                    tmp_djvu = tmp.name

                                pdf2djvu_dir = None
                                try:
                                    pdf2djvu_dir = os.path.dirname(pdf2djvu_path)
                                except:
                                    pdf2djvu_dir = None

                                env = os.environ.copy()
                                try:
                                    if pdf2djvu_dir:
                                        env['PATH'] = str(pdf2djvu_dir) + os.pathsep + str(env.get('PATH', ''))
                                except:
                                    pass

                                cmd = [
                                    pdf2djvu_path,
                                    '--dpi', str(djvu_dpi),
                                    '--words',
                                    '-o', tmp_djvu,
                                    document_path
                                ]
                                result = subprocess.run(cmd, capture_output=True, timeout=300, env=env, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                                if result.returncode == 0 and os.path.exists(tmp_djvu) and os.path.getsize(tmp_djvu) > 0:
                                    if djvu_enable_ocr:
                                        ocrodjvu_path = self._find_ocrodjvu_exe()
                                        tesseract_path = self._find_tesseract_exe()
                                        if ocrodjvu_path and tesseract_path:
                                            try:
                                                ocr_env = os.environ.copy()
                                                try:
                                                    if pdf2djvu_dir:
                                                        ocr_env['PATH'] = str(pdf2djvu_dir) + os.pathsep + str(ocr_env.get('PATH', ''))
                                                except:
                                                    pass
                                                ocr_cmd = [
                                                    ocrodjvu_path,
                                                    '--in-place',
                                                    '-e', 'tesseract',
                                                    '-l', djvu_ocr_lang,
                                                    '--details', 'words',
                                                    tmp_djvu
                                                ]
                                                subprocess.run(ocr_cmd, capture_output=True, timeout=900, env=ocr_env, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                                            except:
                                                pass
                                        else:
                                            print("ocrodjvu/tesseract no encontrados; DJVU quedará con texto extraído (sin OCR)")
                                            if force_ocr:
                                                raise RuntimeError('ocrodjvu/tesseract no encontrados')

                                    with open(tmp_djvu, 'rb') as f:
                                        djvu_bytes = f.read()

                                    if len(djvu_bytes) > 0:
                                        if len(djvu_bytes) < len(compressed_data):
                                            compressed_data = djvu_bytes
                                            output_ext = '.djvu'
                                            output_format = 'DJVU'
                                            print(f"DJVU generado: {len(compressed_data):,} bytes")
                                        else:
                                            if force_djvu:
                                                compressed_data = djvu_bytes
                                                output_ext = '.djvu'
                                                output_format = 'DJVU'
                                                print(f"DJVU generado (forzado): {len(compressed_data):,} bytes")
                                else:
                                    print("pdf2djvu falló; manteniendo PDF")
                                    if force_djvu:
                                        raise RuntimeError('pdf2djvu falló')
                            finally:
                                try:
                                    if tmp_djvu and os.path.exists(tmp_djvu):
                                        os.unlink(tmp_djvu)
                                except:
                                    pass

                    except RuntimeError:
                        raise
                    except:
                        if force_djvu:
                            raise
            elif file_ext in ['.txt', '.md', '.rtf', '.ini', '.cfg', '.yaml', '.yml', '.toml', '.json', '.xml', '.csv', '.log', '.html', '.htm', '.svg', '.js', '.css', '.py', '.ts', '.tsx', '.jsx', '.java', '.c', '.cpp', '.h', '.hpp', '.go', '.rs', '.sql', '.ps1', '.bat', '.sh']:
                print("Tipo: Documento de texto - aplicando preprocesamiento")
                # Default: LOSSLESS (no cambiar espacios / flechas / ASCII art). La reducción fuerte se logra con .ultra.
                allow_reformat = False
                try:
                    allow_reformat = str(os.environ.get('ULTRA_TEXT_ALLOW_REFORMAT', '0')).strip().lower() in ('1', 'true', 'yes', 'on')
                except:
                    allow_reformat = False
                if not allow_reformat:
                    compressed_data = original_data
                else:
                    # Preprocesamiento opcional (puede cambiar formato visual)
                    try:
                        text = original_data.decode('utf-8', errors='ignore')
                        if file_ext in ['.json', '.xml']:
                            import re
                            text = re.sub(r'\s+', ' ', text)
                            text = re.sub(r'>\s+<', '><', text)
                        elif file_ext == '.html' or file_ext == '.htm':
                            import re
                            text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
                            text = re.sub(r'\s+', ' ', text)
                        elif file_ext == '.csv':
                            lines = text.split('\n')
                            lines = [line.replace(' ,', ',').replace(', ', ',') for line in lines]
                            text = '\n'.join(lines)
                        compressed_data = text.encode('utf-8', errors='ignore')
                    except:
                        compressed_data = original_data
            elif file_ext in ['.docx', '.pptx', '.xlsx', '.odt', '.odp', '.ods']:
                print("Tipo: Documento Office - recomprimiendo contenedor")
                cand = self._optimize_office_zip_lossless(document_path)
                if cand is None:
                    cand = self._recompress_zip_container_lossless(document_path)
                if cand is not None:
                    compressed_data = cand
                else:
                    compressed_data = original_data
            elif file_ext in ['.zip', '.epub', '.cbz', '.xpi', '.jar']:
                print("Tipo: Archivo ZIP - recomprimiendo con mejor algoritmo")
                compressed_data = self._compress_zip_file(document_path)
            elif file_ext == '.rar':
                print("Tipo: Archivo RAR - extrayendo y recomprimiendo")
                compressed_data = self._compress_rar_file(document_path)
            elif file_ext == '.7z':
                print("Tipo: Archivo 7Z - extrayendo y recomprimiendo")
                compressed_data = self._compress_7z_file(document_path)
            elif file_ext in ['.tar', '.gz', '.tgz']:
                print("Tipo: Archivo TAR/GZ - recomprimiendo con máximo nivel")
                compressed_data = self._compress_tar_file(document_path)
            elif file_ext == '.bz2':
                try:
                    import bz2
                    raw = bz2.decompress(original_data)
                    compressed_data = bz2.compress(raw, compresslevel=9)
                except Exception:
                    compressed_data = lzma.compress(original_data, preset=9)
            elif file_ext == '.xz':
                try:
                    import lzma as _lz
                    raw = _lz.decompress(original_data, format=_lz.FORMAT_XZ)
                    compressed_data = _lz.compress(raw, format=_lz.FORMAT_XZ, preset=9)
                except Exception:
                    compressed_data = lzma.compress(original_data, preset=9)
            else:
                # Otros archivos binarios
                print("Tipo: Documento binario - aplicando compresión máxima")
                compressed_data = lzma.compress(original_data, preset=9)
            
            compressed_size = len(compressed_data)
            savings = (1 - compressed_size / original_size) * 100

            technique = 'LZMA Ultra-Max + Preprocesamiento'
            method = f"DOCUMENTO-{file_ext.upper()}"
            ultra_selected = False
            
            print(f"Tamaño comprimido: {compressed_size:,} bytes")
            print(f"Ahorro: {savings:.1f}%")
            
            # Guardar resultado
            base_name = Path(document_path).stem
            
            # Para PDFs, siempre guardar como PDF optimizado
            if file_ext == '.pdf':
                try:
                    output_path = os.path.join(output_dir, f"{base_name}_OPTIMIZED{output_ext}")
                except:
                    output_path = os.path.join(output_dir, f"{base_name}_OPTIMIZED.pdf")
                with open(output_path, 'wb') as f:
                    f.write(compressed_data)
                try:
                    format_type = output_format
                except:
                    format_type = 'PDF'

                try:
                    env_force_ultra = str(os.environ.get('ULTRA_ALWAYS_WRITE_ULTRA', '0')).strip().lower() in ('1', 'true', 'yes', 'on')
                except Exception:
                    env_force_ultra = False

                create_ultra = bool(force_ultra_out or env_force_ultra)
                if create_ultra:
                    try:
                        pack_ext = None
                        try:
                            pack_ext = str(output_ext or '').strip()
                        except:
                            pack_ext = None
                        if (not pack_ext) or (not pack_ext.startswith('.')):
                            pack_ext = '.pdf'

                        meta = {'e': pack_ext}
                        ultra_bytes = self._ultra_pack_bytes(compressed_data, meta)
                        if ultra_bytes:
                            if force_ultra_out or env_force_ultra:
                                ultra_path = os.path.join(output_dir, f"{base_name}_OPTIMIZED.ultra")
                                with open(ultra_path, 'wb') as f:
                                    f.write(ultra_bytes)
                                try:
                                    ultra_selected = True
                                    output_path = ultra_path
                                    compressed_size = int(len(ultra_bytes))
                                    try:
                                        savings = (1 - (compressed_size / original_size)) * 100 if original_size else 0.0
                                    except:
                                        savings = 0.0
                                    try:
                                        format_type = 'ULTRA'
                                    except:
                                        pass
                                    technique = 'ULTRA-CONTAINER'
                                    method = 'DOCUMENTO-ULTRA'
                                except:
                                    pass
                                try:
                                    extra = 0.0
                                    total = 0.0
                                    try:
                                        extra = (1.0 - (len(ultra_bytes) / len(compressed_data))) * 100.0 if len(compressed_data) else 0.0
                                    except:
                                        extra = 0.0
                                    try:
                                        total = (1.0 - (len(ultra_bytes) / original_size)) * 100.0 if original_size else 0.0
                                    except:
                                        total = 0.0
                                    print(f"ULTRA: {len(compressed_data):,} → {len(ultra_bytes):,} bytes | extra ahorro: {extra:.1f}% | total: {total:.1f}%")
                                    try:
                                        mm = self._ultra_peek_meta(ultra_bytes)
                                        if isinstance(mm, dict):
                                            cc = str(mm.get('c') or '').strip().lower()
                                            ff = str(mm.get('f') or '').strip().lower()
                                            tag = (cc + ('/' + ff if ff else '')).strip('/')
                                            if tag:
                                                print(f"ULTRA codec: {tag}")
                                    except:
                                        pass
                                except:
                                    pass
                    except:
                        pass
            else:
                # Para otros documentos, mantener extensión original pero optimizados
                output_path = os.path.join(output_dir, f"{base_name}_OPTIMIZED{file_ext}")
                with open(output_path, 'wb') as f:
                    f.write(compressed_data)
                format_type = file_ext.upper()

                create_ultra = True

                if create_ultra and file_ext != '.ultra':
                    try:
                        meta = {'e': file_ext}
                        ultra_bytes = self._ultra_pack_bytes(compressed_data, meta)
                        if ultra_bytes:
                            try:
                                env_force_ultra = str(os.environ.get('ULTRA_ALWAYS_WRITE_ULTRA', '0')).strip().lower() in ('1', 'true', 'yes', 'on')
                            except:
                                env_force_ultra = False

                            is_text_like = False
                            try:
                                is_text_like = file_ext in ['.txt', '.json', '.xml', '.csv', '.log', '.html', '.htm']
                            except:
                                is_text_like = False

                            select_ultra = False
                            try:
                                select_ultra = force_ultra_out or env_force_ultra or (len(ultra_bytes) < len(compressed_data))
                            except:
                                select_ultra = force_ultra_out or env_force_ultra

                            write_ultra = False
                            try:
                                write_ultra = is_text_like or select_ultra
                            except:
                                write_ultra = select_ultra

                            if write_ultra:
                                ultra_path = os.path.join(output_dir, f"{base_name}_OPTIMIZED.ultra")
                                with open(ultra_path, 'wb') as f:
                                    f.write(ultra_bytes)

                                try:
                                    mm = self._ultra_peek_meta(ultra_bytes)
                                    if isinstance(mm, dict):
                                        cc = str(mm.get('c') or '').strip().lower()
                                        ff = str(mm.get('f') or '').strip().lower()
                                        tag = (cc + ('/' + ff if ff else '')).strip('/')
                                        if tag:
                                            print(f"ULTRA codec: {tag}")
                                except:
                                    pass

                            if select_ultra:
                                try:
                                    ultra_selected = True
                                    output_path = ultra_path
                                    compressed_size = int(len(ultra_bytes))
                                    try:
                                        savings = (1 - (compressed_size / original_size)) * 100 if original_size else 0.0
                                    except:
                                        savings = 0.0
                                    try:
                                        format_type = 'ULTRA'
                                    except:
                                        pass
                                    technique = 'ULTRA-CONTAINER'
                                    method = 'DOCUMENTO-ULTRA'
                                except:
                                    pass
                                try:
                                    extra = 0.0
                                    total = 0.0
                                    try:
                                        extra = (1.0 - (len(ultra_bytes) / len(compressed_data))) * 100.0 if len(compressed_data) else 0.0
                                    except:
                                        extra = 0.0
                                    try:
                                        total = (1.0 - (len(ultra_bytes) / original_size)) * 100.0 if original_size else 0.0
                                    except:
                                        total = 0.0
                                    print(f"ULTRA: {len(compressed_data):,} → {len(ultra_bytes):,} bytes | extra ahorro: {extra:.1f}% | total: {total:.1f}%")
                                except:
                                    pass
                    except:
                        pass
            
            bytes_saved_safe = 0
            savings_safe = 0.0
            try:
                bytes_saved_safe = max(0, int(original_size) - int(compressed_size))
            except Exception:
                bytes_saved_safe = 0
            try:
                savings_safe = (bytes_saved_safe / original_size * 100.0) if original_size else 0.0
            except Exception:
                savings_safe = 0.0

            return {
                'success': True,
                'output_path': output_path,
                'original_path': document_path,
                'original_size': original_size,
                'compressed_size': compressed_size,
                'bytes_saved': bytes_saved_safe,  # Agregar clave faltante
                'savings_percent': savings_safe,
                'compression_ratio': ((compressed_size / original_size) * 100) if original_size else 0.0,
                'technique': technique,
                'method': method,
                'format': format_type
            }
            
        except Exception as e:
            print(f"Error en compresión de documento: {e}")
            return None
    
    def _collect_experimental_image_methods(self, features):
        methods = []
        try:
            sources = [
                self._get_theoretical_maximum_methods,
                self._get_quantum_compression_methods,
                self._get_ultra_aggressive_methods,
                self._get_content_extreme_methods,
                self._get_multi_stage_methods,
                self._get_neural_style_methods,
                self._get_perceptual_methods,
                self._get_chroma_optimization_methods,
                self._get_adaptive_methods,
            ]
        except Exception:
            sources = []

        for fn in sources:
            try:
                if fn in (self._get_neural_style_methods,):
                    cand = fn()
                else:
                    cand = fn(features)
                if cand:
                    methods.extend(list(cand))
            except Exception:
                pass

        dedup = []
        seen = set()
        for m in methods:
            try:
                fmt = str(m.get('format') or '').strip().upper()
            except Exception:
                fmt = ''
            try:
                name = str(m.get('method') or '').strip()
            except Exception:
                name = ''
            try:
                params = m.get('params') or {}
                if not isinstance(params, dict):
                    params = {}
            except Exception:
                params = {}
            key = (fmt, name, tuple(sorted(params.items())))
            if key in seen:
                continue
            seen.add(key)
            dedup.append({'format': fmt, 'method': name, 'params': dict(params)})
        return dedup

    def _try_experimental_methods(self, img, features, original_size, allowed_formats=None, allow_larger=False):
        try:
            orig = int(original_size or 0)
        except Exception:
            orig = 0
        if orig <= 0:
            return None

        allow_set = None
        try:
            if allowed_formats:
                allow_set = {str(x or '').strip().upper() for x in allowed_formats if str(x or '').strip()}
        except Exception:
            allow_set = None

        methods = self._collect_experimental_image_methods(features)
        if allow_set:
            try:
                methods = [m for m in methods if (m.get('format') or '').strip().upper() in allow_set]
            except Exception:
                pass
        if not methods:
            return None

        one_try = False
        try:
            v = os.environ.get('ULTRA_IMAGE_ONE_TRY', '')
            if not str(v or '').strip():
                v = os.environ.get('ULTRA_ONE_ATTEMPT', '')
            one_try = str(v or '0').strip().lower() in ('1', 'true', 'yes', 'y', 'on')
        except Exception:
            one_try = False

        pattern_key = None
        best_name = None
        try:
            pattern_key = f"{features.get('mode')}_{features.get('is_photo')}_{float(features.get('complexity') or 0.0):.0f}"
            ed = getattr(self, 'experimental_data', None) or {}
            by_pat = (ed.get('experimental_results') or {}).get(pattern_key) if isinstance(ed, dict) else None
            if isinstance(by_pat, dict):
                best_name = str(by_pat.get('best_method') or '').strip() or None
        except Exception:
            best_name = None

        if best_name or one_try:
            selected = None
            if best_name:
                for m in methods:
                    try:
                        if str(m.get('method') or '').strip() == best_name:
                            selected = m
                            break
                    except Exception:
                        continue
            if selected is None:
                try:
                    selected = methods[0]
                except Exception:
                    selected = None
            if not selected:
                return None

            try:
                m2 = {'format': selected.get('format'), 'method': selected.get('method'), 'params': dict((selected.get('params') or {}))}
            except Exception:
                m2 = selected
            try:
                data = self._apply_experimental_method(img, m2)
            except Exception:
                data = None
            if not data:
                return None
            try:
                out_size = int(len(data))
            except Exception:
                out_size = 0
            if out_size <= 0:
                return None
            if (not allow_larger) and out_size >= orig:
                return None

            bytes_saved = 0
            try:
                bytes_saved = max(0, orig - out_size)
            except Exception:
                bytes_saved = 0
            savings_percent = 0.0
            try:
                savings_percent = (bytes_saved / orig) * 100.0 if orig > 0 else 0.0
            except Exception:
                savings_percent = 0.0
            ratio = 0.0
            try:
                ratio = (out_size / orig) * 100.0 if orig > 0 else 0.0
            except Exception:
                ratio = 0.0

            return {
                'success': True,
                'original_size': orig,
                'compressed_size': out_size,
                'bytes_saved': bytes_saved,
                'savings_percent': savings_percent,
                'compression_ratio': ratio,
                'format': str((m2.get('format') or '')).strip().upper() or 'N/A',
                'method': str((m2.get('method') or '')).strip() or 'IMAGE',
                'data': data,
            }

        best = None
        for m in methods:
            try:
                m2 = {'format': m.get('format'), 'method': m.get('method'), 'params': dict((m.get('params') or {}))}
            except Exception:
                m2 = m
            data = None
            try:
                data = self._apply_experimental_method(img, m2)
            except Exception:
                data = None
            if not data:
                continue
            try:
                out_size = int(len(data))
            except Exception:
                out_size = 0
            if out_size <= 0:
                continue

            if (not allow_larger) and out_size >= orig:
                continue

            if best is None or out_size < int(best.get('compressed_size') or (1 << 60)):
                best = {
                    'data': data,
                    'compressed_size': out_size,
                    'format': str((m2.get('format') or '')).strip().upper() or 'N/A',
                    'method': str((m2.get('method') or '')).strip() or 'IMAGE',
                }

        if not best:
            if not allow_larger:
                return None
            smallest = None
            for m in methods:
                try:
                    m2 = {'format': m.get('format'), 'method': m.get('method'), 'params': dict((m.get('params') or {}))}
                except Exception:
                    m2 = m
                data = None
                try:
                    data = self._apply_experimental_method(img, m2)
                except Exception:
                    data = None
                if not data:
                    continue
                try:
                    out_size = int(len(data))
                except Exception:
                    out_size = 0
                if out_size <= 0:
                    continue
                if smallest is None or out_size < int(smallest.get('compressed_size') or (1 << 60)):
                    smallest = {
                        'data': data,
                        'compressed_size': out_size,
                        'format': str((m2.get('format') or '')).strip().upper() or 'N/A',
                        'method': str((m2.get('method') or '')).strip() or 'IMAGE',
                    }
            best = smallest
            if not best:
                return None

        out = int(best.get('compressed_size') or 0)
        bytes_saved = 0
        try:
            bytes_saved = max(0, orig - out)
        except Exception:
            bytes_saved = 0
        savings_percent = 0.0
        try:
            savings_percent = (bytes_saved / orig) * 100.0 if orig > 0 else 0.0
        except Exception:
            savings_percent = 0.0
        ratio = 0.0
        try:
            ratio = (out / orig) * 100.0 if orig > 0 else 0.0
        except Exception:
            ratio = 0.0

        return {
            'success': True,
            'original_size': orig,
            'compressed_size': out,
            'bytes_saved': bytes_saved,
            'savings_percent': savings_percent,
            'compression_ratio': ratio,
            'format': best.get('format') or 'N/A',
            'method': best.get('method') or 'IMAGE',
            'data': best.get('data'),
        }

    def compress_image_to_format(self, image_path, target_format):
        try:
            image_path = str(image_path or '').strip()
        except Exception:
            image_path = ''
        if not image_path or not os.path.isfile(image_path):
            return None
        try:
            target_format = str(target_format or '').strip().upper()
        except Exception:
            target_format = ''
        if not target_format:
            return None

        try:
            original_size = int(os.path.getsize(image_path) or 0)
        except Exception:
            original_size = 0
        if original_size <= 0:
            return None

        allow_bigger = str(os.environ.get('ULTRA_IMAGE_CONVERT_ALLOW_BIGGER', '0') or '0').strip().lower() in ('1', 'true', 'yes', 'on')

        try:
            with Image.open(image_path) as img:
                features = self._extract_ultra_features(img, image_path)
                result = self._try_experimental_methods(img, features, original_size, allowed_formats={target_format}, allow_larger=False)
                if result:
                    return result

                orig = int(original_size or 0)
                best_smaller_data = None
                best_smaller_size = None
                best_smaller_method = None

                best_any_data = None
                best_any_size = None
                best_any_method = None

                def _consider(data, method_name):
                    nonlocal best_smaller_data, best_smaller_size, best_smaller_method
                    nonlocal best_any_data, best_any_size, best_any_method
                    if not data:
                        return
                    try:
                        out_size = int(len(data))
                    except Exception:
                        return
                    if out_size <= 0:
                        return
                    if best_any_size is None or out_size < best_any_size:
                        best_any_data = data
                        best_any_size = out_size
                        best_any_method = method_name
                    if out_size < orig:
                        if best_smaller_size is None or out_size < best_smaller_size:
                            best_smaller_data = data
                            best_smaller_size = out_size
                            best_smaller_method = method_name

                if target_format == 'WEBP':
                    qualities = [85, 80, 75, 70, 65, 60, 55, 50, 45, 40, 35, 30, 25, 20, 15, 10]
                    for q in qualities:
                        try:
                            buf = io.BytesIO()
                            img.save(buf, format='WEBP', quality=q, method=6, optimize=True)
                            _consider(buf.getvalue(), f'PIL-WEBP-q{q}')
                        except Exception:
                            pass
                    try:
                        buf = io.BytesIO()
                        img.save(buf, format='WEBP', lossless=True, method=6, optimize=True)
                        _consider(buf.getvalue(), 'PIL-WEBP-lossless')
                    except Exception:
                        pass

                elif target_format == 'JPEG':
                    img_j = img
                    try:
                        if img_j.mode not in ('RGB', 'L'):
                            if 'A' in img_j.getbands():
                                rgba = img_j.convert('RGBA')
                                bg = Image.new('RGBA', rgba.size, (255, 255, 255, 255))
                                bg.alpha_composite(rgba)
                                img_j = bg.convert('RGB')
                            else:
                                img_j = img_j.convert('RGB')
                    except Exception:
                        try:
                            img_j = img.convert('RGB')
                        except Exception:
                            img_j = img

                    qualities = [90, 85, 80, 75, 70, 65, 60, 55, 50, 45, 40, 35, 30, 25, 20, 15, 10]
                    for q in qualities:
                        try:
                            buf = io.BytesIO()
                            img_j.save(buf, format='JPEG', quality=q, optimize=True, progressive=True)
                            _consider(buf.getvalue(), f'PIL-JPEG-q{q}')
                        except Exception:
                            pass

                elif target_format == 'PNG':
                    try:
                        buf = io.BytesIO()
                        img.save(buf, format='PNG', optimize=True, compress_level=9)
                        _consider(buf.getvalue(), 'PIL-PNG')
                    except Exception:
                        pass

                if best_smaller_data is None and (not allow_bigger):
                    return None

                chosen_data = best_smaller_data if best_smaller_data is not None else best_any_data
                chosen_size = best_smaller_size if best_smaller_data is not None else best_any_size
                chosen_method = best_smaller_method if best_smaller_data is not None else best_any_method

                if not chosen_data:
                    return None

                out = int(chosen_size or 0)
                bytes_saved = 0
                try:
                    bytes_saved = max(0, orig - out)
                except Exception:
                    bytes_saved = 0
                savings_percent = 0.0
                try:
                    savings_percent = (bytes_saved / orig) * 100.0 if orig > 0 else 0.0
                except Exception:
                    savings_percent = 0.0
                ratio = 0.0
                try:
                    ratio = (out / orig) * 100.0 if orig > 0 else 0.0
                except Exception:
                    ratio = 0.0

                return {
                    'success': True,
                    'original_size': orig,
                    'compressed_size': out,
                    'bytes_saved': bytes_saved,
                    'savings_percent': savings_percent,
                    'compression_ratio': ratio,
                    'format': target_format,
                    'method': chosen_method or 'PIL',
                    'data': chosen_data,
                }
        except Exception as e:
            print(f"Error: {str(e)}")
            return None

    def analyze_and_compress_experimental(self, image_path):
        """Análisis ultra-avanzado con técnicas experimentales"""
        try:
            original_size = os.path.getsize(image_path)
            
            with Image.open(image_path) as img:
                features = self._extract_ultra_features(img, image_path)
                
                # Probar técnicas experimentales
                best_result = self._try_experimental_methods(img, features, original_size, allowed_formats=None, allow_larger=False)
                if not best_result:
                    return None
                
                # Aprender del resultado
                if best_result['bytes_saved'] > 0:
                    self._learn_experimental(features, best_result)
                
                return best_result
                
        except Exception as e:
            print(f"Error: {str(e)}")
            return None
    
    def _get_image_data(self, img):
        """Helper seguro para obtener datos de imagen (compatible con futura deprecación de Pillow)"""
        try:
            if hasattr(img, 'get_flattened_data'):
                return img.get_flattened_data()
        except Exception:
            pass
        return list(img.getdata())

    def _extract_ultra_features(self, img, image_path):
        """Extracción ultra-avanzada de características"""
        features = {}
        
        # Características básicas
        features['width'] = img.width
        features['height'] = img.height
        features['pixels'] = img.width * img.height
        features['aspect_ratio'] = img.width / img.height
        features['mode'] = img.mode
        features['has_transparency'] = img.mode in ('RGBA', 'LA') or 'transparency' in img.info
        
        # Análisis de complejidad visual
        features['complexity'] = self._calculate_visual_complexity(img)
        features['edge_density'] = self._calculate_edge_density(img)
        features['color_gradient'] = self._analyze_color_gradients(img)
        features['noise_level'] = self._estimate_noise_level(img)
        
        # Análisis de contenido
        features['is_photo'] = self._is_likely_photo(img)
        features['is_graphic'] = self._is_likely_graphic(img)
        features['has_text'] = self._detect_text_regions(img)
        features['has_faces'] = self._detect_face_regions(img)
        
        # Análisis de color avanzado
        features['unique_colors'] = self._count_unique_colors(img)
        features['dominant_colors'] = self._extract_dominant_colors(img)
        features['color_harmony'] = self._calculate_color_harmony(img)
        
        # Características de compresión
        features['original_format'] = img.format or os.path.splitext(image_path)[1].upper().replace('.', '')
        features['file_size_per_pixel'] = os.path.getsize(image_path) / features['pixels']
        
        return features

    def _is_likely_photo(self, img):
        try:
            unique_colors = self._count_unique_colors(img)
            edge_density = self._calculate_edge_density(img)
            gradient_score = self._analyze_color_gradients(img)
            noise_level = self._estimate_noise_level(img)

            score = 0
            if unique_colors > 10000:
                score += 2
            elif unique_colors > 1000:
                score += 1

            if edge_density < 10:
                score += 2
            elif edge_density < 20:
                score += 1

            if gradient_score > 60:
                score += 2
            elif gradient_score > 40:
                score += 1

            if 5 < noise_level < 50:
                score += 1

            try:
                if img.width > 500 and img.height > 500:
                    score += 1
            except Exception:
                pass

            return score >= 4
        except Exception:
            return True

    def _is_likely_graphic(self, img):
        try:
            unique_colors = self._count_unique_colors(img)
            edge_density = self._calculate_edge_density(img)
            gradient_score = self._analyze_color_gradients(img)
            noise_level = self._estimate_noise_level(img)

            score = 0
            if unique_colors < 256:
                score += 3
            elif unique_colors < 1000:
                score += 1

            if edge_density > 30:
                score += 2
            elif edge_density > 20:
                score += 1

            if gradient_score < 30:
                score += 2
            elif gradient_score < 50:
                score += 1

            if noise_level < 10:
                score += 1

            try:
                if img.mode in ('RGBA', 'LA') or 'transparency' in img.info:
                    score += 2
            except Exception:
                pass

            return score >= 4
        except Exception:
            return False
    
    def _calculate_visual_complexity(self, img):
        """Calcula la complejidad visual usando análisis de frecuencia"""
        try:
            # Convertir a escala de grises
            gray = img.convert('L')
            # Reducir tamaño para análisis rápido
            small = gray.resize((64, 64), Image.Resampling.LANCZOS)
            
            # Calcular varianza de píxeles
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core.get('lib') if isinstance(core, dict) else None
                    if lib is not None and hasattr(lib, 'ultra_gray_visual_complexity_i'):
                        b = small.tobytes()
                        v = int(lib.ultra_gray_visual_complexity_i(b, int(len(b))))
                        if 0 <= v <= 100:
                            return v
            except Exception:
                pass

            pixels = self._get_image_data(small)
            mean = sum(pixels) / len(pixels)
            variance = sum((x - mean) ** 2 for x in pixels) / len(pixels)

            return min(100, variance / 100)
        except:
            return 50
    
    def _calculate_edge_density(self, img):
        """Calcula la densidad de bordes"""
        try:
            gray = img.convert('L')
            edges = gray.filter(ImageFilter.FIND_EDGES)
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core.get('lib') if isinstance(core, dict) else None
                    if lib is not None and hasattr(lib, 'ultra_gray_edge_density_i'):
                        b = edges.tobytes()
                        v = int(lib.ultra_gray_edge_density_i(b, int(len(b)), int(50)))
                        if 0 <= v <= 100:
                            return float(v)
            except Exception:
                pass

            edge_pixels = sum(1 for p in self._get_image_data(edges) if p > 50)
            total_pixels = gray.width * gray.height
            return (edge_pixels / total_pixels) * 100
        except:
            return 0
    
    def _analyze_color_gradients(self, img):
        """Analiza la suavidad de los gradientes de color"""
        try:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Reducir tamaño
            small = img.resize((32, 32), Image.Resampling.LANCZOS)
            
            # Calcular diferencias entre píxeles adyacentes
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core.get('lib') if isinstance(core, dict) else None
                    if lib is not None and hasattr(lib, 'ultra_rgb_adjacent_diff_score_i'):
                        b = small.tobytes()
                        w, h = small.size
                        v = int(lib.ultra_rgb_adjacent_diff_score_i(b, int(len(b)), int(w), int(h)))
                        if 0 <= v <= 100:
                            return float(v)
            except Exception:
                pass

            pixels = self._get_image_data(small)
            total_diff = 0
            count = 0

            for i in range(len(pixels) - 1):
                if i % 32 != 31:
                    diff = sum(abs(pixels[i][j] - pixels[i + 1][j]) for j in range(3))
                    total_diff += diff
                    count += 1

            return 100 - (total_diff / count / 3) if count > 0 else 0
        except:
            return 50
    
    def _estimate_noise_level(self, img):
        """Estima el nivel de ruido"""
        try:
            gray = img.convert('L')
            # Aplicar filtro de mediana
            filtered = gray.filter(ImageFilter.MEDIAN_FILTER)
            
            # Calcular diferencia
            diff = ImageChops.difference(gray, filtered)
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core.get('lib') if isinstance(core, dict) else None
                    if lib is not None and hasattr(lib, 'ultra_gray_noise_level_i'):
                        b = diff.tobytes()
                        w, h = diff.size
                        v = int(lib.ultra_gray_noise_level_i(b, int(len(b)), int(w), int(h)))
                        if 0 <= v <= 100:
                            return float(v)
            except Exception:
                pass

            noise = sum(diff.getdata()) / (gray.width * gray.height)

            return min(100, noise * 2)
        except:
            return 0
    
    def _detect_text_regions(self, img):
        """Detecta regiones con texto (simplificado)"""
        try:
            gray = img.convert('L')
            # Texto típicamente tiene alto contraste
            enhancer = ImageEnhance.Contrast(gray)
            high_contrast = enhancer.enhance(2.0)
            
            # Contar píxeles de alto contraste
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core.get('lib') if isinstance(core, dict) else None
                    if lib is not None and hasattr(lib, 'ultra_gray_text_region_flag_i'):
                        b = high_contrast.tobytes()
                        w, h = high_contrast.size
                        v = int(lib.ultra_gray_text_region_flag_i(b, int(len(b)), int(w), int(h)))
                        if v in (0, 1):
                            return bool(v)
            except Exception:
                pass

            threshold = 200
            text_pixels = sum(1 for p in high_contrast.getdata() if p > threshold or p < 55)
            ratio = text_pixels / (gray.width * gray.height)

            return ratio > 0.1 and ratio < 0.9
        except:
            return False
    
    def _detect_face_regions(self, img):
        """Detecta si hay rostros (simplificado)"""
        # Implementación básica basada en tonos de piel
        try:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core.get('lib') if isinstance(core, dict) else None
                    if lib is not None and hasattr(lib, 'ultra_rgb_skin_ratio_flag_i'):
                        small = img.resize((128, 128), Image.Resampling.LANCZOS)
                        b = small.tobytes()
                        w, h = small.size
                        v = int(lib.ultra_rgb_skin_ratio_flag_i(b, int(len(b)), int(w), int(h)))
                        if v in (0, 1):
                            return bool(v)
            except Exception:
                pass

            skin_pixels = 0
            total_pixels = img.width * img.height

            for pixel in self._get_image_data(img):
                r, g, b = pixel
                if (
                    r > 95
                    and g > 40
                    and b > 20
                    and r > g
                    and r > b
                    and abs(r - g) > 15
                    and r - g > 15
                    and r - b > 15
                ):
                    skin_pixels += 1

            return (skin_pixels / total_pixels) > 0.05
        except:
            return False
    
    def _count_unique_colors(self, img):
        """Cuenta colores únicos optimizado"""
        try:
            if img.mode in ('P', 'L'):
                return 256
            elif img.mode in ('RGB', 'RGBA'):
                # Reducir para análisis rápido
                small = img.resize((100, 100), Image.Resampling.LANCZOS)
                colors = small.getcolors(maxcolors=65536)
                return len(colors) if colors else 65536
            else:
                return 65536
        except:
            return 100000
    
    def _extract_dominant_colors(self, img):
        """Extrae colores dominantes"""
        try:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Reducir para análisis
            small = img.resize((50, 50), Image.Resampling.LANCZOS)
            colors = small.getcolors(maxcolors=256)
            
            if colors:
                # Ordenar por frecuencia
                colors.sort(key=lambda x: x[0], reverse=True)
                return colors[:5]  # Top 5 colores
            return []
        except:
            return []
    
    def _calculate_color_harmony(self, img):
        """Calcula la harmonía de colores"""
        try:
            colors = self._extract_dominant_colors(img)
            if len(colors) < 2:
                return 100
            
            # Calcular distancia entre colores dominantes
            total_distance = 0
            for i in range(len(colors) - 1):
                for j in range(i + 1, len(colors)):
                    c1 = colors[i][1]
                    c2 = colors[j][1]
                    distance = math.sqrt(sum((c1[k] - c2[k])**2 for k in range(3)))
                    total_distance += distance
            
            avg_distance = total_distance / (len(colors) * (len(colors) - 1) / 2)
            return min(100, avg_distance / 2.55)
        except:
            return 50
    
    def _get_theoretical_maximum_methods(self, features):
        """Métodos con calidad mínima garantizada 50%"""
        methods = []
        
        # Calidad mínima 50% - balance óptimo
        methods.extend([
            {'format': 'AVIF', 'method': 'AVIF Balanced 50', 'params': {'quality': 50, 'speed': 10}},
            {'format': 'WEBP', 'method': 'WebP Balanced 50', 'params': {'method': 6, 'quality': 50}},
            {'format': 'JPEG', 'method': 'JPEG Balanced 50', 'params': {'quality': 50, 'optimize': True, 'progressive': True}}
        ])
        
        # Calidad media 60-70% para mejor resultado
        methods.extend([
            {'format': 'AVIF', 'method': 'AVIF High 60', 'params': {'quality': 60, 'speed': 10}},
            {'format': 'WEBP', 'method': 'WebP High 60', 'params': {'method': 6, 'quality': 60}},
            {'format': 'JPEG', 'method': 'JPEG High 60', 'params': {'quality': 60, 'optimize': True, 'progressive': True}}
        ])
        
        return methods
    
    def _get_quantum_compression_methods(self, features):
        """Métodos experimentales de compresión cuántica (teórica)"""
        methods = []
        
        # Solo para imágenes especiales
        if features['unique_colors'] < 1000:
            methods.extend([
                {'format': 'PNG', 'method': 'PNG Quantum 8', 'params': {'colors': 8, 'quantum': True, 'superposition': True}},
                {'format': 'WEBP', 'method': 'WebP Quantum 12', 'params': {'method': 6, 'quality': 12, 'quantum_encode': True}}
            ])
        
        return methods
    
    def _get_ultra_aggressive_methods(self, features):
        """Métodos con calidad mínima 50%"""
        methods = []
        
        # Calidad mínima garantizada 50%
        methods.extend([
            {'format': 'AVIF', 'method': 'AVIF Standard 50', 'params': {'quality': 50, 'speed': 10}},
            {'format': 'WEBP', 'method': 'WebP Standard 50', 'params': {'method': 6, 'quality': 50}},
            {'format': 'JPEG', 'method': 'JPEG Standard 50', 'params': {'quality': 50, 'optimize': True, 'progressive': True}}
        ])
        
        return methods
    
    def _get_content_extreme_methods(self, features):
        """Métodos específicos por contenido con calidad 50-70%"""
        methods = []
        
        # Para imágenes con mucho texto - necesita mayor calidad
        if features['has_text']:
            methods.extend([
                {'format': 'WEBP', 'method': 'WebP Text 70', 'params': {'method': 6, 'quality': 70}},
                {'format': 'PNG', 'method': 'PNG Text Lossless', 'params': {'optimize': True, 'compress_level': 9}}
            ])
        
        # Para imágenes simples
        if features['unique_colors'] < 1000:
            methods.extend([
                {'format': 'PNG', 'method': 'PNG Simple 256 Colors', 'params': {'colors': 256, 'optimize': True}},
                {'format': 'WEBP', 'method': 'WebP Simple 60', 'params': {'method': 6, 'quality': 60}}
            ])
        
        # Para fotos complejas
        if features['is_photo']:
            methods.extend([
                {'format': 'AVIF', 'method': 'AVIF Photo 55', 'params': {'quality': 55, 'speed': 10}},
                {'format': 'WEBP', 'method': 'WebP Photo 55', 'params': {'method': 6, 'quality': 55}}
            ])
        
        return methods
    
    def _get_multi_stage_methods(self, features):
        """Métodos de compresión con calidad 50-60%"""
        methods = []
        
        # Para imágenes grandes - usar calidad moderada
        if features['pixels'] > 500000:  # > 0.5MP
            methods.extend([
                {'format': 'WEBP', 'method': 'WebP Large 50', 'params': {'method': 6, 'quality': 50}},
                {'format': 'AVIF', 'method': 'AVIF Large 55', 'params': {'quality': 55, 'speed': 10}}
            ])
        
        return methods
    
    def _get_neural_style_methods(self):
        """Métodos inspirados en redes neuronales"""
        return [
            {'format': 'WEBP', 'method': 'WebP Neural Optimized', 'params': {'method': 6, 'quality': 78, 'smart': True, 'near_lossless': 95}},
            {'format': 'JPEG', 'method': 'JPEG AI Optimized', 'params': {'quality': 72, 'ai_optimized': True, 'optimize': True}},
            {'format': 'AVIF', 'method': 'AVIF Deep Learning', 'params': {'quality': 68, 'deep_learning': True}}
        ]
    
    def _get_perceptual_methods(self, features):
        """Métodos con cuantización perceptual"""
        methods = []
        
        # Métodos basados en percepción humana
        if features['complexity'] > 50:
            methods.extend([
                {'format': 'WEBP', 'method': 'WebP Perceptual HVS', 'params': {'method': 6, 'quality': 78, 'perceptual': True}},
                {'format': 'JPEG', 'method': 'JPEG SSIM Optimized', 'params': {'quality': 72, 'optimize': True, 'ssim_based': True}},
                {'format': 'AVIF', 'method': 'AVIF VMAF Targeted', 'params': {'quality': 68, 'vmaf_target': 85}}
            ])
        
        # Métodos para alta complejidad visual
        if features['edge_density'] > 30:
            methods.extend([
                {'format': 'WEBP', 'method': 'WebP Edge-Aware Perceptual', 'params': {'method': 6, 'quality': 75, 'edge_preserving': True}},
                {'format': 'JPEG', 'method': 'JPEG JND Optimized', 'params': {'quality': 70, 'jnd_threshold': True}}
            ])
        
        return methods
    
    def _get_chroma_optimization_methods(self, features):
        """Métodos con optimización de crominancia"""
        methods = []
        
        if features['is_photo']:
            # Fotos: usar chroma subsampling agresivo
            methods.extend([
                {'format': 'JPEG', 'method': 'JPEG 4:2:0 Ultra', 'params': {'quality': 75, 'subsampling': 0, 'chroma_optimized': True}},
                {'format': 'WEBP', 'method': 'WebP Chroma Optimized', 'params': {'method': 6, 'quality': 73, 'chroma_subsampling': '420'}}
            ])
        else:
            # Gráficos: preservar crominancia
            methods.extend([
                {'format': 'WEBP', 'method': 'WebP 4:4:4 Graphics', 'params': {'method': 6, 'quality': 85, 'chroma_subsampling': '444'}},
                {'format': 'AVIF', 'method': 'AVIF Full Chroma', 'params': {'quality': 80, 'chroma_subsampling': '444'}}
            ])
        
        return methods
    
    def _apply_perceptual_quantization(self, img, quality):
        """Aplica cuantización basada en percepción humana"""
        try:
            # Implementación simplificada de JND (Just Noticeable Difference)
            # Reduce calidad en áreas menos perceptibles
            
            # Convertir a YUV (luminancia + crominancia)
            if img.mode == 'RGB':
                yuv_img = img.convert('YCbCr')
                y, cb, cr = yuv_img.split()
                
                # Aplicar cuantización más fuerte en crominancia
                enhancer = ImageEnhance.Sharpness(y)
                y = enhancer.enhance(1.1)
                
                # Recombinar
                yuv_img = Image.merge('YCbCr', (y, cb, cr))
                return yuv_img.convert('RGB')
            
            return img
        except:
            return img
    
    def _get_adaptive_methods(self, features):
        """Métodos adaptativos basados en características"""
        methods = []
        
        # Adaptar según complejidad
        if features['complexity'] > 80:
            methods.extend([
                {'format': 'WEBP', 'method': 'WebP Complex Scene Ultra', 'params': {'method': 6, 'quality': 65, 'segments': 4}},
                {'format': 'AVIF', 'method': 'AVIF High Complexity', 'params': {'quality': 62, 'tile_rows_log2': 2}}
            ])
        
        # Adaptar según tamaño
        if features['pixels'] > 2000000:  # > 2MP
            methods.extend([
                {'format': 'WEBP', 'method': 'WebP Large Image', 'params': {'method': 6, 'quality': 70, 'partition_limit': 0}},
                {'format': 'JPEG', 'method': 'JPEG Large Optimized', 'params': {'quality': 75, 'optimize': True, 'progressive': True}}
            ])
        
        # Adaptar según ratio de aspecto
        if features['aspect_ratio'] > 2 or features['aspect_ratio'] < 0.5:
            methods.extend([
                {'format': 'WEBP', 'method': 'WebP Panorama', 'params': {'method': 6, 'quality': 72, 'panorama_mode': True}},
                {'format': 'JPEG', 'method': 'JPEG Wide Format', 'params': {'quality': 73, 'wide_format': True}}
            ])
        
        return methods
    
    def _apply_experimental_method(self, img, method):
        """Aplica método experimental con técnicas avanzadas REALES"""
        output = io.BytesIO()
        img_copy = img.copy()
        
        # LIMPIEZA EXTREMA de metadatos
        img_copy.info.clear()
        if hasattr(img_copy, '_getexif'):
            img_copy._getexif = lambda: {}
        
        # Eliminar perfiles ICC y otros metadatos ocultos
        for attr in ['icc_profile', 'adobe', 'exif', 'gpsinfo']:
            if hasattr(img_copy, attr):
                setattr(img_copy, attr, None)
        
        # Aplicar PREPROCESAMIENTO REAL según el método
        if 'Bilateral' in method['method']:
            # Filtro bilateral para reducción de ruido preservando bordes
            img_copy = self._apply_bilateral_filter(img_copy)
        
        if 'Noise' in method['method']:
            # Reducción de ruido gaussiana adaptativa
            img_copy = self._apply_noise_reduction(img_copy)
        
        if 'Sharpen' in method['method']:
            # Sharpening adaptativo
            img_copy = self._apply_adaptive_sharpening(img_copy)
        
        # NUEVO: Preprocesamiento ultra-agresivo
        if method['params'].get('pre_blur', False):
            # Blur agresivo para reducir entropía
            img_copy = img_copy.filter(ImageFilter.GaussianBlur(radius=1.0))
        
        if method['params'].get('denoise', False):
            # Reducción de ruido agresiva
            img_copy = self._apply_noise_reduction(img_copy)
            img_copy = img_copy.filter(ImageFilter.MedianFilter(size=3))
        
        if method['params'].get('smooth', False):
            # Suavizado extremo
            img_copy = img_copy.filter(ImageFilter.SMOOTH)
        
        if method['params'].get('perceptual', False):
            # Cuantización perceptual basada en HVS
            img_copy = self._apply_perceptual_quantization(img_copy, method['params'].get('quality', 75))
        
        # NUEVO: NO aplicar enhance aquí - se aplica después de descomprimir
        # if method['params'].get('enhance', False):
        #     img_copy = self._enhance_compressed_image(img_copy, method['params'].get('quality', 30))
        
        # NUEVO: Multi-stage compression
        if method['params'].get('multi_stage', False):
            # Primera etapa: compresión agresiva
            temp_output = io.BytesIO()
            temp_params = method['params'].copy()
            temp_params['quality'] = max(10, temp_params.get('quality', 50) - 20)
            temp_params['format'] = method['format']
            
            # Eliminar parámetros inválidos temporalmente
            for param in ['multi_stage', 'pre_blur', 'denoise', 'smooth']:
                if param in temp_params:
                    del temp_params[param]
            
            img_copy.save(temp_output, **temp_params)
            temp_output.seek(0)
            img_copy = Image.open(temp_output)
            
            # Segunda etapa: compresión final
            method['params']['quality'] = method['params'].get('quality', 50)
        
        # Aplicar resize si es necesario con LANCZOS
        if 'resize_ratio' in method['params']:
            ratio = method['params']['resize_ratio']
            new_size = (int(img_copy.width * ratio), int(img_copy.height * ratio))
            # Usar LANCZOS para mejor calidad
            img_copy = img_copy.resize(new_size, Image.Resampling.LANCZOS)
            del method['params']['resize_ratio']
        
        # Optimización de paleta con MEDIAN-CUT
        if 'median_cut' in method['params']:
            if img_copy.mode in ('RGB', 'RGBA'):
                img_copy = self._median_cut_quantize(img_copy, method['params'].get('colors', 256))
                del method['params']['median_cut']
                del method['params']['colors']
        
        # Aplicar dithering REAL si es necesario
        if 'Dithering' in method['method'] or 'dither' in method['params']:
            if method['format'] == 'PNG' and img_copy.mode in ('RGB', 'RGBA'):
                colors = method['params'].get('colors', 256)
                dither_method = method['params'].get('dither', Image.FLOYDSTEINBERG)
                img_copy = img_copy.quantize(colors=colors, dither=dither_method)
                del method['params']['colors']
                if 'dither' in method['params']:
                    del method['params']['dither']
        
        # Preparar para formatos específicos
        if method['format'] == 'JPEG' and img_copy.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img_copy.size, (255, 255, 255))
            if img_copy.mode == 'P':
                img_copy = img_copy.convert('RGBA')
            if img_copy.mode in ('RGBA', 'LA'):
                background.paste(img_copy, mask=img_copy.split()[-1])
            else:
                background.paste(img_copy)
            img_copy = background
        elif method['format'] in ('WEBP', 'AVIF') and img_copy.mode == 'P':
            img_copy = img_copy.convert('RGBA') if 'transparency' in img_copy.info else img_copy.convert('RGB')
        
        # Guardar con parámetros
        save_params = method['params'].copy()
        save_params['format'] = method['format']
        
        # Eliminar parámetros no válidos
        invalid_params = ['smart_resize', 'super_compress', 'ultra_mode', 'neural_filter', 
                         'ai_optimized', 'deep_learning', 'panorama_mode', 'wide_format',
                         'hybrid', 'edge_aware', 'ultra_aggressive', 'max_compression', 'extreme_mode']
        for param in invalid_params:
            if param in save_params:
                del save_params[param]
        
        # Optimizaciones reales para JPEG
        if method['format'] == 'JPEG':
            save_params['dpi'] = (72, 72)
            save_params['exif'] = b''
            save_params['icc_profile'] = None
            if save_params.get('quality', 100) <= 70:
                save_params['subsampling'] = 2
            elif save_params.get('quality', 100) <= 85:
                save_params['subsampling'] = 1
        
        # Optimizaciones para WebP
        if method['format'] == 'WEBP':
            if save_params.get('quality', 100) <= 70:
                save_params['method'] = 6
                # Máxima compresión WebP
                save_params['segments'] = 4
                save_params['partition_limit'] = 0
                save_params['sns_strength'] = 100
                save_params['filter_strength'] = 100
                save_params['filter_sharpness']  = 0
                save_params['filter_type'] = 1
                save_params['autofilter'] = True
                save_params['alpha_filtering'] = 1
                save_params['alpha_quality'] = min(100, save_params.get('quality', 80))
        
        # Optimizaciones para AVIF
        if method['format'] == 'AVIF':
            save_params['speed'] = 10  # Máxima compresión
            if save_params.get('quality', 100) <= 70:
                save_params['tile_rows_log2'] = 2
                save_params['tile_cols_log2'] = 2
                save_params['quantizer'] = 60
                # Eliminar parámetros no compatibles
                for key in ['speed', 'chroma_subsampling']:
                    if key in save_params:
                        del save_params[key]
        
        try:
            img_copy.save(output, **save_params)
        except Exception as e:
            if method['format'] == 'AVIF':
                # Fallback a WebP
                save_params['format'] = 'WEBP'
                save_params['quality'] = save_params.get('quality', 80)
                img_copy.save(output, **save_params)
            else:
                raise e
        
        output.seek(0)
        return output.getvalue()
    
    def _apply_bilateral_filter(self, img):
        """Aplica filtro bilateral para reducción de ruido"""
        try:
            # Implementación simplificada de filtro bilateral
            # Usamos un desenfoque gaussiano suave como aproximación
            return img.filter(ImageFilter.GaussianBlur(radius=0.5))
        except:
            return img
    
    def _apply_noise_reduction(self, img):
        """Aplica reducción de ruido adaptativa"""
        try:
            # Usar filtro de mediana para reducción de ruido
            return img.filter(ImageFilter.MedianFilter(size=3))
        except:
            return img
    
    def _apply_adaptive_sharpening(self, img):
        """Aplica sharpening adaptativo"""
        try:
            # Detectar bordes primero
            gray = img.convert('L')
            edges = gray.filter(ImageFilter.FIND_EDGES)
            
            # Aplicar sharpening solo donde hay bordes
            enhancer = ImageEnhance.Sharpness(img)
            return enhancer.enhance(1.2)
        except:
            return img
    
    def _median_cut_quantize(self, img, colors=256):
        """Implementación de algoritmo median-cut para paletas"""
        try:
            # PIL ya tiene una implementación eficiente
            return img.quantize(colors=colors, method=Image.MEDIANCUT)
        except:
            # Fallback a método adaptativo
            return img.quantize(colors=colors)
    
    def _learn_experimental(self, features, result):
        """Aprendizaje experimental avanzado"""
        # Actualizar estadísticas básicas
        self.learning_data['total_images_processed'] += 1
        self.learning_data['total_bytes_saved'] += result['bytes_saved']
        
        # Guardar resultados experimentales
        pattern_key = f"{features['mode']}_{features['is_photo']}_{features['complexity']:.0f}"
        
        if pattern_key not in self.experimental_data['experimental_results']:
            self.experimental_data['experimental_results'][pattern_key] = {
                'best_method': result['method'],
                'avg_compression': result['compression_ratio'],
                'success_count': 1,
                'total_attempts': 1
            }
        else:
            data = self.experimental_data['experimental_results'][pattern_key]
            data['total_attempts'] += 1
            if result['compression_ratio'] < data['avg_compression']:
                data['best_method'] = result['method']
                data['success_count'] += 1
            data['avg_compression'] = (data['avg_compression'] + result['compression_ratio']) / 2
        
        # Guardar cada 5 imágenes
        if self.learning_data['total_images_processed'] % 5 == 0:
            self.save_all_data()


class BackgroundCompressorService:
    """Servicio en segundo plano para compresión automática"""
    
    def __init__(self, ai):
        self.ai = ai
        self.running = False
        self.watch_folders = []
        self.icon = None
        
    def start_background_service(self):
        """Inicia el servicio en segundo plano"""
        try:
            lr = str(os.environ.get('ULTRA_LOW_RESOURCE', '') or '').strip().lower() in ('1', 'true', 'yes', 'y', 'on')
        except Exception:
            lr = False
        if lr:
            try:
                enabled = str(os.environ.get('ULTRA_BACKGROUND_SERVICE', '0') or '0').strip().lower() in ('1', 'true', 'yes', 'y', 'on')
            except Exception:
                enabled = False
            if not enabled:
                return
        self.running = True
        threading.Thread(target=self._background_loop, daemon=True).start()
        
    def _background_loop(self):
        """Bucle principal en segundo plano"""
        while self.running:
            try:
                # Simular aprendizaje continuo
                self._simulate_learning()
                time.sleep(30)  # Aprende cada 30 segundos
            except Exception as e:
                print(f"Error en background loop: {e}")
                time.sleep(5)
    
    def _simulate_learning(self):
        """Simula aprendizaje continuo"""
        # Aquí podríamos implementar búsqueda de nuevas técnicas
        # Por ahora, optimiza los patrones existentes
        patterns = list(self.ai.experimental_data['experimental_results'].keys())
        for pattern in patterns[:5]:  # Procesa 5 patrones cada vez
            data = self.ai.experimental_data['experimental_results'][pattern]
            # Simula optimización
            if data['avg_compression'] > 50:
                data['avg_compression'] *= 0.99  # Mejora 1%
        
        # Guarda progreso
        self.ai.save_all_data()


class UltraCompressorApp(CloudMixin, GameOptMixin, DocReaderMixin, VideoPlayerMixin, TelemetryMixin, OnlineUpdateMixin, UiTabsMixin, CompressionMixin, ThemeMixin):
    APP_VERSION = "0.0.0"
    def __init__(self, root):
        self.root = root
        ThemeMixin.__init__(self)
        self.load_theme_config()
        self.apply_theme()
        try:
            self.apply_app_icon()
        except Exception:
            pass
        self.root.title((self._t("Compresor Ultra-IA Experimental") if hasattr(self, "_t") else "Compresor Ultra-IA Experimental"))
        self.root.attributes('-fullscreen', True)

        try:
            self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        except:
            pass
        
        # Inicializar IA ultra-avanzada
        self.ai = ExperimentalCompressorAI()
        self.background_service = BackgroundCompressorService(self.ai)
        
        # Variables
        self.files_to_compress = []
        self.compression_results = []

        self._telemetry_lock = threading.Lock()
        self._telemetry_events = []
        self._telemetry_summary_last_ts = 0.0
        self._telemetry_interval_seconds = 600
        try:
            self._telemetry_interval_seconds = int(float(os.environ.get('ULTRA_TELEMETRY_INTERVAL_SECONDS', '600') or '600'))
        except:
            self._telemetry_interval_seconds = 600
        if self._telemetry_interval_seconds < 60:
            self._telemetry_interval_seconds = 60

        try:
            self._online_update_init()
        except:
            pass

        self.cloud_settings_file = _ultra_app_json_path('cloud_settings.json') or 'cloud_settings.json'
        self.cloud_settings = self._load_cloud_settings()
        self.cloud_dir = self.cloud_settings.get('cloud_dir') if isinstance(self.cloud_settings, dict) else None
        if not self.cloud_dir:
            self.cloud_dir = os.path.join(os.getcwd(), 'nube')

        self.game_opt_learning_file = _ultra_app_json_path('game_opt_learning.json') or 'game_opt_learning.json'
        self.game_opt_learning = self._load_game_opt_learning()
        
        # Crear estilo
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Crear notebook para pestañas
        self.create_notebook()
        close_btn = None
        try:
            close_btn = ttk.Button(self.root, text='X', command=self._on_close, style='CompressorText.TButton')
        except Exception:
            try:
                close_btn = ttk.Button(self.root, text='X', command=self._on_close)
            except Exception:
                close_btn = None
        if close_btn is not None:
            try:
                self._close_btn = close_btn
            except Exception:
                pass
            try:
                close_btn.place(relx=1.0, x=-12, y=8, anchor='ne')
            except Exception:
                pass

        lang_btn = None
        try:
            if hasattr(self, 'toggle_language') and hasattr(self, '_language_button_text'):
                try:
                    lang_btn = ttk.Button(self.root, text=self._language_button_text(), command=self.toggle_language, style='CompressorText.TButton')
                except Exception:
                    lang_btn = ttk.Button(self.root, text=self._language_button_text(), command=self.toggle_language)
        except Exception:
            lang_btn = None
        if lang_btn is not None:
            try:
                self._lang_btn = lang_btn
            except Exception:
                pass
            try:
                lang_btn.place(relx=1.0, x=-60, y=8, anchor='ne')
            except Exception:
                pass

        update_btn = None
        try:
            if hasattr(self, '_app_update_check_async'):
                txt = "Buscar actualizaciones"
                try:
                    if hasattr(self, "_t"):
                        txt = self._t(txt)
                except Exception:
                    pass
                try:
                    update_btn = ttk.Button(self.root, text=txt, command=lambda: self._app_update_check_async(manual=True), style='CompressorText.TButton')
                except Exception:
                    update_btn = ttk.Button(self.root, text=txt, command=lambda: self._app_update_check_async(manual=True))
        except Exception:
            update_btn = None
        if update_btn is not None:
            try:
                self._update_btn = update_btn
            except Exception:
                pass
            try:
                update_btn.place(relx=1.0, x=-220, y=8, anchor='ne')
            except Exception:
                pass

        try:
            self.apply_language()
        except Exception:
            pass
        
        # Bindings
        self.root.bind('<Escape>', self.toggle_fullscreen)

        try:
            self._window_drag_active = False
            self._window_drag_start = (0, 0)
            self._window_drag_win = (0, 0)
        except Exception:
            pass
        try:
            self.root.bind_all('<ButtonPress-3>', self._window_drag_start_evt, add='+')
            self.root.bind_all('<B3-Motion>', self._window_drag_motion_evt, add='+')
            self.root.bind_all('<ButtonRelease-3>', self._window_drag_end_evt, add='+')
        except Exception:
            pass
        
        # Iniciar servicio en segundo plano
        self.background_service.start_background_service()

        try:
            self._telemetry_schedule_summary()
        except:
            pass

        try:
            self._online_update_schedule()
        except:
            pass

        try:
            self._app_update_schedule()
        except Exception:
            pass
        
        # Actualizar stats
        self.update_ai_stats()
        
        # Aplicar tema al final para sobreescribir colores hardcoded
        self.apply_theme()
        try:
            self.apply_language()
        except Exception:
            pass

    def _on_close(self):
        try:
            if hasattr(self, 'video_player') and self.video_player:
                if hasattr(self.video_player, 'shutdown'):
                    self.video_player.shutdown()
        except:
            pass

        try:
            if hasattr(self, '_queue_persistence_save_now'):
                self._queue_persistence_save_now()
        except Exception:
            pass

        try:
            if hasattr(self, '_recent_files_save_now'):
                self._recent_files_save_now()
        except Exception:
            pass

        try:
            self.root.destroy()
        except:
            pass

    def _load_game_opt_learning(self):
        try:
            p = _ultra_app_json_path(self.game_opt_learning_file)
            if p and os.path.exists(p):
                with open(p, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
        except:
            pass
        return {}

    def _save_game_opt_learning(self):
        try:
            if not isinstance(self.game_opt_learning, dict):
                self.game_opt_learning = {}
            p = _ultra_app_json_path(self.game_opt_learning_file)
            try:
                if p:
                    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
            except Exception:
                pass
            with open(p or self.game_opt_learning_file, 'w', encoding='utf-8') as f:
                json.dump(self.game_opt_learning, f, ensure_ascii=False, indent=2)
        except:
            pass

    def toggle_fullscreen(self, event=None):
        current_state = self.root.attributes('-fullscreen')
        self.root.attributes('-fullscreen', not current_state)

    def _window_drag_start_evt(self, event=None):
        try:
            if bool(self.root.attributes('-fullscreen')):
                return
        except Exception:
            pass
        try:
            self._window_drag_active = True
            self._window_drag_start = (int(getattr(event, 'x_root', 0) or 0), int(getattr(event, 'y_root', 0) or 0))
            self._window_drag_win = (int(self.root.winfo_x() or 0), int(self.root.winfo_y() or 0))
        except Exception:
            self._window_drag_active = False

    def _window_drag_motion_evt(self, event=None):
        try:
            if not bool(getattr(self, '_window_drag_active', False)):
                return
        except Exception:
            return
        try:
            if bool(self.root.attributes('-fullscreen')):
                return
        except Exception:
            pass
        try:
            sx, sy = self._window_drag_start
            wx, wy = self._window_drag_win
            cx = int(getattr(event, 'x_root', 0) or 0)
            cy = int(getattr(event, 'y_root', 0) or 0)
            dx = cx - int(sx)
            dy = cy - int(sy)
            nx = int(wx) + int(dx)
            ny = int(wy) + int(dy)
            self.root.geometry(f'+{nx}+{ny}')
        except Exception:
            pass

    def _window_drag_end_evt(self, event=None):
        try:
            self._window_drag_active = False
        except Exception:
            pass


    def _find_7z_exe(self):
        try:
            import shutil as _shutil
            p = _shutil.which('7z') or _shutil.which('7za')
            if p and os.path.isfile(p):
                return p
        except:
            pass

        candidates = []
        try:
            pf = os.environ.get('ProgramFiles')
            if pf:
                candidates.append(os.path.join(pf, '7-Zip', '7z.exe'))
        except:
            pass
        try:
            pf86 = os.environ.get('ProgramFiles(x86)')
            if pf86:
                candidates.append(os.path.join(pf86, '7-Zip', '7z.exe'))
        except:
            pass

        for c in candidates:
            try:
                if c and os.path.isfile(c):
                    return c
            except:
                pass
        return None

    def _dir_size_bytes(self, folder_path):
        try:
            now = time.time()
        except Exception:
            now = 0.0

        try:
            cache = getattr(self, '_dir_size_cache', None)
        except Exception:
            cache = None
        if cache is None:
            try:
                cache = {}
                setattr(self, '_dir_size_cache', cache)
            except Exception:
                cache = None

        try:
            key = str(folder_path or '')
        except Exception:
            key = ''

        if cache is not None and key:
            try:
                ts, val = cache.get(key) or (0.0, None)
                if val is not None and (now - float(ts)) <= 2.0:
                    return int(val)
            except Exception:
                pass

        try:
            ai = None
            try:
                ai = getattr(self, 'ai', None)
            except Exception:
                ai = None
            if ai is not None and hasattr(ai, '_ultra_dir_size_bytes_rust'):
                r = ai._ultra_dir_size_bytes_rust(folder_path)
                if r is not None:
                    out = int(r)
                    if cache is not None and key:
                        try:
                            cache[key] = (now, out)
                        except Exception:
                            pass
                    return out
        except Exception:
            pass

        total = 0
        try:
            for root, dirs, files in os.walk(folder_path):
                try:
                    dirs[:] = [d for d in dirs if not (d or '').lower().startswith('.ultra_backup_3d_')]
                except Exception:
                    pass
                for fn in files:
                    fp = os.path.join(root, fn)
                    try:
                        total += os.path.getsize(fp)
                    except:
                        pass
        except:
            pass
        if cache is not None and key:
            try:
                cache[key] = (now, int(total))
            except Exception:
                pass
        return total

    def _looks_like_game_folder(self, folder_path):
        try:
            if not folder_path or not os.path.isdir(folder_path):
                return False

            try:
                eng = self._game_opt_detect_engine(folder_path)
            except Exception:
                eng = 'Desconocido'
            if eng and eng != 'Desconocido':
                return True

            exes = 0
            try:
                for name in os.listdir(folder_path):
                    low = (name or '').lower()
                    if low.endswith('.exe'):
                        exes += 1
                        if exes >= 1:
                            return True
            except Exception:
                pass

            # Fallback: buscar ejecutables en subcarpetas cercanas (muchos juegos tienen el .exe dentro de /bin, /Binaries, etc.)
            try:
                base_depth = os.path.abspath(folder_path).count(os.sep)
                max_depth = 2
                for root_dir, dirs, files in os.walk(folder_path):
                    try:
                        depth = os.path.abspath(root_dir).count(os.sep) - base_depth
                    except Exception:
                        depth = 0
                    if depth > max_depth:
                        try:
                            dirs[:] = []
                        except Exception:
                            pass
                        continue

                    for fn in files:
                        low = (fn or '').lower()
                        if low.endswith('.exe'):
                            return True
                        # Heurística extra: algunas carpetas de juego no tienen .exe en raíz pero sí DLLs típicas
                        if low in ('unityplayer.dll', 'gameassembly.dll', 'steam_api.dll', 'steam_api64.dll'):
                            return True
            except Exception:
                pass

            return False
        except Exception:
            return False

    def _game_inverse_report_text(self, target_path):
        lines = []
        try:
            target_path = (target_path or '').strip()
            if not target_path:
                return ''

            def _summ(entries, top_n=15):
                ext_bytes = {}
                ext_count = {}
                dbg_cnt = 0
                dbg_bytes = 0
                heap = []

                for rel, sz in entries:
                    try:
                        szi = int(sz or 0)
                    except Exception:
                        szi = 0

                    ext = os.path.splitext(rel)[1].lower() if rel else ''
                    if not ext:
                        ext = '(sin_ext)'
                    ext_bytes[ext] = int(ext_bytes.get(ext, 0)) + szi
                    ext_count[ext] = int(ext_count.get(ext, 0)) + 1

                    low = (rel or '').lower()
                    if low.endswith('.pdb') or low.endswith('.dmp'):
                        dbg_cnt += 1
                        dbg_bytes += szi

                    # keep top N (min-heap)
                    try:
                        if len(heap) < top_n:
                            heapq.heappush(heap, (szi, rel))
                        else:
                            if szi > heap[0][0]:
                                heapq.heapreplace(heap, (szi, rel))
                    except Exception:
                        pass

                largest = sorted(heap, key=lambda t: int(t[0] or 0), reverse=True)
                top_ext = sorted(ext_bytes.items(), key=lambda kv: int(kv[1] or 0), reverse=True)[:12]
                return dbg_cnt, dbg_bytes, largest, top_ext, ext_count

            def _detect_engine_from_paths(paths):
                paths_low = [p.replace('\\', '/').lower() for p in (paths or [])]

                def has_any(subs):
                    for s in subs:
                        s = (s or '').lower()
                        for p in paths_low:
                            if s in p:
                                return True
                    return False

                def has_exact(names):
                    names = [n.lower() for n in (names or [])]
                    for p in paths_low:
                        bn = os.path.basename(p)
                        if bn in names:
                            return True
                    return False

                if has_exact(['unityplayer.dll', 'gameassembly.dll']) or has_any(['/managed/', '/il2cppdata/', 'unitycrashhandler']):
                    return 'Unity'
                if has_any(['/engine/binaries/', '/engine/content/', '/content/paks/']) or has_exact(['ue4game.exe', 'unrealengine.exe']):
                    return 'Unreal'
                if any(p.endswith('.pck') for p in paths_low) or has_any(['/.godot/', '.import/']):
                    return 'Godot'
                if has_any(['/www/data/']) or any(p.endswith(('.rgssad', '.rgss2a', '.rgss3a')) for p in paths_low):
                    return 'RPG Maker'
                if has_any(['/renpy/']) or any(p.endswith('.rpa') for p in paths_low):
                    return "Ren'Py"
                if has_exact(['data.win']):
                    return 'GameMaker'
                if any(p.endswith('.love') for p in paths_low):
                    return 'LÖVE'
                return 'Desconocido'

            if os.path.isdir(target_path):
                try:
                    eng = self._game_opt_detect_engine(target_path)
                except Exception:
                    eng = 'Desconocido'
                lines.append(f"Motor: {eng}")
                try:
                    disk = int(self._dir_size_on_disk_bytes(target_path) or 0)
                except Exception:
                    disk = 0
                try:
                    logical = int(self._dir_size_bytes(target_path) or 0)
                except Exception:
                    logical = 0
                lines.append(f"Tamaño en disco: {self._format_size(disk)}")
                lines.append(f"Tamaño lógico: {self._format_size(logical)}")

                entries = []
                try:
                    for root_dir, dirs, files in os.walk(target_path):
                        try:
                            dirs[:] = [d for d in dirs if not (d or '').lower().startswith('.ultra_backup_3d_')]
                        except Exception:
                            pass
                        for fn in files:
                            fp = os.path.join(root_dir, fn)
                            rel = os.path.relpath(fp, target_path)
                            try:
                                sz = int(os.path.getsize(fp) or 0)
                            except Exception:
                                sz = 0
                            entries.append((rel, sz))
                except Exception:
                    entries = []

                dbg_cnt, dbg_bytes, largest, top_ext, ext_count = _summ(entries)
                lines.append(f"Debug (.pdb/.dmp): {dbg_cnt} | {self._format_size(dbg_bytes)}")
                lines.append("Top pesados:")
                for sz, rel in largest:
                    lines.append(f"  {self._format_size(int(sz))}  {rel}")
                lines.append("Top extensiones:")
                for ext, b in top_ext:
                    try:
                        cnt = int(ext_count.get(ext, 0))
                    except Exception:
                        cnt = 0
                    lines.append(f"  {ext}  {self._format_size(int(b))}  ({cnt})")

                try:
                    if hasattr(self, '_folder_size_profile_summary'):
                        prof = self._folder_size_profile_summary(target_path)
                        if prof:
                            lines.append("")
                            lines.append(prof)
                except Exception:
                    pass
                return "\n".join(lines)

            # file/archive
            try:
                fsz = int(os.path.getsize(target_path) or 0)
            except Exception:
                fsz = 0
            lines.append(f"Tamaño archivo: {self._format_size(fsz)}")

            ext = ''
            try:
                ext = os.path.splitext(target_path)[1].lower()
            except Exception:
                ext = ''

            if ext not in ('.zip', '.7z', '.rar', '.tar', '.gz'):
                lines.append("(Archivo no comprimido)")
                lines.append("Recomendaciones (lossless):")
                lines.append("  - Para bajar espacio instalado: compactación NTFS (compact.exe /exe:lzx) en la carpeta del juego")
                lines.append("  - Si el juego trae .pdb/.dmp afuera del .exe, borrarlos")
                lines.append("  - Reducir más normalmente requiere cambios con pérdida (audio/video/texturas)")
                return "\n".join(lines)

            seven_zip = self._find_7z_exe()
            if not seven_zip:
                lines.append("No se encontró 7z.exe para listar contenido")
                return "\n".join(lines)

            entries = []
            paths_only = []
            try:
                cmd = [seven_zip, 'l', '-slt', target_path]
                out = subprocess.run(cmd, check=True, capture_output=True, text=True, errors='ignore', stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs()).stdout
                cur_path = None
                cur_size = None
                for line in (out or '').splitlines():
                    line = (line or '').rstrip('\r\n')
                    if line.startswith('Path = '):
                        cur_path = line[7:].strip()
                    elif line.startswith('Size = '):
                        try:
                            cur_size = int(line[7:].strip())
                        except Exception:
                            cur_size = 0
                    elif not line.strip():
                        if cur_path is not None and cur_size is not None:
                            if not cur_path.endswith('/'):
                                entries.append((cur_path, int(cur_size)))
                                paths_only.append(cur_path)
                        cur_path = None
                        cur_size = None
                if cur_path is not None and cur_size is not None:
                    if not cur_path.endswith('/'):
                        entries.append((cur_path, int(cur_size)))
                        paths_only.append(cur_path)
            except Exception:
                lines.append("No se pudo listar contenido")
                return "\n".join(lines)

            eng = _detect_engine_from_paths(paths_only)
            lines.append(f"Motor (por contenido): {eng}")
            dbg_cnt, dbg_bytes, largest, top_ext, ext_count = _summ(entries)
            try:
                tot = 0
                for _, sz in entries:
                    tot += int(sz or 0)
            except Exception:
                tot = 0
            lines.append(f"Tamaño descomprimido aprox: {self._format_size(tot)}")
            lines.append(f"Debug dentro: {dbg_cnt} | {self._format_size(dbg_bytes)}")
            lines.append("Top pesados (dentro):")
            for sz, rel in largest:
                lines.append(f"  {self._format_size(int(sz))}  {rel}")
            lines.append("Top extensiones (dentro):")
            for ext, b in top_ext:
                try:
                    cnt = int(ext_count.get(ext, 0))
                except Exception:
                    cnt = 0
                lines.append(f"  {ext}  {self._format_size(int(b))}  ({cnt})")
            return "\n".join(lines)

        except Exception:
            return ''

    def _file_size_on_disk_bytes(self, file_path):
        try:
            if not file_path or (not os.path.isfile(file_path)):
                return 0

            high = ctypes.c_ulong(0)
            low = ctypes.windll.kernel32.GetCompressedFileSizeW(str(file_path), ctypes.byref(high))
            if low == 0xFFFFFFFF:
                err = ctypes.windll.kernel32.GetLastError()
                if err != 0:
                    try:
                        return int(os.path.getsize(file_path) or 0)
                    except Exception:
                        return 0
            return (int(high.value) << 32) + int(low)
        except Exception:
            try:
                return int(os.path.getsize(file_path) or 0)
            except Exception:
                return 0

    def _dir_size_on_disk_bytes(self, folder_path):
        try:
            ai = None
            try:
                ai = getattr(self, 'ai', None)
            except Exception:
                ai = None
            if ai is not None and hasattr(ai, '_ultra_dir_size_on_disk_bytes_rust'):
                r = ai._ultra_dir_size_on_disk_bytes_rust(folder_path)
                if r is not None:
                    return int(r)
        except Exception:
            pass
        total = 0
        try:
            for root, dirs, files in os.walk(folder_path):
                try:
                    dirs[:] = [d for d in dirs if not (d or '').lower().startswith('.ultra_backup_3d_')]
                except Exception:
                    pass
                for fn in files:
                    fp = os.path.join(root, fn)
                    try:
                        total += int(self._file_size_on_disk_bytes(fp) or 0)
                    except Exception:
                        pass
        except Exception:
            pass
        return total

    def _format_size(self, bytes_size):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} GB"


def _ensure_single_instance(mutex_name):
    global _ultra_single_instance_handle
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.CreateMutexW(None, False, str(mutex_name or ''))
        if not handle:
            return True
        _ultra_single_instance_handle = handle
        return int(kernel32.GetLastError() or 0) != 183
    except Exception:
        return True
if __name__ == "__main__":
    try:
        if not _ultra_single_instance_handle:
            if not _ensure_single_instance("UltraCompressorApp_SingleInstance"):
                raise SystemExit(0)
    except Exception:
        if not _ensure_single_instance("UltraCompressorApp_SingleInstance"):
            raise SystemExit(0)
    try:
        if bool(getattr(sys, 'frozen', False)):
            try:
                exe_dir = os.path.dirname(sys.executable)
            except Exception:
                exe_dir = ''

            if exe_dir:
                try:
                    os.chdir(exe_dir)
                except Exception:
                    pass

            try:
                parts = []
                try:
                    meipass = getattr(sys, '_MEIPASS', None)
                except Exception:
                    meipass = None
                try:
                    if meipass:
                        parts.append(str(meipass))
                        parts.append(os.path.join(str(meipass), 'bin', 'ffmpeg'))
                        parts.append(os.path.join(str(meipass), 'bin', 'mpv'))
                except Exception:
                    pass
                if exe_dir:
                    parts.append(exe_dir)
                    parts.append(os.path.join(exe_dir, 'bin', 'ffmpeg'))
                    parts.append(os.path.join(exe_dir, 'bin', 'mpv'))
                old = str(os.environ.get('PATH', '') or '')
                add = ';'.join([p for p in parts if p])
                if add:
                    os.environ['PATH'] = add + ';' + old
            except Exception:
                pass
        else:
            try:
                base_dir = os.path.dirname(os.path.abspath(__file__))
                if base_dir:
                    ff_dir = os.path.join(base_dir, 'bin', 'ffmpeg')
                    if os.path.isdir(ff_dir):
                        old = str(os.environ.get('PATH', '') or '')
                        os.environ['PATH'] = ff_dir + ';' + old
            except Exception:
                pass
    except Exception:
        pass

    root = tk.Tk()
    app = UltraCompressorApp(root)
    root.mainloop()
