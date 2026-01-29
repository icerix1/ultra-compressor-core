#!/usr/bin/env python3
"""
Sistema EXTREMO de Compresión de Videos con IA
Técnicas de vanguardia para 90% compresión manteniendo calidad
"""

import os
import subprocess
import json
import threading
import tempfile
import shutil
from pathlib import Path
import time
import math
import sys

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except Exception:
    np = None
    NUMPY_AVAILABLE = False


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

class ExtremeVideoCompressorAI:
    """Sistema AI de compresión extrema (hasta 90%)"""
    
    def __init__(self):
        self.learning_data = self.load_learning_data()
        self.internet_techniques = self.load_internet_techniques()
        self.ffmpeg_available = self.check_ffmpeg()
        self.available_codecs = self.check_available_codecs()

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

            import sys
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
            class _UltraBuf(ctypes.Structure):
                _fields_ = [
                    ('ptr', ctypes.c_void_p),
                    ('len', ctypes.c_size_t),
                ]
            fn_complexity = None
            fn_var = None
            fn_motion = None
            fn_scenes = None
            fn_probe = None
            fn_free = None
            try:
                fn_complexity = getattr(lib, 'ultra_video_complexity_i_w')
            except Exception:
                fn_complexity = None
            try:
                fn_var = getattr(lib, 'ultra_video_bitrate_variance_i_w')
            except Exception:
                fn_var = None
            try:
                fn_motion = getattr(lib, 'ultra_video_motion_level_i_w')
            except Exception:
                fn_motion = None
            try:
                fn_scenes = getattr(lib, 'ultra_video_scene_count_i_w')
            except Exception:
                fn_scenes = None
            try:
                fn_probe = getattr(lib, 'ultra_video_probe_summary_w')
            except Exception:
                fn_probe = None
            try:
                fn_free = getattr(lib, 'ultra_free')
            except Exception:
                fn_free = None

            if fn_complexity is not None:
                fn_complexity.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32]
                fn_complexity.restype = ctypes.c_int32
            if fn_var is not None:
                fn_var.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32]
                fn_var.restype = ctypes.c_int32
            if fn_motion is not None:
                fn_motion.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                fn_motion.restype = ctypes.c_int32
            if fn_scenes is not None:
                fn_scenes.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                fn_scenes.restype = ctypes.c_int32
            if fn_probe is not None:
                fn_probe.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                fn_probe.restype = _UltraBuf
            if fn_free is not None:
                fn_free.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                fn_free.restype = None

            if fn_complexity is None and fn_var is None and fn_motion is None and fn_scenes is None and fn_probe is None:
                return None

            core = {'dll': dll_path, 'lib': lib, 'UltraBuf': _UltraBuf}
            try:
                setattr(self, '_ultra_rust_core_cache', core)
            except Exception:
                pass
            return core
        except Exception:
            return None

    def check_ffmpeg(self):
        """Verifica FFmpeg con soporte avanzado"""
        try:
            result = subprocess.run(
                ['ffmpeg', '-version'],
                capture_output=True,
                text=True,
                timeout=5,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            return result.returncode == 0
        except:
            return False
    
    def check_available_codecs(self):
        """Verifica qué codecs avanzados están disponibles"""
        codecs = {
            'libx264': False,
            'libx265': False,
            'libaom-av1': False,
            'libsvtav1': False,
            'libvpx-vp9': False,
            'h264_nvenc': False,
            'hevc_nvenc': False
        }
        
        try:
            result = subprocess.run(
                ['ffmpeg', '-hide_banner', '-encoders'],
                capture_output=True,
                text=True,
                timeout=10,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            for codec in codecs:
                if codec in result.stdout:
                    codecs[codec] = True
                    print(f"✓ Codec disponible: {codec}")
                    
        except:
            pass
            
        return codecs
    
    def load_learning_data(self):
        """Carga datos de aprendizaje extremo"""
        try:
            p = _app_json_path('extreme_video_compression_ai.json')
            if p and os.path.exists(p):
                with open(p, 'r') as f:
                    return json.load(f)
        except:
            pass
        return {
            'extreme_patterns': {},
            'neural_weights': {},
            'temporal_filters': {},
            'codec_combinations': {},
            'compression_history': [],
            'total_videos_processed': 0,
            'total_bytes_saved': 0,
            'best_techniques': {}
        }
    
    def load_internet_techniques(self):
        """Carga técnicas experimentales de investigación"""
        return {
            'neural_compression': {
                'autoencoder': {
                    'description': 'Redes neuronales para compresión no lineal',
                    'implementation': 'Simulado con filtros avanzados'
                },
                'gans': {
                    'description': 'Redes generativas para reconstrucción',
                    'implementation': 'Filtros psico-visuales mejorados'
                }
            },
            'temporal_methods': {
                'motion_compensation': {
                    'description': 'Compensación de movimiento entre frames',
                    'params': 'me=tesa:subme=6'
                },
                'temporal_filtering': {
                    'description': 'Filtrado temporal para reducir redundancia',
                    'params': 'mbrange=24:chroma_me=1'
                }
            },
            'spatial_methods': {
                'adaptive_quant': {
                    'description': 'Cuantización adaptativa espacial',
                    'params': 'aq-mode=3:aq-strength=1.5'
                },
                'psy_optimization': {
                    'description': 'Optimización psico-visual avanzada',
                    'params': 'psy-rd=2.0:psy-rdoq=2.0'
                }
            },
            'hybrid_codecs': {
                'av1': {
                    'efficiency': '50% mejor que H.264',
                    'crf_range': '40-55 para compresión extrema'
                },
                'svt_av1': {
                    'efficiency': 'Rápido y eficiente',
                    'params': 'preset=6:tile-columns=2:tile-rows=2'
                },
                'vp9': {
                    'efficiency': '30% mejor que H.264',
                    'params': 'cpu-used=4:tile-columns=4'
                }
            }
        }
    
    def save_learning_data(self):
        """Guarda datos de aprendizaje extremo"""
        try:
            p = _app_json_path('extreme_video_compression_ai.json')
            try:
                if p:
                    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
            except Exception:
                pass
            with open(p or 'extreme_video_compression_ai.json', 'w') as f:
                json.dump(self.learning_data, f, indent=2)
        except:
            pass
    
    def analyze_video_extreme(self, video_path):
        """Análisis COMPLETO del video para compresión inteligente"""
        try:
            def _parse_rate(v):
                try:
                    s = str(v or '').strip()
                except Exception:
                    s = ''
                if not s:
                    return 30.0
                if '/' in s:
                    try:
                        a, b = s.split('/', 1)
                        num = float(a.strip())
                        den = float(b.strip())
                        if den != 0:
                            return float(num / den)
                    except Exception:
                        pass
                try:
                    return float(s)
                except Exception:
                    return 30.0

            data = None
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core['lib']
                    if hasattr(lib, 'ultra_video_probe_summary_w'):
                        buf = ctypes.create_unicode_buffer(str(video_path or ''))
                        n = 0
                        try:
                            n = max(0, int(len(buf)) - 1)
                        except Exception:
                            n = 0
                        if n > 0:
                            b = lib.ultra_video_probe_summary_w(ctypes.cast(buf, ctypes.c_void_p), n)
                            try:
                                ptr = getattr(b, 'ptr', None)
                                ln = int(getattr(b, 'len', 0) or 0)
                            except Exception:
                                ptr = None
                                ln = 0
                            if ptr and ln > 0:
                                raw = ctypes.string_at(ptr, ln)
                                try:
                                    if hasattr(lib, 'ultra_free'):
                                        lib.ultra_free(ptr, ln)
                                except Exception:
                                    pass
                                try:
                                    data = json.loads((raw or b'').decode('utf-8', errors='ignore') or '{}')
                                except Exception:
                                    data = None
            except Exception:
                data = None

            if not isinstance(data, dict) or not data:
                probe_cmd = [
                    'ffprobe', '-v', 'error', '-show_format', '-show_streams',
                    '-select_streams', 'v:0', '-of', 'json', video_path
                ]
                result = subprocess.run(
                    probe_cmd,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    stdin=subprocess.DEVNULL,
                    **self._subprocess_hidden_window_kwargs(),
                )
                if result.returncode != 0:
                    return None
                data = json.loads(result.stdout)
            
            # Extraer información básica
            video_stream = None
            for stream in data.get('streams', []):
                if stream.get('codec_type') == 'video':
                    video_stream = stream
                    break
            if not video_stream:
                try:
                    video_stream = (data.get('streams') or [{}])[0]
                except Exception:
                    video_stream = None
            
            if not video_stream:
                return None
            
            width = int(video_stream.get('width', 0))
            height = int(video_stream.get('height', 0))
            fmt = {}
            try:
                fmt = data.get('format') or {}
            except Exception:
                fmt = {}
            duration = float(fmt.get('duration', 0) or 0)
            bitrate = int(fmt.get('bit_rate', 0) or 0)
            fps = _parse_rate(video_stream.get('r_frame_rate') or video_stream.get('avg_frame_rate') or '30/1')
            
            # Análisis avanzado del video completo
            print("Analizando características completas del video...")
            
            # 1. Detección de escenas
            scene_count = self.detect_scenes(video_path)
            
            # 2. Análisis de movimiento
            motion_level = self.analyze_motion(video_path)
            
            # 3. Análisis de complejidad
            complexity = self.analyze_complexity(video_path)
            
            # 4. Distribución de bitrate
            bitrate_variance = self.analyze_bitrate_variance(video_path)
            
            # Calcular características
            features = {
                'width': width,
                'height': height,
                'duration': duration,
                'bitrate': bitrate,
                'fps': fps,
                'size': os.path.getsize(video_path),
                'scene_count': scene_count,
                'motion_level': motion_level,
                'complexity_score': complexity,
                'bitrate_variance': bitrate_variance,
                'needs_downscale': width > 1280 or height > 720,
                'target_width': min(width, 1280),
                'target_height': min(height, 720)
            }
            
            # Calcular potencial de compresión basado en análisis completo
            features['compression_potential'] = self.calculate_compression_potential(features)
            
            print(f"Análisis completo: {scene_count} escenas, movimiento: {motion_level}, complejidad: {complexity}")
            
            return features
            
        except Exception as e:
            print(f"Error en análisis: {e}")
            return None
    
    def detect_scenes(self, video_path):
        """Cuenta el número de escenas en el video"""
        try:
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core['lib']
                    if hasattr(lib, 'ultra_video_scene_count_i_w'):
                        buf = ctypes.create_unicode_buffer(str(video_path or ''))
                        n = 0
                        try:
                            n = max(0, int(len(buf)) - 1)
                        except Exception:
                            n = 0
                        if n > 0:
                            v = int(lib.ultra_video_scene_count_i_w(ctypes.cast(buf, ctypes.c_void_p), n))
                            if v >= 1:
                                return v
            except Exception:
                pass

            cmd = [
                'ffprobe', '-v', 'error',
                '-f', 'lavfi', 'movie=' + video_path.replace('\\', '/').replace(':', '\\:') + ',select=gt(scene\\,0.3),showinfo',
                '-show_entries', 'frame=pkt_pts_time',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                '-'
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if result.returncode == 0:
                scenes = [line for line in result.stdout.split('\n') if line.strip()]
                return len(scenes)
            return 1
        except:
            return 1
    
    def analyze_motion(self, video_path):
        """Analiza el nivel de movimiento del video"""
        try:
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core['lib']
                    if hasattr(lib, 'ultra_video_motion_level_i_w'):
                        buf = ctypes.create_unicode_buffer(str(video_path or ''))
                        n = 0
                        try:
                            n = max(0, int(len(buf)) - 1)
                        except Exception:
                            n = 0
                        if n > 0:
                            v = int(lib.ultra_video_motion_level_i_w(ctypes.cast(buf, ctypes.c_void_p), n))
                            if v == 0:
                                return 'bajo'
                            if v == 1:
                                return 'medio'
                            if v == 2:
                                return 'alto'
            except Exception:
                pass

            # Muestrear 10 puntos del video para analizar movimiento
            cmd = [
                'ffmpeg', '-i', video_path,
                '-vf', 'select=not(mod(n\\,1000)),mpdecimate',
                '-f', 'null', '-'
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            # Contar frames duplicados vs únicos
            if result.returncode == 0:
                lines = result.stderr.split('\n')
                dup_frames = sum(1 for line in lines if 'dup' in line and 'drop' not in line)
                total_frames = sum(1 for line in lines if 'frame=' in line)
                
                if total_frames > 0:
                    motion_ratio = 1 - (dup_frames / total_frames)
                    if motion_ratio < 0.3:
                        return 'bajo'
                    elif motion_ratio < 0.7:
                        return 'medio'
                    else:
                        return 'alto'
            return 'medio'
        except:
            return 'medio'
    
    def analyze_complexity(self, video_path):
        """Analiza la complejidad visual del video"""
        try:
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core['lib']
                    buf = ctypes.create_unicode_buffer(str(video_path or ''))
                    n = 0
                    try:
                        n = max(0, int(len(buf)) - 1)
                    except Exception:
                        n = 0
                    if n > 0:
                        v = int(lib.ultra_video_complexity_i_w(ctypes.cast(buf, ctypes.c_void_p), n, 10))
                        if 0 <= v <= 100:
                            return v
            except Exception:
                pass

            # Extraer frames clave y analizar
            cmd = [
                'ffmpeg', '-i', video_path,
                '-vf', 'select=eq(pict_type\\,I)',
                '-vframes', '10',
                '-f', 'rawvideo',
                '-pix_fmt', 'rgb24',
                '-'
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                timeout=30,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if result.returncode == 0 and len(result.stdout) > 0:
                if bool(NUMPY_AVAILABLE):
                    data = np.frombuffer(result.stdout, dtype=np.uint8)
                    if len(data) > 0:
                        complexity = np.std(data) / 255.0
                        return int(complexity * 100)

                n_total = 0
                mean = 0.0
                m2 = 0.0
                for b in result.stdout:
                    n_total += 1
                    x = float(b)
                    delta = x - mean
                    mean += delta / float(n_total)
                    delta2 = x - mean
                    m2 += delta * delta2
                if n_total >= 2:
                    var = m2 / float(n_total - 1)
                    std = math.sqrt(var)
                    return int((std / 255.0) * 100.0)
            return 50
        except:
            return 50
    
    def analyze_bitrate_variance(self, video_path):
        """Analiza la variación del bitrate a lo largo del video"""
        try:
            try:
                core = self._ultra_rust_core()
                if core:
                    import ctypes
                    lib = core['lib']
                    if hasattr(lib, 'ultra_video_bitrate_variance_i_w'):
                        buf = ctypes.create_unicode_buffer(str(video_path or ''))
                        n = 0
                        try:
                            n = max(0, int(len(buf)) - 1)
                        except Exception:
                            n = 0
                        if n > 0:
                            v = int(lib.ultra_video_bitrate_variance_i_w(ctypes.cast(buf, ctypes.c_void_p), n, 0))
                            if 0 <= v <= 100:
                                return v
            except Exception:
                pass

            cmd = [
                'ffprobe', '-v', 'error',
                '-show_frames',
                '-select_streams', 'v:0',
                '-show_entries', 'frame=pkt_size',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                video_path
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if result.returncode == 0:
                sizes = [int(line) for line in result.stdout.split('\n') if line.strip().isdigit()]
                if len(sizes) > 10:
                    import statistics
                    variance = statistics.stdev(sizes) / statistics.mean(sizes)
                    return min(variance * 100, 100)
            return 30
        except:
            return 30
    
    def calculate_compression_potential(self, features):
        """Calcula potencial basado en análisis completo"""
        potential = 30
        
        # Basado en bitrate
        if features['bitrate'] > 10000000:  # >10 Mbps
            potential += 20
        elif features['bitrate'] > 5000000:
            potential += 15
        
        # Basado en escenas (más escenas = más complejo = menos compresión)
        if features['scene_count'] < 10:
            potential += 15
        elif features['scene_count'] < 50:
            potential += 10
        
        # Basado en movimiento
        if features['motion_level'] == 'bajo':
            potential += 15
        elif features['motion_level'] == 'medio':
            potential += 5
        
        # Basado en complejidad
        if features['complexity_score'] < 30:
            potential += 15
        elif features['complexity_score'] < 60:
            potential += 5
        
        # Basado en variación de bitrate
        if features['bitrate_variance'] < 20:
            potential += 10
        
        # Basado en resolución
        if features['needs_downscale']:
            potential += 10
        
        return min(80, potential)
    
    def get_extreme_settings(self, features):
        """Genera 8 configuraciones de ALTA CALIDAD (máximo 720p)"""
        settings = []
        
        # 1. NVENC alta calidad 720p
        settings.append({
            'codec': 'h264_nvenc',
            'cq': 25,  # Calidad alta
            'preset': 'p4',
            'profile': 'high',
            'rc': 'vbr',
            'b:v': '3M',  # Bitrate más alto
            'maxrate': '4M',
            'bufsize': '8M',
            'audio_codec': 'aac',
            'audio_bitrate': '128k',  # Audio alta calidad
            'technique': 'nvenc_720p_hq',
            'downscale': True,
            'target_width': 1280,
            'target_height': 720
        })
        
        # 2. NVENC calidad original (sin downscale)
        settings.append({
            'codec': 'h264_nvenc',
            'cq': 28,
            'preset': 'p4',
            'profile': 'high',
            'rc': 'vbr',
            'b:v': '4M',
            'maxrate': '5M',
            'bufsize': '10M',
            'audio_codec': 'aac',
            'audio_bitrate': '128k',
            'technique': 'nvenc_original_hq',
            'downscale': False
        })
        
        # 3. NVENC balance velocidad-calidad
        settings.append({
            'codec': 'h264_nvenc',
            'cq': 30,
            'preset': 'p5',
            'profile': 'high',
            'rc': 'vbr',
            'b:v': '2.5M',
            'maxrate': '3.5M',
            'bufsize': '7M',
            'audio_codec': 'aac',
            'audio_bitrate': '96k',
            'technique': 'nvenc_balanced',
            'downscale': True,
            'target_width': 1280,
            'target_height': 720
        })
        
        # 4. H.264 CPU alta calidad
        settings.append({
            'codec': 'libx264',
            'crf': 23,  # Alta calidad
            'preset': 'medium',
            'profile': 'high',
            'audio_codec': 'aac',
            'audio_bitrate': '128k',
            'technique': 'x264_hq',
            'downscale': False
        })
        
        # 5. H.264 CPU rápido 720p
        settings.append({
            'codec': 'libx264',
            'crf': 25,
            'preset': 'fast',
            'profile': 'high',
            'audio_codec': 'aac',
            'audio_bitrate': '96k',
            'technique': 'x264_fast_720p',
            'downscale': True,
            'target_width': 1280,
            'target_height': 720
        })
        
        # 6. H.265 CPU alta eficiencia
        settings.append({
            'codec': 'libx265',
            'crf': 28,
            'preset': 'medium',
            'audio_codec': 'aac',
            'audio_bitrate': '128k',
            'technique': 'x265_efficient',
            'downscale': True,
            'target_width': 1280,
            'target_height': 720
        })
        
        # 7. VP9 CPU alta calidad
        if self.available_codecs.get('libvpx-vp9'):
            settings.append({
                'codec': 'libvpx-vp9',
                'crf': 31,  # Calidad alta
                'cpu_used': '2',  # Calidad sobre velocidad
                'audio_codec': 'libopus',
                'audio_bitrate': '96k',
                'technique': 'vp9_hq',
                'downscale': True,
                'target_width': 1280,
                'target_height': 720
            })
        
        # 8. AV1 CPU alta eficiencia
        if self.available_codecs.get('libaom-av1'):
            settings.append({
                'codec': 'libaom-av1',
                'crf': 33,
                'cpu_used': '4',  # Balance
                'tiles': '2x2',
                'audio_codec': 'libopus',
                'audio_bitrate': '96k',
                'technique': 'av1_efficient',
                'downscale': True,
                'target_width': 1280,
                'target_height': 720
            })
        
        return settings
    
    def compress_extreme(self, input_path, output_path, settings):
        """Compresión adaptativa (GPU o CPU)"""
        if not self.ffmpeg_available:
            return False, "FFmpeg no disponible"
        
        try:
            cmd = ['ffmpeg', '-y', '-hwaccel', 'cuda', '-i', input_path]
            
            # Downscale si es necesario
            if settings.get('downscale', False):
                target_width = settings.get('target_width', 1280)
                target_height = settings.get('target_height', 720)
                cmd.extend(['-vf', f'scale={target_width}:{target_height}'])
            
            # Codec video
            cmd.extend(['-c:v', settings['codec']])
            
            # Parámetros específicos del codec
            if settings['codec'] in ('h264_nvenc', 'hevc_nvenc'):
                # GPU NVENC
                cmd.extend(['-preset', settings['preset']])
                cmd.extend(['-cq', str(settings['cq'])])
                cmd.extend(['-rc', settings['rc']])
                cmd.extend(['-b:v', settings['b:v']])
                cmd.extend(['-maxrate', settings['maxrate']])
                cmd.extend(['-bufsize', settings['bufsize']])
                cmd.extend(['-profile:v', settings['profile']])

                # Ajustes opcionales (mejoran calidad percibida en movimiento con poco impacto de velocidad)
                if 'rc_lookahead' in settings:
                    cmd.extend(['-rc-lookahead', str(settings['rc_lookahead'])])
                if 'spatial_aq' in settings:
                    cmd.extend(['-spatial_aq', str(settings['spatial_aq'])])
                if 'temporal_aq' in settings:
                    cmd.extend(['-temporal_aq', str(settings['temporal_aq'])])
                if 'aq_strength' in settings:
                    cmd.extend(['-aq-strength', str(settings['aq_strength'])])
            elif settings['codec'] == 'libx264':
                # CPU H.264
                cmd.extend(['-preset', settings['preset']])
                cmd.extend(['-crf', str(settings['crf'])])
                cmd.extend(['-profile:v', settings['profile']])
            elif settings['codec'] == 'libx265':
                # CPU H.265
                cmd.extend(['-preset', settings['preset']])
                cmd.extend(['-crf', str(settings['crf'])])
            elif settings['codec'] == 'libvpx-vp9':
                # VP9
                cmd.extend(['-crf', str(settings['crf'])])
                cmd.extend(['-cpu-used', str(settings['cpu_used'])])
            elif settings['codec'] == 'libaom-av1':
                # AV1
                cmd.extend(['-crf', str(settings['crf'])])
                cmd.extend(['-cpu-used', str(settings['cpu_used'])])
                if 'tiles' in settings:
                    cmd.extend(['-tiles', settings['tiles']])
            
            # Audio
            cmd.extend(['-c:a', settings['audio_codec']])
            if settings.get('audio_codec') != 'copy':
                cmd.extend(['-b:a', settings['audio_bitrate']])
            
            # Optimizaciones finales
            cmd.extend([
                '-movflags', '+faststart',
                '-pix_fmt', 'yuv420p',
                '-vsync', 'cfr'
            ])
            
            cmd.append(output_path)
            
            # Ejecutar
            print(f"Compresión [{settings['technique']}]: ", end='')
            
            if settings['codec'] in ('h264_nvenc', 'hevc_nvenc'):
                print(f"GPU CQ={settings['cq']}")
            else:
                print(f"CPU CRF={settings.get('crf', settings.get('cq', 'N/A'))}")
            
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if process.returncode == 0:
                if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    return True, f"Éxito: {settings['technique']}"
                else:
                    return False, "Archivo no creado"
            else:
                return False, process.stderr[:200]
                
        except Exception as e:
            return False, f"Excepción: {str(e)}"
    
    def compress_fallback_cpu(self, input_path, output_path, settings):
        """Fallback a CPU si GPU no está disponible"""
        try:
            cmd = [
                'ffmpeg', '-y', '-i', input_path,
                '-c:v', 'libx264',
                '-preset', 'veryfast',
                '-crf', '35',
                '-c:a', 'aac',
                '-b:a', '64k',
                '-movflags', '+faststart',
                '-y'
            ]
            cmd.append(output_path)
            
            print("Fallback: usando CPU (veryfast)")
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if process.returncode == 0:
                return True, "CPU fallback éxito"
            else:
                return False, process.stderr[:200]
                
        except Exception as e:
            return False, f"Excepción CPU: {str(e)}"
    
    def analyze_and_compress_extreme(self, video_path, output_dir=None):
        """MODO INSTANTÁNEO - Sin análisis, compresión directa"""
        if not self.ffmpeg_available:
            return None
        
        print("Modo INSTANTÁNEO activado - modo PERCEPTUAL RÁPIDO (agresivo)")
        
        # Preferir GPU HEVC si está disponible (más rápido y buena eficiencia)
        use_gpu_hevc = bool(self.available_codecs.get('hevc_nvenc'))
        use_gpu_h264 = bool(self.available_codecs.get('h264_nvenc'))
        prefer_x265 = bool(self.available_codecs.get('libx265'))
        codec = 'hevc_nvenc' if use_gpu_hevc else ('h264_nvenc' if use_gpu_h264 else ('libx265' if prefer_x265 else 'libx264'))
        
        # Análisis básico rápido para ajustar CRF (sin costar mucho)
        try:
            probe_cmd = [
                'ffprobe', '-v', 'error', '-show_format', '-show_streams',
                '-select_streams', 'v:0', '-of', 'json', video_path
            ]
            result = subprocess.run(
                probe_cmd,
                capture_output=True,
                text=True,
                timeout=5,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if result.returncode == 0:
                data = json.loads(result.stdout)
                video_stream = data.get('streams', [{}])[0]

                # FPS: r_frame_rate suele venir como "60000/1001" o "60/1"
                fps = 0.0
                try:
                    rfr = str(video_stream.get('r_frame_rate', '') or '')
                    if '/' in rfr:
                        a, b = rfr.split('/', 1)
                        a = float(a)
                        b = float(b)
                        fps = a / b if b else 0.0
                    else:
                        fps = float(rfr) if rfr else 0.0
                except:
                    fps = 0.0

                features = {
                    'width': int(video_stream.get('width', 0)),
                    'height': int(video_stream.get('height', 0)),
                    'bitrate': int(data['format'].get('bit_rate', 0)),
                    'fps': fps,
                    'compression_potential': 50,  # Valor por defecto
                    'complexity_score': 50,  # Valor por defecto para evitar errores
                    'scene_count': 1,
                    'motion_level': 'medio',
                    'bitrate_variance': 30
                }
            else:
                features = {
                    'compression_potential': 50,
                    'complexity_score': 50,
                    'scene_count': 1,
                    'motion_level': 'medio',
                    'bitrate_variance': 30
                }
        except:
            features = {
                'compression_potential': 50,
                'complexity_score': 50,
                'scene_count': 1,
                'motion_level': 'medio',
                'bitrate_variance': 30
            }

        # --- Estrategia RÁPIDA pero perceptual ---
        # Objetivo: empujar 70-80% cuando haya margen, evitando degradación visible.
        # Usamos un piso de bitrate aproximado por resolución.
        try:
            w = int(features.get('width', 0) or 0)
            h = int(features.get('height', 0) or 0)
        except:
            w, h = 0, 0

        # Piso de bitrate (bps) para evitar artifacts. Ajustable.
        # Nota: esto NO garantiza "cero pérdida", pero reduce muchísimo el riesgo.
        max_dim = max(w, h)
        src_bps = 0
        try:
            src_bps = int(features.get('bitrate', 0) or 0)
        except:
            src_bps = 0

        fps = 0.0
        try:
            fps = float(features.get('fps', 0.0) or 0.0)
        except:
            fps = 0.0

        # Heurística rápida: gameplay suele ser bitrate alto y/o 60fps.
        # (sin análisis pesado de movimiento)
        is_1080p = (max_dim >= 900 and max_dim <= 1200)
        is_gameplay_like = bool((fps >= 50.0) or (src_bps >= 8_000_000))

        if max_dim >= 2160:
            min_video_bps = 7_000_000
        elif max_dim >= 1440:
            min_video_bps = 4_000_000
        elif max_dim >= 1080:
            # 1080p: si es gameplay (mucho movimiento), dejamos piso un poco más bajo
            # para empujar tamaño, pero no lo bajamos demasiado para no destruir detalle.
            if is_gameplay_like:
                min_video_bps = 1_600_000
            else:
                min_video_bps = 2_000_000
        elif max_dim >= 720:
            min_video_bps = 1_200_000
        else:
            min_video_bps = 800_000

        # Si el bitrate fuente es muy alto, permitimos empujar más (pero manteniendo piso)
        # Objetivo: reducir fuerte cuando hay margen real.
        if src_bps > 0 and max_dim >= 1080:
            try:
                target_from_source = int(src_bps * 0.18)
                min_video_bps = max(int(min_video_bps), min(target_from_source, int(min_video_bps * 1.3)))
            except:
                pass

        # 1) Si hay GPU NVENC: modo rápido (1 intento)
        if codec in ('hevc_nvenc', 'h264_nvenc'):
            def _k(bps):
                return f"{max(int(bps // 1000), 1)}k"

            # VBV para empujar tamaño pero con piso.
            # En gameplay 1080p ajustamos un poco más agresivo.
            if is_1080p and is_gameplay_like:
                maxrate_bps = int(min_video_bps * 1.35)
                bufsize_bps = int(min_video_bps * 2.7)
            else:
                maxrate_bps = int(min_video_bps * 1.6)
                bufsize_bps = int(min_video_bps * 3.2)

            # CQ (más alto = más compresión). HEVC tolera un poco más.
            cq = 30 if codec == 'hevc_nvenc' else 28
            if max_dim >= 2160:
                cq = 28 if codec == 'hevc_nvenc' else 26

            # Gameplay 1080p: empujar un poco más el CQ, pero si es 60fps bajamos 1 para evitar banding/blocks
            if is_1080p and is_gameplay_like:
                if codec == 'hevc_nvenc':
                    cq = 32
                    if fps >= 59.0:
                        cq = 31
                else:
                    cq = 30

            best_settings = {
                'codec': codec,
                'cq': cq,
                'preset': 'p5',
                'profile': 'main' if codec == 'hevc_nvenc' else 'high',
                'rc': 'vbr',
                'b:v': _k(min_video_bps),
                'maxrate': _k(maxrate_bps),
                'bufsize': _k(bufsize_bps),
                # NVENC: ayuda en movimiento sin ralentizar demasiado
                'rc_lookahead': 16,
                'spatial_aq': 1,
                'temporal_aq': 1,
                'aq_strength': 8,
                'audio_codec': 'aac',
                'audio_bitrate': '128k',
                'technique': f"fast_{codec}_cq{cq}",
                'downscale': False
            }
            return self.compress_full_video(video_path, output_dir, best_settings, features)

        # 2) CPU: un solo intento con x265 preset medium (más rápido) y CRF agresivo
        if codec == 'libx265':
            # más agresivo para apuntar 70-80% cuando haya margen
            crf = 27
            if max_dim >= 2160:
                crf = 26
            elif max_dim <= 720:
                crf = 28

            # Gameplay 1080p: empujar un poco más por tamaño pero manteniendo velocidad
            if is_1080p and is_gameplay_like:
                crf = 28

            best_settings = {
                'codec': 'libx265',
                'crf': crf,
                'preset': 'fast',
                'audio_codec': 'aac',
                'audio_bitrate': '128k',
                'technique': f"fast_x265_fast_crf{crf}",
                'downscale': False
            }
            return self.compress_full_video(video_path, output_dir, best_settings, features)

        # 3) Fallback x264
        best_settings = {
            'codec': 'libx264',
            'crf': 23,
            'preset': 'medium',
            'audio_codec': 'aac',
            'audio_bitrate': '128k',
            'technique': 'fast_x264_medium',
            'downscale': False
        }
        return self.compress_full_video(video_path, output_dir, best_settings, features)
    
    def select_best_technique(self, settings_list, features):
        """Selecciona la mejor técnica basada en el análisis completo"""
        # Estrategia basada en características del video
        
        # Si el video tiene pocas escenas y bajo movimiento, usar compresión máxima
        if features['scene_count'] < 20 and features['motion_level'] == 'bajo':
            for s in settings_list:
                if s['technique'] == 'nvenc_balanced':
                    return s
        
        # Si el video es muy complejo, mantener calidad
        if features['complexity_score'] > 70 or features['motion_level'] == 'alto':
            for s in settings_list:
                if s['technique'] == 'nvenc_original_hq':
                    return s
        
        # Si el bitrate es muy alto, usar compresión agresiva
        if features['bitrate'] > 10000000:  # >10 Mbps
            for s in settings_list:
                if s['technique'] == 'nvenc_720p_hq':
                    return s
        
        # Default: balance calidad-compresión
        for s in settings_list:
            if s['technique'] == 'nvenc_balanced':
                return s
        
        # Fallback
        return settings_list[0]
    
    def create_test_clip(self, video_path):
        """Crea un clip de 3 segundos para testing ultra-rápido"""
        try:
            clip_path = tempfile.mktemp(suffix='.mp4')
            
            cmd = [
                'ffmpeg', '-y',
                '-hwaccel', 'cuda',  # GPU decoding
                '-i', video_path,
                '-t', '3',  # 3 segundos ultra-rápido
                '-c', 'copy',  # Sin recodificar
                '-avoid_negative_ts', 'make_zero',
                clip_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if result.returncode == 0 and os.path.exists(clip_path):
                return clip_path
            else:
                return None
                
        except:
            return None
    
    def test_technique_clip(self, clip_path, settings):
        """Prueba una técnica en el clip corto"""
        try:
            output_path = tempfile.mktemp(suffix='.mp4')
            
            # Comprimir clip
            success, message = self.compress_clip(clip_path, output_path, settings)
            
            if success and os.path.exists(output_path):
                result = {
                    'success': True,
                    'compressed_size': os.path.getsize(output_path),
                    'settings': settings,
                    'technique': settings['technique']
                }
                
                # Limpiar
                os.unlink(output_path)
                return result
            else:
                return None
                
        except:
            return None
    
    def compress_clip(self, input_path, output_path, settings):
        """Comprime un clip con las configuraciones dadas"""
        try:
            cmd = ['ffmpeg', '-y', '-hwaccel', 'cuda', '-i', input_path]  # GPU decoding siempre
            
            # Downscale si es necesario
            if settings.get('downscale', False):
                target_width = settings.get('target_width', 1280)
                target_height = settings.get('target_height', 720)
                cmd.extend(['-vf', f'scale={target_width}:{target_height}'])
            
            # Codec video
            cmd.extend(['-c:v', settings['codec']])
            
            # Parámetros específicos del codec
            if settings['codec'] == 'h264_nvenc':
                cmd.extend(['-preset', settings['preset']])
                cmd.extend(['-cq', str(settings['cq'])])
                cmd.extend(['-rc', settings['rc']])
                cmd.extend(['-b:v', settings['b:v']])
                cmd.extend(['-maxrate', settings.get('maxrate', '1M')])
                cmd.extend(['-bufsize', settings.get('bufsize', '2M')])
                cmd.extend(['-profile:v', settings['profile']])
            elif settings['codec'] == 'libx264':
                cmd.extend(['-preset', settings['preset']])
                cmd.extend(['-crf', str(settings['crf'])])
                cmd.extend(['-profile:v', settings['profile']])
            elif settings['codec'] == 'libx265':
                cmd.extend(['-preset', settings['preset']])
                cmd.extend(['-crf', str(settings['crf'])])
            elif settings['codec'] == 'libvpx-vp9':
                cmd.extend(['-crf', str(settings['crf'])])
                cmd.extend(['-cpu-used', str(settings['cpu_used'])])
            elif settings['codec'] == 'libaom-av1':
                cmd.extend(['-crf', str(settings['crf'])])
                cmd.extend(['-cpu-used', str(settings['cpu_used'])])
                if 'tiles' in settings:
                    cmd.extend(['-tiles', settings['tiles']])
            
            # Audio
            cmd.extend(['-c:a', settings['audio_codec']])
            cmd.extend(['-b:a', settings['audio_bitrate']])
            
            # Optimizaciones
            cmd.extend([
                '-movflags', '+faststart',
                '-pix_fmt', 'yuv420p',
                '-vsync', 'cfr'
            ])
            
            cmd.append(output_path)
            
            # Ejecutar con timeout reducido
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            return process.returncode == 0, "Éxito" if process.returncode == 0 else process.stderr[:200]
            
        except Exception as e:
            return False, str(e)
    
    def compress_full_video(self, video_path, output_dir, settings, features):
        """Aplica la mejor técnica al video completo"""
        if not output_dir:
            output_dir = os.path.dirname(video_path)
        
        base_name = Path(video_path).stem
        output_path = os.path.join(output_dir, f"{base_name}_EXTREMO-{settings['technique']}.mp4")
        
        # Usar el compresor existente pero con las mejores settings
        success, message = self.compress_extreme(video_path, output_path, settings)
        
        if success:
            original_size = os.path.getsize(video_path)
            compressed_size = os.path.getsize(output_path)
            savings = (1 - compressed_size / original_size) * 100
            
            # Actualizar aprendizaje
            self.update_learning_extreme(video_path, {
                'output_path': output_path,
                'original_size': original_size,
                'compressed_size': compressed_size,
                'savings_percent': savings,
                'technique': settings['technique'],
                'features': features
            })
            
            return {
                'success': True,
                'output_path': output_path,
                'original_path': video_path,
                'original_size': original_size,
                'compressed_size': compressed_size,
                'bytes_saved': original_size - compressed_size,
                'savings_percent': savings,
                'compression_ratio': (compressed_size / original_size) * 100,
                'format': 'MP4',
                'method': f"EXTREMO-{settings['technique'].upper()}",
                'technique': settings['technique'],  # Agregar clave technique
                'features': features,  # Agregar clave features
                'data': None
            }
        else:
            return None
    
    def update_learning_extreme(self, original_path, result):
        """Actualiza sistema de aprendizaje extremo"""
        self.learning_data['total_videos_processed'] += 1
        self.learning_data['total_bytes_saved'] += result['original_size'] - result['compressed_size']
        
        # Guardar en historial
        self.learning_data['compression_history'].append({
            'timestamp': time.time(),
            'technique': result['technique'],
            'savings': result['savings_percent'],
            'complexity': result['features']['complexity_score'],
            'potential': result['features']['compression_potential']
        })
        
        # Mantener últimos 1000
        if len(self.learning_data['compression_history']) > 1000:
            self.learning_data['compression_history'] = self.learning_data['compression_history'][-1000:]
        
        self.save_learning_data()
        print(f"IA EXTREMA aprendida: {result['technique']} con {result['savings_percent']:.1f}% ahorro")

# Función de prueba
if __name__ == "__main__":
    compressor = ExtremeVideoCompressorAI()
    
    if not compressor.ffmpeg_available:
        print("FFmpeg no está instalado.")
    else:
        print("Sistema EXTREMO de Compresión de Videos listo!")
        print("Objetivo: Hasta 90% de reducción manteniendo calidad")
