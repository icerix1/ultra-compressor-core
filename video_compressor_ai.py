#!/usr/bin/env python3
"""
Sistema de compresión de videos AI - Extensión del compresor de imágenes
Usa FFmpeg para compresión inteligente con calidad 50-70% equivalente
"""

import os
import sys
import subprocess
import json
import threading
import queue
import time
from pathlib import Path
import tempfile
import shutil
import re


def _app_base_dir():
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

def _app_json_path(fn):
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
    base_dir = _app_base_dir()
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


def _parse_ffprobe_fps(rate_str):
    try:
        if not rate_str:
            return 0.0
        s = str(rate_str).strip()
        if '/' in s:
            num, den = s.split('/', 1)
            num = float(num)
            den = float(den)
            if den == 0:
                return 0.0
            return num / den
        return float(s)
    except:
        return 0.0

class VideoCompressorAI:
    """Sistema AI de compresión de videos"""
    
    def __init__(self):
        self.ffmpeg_path, self.ffprobe_path = self._resolve_ffmpeg_tools()
        self.learning_data = self.load_video_learning_data()
        self.ffmpeg_available = self.check_ffmpeg()
        self.low_resource_mode = self._detect_low_resource_mode()
        self.available_encoders = self._load_available_encoders() if self.ffmpeg_available else set()

    def _ultra_rust_core(self):
        try:
            try:
                core = getattr(self, '_ultra_rust_core_cache', None)
            except Exception:
                core = None
            try:
                if isinstance(core, dict) and core.get('lib'):
                    return core
            except Exception:
                pass

            import ctypes

            dll_path = None
            candidates = []
            try:
                candidates.append(os.path.join(os.getcwd(), 'rust_ultra_core', 'target', 'release', 'ultra_core.dll'))
            except Exception:
                pass
            try:
                candidates.append(os.path.join(os.getcwd(), 'ultra_core.dll'))
            except Exception:
                pass
            try:
                candidates.append(os.path.join(os.getcwd(), 'bin', 'ultra_core.dll'))
            except Exception:
                pass
            try:
                base_dir = None
                try:
                    if getattr(sys, 'frozen', False):
                        base_dir = os.path.dirname(sys.executable)
                except Exception:
                    base_dir = None
                if not base_dir:
                    try:
                        base_dir = os.path.dirname(os.path.abspath(__file__))
                    except Exception:
                        base_dir = None
                if base_dir:
                    candidates.append(os.path.join(base_dir, 'ultra_core.dll'))
                    candidates.append(os.path.join(base_dir, 'bin', 'ultra_core.dll'))
                    candidates.append(os.path.join(base_dir, 'rust_ultra_core', 'target', 'release', 'ultra_core.dll'))
            except Exception:
                pass

            for p in candidates:
                try:
                    if p and os.path.isfile(p):
                        dll_path = p
                        break
                except Exception:
                    continue
            if not dll_path:
                return None

            lib = ctypes.CDLL(dll_path)
            fn_complexity = None
            fn_motion = None
            try:
                fn_complexity = getattr(lib, 'ultra_video_complexity_i_w')
            except Exception:
                fn_complexity = None
            try:
                fn_motion = getattr(lib, 'ultra_video_motion_level_i_w')
            except Exception:
                fn_motion = None

            if fn_complexity is not None:
                fn_complexity.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32]
                fn_complexity.restype = ctypes.c_int32
            if fn_motion is not None:
                fn_motion.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                fn_motion.restype = ctypes.c_int32

            if fn_complexity is None and fn_motion is None:
                return None

            core = {'dll': dll_path, 'lib': lib}
            try:
                setattr(self, '_ultra_rust_core_cache', core)
            except Exception:
                pass
            return core
        except Exception:
            return None

    def _load_available_encoders(self):
        try:
            cache = self.learning_data.get('ffmpeg_encoders_cache') if isinstance(self.learning_data, dict) else None
        except Exception:
            cache = None

        try:
            ver = str(getattr(self, 'ffmpeg_version_line', '') or '').strip()
        except Exception:
            ver = ''

        if isinstance(cache, dict):
            try:
                enc = cache.get('encoders')
                cache_ver = str(cache.get('version') or '').strip()
                if ver and cache_ver and cache_ver == ver and isinstance(enc, list) and enc:
                    return set(str(x) for x in enc if x)
            except Exception:
                pass

        encoders = self.get_available_encoders()
        try:
            if isinstance(self.learning_data, dict):
                self.learning_data['ffmpeg_encoders_cache'] = {
                    'ts': time.time(),
                    'version': ver,
                    'encoders': sorted(list(encoders))
                }
                self.save_video_learning_data()
        except Exception:
            pass
        return encoders

    def _detect_low_resource_mode(self):
        try:
            v = str(os.environ.get('ULTRA_LOW_RESOURCE', '') or '').strip().lower()
            if v in ('1', 'true', 'yes', 'y', 'on'):
                return True
            if v in ('0', 'false', 'no', 'n', 'off'):
                return False
        except Exception:
            pass

        cpu = 0
        try:
            cpu = int(os.cpu_count() or 0)
        except Exception:
            cpu = 0

        ram_mb = None
        try:
            if os.name == 'nt':
                import ctypes

                class _MSE(ctypes.Structure):
                    _fields_ = [
                        ('dwLength', ctypes.c_ulong),
                        ('dwMemoryLoad', ctypes.c_ulong),
                        ('ullTotalPhys', ctypes.c_ulonglong),
                        ('ullAvailPhys', ctypes.c_ulonglong),
                        ('ullTotalPageFile', ctypes.c_ulonglong),
                        ('ullAvailPageFile', ctypes.c_ulonglong),
                        ('ullTotalVirtual', ctypes.c_ulonglong),
                        ('ullAvailVirtual', ctypes.c_ulonglong),
                        ('ullAvailExtendedVirtual', ctypes.c_ulonglong),
                    ]

                st = _MSE()
                st.dwLength = ctypes.sizeof(_MSE)
                if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
                    ram_mb = int(st.ullTotalPhys // (1024 * 1024))
        except Exception:
            ram_mb = None

        try:
            if ram_mb is not None and ram_mb <= 4096:
                return True
        except Exception:
            pass
        try:
            if cpu and cpu <= 4:
                return True
        except Exception:
            pass
        return False

    def _resolve_ffmpeg_tools(self):
        ffmpeg = None
        ffprobe = None
        try:
            base_dir = None
            try:
                if bool(getattr(sys, 'frozen', False)):
                    base_dir = getattr(sys, '_MEIPASS', None) or os.path.dirname(sys.executable)
                else:
                    base_dir = os.path.dirname(os.path.abspath(__file__))
            except Exception:
                base_dir = os.getcwd()

            search_dirs = []
            try:
                if base_dir:
                    search_dirs.append(base_dir)
                    search_dirs.append(os.path.join(base_dir, 'bin', 'ffmpeg'))
                    search_dirs.append(os.path.join(base_dir, '_internal', 'bin', 'ffmpeg'))
            except Exception:
                pass

            try:
                meipass = getattr(sys, '_MEIPASS', None)
            except Exception:
                meipass = None
            if meipass:
                try:
                    search_dirs.append(meipass)
                    search_dirs.append(os.path.join(meipass, 'bin', 'ffmpeg'))
                except Exception:
                    pass

            try:
                for d in search_dirs:
                    for nm in ('ffmpeg.exe', 'ffmpeg'):
                        cand = os.path.join(d, nm)
                        if os.path.isfile(cand):
                            ffmpeg = cand
                            break
                    if ffmpeg:
                        break
            except Exception:
                pass
            try:
                for d in search_dirs:
                    for nm in ('ffprobe.exe', 'ffprobe'):
                        cand = os.path.join(d, nm)
                        if os.path.isfile(cand):
                            ffprobe = cand
                            break
                    if ffprobe:
                        break
            except Exception:
                pass

            if not ffmpeg:
                ffmpeg = shutil.which('ffmpeg') or shutil.which('ffmpeg.exe')
            if not ffprobe:
                ffprobe = shutil.which('ffprobe') or shutil.which('ffprobe.exe')
        except Exception:
            ffmpeg = None
            ffprobe = None
        return ffmpeg or 'ffmpeg', ffprobe or 'ffprobe'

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

    def get_available_encoders(self):
        encoders = set()
        try:
            result = subprocess.run([self.ffmpeg_path, '-hide_banner', '-encoders'], capture_output=True, text=True, timeout=8, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            out = (result.stdout or '') + '\n' + (result.stderr or '')
            for line in out.splitlines():
                if 'libsvtav1' in line:
                    encoders.add('libsvtav1')
                if 'libaom-av1' in line:
                    encoders.add('libaom-av1')
                if 'libvpx-vp9' in line:
                    encoders.add('libvpx-vp9')
                if 'h264_nvenc' in line:
                    encoders.add('h264_nvenc')
                if 'hevc_nvenc' in line:
                    encoders.add('hevc_nvenc')
                if 'libx264' in line:
                    encoders.add('libx264')
                if 'libx265' in line:
                    encoders.add('libx265')
        except:
            pass
        return encoders
        
    def check_ffmpeg(self):
        """Verifica si FFmpeg está disponible"""
        try:
            result = subprocess.run([self.ffmpeg_path, '-version'], capture_output=True, text=True, timeout=5, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            try:
                first = (result.stdout or '').splitlines()[0] if (result.stdout or '').strip() else ''
                self.ffmpeg_version_line = str(first or '').strip()
            except Exception:
                self.ffmpeg_version_line = ''
            return result.returncode == 0
        except:
            try:
                self.ffmpeg_version_line = ''
            except Exception:
                pass
            return False
    
    def load_video_learning_data(self):
        """Carga datos de aprendizaje para videos"""
        try:
            p = _app_json_path('video_compression_learning.json')
            if p and os.path.exists(p):
                with open(p, 'r') as f:
                    return json.load(f)
        except:
            pass
        return {
            'video_patterns': {},
            'successful_compressions': [],
            'total_videos_processed': 0,
            'total_bytes_saved': 0
        }
    
    def save_video_learning_data(self):
        """Guarda datos de aprendizaje de videos"""
        try:
            p = _app_json_path('video_compression_learning.json')
            try:
                if p:
                    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
            except Exception:
                pass
            with open(p or 'video_compression_learning.json', 'w') as f:
                json.dump(self.learning_data, f, indent=2)
        except:
            pass
    
    def analyze_video(self, video_path):
        """Analiza características del video"""
        if not self.ffmpeg_available:
            return None
            
        try:
            # Obtener información del video
            fast_mode = str(os.environ.get('ULTRA_VIDEO_FAST', '0')).strip() in ('1', 'true', 'yes', 'on')
            low_res = bool(getattr(self, 'low_resource_mode', False))
            if fast_mode or low_res:
                cmd = [
                    self.ffprobe_path, '-v', 'quiet', '-print_format', 'json',
                    '-select_streams', 'v:0,a:0',
                    '-show_entries', 'format=duration,bit_rate,size:stream=codec_type,codec_name,width,height,r_frame_rate',
                    video_path
                ]
            else:
                cmd = [
                    self.ffprobe_path, '-v', 'quiet', '-print_format', 'json',
                    '-show_format', '-show_streams', video_path
                ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            
            if result.returncode != 0:
                return None
                
            info = json.loads(result.stdout)
            
            # Extraer características relevantes
            video_stream = None
            for stream in info['streams']:
                if stream['codec_type'] == 'video':
                    video_stream = stream
                    break
            
            if not video_stream:
                return None
            
            duration = float(info['format'].get('duration', 0))
            width = int(video_stream.get('width', 0))
            height = int(video_stream.get('height', 0))
            fps = _parse_ffprobe_fps(video_stream.get('r_frame_rate', '0/1'))
            bitrate = int(info['format'].get('bit_rate', 0))

            # Heurística rápida de movimiento (evita ejecutar ffmpeg solo para esto)
            is_high_motion = False
            try:
                if fps >= 50:
                    is_high_motion = True
                else:
                    pixels = max(1, width * height)
                    # bitrate por pixel-frame (aprox): más alto suele indicar contenido complejo/movimiento
                    bppf = float(bitrate) / float(pixels * max(1.0, fps)) if bitrate > 0 else 0.0
                    if bppf >= 0.12:
                        is_high_motion = True
            except:
                is_high_motion = False

            motion_level = None
            complexity_score = None
            if not fast_mode:
                try:
                    core = self._ultra_rust_core()
                    if core:
                        import ctypes

                        lib = core.get('lib')
                        if lib:
                            buf = ctypes.create_unicode_buffer(str(video_path or ''))
                            n = 0
                            try:
                                n = max(0, int(len(buf)) - 1)
                            except Exception:
                                n = 0
                            if n > 0:
                                try:
                                    if hasattr(lib, 'ultra_video_motion_level_i_w'):
                                        mv = int(lib.ultra_video_motion_level_i_w(ctypes.cast(buf, ctypes.c_void_p), n))
                                        if mv == 0:
                                            motion_level = 'bajo'
                                            is_high_motion = False
                                        elif mv == 1:
                                            motion_level = 'medio'
                                            is_high_motion = bool(is_high_motion)
                                        elif mv == 2:
                                            motion_level = 'alto'
                                            is_high_motion = True
                                except Exception:
                                    pass
                                try:
                                    if hasattr(lib, 'ultra_video_complexity_i_w'):
                                        cv = int(lib.ultra_video_complexity_i_w(ctypes.cast(buf, ctypes.c_void_p), n, 10))
                                        if 0 <= cv <= 100:
                                            complexity_score = cv
                                except Exception:
                                    pass
                except Exception:
                    pass

            features = {
                'duration': duration,
                'width': width,
                'height': height,
                'fps': fps,
                'bitrate': bitrate,
                'codec': video_stream.get('codec_name', ''),
                'size': int(info['format'].get('size', 0)),
                'resolution': width * height,
                'has_audio': any(s['codec_type'] == 'audio' for s in info['streams']),
                'is_high_motion': False if fast_mode else is_high_motion,
                'motion_level': None if fast_mode else motion_level,
                'complexity_score': None if fast_mode else complexity_score,
                'content_type': self._classify_content(video_path, duration=duration)
            }
            
            return features
            
        except Exception as e:
            print(f"Error analizando video: {e}")
            return None
    
    def _detect_motion_type(self, video_path):
        """Detecta si el video tiene mucho movimiento"""
        try:
            # Muestrear 10 frames para analizar movimiento
            cmd = [
                self.ffmpeg_path, '-i', video_path, '-vf', 'select=eq(n\\,10)+eq(n\\,20)+eq(n\\,30)',
                '-frames:v', '3', '-f', 'null', '-'
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            
            # Análisis simple basado en el output
            if 'frame=' in result.stderr:
                return True
            return False
        except:
            return False
    
    def _classify_content(self, video_path, duration=None):
        """Clasifica el tipo de contenido del video"""
        try:
            # Análisis básico del nombre y duración
            name = Path(video_path).stem.lower()
            if duration is None:
                duration = self.get_video_duration(video_path)
            
            if any(word in name for word in ['screencast', 'screen', 'tutorial', 'presentation']):
                return 'screencast'
            elif any(word in name for word in ['movie', 'film', 'cinema']):
                return 'movie'
            elif duration < 60:
                return 'clip'
            elif duration > 1800:
                return 'long_form'
            else:
                return 'general'
        except:
            return 'unknown'
    
    def get_video_duration(self, video_path):
        """Obtiene duración del video"""
        try:
            cmd = [
                self.ffprobe_path, '-v', 'error', '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1', video_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            return float(result.stdout.strip())
        except:
            return 0

    def _probe_duration_seconds(self, path):
        try:
            cmd = [
                self.ffprobe_path, '-v', 'error', '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1', path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            if result.returncode != 0:
                return 0.0
            return float((result.stdout or '').strip() or 0.0)
        except:
            return 0.0

    def _ffmpeg_has_filter(self, filter_name):
        try:
            cache = getattr(self, '_ffmpeg_filter_cache', None)
            if not isinstance(cache, dict):
                cache = {}
                setattr(self, '_ffmpeg_filter_cache', cache)
            if filter_name in cache:
                return bool(cache.get(filter_name))

            result = subprocess.run([self.ffmpeg_path, '-hide_banner', '-filters'], capture_output=True, text=True, timeout=8, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            out = (result.stdout or '') + '\n' + (result.stderr or '')
            ok = filter_name in out
            cache[filter_name] = ok
            return bool(ok)
        except:
            return False

    def _vmaf_sample(self, ref_path, dist_path):
        """Calcula VMAF aproximado (muestreo) si libvmaf está disponible.
        Retorna float o None si no se pudo.
        """
        try:
            if not self._ffmpeg_has_filter('libvmaf'):
                return None

            dur = self._probe_duration_seconds(ref_path)
            if dur <= 0:
                return None

            sample_len = float(os.environ.get('ULTRA_VIDEO_VMAF_SAMPLE_LEN', '10') or '10')
            if sample_len <= 1:
                sample_len = 10.0

            # 3 muestras: inicio, medio, final
            offsets = [0.0]
            if dur > sample_len * 2:
                offsets.append(max((dur / 2.0) - (sample_len / 2.0), 0.0))
            if dur > sample_len + 2:
                offsets.append(max(dur - sample_len - 1.0, 0.0))

            scores = []
            for ss in offsets:
                # Reducir resolución para speed, sin afectar mucho el score relativo
                # Orden libvmaf: [distorted][reference]
                cmd = [
                    self.ffmpeg_path, '-hide_banner', '-nostats',
                    '-ss', str(ss), '-t', str(sample_len), '-i', dist_path,
                    '-ss', str(ss), '-t', str(sample_len), '-i', ref_path,
                    '-an', '-sn',
                    '-lavfi', 'scale=1280:-2:flags=bicubic,format=yuv420p[dist];[1:v]scale=1280:-2:flags=bicubic,format=yuv420p[ref];[dist][ref]libvmaf',
                    '-f', 'null', '-'
                ]
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                out = (p.stdout or '') + '\n' + (p.stderr or '')
                m = re.search(r'VMAF\s+score:\s*([0-9]+\.?[0-9]*)', out, re.IGNORECASE)
                if m:
                    try:
                        scores.append(float(m.group(1)))
                    except:
                        pass

            if not scores:
                return None
            return float(sum(scores) / len(scores))
        except:
            return None
    
    def get_optimal_settings(self, features):
        """Determina configuración óptima simplificada"""
        settings = []

        # Perfil por defecto: prioriza calidad alta con compresión eficiente.
        # Para permitir presets/CRF MUY agresivos (más pérdida), usar:
        # ULTRA_VIDEO_PROFILE=size
        profile = str(os.environ.get('ULTRA_VIDEO_PROFILE', 'fast')).strip().lower()
        if profile not in ('quality', 'size', 'fast'):
            profile = 'fast'

        fast_mode = (profile == 'fast') or (str(os.environ.get('ULTRA_VIDEO_FAST', '0')).strip() in ('1', 'true', 'yes', 'on'))

        prefer_nvenc = str(os.environ.get('ULTRA_VIDEO_PREFER_NVENC', '1')).strip() in ('1', 'true', 'yes', 'on')
        disable_nvenc = str(os.environ.get('ULTRA_VIDEO_DISABLE_NVENC', '0')).strip() in ('1', 'true', 'yes', 'on')

        target_savings_percent = 95.0
        try:
            target_savings_percent = float(os.environ.get('ULTRA_VIDEO_TARGET_SAVINGS', '80') or '80')
        except:
            target_savings_percent = 80.0
        try:
            target_savings_percent = max(0.0, min(99.0, float(target_savings_percent)))
        except:
            target_savings_percent = 80.0

        enable_slow_codecs = (
            (profile == 'size')
            and (str(os.environ.get('ULTRA_VIDEO_ENABLE_SLOW_CODECS', '0')).strip() in ('1', 'true', 'yes', 'on'))
        )

        use_opus = str(os.environ.get('ULTRA_VIDEO_USE_OPUS', '0')).strip() in ('1', 'true', 'yes', 'on')

        default_audio_codec = 'aac'
        try:
            if (profile == 'quality') and (not use_opus) and float(target_savings_percent) < 50.0:
                default_audio_codec = 'copy'
        except Exception:
            default_audio_codec = 'aac'
        default_audio_bitrate = '112k' if profile == 'quality' else '96k'
        try:
            if float(target_savings_percent) >= 85.0:
                default_audio_bitrate = '64k'
            elif float(target_savings_percent) >= 65.0:
                default_audio_bitrate = '80k'
        except Exception:
            pass

        x265_params = ''
        try:
            x265_params = str(os.environ.get('ULTRA_VIDEO_X265_PARAMS', '') or '').strip()
        except Exception:
            x265_params = ''
        if not x265_params:
            low_res = bool(getattr(self, 'low_resource_mode', False))
            if float(target_savings_percent) >= 85.0 and (not fast_mode):
                x265_params = 'aq-mode=3:aq-strength=0.7:psy-rd=2.2:psy-rdoq=1.2:rc-lookahead=30' if low_res else 'aq-mode=3:aq-strength=0.7:psy-rd=2.2:psy-rdoq=1.2:rc-lookahead=50'
            elif float(target_savings_percent) >= 70.0 and (not fast_mode):
                x265_params = 'aq-mode=3:aq-strength=0.8:psy-rd=2.0:psy-rdoq=1.0:rc-lookahead=25' if low_res else 'aq-mode=3:aq-strength=0.8:psy-rd=2.0:psy-rdoq=1.0:rc-lookahead=40'
            else:
                x265_params = 'aq-mode=3:aq-strength=0.8:psy-rd=1.6:psy-rdoq=1.0'

        x264_params = ''
        try:
            x264_params = str(os.environ.get('ULTRA_VIDEO_X264_PARAMS', '') or '').strip()
        except Exception:
            x264_params = ''
        if not x264_params:
            x264_params = 'aq-mode=3:aq-strength=0.8:psy-rd=1.0'

        def _pick_crf(codec_name, content_type):
            try:
                t = float(target_savings_percent)
            except Exception:
                t = 60.0
            if codec_name == 'libx265':
                if t >= 95.0:
                    crf = 34
                elif t >= 90.0:
                    crf = 33
                elif t >= 80.0:
                    crf = 32
                elif t >= 70.0:
                    crf = 31
                elif t >= 60.0:
                    crf = 30
                elif t >= 50.0:
                    crf = 29
                else:
                    crf = 26
            else:
                if t >= 95.0:
                    crf = 32
                elif t >= 90.0:
                    crf = 31
                elif t >= 80.0:
                    crf = 30
                elif t >= 70.0:
                    crf = 29
                elif t >= 60.0:
                    crf = 28
                elif t >= 50.0:
                    crf = 27
                else:
                    crf = 24

            try:
                if str(content_type or '').strip().lower() == 'screencast':
                    crf += 2
                elif str(content_type or '').strip().lower() == 'movie':
                    crf -= 1
            except Exception:
                pass
            try:
                if profile == 'size':
                    crf += 2
            except Exception:
                pass
            try:
                crf = int(crf)
            except Exception:
                crf = 30
            return max(18, min(38, crf))

        # Perfil super extremo (orientado a tamaño mínimo).
        # IMPORTANTE: bajar resolución/FPS SIEMPRE compromete calidad, por eso está desactivado
        # por defecto. Se puede habilitar con la variable de entorno:
        # ULTRA_VIDEO_ALLOW_DOWNSCALE=1
        allow_downscale = str(os.environ.get('ULTRA_VIDEO_ALLOW_DOWNSCALE', '0')).strip() in ('1', 'true', 'yes', 'on')
        super_vf = None
        try:
            # Si se habilita, y es >=1080p, bajar a 720p
            if allow_downscale and int(features.get('height', 0)) >= 1080:
                super_vf = 'scale=-2:720'
        except:
            super_vf = None

        super_fps = None
        try:
            if allow_downscale and float(features.get('fps', 0)) >= 50:
                super_fps = 30
        except:
            super_fps = None

        # NVENC: si hay GPU, suele ser MUCHO más rápido. Lo preferimos por defecto.
        if (prefer_nvenc and (not disable_nvenc)) and self.available_encoders:
            nvenc_preset = 'p4'
            try:
                nvenc_preset = str(os.environ.get('ULTRA_VIDEO_NVENC_PRESET', '') or '').strip() or nvenc_preset
            except:
                nvenc_preset = 'p4'

            nvenc_qps = [26]
            if target_savings_percent >= 95.0:
                nvenc_qps = [30, 32, 34, 36]
            elif target_savings_percent >= 90.0:
                nvenc_qps = [28, 30, 32, 34]

            # Si el objetivo es MUY agresivo, intentamos también un encode por bitrate objetivo.
            # Esto puede lograr tamaños más cercanos al target, pero puede degradar calidad.
            try:
                dur = float(features.get('duration', 0) or 0)
                src_size = int(features.get('size', 0) or 0)
                if target_savings_percent >= 95.0 and dur > 1 and src_size > 0:
                    target_size = max(int(src_size * (1.0 - (target_savings_percent / 100.0))), 1)

                    # Audio bps aproximado
                    audio_bps = 64000
                    try:
                        ab = str(default_audio_bitrate).strip().lower()
                        if ab.endswith('k'):
                            audio_bps = int(float(ab[:-1]) * 1000)
                        elif ab.isdigit():
                            audio_bps = int(ab)
                    except:
                        audio_bps = 64000

                    total_bps = int((target_size * 8) / max(dur, 1.0))
                    # Dejar un margen para contenedor/overhead
                    video_bps = max(int(total_bps - int(audio_bps * 1.05)), 150000)

                    if 'hevc_nvenc' in self.available_encoders:
                        settings.append({
                            'codec': 'hevc_nvenc',
                            'preset': nvenc_preset,
                            'rc': 'vbr',
                            'b_v': str(video_bps),
                            'maxrate': str(int(video_bps * 1.20)),
                            'bufsize': str(int(video_bps * 2.0)),
                            'container': 'mp4',
                            'audio_codec': default_audio_codec,
                            'audio_bitrate': default_audio_bitrate,
                            'technique': 'nvenc_hevc_target_bitrate'
                        })
                    elif 'h264_nvenc' in self.available_encoders:
                        settings.append({
                            'codec': 'h264_nvenc',
                            'preset': nvenc_preset,
                            'rc': 'vbr',
                            'b_v': str(video_bps),
                            'maxrate': str(int(video_bps * 1.20)),
                            'bufsize': str(int(video_bps * 2.0)),
                            'container': 'mp4',
                            'audio_codec': default_audio_codec,
                            'audio_bitrate': default_audio_bitrate,
                            'technique': 'nvenc_h264_target_bitrate'
                        })
            except:
                pass

            if 'hevc_nvenc' in self.available_encoders:
                for qp in nvenc_qps:
                    try:
                        qp = int(qp)
                    except:
                        qp = 30
                    settings.append({
                        'codec': 'hevc_nvenc',
                        'preset': nvenc_preset,
                        'rc': 'constqp',
                        'qp': qp,
                        'container': 'mp4',
                        'audio_codec': default_audio_codec,
                        'audio_bitrate': default_audio_bitrate,
                        'technique': f"nvenc_hevc_qp{qp}"
                    })
            elif 'h264_nvenc' in self.available_encoders:
                for qp in nvenc_qps:
                    try:
                        qp = int(qp)
                    except:
                        qp = 30
                    settings.append({
                        'codec': 'h264_nvenc',
                        'preset': nvenc_preset,
                        'rc': 'constqp',
                        'qp': qp,
                        'container': 'mp4',
                        'audio_codec': default_audio_codec,
                        'audio_bitrate': default_audio_bitrate,
                        'technique': f"nvenc_h264_qp{qp}"
                    })

        # Si hay AV1/VP9 disponible, agregar opciones más comprimibles.
        # Nota: AV1 suele ser más lento; se incluye solo si se habilita.
        if enable_slow_codecs and self.available_encoders:
            if 'libsvtav1' in self.available_encoders:
                settings.append({
                    'codec': 'libsvtav1',
                    'crf': 33 if profile == 'quality' else 35,
                    'preset': '7' if profile == 'quality' else '8',
                    'tune': None,
                    'container': 'mkv',
                    'audio_codec': 'libopus' if use_opus else default_audio_codec,
                    'audio_bitrate': default_audio_bitrate,
                    'technique': 'svtav1'
                })

                if profile == 'size':
                    # SUPER EXTREMO (más compresión)
                    settings.append({
                        'codec': 'libsvtav1',
                        'crf': 40,
                        'preset': '10',
                        'tune': None,
                        'container': 'mkv',
                        'audio_codec': 'libopus' if use_opus else default_audio_codec,
                        'audio_bitrate': '48k',
                        'vf': super_vf,
                        'fps': super_fps,
                        'technique': 'super_extreme_av1'
                    })
            elif 'libaom-av1' in self.available_encoders:
                settings.append({
                    'codec': 'libaom-av1',
                    'crf': 33 if profile == 'quality' else 35,
                    'preset': ('4' if (profile == 'quality' and float(target_savings_percent) >= 70.0 and (not fast_mode)) else ('6' if profile == 'quality' else '8')),
                    'tune': None,
                    'container': 'mkv',
                    'audio_codec': 'libopus' if use_opus else default_audio_codec,
                    'audio_bitrate': default_audio_bitrate,
                    'technique': 'aom_av1'
                })

                if profile == 'size':
                    # SUPER EXTREMO (más compresión)
                    settings.append({
                        'codec': 'libaom-av1',
                        'crf': 40,
                        'preset': '8',
                        'tune': None,
                        'container': 'mkv',
                        'audio_codec': 'libopus' if use_opus else default_audio_codec,
                        'audio_bitrate': '48k',
                        'vf': super_vf,
                        'fps': super_fps,
                        'technique': 'super_extreme_av1'
                    })

            if 'libvpx-vp9' in self.available_encoders:
                settings.append({
                    'codec': 'libvpx-vp9',
                    'crf': 32 if profile == 'quality' else 33,
                    'preset': '4',
                    'tune': None,
                    'container': 'mkv',
                    'audio_codec': 'libopus' if use_opus else default_audio_codec,
                    'audio_bitrate': default_audio_bitrate,
                    'technique': 'vp9'
                })

                if profile == 'size':
                    # SUPER EXTREMO (más compresión)
                    settings.append({
                        'codec': 'libvpx-vp9',
                        'crf': 38,
                        'preset': '6',
                        'tune': None,
                        'container': 'mkv',
                        'audio_codec': 'libopus' if use_opus else default_audio_codec,
                        'audio_bitrate': '48k',
                        'vf': super_vf,
                        'fps': super_fps,
                        'technique': 'super_extreme_vp9'
                    })
        
        # Configuraciones básicas según contenido
        # Nota: para velocidad, usamos presets más rápidos en CPU.
        cpu_preset = 'medium'
        try:
            cpu_preset = str(os.environ.get('ULTRA_VIDEO_CPU_PRESET', '') or '').strip() or cpu_preset
        except:
            cpu_preset = 'medium'
        
        # Optimización para computadoras viejas (low resource) o modo rápido
        if fast_mode or getattr(self, 'low_resource_mode', False):
            cpu_preset = 'superfast'

        cpu_first = bool(fast_mode or getattr(self, 'low_resource_mode', False))
        if features['content_type'] == 'screencast':
            cpu_a = {
                'codec': 'libx264',
                'crf': _pick_crf('libx264', 'screencast'),
                'preset': cpu_preset,
                'tune': 'animation',
                'container': 'mp4',
                'audio_codec': default_audio_codec,
                'audio_bitrate': default_audio_bitrate,
                'x264_params': x264_params,
                'technique': 'x264_screencast',
            }
            cpu_b = {
                'codec': 'libx265',
                'crf': _pick_crf('libx265', 'screencast'),
                'preset': cpu_preset,
                'tune': 'animation',
                'container': 'mp4',
                'audio_codec': default_audio_codec,
                'audio_bitrate': default_audio_bitrate,
                'x265_params': x265_params,
                'technique': 'x265_screencast',
            }
        elif features['content_type'] == 'movie':
            cpu_a = {
                'codec': 'libx264',
                'crf': _pick_crf('libx264', 'movie'),
                'preset': cpu_preset,
                'tune': 'film',
                'container': 'mp4',
                'audio_codec': default_audio_codec,
                'audio_bitrate': default_audio_bitrate,
                'x264_params': x264_params,
                'technique': 'x264_movie',
            }
            cpu_b = {
                'codec': 'libx265',
                'crf': _pick_crf('libx265', 'movie'),
                'preset': cpu_preset,
                'tune': 'film',
                'container': 'mp4',
                'audio_codec': default_audio_codec,
                'audio_bitrate': default_audio_bitrate,
                'x265_params': x265_params,
                'technique': 'x265_movie',
            }
        else:
            cpu_a = {
                'codec': 'libx264',
                'crf': _pick_crf('libx264', 'general'),
                'preset': cpu_preset,
                'tune': None,
                'container': 'mp4',
                'audio_codec': default_audio_codec,
                'audio_bitrate': default_audio_bitrate,
                'x264_params': x264_params,
                'technique': 'x264_general',
            }
            cpu_b = {
                'codec': 'libx265',
                'crf': _pick_crf('libx265', 'general'),
                'preset': cpu_preset,
                'tune': None,
                'container': 'mp4',
                'audio_codec': default_audio_codec,
                'audio_bitrate': default_audio_bitrate,
                'x265_params': x265_params,
                'technique': 'x265_general',
            }
        settings.extend([cpu_a, cpu_b] if cpu_first else [cpu_b, cpu_a])
        
        # Ajustes según resolución
        for s in settings:
            if features['resolution'] > 1920 * 1080:  # 4K+
                try:
                    if 'crf' in s:
                        s['crf'] = s['crf'] - 1  # Mejor calidad para alta resolución
                except:
                    pass
        
        # Ajustes según movimiento
        if features.get('is_high_motion', False):
            for s in settings:
                # Si el preset no es un string (por ejemplo presets numéricos en AV1/VP9)
                # lo dejamos como viene.
                try:
                    if fast_mode and isinstance(s.get('preset'), str) and s.get('codec') in ('libx264', 'libx265'):
                        p = str(s.get('preset') or '').strip().lower()
                        if p in ('medium', 'slow', 'slower', 'veryslow'):
                            s['preset'] = 'superfast'
                except:
                    pass

                # En alto movimiento, H.265 suele necesitar CRF un poco más bajo para evitar artefactos.
                # Como queremos más compresión igualmente, bajamos solo 1.
                try:
                    if s.get('codec') == 'libx265':
                        s['crf'] = max(int(s.get('crf', 30)) - 1, 20)
                except:
                    pass

        def _preset_to_crf_delta(preset_name):
            try:
                p = str(preset_name or '').strip().lower()
            except Exception:
                p = ''
            if p in ('fast', 'faster'):
                return 1
            if p in ('veryfast',):
                return 2
            if p in ('superfast',):
                return 3
            if p in ('ultrafast',):
                return 4
            return 0

        for s in settings:
            try:
                if s.get('codec') not in ('libx264', 'libx265'):
                    continue
                if 'crf' not in s:
                    continue
                d = _preset_to_crf_delta(s.get('preset'))
                if not d:
                    continue
                s['crf'] = max(18, min(38, int(s.get('crf', 30)) + int(d)))
            except Exception:
                continue
        
        try:
            pattern_key = f"{features.get('content_type')}_{features.get('resolution')}"
            patterns = self.learning_data.get('video_patterns') if isinstance(self.learning_data, dict) else None
            pattern = patterns.get(pattern_key) if isinstance(patterns, dict) else None
            best_settings = pattern.get('best_settings') if isinstance(pattern, dict) else None
            if isinstance(best_settings, dict) and best_settings:
                best_copy = dict(best_settings)
                match_idx = None
                for idx, s in enumerate(settings):
                    try:
                        if (
                            str(s.get('codec') or '') == str(best_copy.get('codec') or '') and
                            str(s.get('container') or '') == str(best_copy.get('container') or '') and
                            str(s.get('audio_codec') or '') == str(best_copy.get('audio_codec') or '') and
                            str(s.get('audio_bitrate') or '') == str(best_copy.get('audio_bitrate') or '') and
                            str(s.get('preset') or '') == str(best_copy.get('preset') or '') and
                            str(s.get('crf') or '') == str(best_copy.get('crf') or '')
                        ):
                            match_idx = idx
                            break
                    except Exception:
                        continue
                if match_idx is None:
                    settings.insert(0, best_copy)
                elif match_idx > 0:
                    settings.insert(0, settings.pop(match_idx))
        except Exception:
            pass

        return settings
    
    def compress_video(self, input_path, output_path, settings, progress_cb=None, duration_s=None):
        """Comprime video con configuración simplificada y robusta"""
        if not self.ffmpeg_available:
            return False, "FFmpeg no disponible"
        
        try:
            def _emit(payload):
                try:
                    if progress_cb:
                        progress_cb(payload)
                except Exception:
                    pass

            # Construir comando FFmpeg simplificado
            cmd = [
                self.ffmpeg_path,
                '-hide_banner',
                '-loglevel', 'error',
                '-nostdin',
                '-y',
                '-fflags', '+genpts',
                '-progress', 'pipe:1',
                '-nostats',
                '-stats_period', '0.5',
            ]

            try:
                fast_probe_enabled = str(os.environ.get('ULTRA_VIDEO_FAST_PROBE', '1') or '').strip().lower() in ('1', 'true', 'yes', 'y', 'on')
            except Exception:
                fast_probe_enabled = True
            try:
                force_full_probe = bool((settings or {}).get('_ultra_full_probe', False))
            except Exception:
                force_full_probe = False
            if fast_probe_enabled and (not force_full_probe):
                try:
                    probesize = str(os.environ.get('ULTRA_VIDEO_PROBESIZE', '32M') or '32M').strip()
                except Exception:
                    probesize = '32M'
                try:
                    analyzeduration = str(os.environ.get('ULTRA_VIDEO_ANALYZEDURATION', '15000000') or '15000000').strip()
                except Exception:
                    analyzeduration = '15000000'
                cmd.extend(['-probesize', probesize, '-analyzeduration', analyzeduration])

            cmd.extend(['-i', input_path])

            # Mapear streams explícitamente para evitar pistas no deseadas (subs, data, etc.)
            cmd.extend(['-map', '0:v:0'])
            cmd.extend(['-map', '0:a:0?'])
            cmd.extend(['-sn', '-dn'])

            # Quitar metadata/chapters (ahorra un poco y evita rarezas)
            cmd.extend(['-map_metadata', '-1'])
            cmd.extend(['-map_chapters', '-1'])
            
            # Codec video
            codec = settings['codec']
            cmd.extend(['-c:v', codec])

            # NVENC no usa CRF. Usar constqp (muy rápido) por defecto.
            if codec in ('h264_nvenc', 'hevc_nvenc'):
                try:
                    cmd.extend(['-preset', str(settings.get('preset', 'p5'))])
                except:
                    pass
                try:
                    rc = str(settings.get('rc', 'constqp'))
                    cmd.extend(['-rc', rc])
                    if rc == 'constqp':
                        qp = int(settings.get('qp', 26))
                        cmd.extend(['-qp:v', str(qp)])
                    else:
                        # En VBR/CBR, permitir control por bitrate objetivo
                        if settings.get('b_v') is not None:
                            cmd.extend(['-b:v', str(settings.get('b_v'))])
                        if settings.get('maxrate') is not None:
                            cmd.extend(['-maxrate', str(settings.get('maxrate'))])
                        if settings.get('bufsize') is not None:
                            cmd.extend(['-bufsize', str(settings.get('bufsize'))])
                except:
                    pass
            else:
                cmd.extend(['-crf', str(settings['crf'])])

            # Filtros / FPS (para super extremo)
            if settings.get('vf'):
                cmd.extend(['-vf', str(settings['vf'])])
            if settings.get('fps'):
                cmd.extend(['-r', str(settings['fps'])])

            # Preset: libx264/libx265 usan -preset textual; SVT-AV1 usa -preset numérico;
            # VP9 usa -cpu-used. Lo manejamos por codec.
            if codec in ('libx264', 'libx265'):
                cmd.extend(['-preset', str(settings.get('preset', 'slow'))])
                cmd.extend(['-threads', '0'])
            elif codec == 'libsvtav1':
                cmd.extend(['-b:v', '0'])
                cmd.extend(['-preset', str(settings.get('preset', '8'))])
                cmd.extend(['-svtav1-params', 'tune=0:enable-qm=1:qm-min=0:qm-max=15:film-grain=0'])
            elif codec == 'libaom-av1':
                cmd.extend(['-b:v', '0'])
                cmd.extend(['-cpu-used', str(settings.get('preset', '6'))])
                cmd.extend(['-row-mt', '1'])
                cmd.extend(['-tiles', '2x2'])
            elif codec == 'libvpx-vp9':
                cmd.extend(['-b:v', '0'])
                cmd.extend(['-cpu-used', str(settings.get('preset', '4'))])
                cmd.extend(['-deadline', 'good'])
                cmd.extend(['-row-mt', '1'])
                cmd.extend(['-tile-columns', '2'])
                cmd.extend(['-tile-rows', '1'])
            
            # Tune solo si no es 'none'
            if settings.get('tune') and settings['tune'] != 'none':
                cmd.extend(['-tune', settings['tune']])

            try:
                if codec == 'libx264' and settings.get('x264_params'):
                    cmd.extend(['-x264-params', str(settings.get('x264_params'))])
                elif codec == 'libx265' and settings.get('x265_params'):
                    cmd.extend(['-x265-params', str(settings.get('x265_params'))])
            except Exception:
                pass
            
            # Codec audio
            audio_codec = settings.get('audio_codec') or 'aac'
            audio_bitrate = settings.get('audio_bitrate') or '96k'
            if str(audio_codec).strip().lower() == 'copy':
                cmd.extend(['-c:a', 'copy'])
            else:
                cmd.extend(['-c:a', audio_codec])
                cmd.extend(['-b:a', audio_bitrate])

            # Alinear timestamps del audio para evitar problemas de duración/seek (común en MKV/Opus)
            try:
                if audio_codec == 'libopus':
                    cmd.extend(['-af', 'aresample=async=1:first_pts=0'])
            except:
                pass
            
            # Optimizaciones básicas
            # faststart solo aplica a MP4.
            if str(settings.get('container', 'mp4')).lower() == 'mp4':
                cmd.extend(['-movflags', '+faststart'])
                # Mejor compatibilidad HEVC en MP4
                try:
                    if settings.get('codec') in ('libx265', 'hevc_nvenc'):
                        cmd.extend(['-tag:v', 'hvc1'])
                except:
                    pass
            else:
                # MKV/WebM: mejorar interleaving para seeking estable
                cmd.extend(['-max_interleave_delta', '0'])
            cmd.extend([
                '-pix_fmt', 'yuv420p',
                '-max_muxing_queue_size', '1024',
            ])
            
            cmd.append(output_path)
            
            _duration_s = None
            try:
                if duration_s is not None:
                    _duration_s = float(duration_s)
            except Exception:
                _duration_s = None
            if not _duration_s:
                try:
                    _duration_s = float(self._probe_duration_seconds(input_path) or 0.0)
                except Exception:
                    _duration_s = None

            timeout_s = None
            try:
                raw = str(os.environ.get('ULTRA_VIDEO_ENCODE_TIMEOUT', '') or '').strip()
                if raw:
                    timeout_s = int(raw)
            except Exception:
                timeout_s = None
            if timeout_s is None:
                timeout_s = 10800
            try:
                timeout_s = max(60, min(int(timeout_s), 86400))
            except Exception:
                timeout_s = 10800

            _emit({
                'phase': 'start',
                'input_path': input_path,
                'output_path': output_path,
                'codec': codec,
                'duration_s': _duration_s,
                'settings': dict(settings or {}),
            })

            print(f"Comando FFmpeg: {' '.join(cmd)}")
            popen_kw = dict(self._subprocess_hidden_window_kwargs())
            start_ts = time.time()
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                text=True,
                errors='ignore',
                **popen_kw
            )

            last_progress_ts = start_ts
            last_out_time_s = 0.0
            last_emit_ts = 0.0
            last_lines = []
            prog = {}
            q = queue.Queue()

            def _reader():
                try:
                    if process.stdout is None:
                        return
                    for ln in process.stdout:
                        try:
                            q.put(ln)
                        except Exception:
                            pass
                finally:
                    try:
                        q.put(None)
                    except Exception:
                        pass

            try:
                threading.Thread(target=_reader, daemon=True).start()
            except Exception:
                pass
            while True:
                now_wall = None
                try:
                    now_wall = time.time()
                except Exception:
                    now_wall = None
                try:
                    if now_wall is not None and (now_wall - start_ts) > float(timeout_s):
                        raise subprocess.TimeoutExpired(cmd='ffmpeg', timeout=timeout_s)
                except subprocess.TimeoutExpired:
                    try:
                        process.kill()
                    except Exception:
                        pass
                    try:
                        process.wait(timeout=5)
                    except Exception:
                        pass
                    return False, f"Timeout: ffmpeg excedió {timeout_s}s"
                line = None
                try:
                    line = q.get(timeout=0.15)
                except Exception:
                    line = None
                if line is None:
                    if process.poll() is not None:
                        break
                    continue

                s = str(line).strip()
                if s:
                    last_lines.append(s)
                    if len(last_lines) > 80:
                        last_lines = last_lines[-80:]

                if '=' not in s:
                    continue

                k, v = s.split('=', 1)
                k = (k or '').strip()
                v = (v or '').strip()
                if not k:
                    continue
                prog[k] = v

                if k != 'progress':
                    continue

                now = time.time()
                last_progress_ts = now
                out_time_s = None
                try:
                    if 'out_time_ms' in prog:
                        out_time_s = float(prog.get('out_time_ms') or 0.0) / 1000000.0
                    elif 'out_time_us' in prog:
                        out_time_s = float(prog.get('out_time_us') or 0.0) / 1000000.0
                    elif 'out_time' in prog:
                        t = str(prog.get('out_time') or '').strip()
                        if t and ':' in t:
                            hh, mm, ss = t.split(':', 2)
                            out_time_s = (float(hh) * 3600.0) + (float(mm) * 60.0) + float(ss)
                except Exception:
                    out_time_s = None

                if out_time_s is None:
                    out_time_s = last_out_time_s
                try:
                    last_out_time_s = max(float(last_out_time_s), float(out_time_s))
                except Exception:
                    pass

                speed = None
                try:
                    sp = str(prog.get('speed') or '').strip().lower()
                    if sp.endswith('x'):
                        speed = float(sp[:-1])
                    elif sp:
                        speed = float(sp)
                except Exception:
                    speed = None

                percent = None
                try:
                    if _duration_s and _duration_s > 0:
                        percent = max(0.0, min(100.0, (float(out_time_s) / float(_duration_s)) * 100.0))
                except Exception:
                    percent = None

                eta_s = None
                try:
                    if _duration_s and _duration_s > 0 and out_time_s is not None:
                        remaining = max(0.0, float(_duration_s) - float(out_time_s))
                        if speed and speed > 0:
                            eta_s = remaining / speed
                        else:
                            elapsed = max(0.001, float(now - start_ts))
                            if percent and percent > 0.1:
                                eta_s = (elapsed * (100.0 - percent)) / percent
                except Exception:
                    eta_s = None

                if now - last_emit_ts >= 0.25 or (percent is not None and percent >= 99.9):
                    last_emit_ts = now
                    _emit({
                        'phase': 'encode',
                        'codec': codec,
                        'duration_s': _duration_s,
                        'out_time_s': out_time_s,
                        'percent': percent,
                        'eta_s': eta_s,
                        'speed': prog.get('speed'),
                        'fps': prog.get('fps'),
                        'frame': prog.get('frame'),
                        'bitrate': prog.get('bitrate'),
                        'total_size': prog.get('total_size'),
                    })

                prog = {}

            try:
                rc = int(process.returncode or 0)
            except Exception:
                rc = 1
            stdout = '\n'.join(last_lines)
            stderr = stdout
            
            if rc == 0:
                # Verificar que el archivo se creó
                if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    # Validar duración aproximada para detectar streams rotos
                    try:
                        src_dur = self._probe_duration_seconds(input_path)
                        out_dur = self._probe_duration_seconds(output_path)
                        tol = 1.0
                        try:
                            if src_dur > 60:
                                tol = max(1.0, min(5.0, src_dur * 0.005))
                        except:
                            tol = 1.0
                        if src_dur > 1 and out_dur > 1 and abs(src_dur - out_dur) > tol:
                            # Si el contenedor es MKV y usamos Opus, reintentar con AAC (más robusto)
                            if str(settings.get('container', '')).lower() == 'mkv' and (settings.get('audio_codec') == 'libopus'):
                                print("Duración sospechosa con Opus, reintentando audio AAC...")
                                retry = dict(settings)
                                retry['audio_codec'] = 'aac'
                                retry['audio_bitrate'] = '96k'
                                return self.compress_video(input_path, output_path, retry, progress_cb=progress_cb, duration_s=_duration_s)

                            # Para cualquier otro caso, rechazar el resultado para no entregar videos con duración incorrecta
                            try:
                                os.unlink(output_path)
                            except:
                                pass
                            return False, "Duración inválida"
                    except:
                        pass
                    print(f"Compresión exitosa: {output_path}")
                    _emit({'phase': 'end', 'success': True, 'output_path': output_path})
                    return True, "Compresión exitosa"
                else:
                    return False, "Error: Archivo de salida no creado"
            else:
                if fast_probe_enabled and (not force_full_probe):
                    retry = dict(settings or {})
                    retry['_ultra_full_probe'] = True
                    return self.compress_video(input_path, output_path, retry, progress_cb=progress_cb, duration_s=_duration_s)
                if str(audio_codec).strip().lower() == 'copy':
                    retry = dict(settings or {})
                    retry['audio_codec'] = 'aac'
                    retry.setdefault('audio_bitrate', '112k')
                    return self.compress_video(input_path, output_path, retry, progress_cb=progress_cb, duration_s=_duration_s)
                print(f"Error FFmpeg stdout: {stdout}")
                print(f"Error FFmpeg stderr: {stderr}")
                return False, f"Error: {stderr[:300]}"
                
        except Exception as e:
            print(f"Excepción en compresión: {e}")
            return False, f"Error: {str(e)}"
    
    def analyze_and_compress(self, video_path, output_dir=None, progress_cb=None):
        """Analiza y comprime video automáticamente"""
        if not self.ffmpeg_available:
            return None
        
        # Analizar video
        features = self.analyze_video(video_path)
        settings_list = None
        original_size = 0
        if not features:
            try:
                original_size = int(os.path.getsize(video_path) or 0)
            except Exception:
                original_size = 0
            low_res = bool(getattr(self, 'low_resource_mode', False))
            features = {
                'size': original_size,
                'duration': None,
                'width': 0,
                'height': 0,
                'codec': '',
                'container': '',
            }
            settings_list = [{
                'codec': 'libx264',
                'crf': 27 if low_res else 26,
                'preset': 'superfast' if low_res else 'veryfast',
                'tune': None,
                'container': 'mp4',
                'audio_codec': 'aac',
                'audio_bitrate': '96k',
                'technique': 'fallback_x264',
            }]
        else:
            try:
                original_size = int(features.get('size') or 0)
            except Exception:
                original_size = 0
            settings_list = self.get_optimal_settings(features)
        
        # Probar configuraciones
        best_result = None

        target_savings_percent = 95.0
        try:
            target_savings_percent = float(os.environ.get('ULTRA_VIDEO_TARGET_SAVINGS', '80') or '80')
        except:
            target_savings_percent = 80.0

        # Por defecto: estrategia automática (rápido + menor tamaño)
        # - Probar 1er candidato (suele ser NVENC si está disponible)
        # - Si ahorra lo suficiente, aceptar
        # - Si no, probar 2do candidato (CPU x265) y elegir el mejor
        # Para modo exhaustivo (probar todo y elegir el mejor), usar:
        # ULTRA_VIDEO_SEARCH_BEST=1
        search_best = str(os.environ.get('ULTRA_VIDEO_SEARCH_BEST', '0')).strip() in ('1', 'true', 'yes', 'on')

        max_tries = None
        try:
            v = str(os.environ.get('ULTRA_VIDEO_MAX_TRIES', '') or '').strip()
            if v:
                max_tries = max(1, int(v))
        except:
            max_tries = None

        if max_tries is None and not search_best:
            max_tries = 2
        try:
            if (not search_best) and bool(getattr(self, 'low_resource_mode', False)):
                max_tries = min(int(max_tries or 2), 2)
        except Exception:
            pass

        # Si el primer intento ya ahorra lo suficiente, aceptamos para ganar tiempo.
        min_accept_savings = 10.0
        try:
            min_accept_savings = float(os.environ.get('ULTRA_VIDEO_MIN_ACCEPT_SAVINGS', '10') or '10')
        except:
            min_accept_savings = 10.0
        
        # Gate opcional por VMAF (para buscar máxima compresión SIN caer debajo de un umbral)
        enable_vmaf = str(os.environ.get('ULTRA_VIDEO_ENABLE_VMAF', '0')).strip() in ('1', 'true', 'yes', 'on')
        vmaf_min = 0.0
        try:
            vmaf_min = float(os.environ.get('ULTRA_VIDEO_VMAF_MIN', '93') or '93')
        except:
            vmaf_min = 93.0

        tries = 0
        for settings in settings_list:
            if max_tries is not None and tries >= max_tries:
                break

            # Crear archivo temporal
            container = str(settings.get('container', 'mp4')).lower()
            suffix = '.mkv' if container == 'mkv' else '.mp4'
            tmp_path = None
            try:
                fd, p = tempfile.mkstemp(suffix=suffix)
                os.close(fd)
                try:
                    os.unlink(p)
                except Exception:
                    pass
                tmp_path = p
            except Exception:
                with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                    tmp_path = tmp.name
                try:
                    os.unlink(tmp_path)
                except Exception:
                    pass
            
            try:
                if progress_cb:
                    progress_cb({
                        'phase': 'attempt',
                        'attempt': int(tries + 1),
                        'max_tries': max_tries,
                        'codec': settings.get('codec'),
                        'technique': settings.get('technique'),
                    })
            except Exception:
                pass
            t0 = None
            try:
                t0 = time.time()
            except Exception:
                t0 = None
            success, message = self.compress_video(video_path, tmp_path, settings, progress_cb=progress_cb, duration_s=features.get('duration'))
            elapsed_s = 0.0
            try:
                if t0 is not None:
                    elapsed_s = float(time.time() - t0)
            except Exception:
                elapsed_s = 0.0

            tries += 1

            if success:
                # Validación opcional de calidad (VMAF muestreado)
                if enable_vmaf:
                    try:
                        score = self._vmaf_sample(video_path, tmp_path)
                        if score is not None and score < vmaf_min:
                            print(f"VMAF bajo ({score:.2f} < {vmaf_min}), descartando configuración")
                            try:
                                os.unlink(tmp_path)
                            except:
                                pass
                            continue
                    except:
                        pass

                # Verificar tamaño
                compressed_size = os.path.getsize(tmp_path)
                savings = (1 - compressed_size / original_size) * 100
                
                replace_best = False
                if not best_result:
                    replace_best = True
                else:
                    try:
                        best_s = float(best_result.get('savings_percent') or 0.0)
                    except Exception:
                        best_s = 0.0
                    try:
                        best_t = float(best_result.get('elapsed_s') or 0.0)
                    except Exception:
                        best_t = 0.0

                    if savings > (best_s + 0.1):
                        replace_best = True
                    elif savings >= (best_s - 1e-6):
                        if elapsed_s > 0.0 and (best_t <= 0.0 or elapsed_s < best_t):
                            replace_best = True

                if replace_best:
                    # Si reemplazamos el mejor, limpiamos el anterior
                    try:
                        if best_result and best_result.get('temp_path') and os.path.exists(best_result.get('temp_path')):
                            os.unlink(best_result.get('temp_path'))
                    except:
                        pass

                    best_result = {
                        'settings': settings,
                        'temp_path': tmp_path,
                        'savings_percent': savings,
                        'original_size': original_size,
                        'compressed_size': compressed_size,
                        'elapsed_s': elapsed_s,
                        'features': features
                    }
                else:
                    # No es el mejor, limpiar este temporal
                    try:
                        os.unlink(tmp_path)
                    except:
                        pass

                # Si alcanzamos el objetivo de ahorro, aceptar.
                try:
                    if (not search_best) and savings >= float(target_savings_percent):
                        break
                except:
                    pass

                # Estrategia rápida: si el 1er intento ya cumple ahorro mínimo (pero no buscamos target alto), aceptar.
                if (not search_best) and tries == 1:
                    try:
                        if float(target_savings_percent) <= float(min_accept_savings) and savings >= min_accept_savings:
                            break
                    except:
                        pass
            else:
                # Limpiar temporal si falló
                try:
                    os.unlink(tmp_path)
                except:
                    pass
        
        # Guardar resultado permanente
        if best_result:
            if not output_dir:
                try:
                    output_dir = os.path.dirname(os.path.abspath(video_path))
                except Exception:
                    output_dir = None
            if output_dir:
                try:
                    os.makedirs(output_dir, exist_ok=True)
                except Exception:
                    pass

                base_name = Path(video_path).stem
                container = str(best_result.get('settings', {}).get('container', 'mp4')).lower()
                ext = 'mkv' if container == 'mkv' else 'mp4'
                final_path = os.path.join(output_dir, f"{base_name}_compressed.{ext}")
                try:
                    if os.path.exists(final_path):
                        n = 1
                        while True:
                            cand = os.path.join(output_dir, f"{base_name}_compressed_{n}.{ext}")
                            if not os.path.exists(cand):
                                final_path = cand
                                break
                            n += 1
                except Exception:
                    pass
                
                try:
                    shutil.move(best_result['temp_path'], final_path)
                except Exception:
                    try:
                        shutil.copy2(best_result['temp_path'], final_path)
                        try:
                            os.unlink(best_result['temp_path'])
                        except Exception:
                            pass
                    except Exception:
                        final_path = best_result.get('temp_path')

                best_result['output_path'] = final_path
                best_result['temp_path'] = final_path
                try:
                    best_result['compression_time'] = float(best_result.get('elapsed_s') or 0.0)
                except Exception:
                    pass
            
            try:
                self.update_learning_data(video_path, best_result)
            except Exception:
                pass
        
        return best_result
    
    def update_learning_data(self, original_path, result):
        """Actualiza datos de aprendizaje"""
        self.learning_data['total_videos_processed'] += 1
        self.learning_data['total_bytes_saved'] += result['original_size'] - result['compressed_size']
        
        # Guardar patrón exitoso
        pattern_key = f"{result['features']['content_type']}_{result['features']['resolution']}"
        if pattern_key not in self.learning_data['video_patterns']:
            self.learning_data['video_patterns'][pattern_key] = {
                'best_settings': result['settings'],
                'success_count': 0,
                'avg_savings': 0
            }
        
        pattern = self.learning_data['video_patterns'][pattern_key]
        pattern['success_count'] += 1
        pattern['avg_savings'] = (pattern['avg_savings'] + result['savings_percent']) / 2
        try:
            t = float(result.get('elapsed_s') or result.get('compression_time') or 0.0)
        except Exception:
            t = 0.0
        try:
            if t > 0.0:
                prev = float(pattern.get('avg_time_s') or 0.0)
                if prev > 0.0:
                    pattern['avg_time_s'] = (prev + t) / 2.0
                else:
                    pattern['avg_time_s'] = t
        except Exception:
            pass
        
        self.save_video_learning_data()

# Función de prueba
if __name__ == "__main__":
    compressor = VideoCompressorAI()
    
    if not compressor.ffmpeg_available:
        print("FFmpeg no está instalado. Por favor, instálalo para usar la compresión de videos.")
        print("Instrucciones:")
        print("1. Descargar FFmpeg desde https://ffmpeg.org/download.html")
        print("2. Agregar FFmpeg al PATH del sistema")
    else:
        print("Sistema de compresión de videos listo!")
        print("FFmpeg detectado y funcionando.")
