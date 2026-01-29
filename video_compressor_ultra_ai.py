#!/usr/bin/env python3
"""
Sistema Ultra-Avanzado de Compresión de Videos con IA
Técnicas experimentales para máxima compresión sin pérdida perceptible
"""

import os
import subprocess
import json
import threading
import tempfile
import shutil
from pathlib import Path
import time
import sys

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except Exception:
    np = None
    NUMPY_AVAILABLE = False

class UltraVideoCompressorAI:
    """Sistema AI de compresión ultra-agresiva"""
    
    def __init__(self, low_resource_mode=None):
        self.learning_data = self.load_learning_data()
        self.scene_patterns = {}
        self.ffmpeg_available = self.check_ffmpeg()
        
        # Detectar modo de bajos recursos si no se especifica
        if low_resource_mode is None:
            try:
                import multiprocessing
                cpu_count = multiprocessing.cpu_count()
                # Consideramos "bajos recursos" si tiene 4 núcleos o menos
                # para asegurar velocidad en máquinas viejas
                self.low_resource_mode = cpu_count <= 4
            except:
                self.low_resource_mode = False
        else:
            self.low_resource_mode = low_resource_mode

        try:
            if not bool(NUMPY_AVAILABLE):
                self.ffmpeg_available = False
        except Exception:
            pass
        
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
    
    def load_learning_data(self):
        """Carga datos de aprendizaje ultra-avanzados"""
        try:
            p = ''
            try:
                base_dir = os.path.dirname(sys.executable) if bool(getattr(sys, 'frozen', False)) else os.path.dirname(os.path.abspath(__file__))
            except Exception:
                base_dir = os.getcwd()
            meipass = None
            try:
                meipass = getattr(sys, '_MEIPASS', None)
            except Exception:
                meipass = None

            candidates = []
            try:
                candidates.append(os.path.join(base_dir, 'data', 'ultra_video_compression_ai.json'))
            except Exception:
                pass
            try:
                candidates.append(os.path.join(base_dir, '_internal', 'data', 'ultra_video_compression_ai.json'))
            except Exception:
                pass
            if meipass:
                try:
                    candidates.append(os.path.join(str(meipass), 'data', 'ultra_video_compression_ai.json'))
                except Exception:
                    pass
            try:
                candidates.append(os.path.join(base_dir, 'ultra_video_compression_ai.json'))
            except Exception:
                pass

            for c in candidates:
                try:
                    if c and os.path.exists(c):
                        p = c
                        break
                except Exception:
                    pass
            if os.path.exists(p):
                with open(p, 'r') as f:
                    return json.load(f)
        except:
            pass
        return {
            'scene_patterns': {},
            'motion_profiles': {},
            'color_spaces': {},
            'optimal_crfs': {},
            'compression_history': [],
            'total_videos_processed': 0,
            'total_bytes_saved': 0,
            'ai_insights': {}
        }
    
    def save_learning_data(self):
        """Guarda datos de aprendizaje"""
        try:
            p = ''
            try:
                base_dir = os.path.dirname(sys.executable) if bool(getattr(sys, 'frozen', False)) else os.path.dirname(os.path.abspath(__file__))
            except Exception:
                base_dir = os.getcwd()
            try:
                p = os.path.join(base_dir, 'data', 'ultra_video_compression_ai.json')
            except Exception:
                p = 'ultra_video_compression_ai.json'
            try:
                os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
            except Exception:
                pass
            with open(p, 'w') as f:
                json.dump(self.learning_data, f, indent=2)
        except:
            pass
    
    def analyze_video_ultra(self, video_path):
        """Análisis ultra-detallado del video"""
        if not self.ffmpeg_available:
            return None
            
        try:
            # Análisis básico con ffprobe
            cmd = [
                'ffprobe', '-v', 'quiet', '-print_format', 'json',
                '-show_format', '-show_streams', video_path
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if result.returncode != 0:
                return None
                
            info = json.loads(result.stdout)
            
            # Extraer streams
            video_stream = None
            audio_stream = None
            
            for stream in info['streams']:
                if stream['codec_type'] == 'video':
                    video_stream = stream
                elif stream['codec_type'] == 'audio':
                    audio_stream = stream
            
            if not video_stream:
                return None
            
            # Características base (definir features temprano)
            features = {
                'duration': float(info['format'].get('duration', 0)),
                'width': int(video_stream.get('width', 0)),
                'height': int(video_stream.get('height', 0)),
                'fps': eval(video_stream.get('r_frame_rate', '0/1')),
                'bitrate': int(info['format'].get('bit_rate', 0)),
                'codec': video_stream.get('codec_name', ''),
                'size': int(info['format'].get('size', 0)),
                'resolution': int(video_stream.get('width', 0)) * int(video_stream.get('height', 0)),
                'has_audio': audio_stream is not None
            }
            
            # Análisis avanzado de escenas
            scene_data = self.analyze_scenes(video_path)
            
            # Análisis de movimiento
            motion_data = self.analyze_motion_advanced(video_path)
            
            # Análisis de color
            color_data = self.analyze_color_space(video_path)
            
            # Agregar análisis avanzado a features
            features.update({
                # Análisis avanzado
                'scene_complexity': scene_data['complexity'],
                'scene_changes': scene_data['changes'],
                'motion_intensity': motion_data['intensity'],
                'motion_type': motion_data['type'],
                'color_depth': color_data['depth'],
                'color_range': color_data['range'],
                'dominant_colors': color_data['dominant'],
                
                # Clasificación IA
                'content_type': self.classify_content_ultra(video_path, scene_data, motion_data),
                'compression_difficulty': self.calculate_difficulty(features, scene_data, motion_data)
            })
            
            return features
            
        except Exception as e:
            print(f"Error en análisis ultra: {e}")
            return None
    
    def analyze_scenes(self, video_path):
        """Analiza cambios de escena y complejidad"""
        try:
            # Usar FFmpeg scene detect
            cmd = [
                'ffmpeg', '-i', video_path, '-vf', 'select=gt(scene\\,0.3)',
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
            
            # Contar cambios de escena
            scene_changes = result.stderr.count('frame=')
            
            # Analizar complejidad basada en bitrate y resolución
            probe_cmd = [
                'ffprobe', '-v', 'error', '-select_streams', 'v:0',
                '-show_entries', 'stream=bit_rate', '-of', 'json', video_path
            ]
            probe_result = subprocess.run(
                probe_cmd,
                capture_output=True,
                text=True,
                timeout=5,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            complexity = 'medium'
            if probe_result.returncode == 0:
                probe_info = json.loads(probe_result.stdout)
                if 'streams' in probe_info and probe_info['streams']:
                    bitrate = int(probe_info['streams'][0].get('bit_rate', 0))
                    if bitrate > 5000000:  # >5 Mbps
                        complexity = 'high'
                    elif bitrate < 1000000:  # <1 Mbps
                        complexity = 'low'
            
            return {
                'changes': scene_changes,
                'complexity': complexity,
                'avg_scene_length': 0  # TODO: Implementar
            }
        except:
            return {'changes': 0, 'complexity': 'medium', 'avg_scene_length': 0}
    
    def analyze_motion_advanced(self, video_path):
        """Análisis avanzado de movimiento"""
        try:
            # Muestrear frames para analizar movimiento
            cmd = [
                'ffmpeg', '-i', video_path, '-vf', 'mpdecimate',
                '-frames:v', '30', '-f', 'null', '-'
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=20,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            # Analizar resultados
            frames_dropped = result.stderr.count('drop')
            
            # Determinar intensidad
            intensity = 'medium'
            motion_type = 'mixed'
            
            if frames_dropped > 20:
                intensity = 'high'
                motion_type = 'fast'
            elif frames_dropped < 5:
                intensity = 'low'
                motion_type = 'static'
            
            return {
                'intensity': intensity,
                'type': motion_type,
                'frames_dropped': frames_dropped
            }
        except:
            return {'intensity': 'medium', 'type': 'mixed', 'frames_dropped': 0}
    
    def analyze_color_space(self, video_path):
        """Analiza características de color"""
        try:
            # Extraer información de color
            cmd = [
                'ffmpeg', '-i', video_path, '-vf', 'signalstats',
                '-frames:v', '10', '-f', 'null', '-'
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=15,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            # Análisis simple basado en output
            depth = '8bit'
            range_type = 'limited'
            
            # TODO: Implementar análisis más sofisticado
            
            return {
                'depth': depth,
                'range': range_type,
                'dominant': ['unknown']  # TODO: Extraer colores dominantes
            }
        except:
            return {'depth': '8bit', 'range': 'limited', 'dominant': ['unknown']}
    
    def classify_content_ultra(self, video_path, scene_data, motion_data):
        """Clasificación ultra-precisa del contenido"""
        name = Path(video_path).stem.lower()
        
        # Patrones avanzados
        if any(word in name for word in ['screencast', 'screen', 'tutorial', 'presentation', 'demo']):
            return 'screencast'
        elif any(word in name for word in ['movie', 'film', 'cinema', 'trailer']):
            return 'cinema'
        elif any(word in name for word in ['game', 'gameplay', 'gaming']):
            return 'gaming'
        elif any(word in name for word in ['anime', 'cartoon', 'animation']):
            return 'animation'
        elif motion_data['type'] == 'static' and scene_data['changes'] < 5:
            return 'static_content'
        elif motion_data['intensity'] == 'high':
            return 'high_motion'
        else:
            return 'general'
    
    def calculate_difficulty(self, features, scene_data, motion_data):
        """Calcula dificultad de compresión (1-10)"""
        difficulty = 5  # Base
        
        # Factores que aumentan dificultad
        if features['resolution'] > 1920 * 1080:
            difficulty += 2
        if motion_data['intensity'] == 'high':
            difficulty += 2
        if scene_data['complexity'] == 'high':
            difficulty += 1
        if scene_data['changes'] > 50:
            difficulty += 1
        
        return min(10, difficulty)
    
    def get_ultra_settings(self, features):
        """Genera configuraciones ultra-optimizadas para máxima compresión"""
        settings = []
        difficulty = features['compression_difficulty']
        content_type = features['content_type']
        
        # Estrategias ultra-agresivas - CRF más alto = más compresión
        # Optimización para hardware viejo/nuevo: Usar 'slow' en lugar de 'veryslow'
        # 'veryslow' es demasiado lento para CPUs viejas. 'slow' ofrece mejor balance.
        
        if content_type == 'screencast':
            # Screencasts: pueden usar CRF alto sin afectar mucho la legibilidad
            base_crf = 32 if difficulty < 7 else 30
            settings.extend([
                {
                    'codec': 'libx264',
                    'crf': base_crf,
                    'preset': 'slow',  # Optimizado de veryslow
                    'tune': 'animation',
                    'profile': 'high',
                    'level': '4.1',
                    'x264_params': 'aq-mode=3:psy-rd=0.8:bframes=4:ref=4',  # ref reducido de 6
                    'audio_codec': 'aac',
                    'audio_bitrate': '64k',
                    'technique': 'screencast_ultra',
                    'two_pass': True
                }
            ])
            
        elif content_type == 'cinema':
            # Cine: CRF agresivo pero preservando detalles importantes
            base_crf = 30 if difficulty < 7 else 28
            settings.extend([
                {
                    'codec': 'libx264',
                    'crf': base_crf,
                    'preset': 'slow',  # Optimizado de veryslow
                    'tune': 'film',
                    'profile': 'high',
                    'level': '4.1',
                    'x264_params': 'aq-mode=3:psy-rd=1.5:bframes=4:ref=4:deblock=-1:-1',  # ref reducido
                    'audio_codec': 'aac',
                    'audio_bitrate': '96k',
                    'technique': 'cinema_ultra',
                    'two_pass': True
                }
            ])
            
        elif content_type == 'gaming':
            # Gaming: balance entre compresión y detalles rápidos
            base_crf = 31 if difficulty < 7 else 29
            settings.extend([
                {
                    'codec': 'libx264',
                    'crf': base_crf,
                    'preset': 'medium',  # Optimizado de slow
                    'tune': 'zerolatency',
                    'profile': 'high',
                    'level': '4.1',
                    'x264_params': 'aq-mode=2:psy-rd=1.0:bframes=3:ref=3',  # Optimizado para velocidad
                    'audio_codec': 'aac',
                    'audio_bitrate': '96k',
                    'technique': 'gaming_ultra',
                    'two_pass': True
                }
            ])
            
        elif content_type == 'animation':
            # Animación: puede usar CRF muy alto
            base_crf = 33 if difficulty < 7 else 31
            settings.extend([
                {
                    'codec': 'libx264',
                    'crf': base_crf,
                    'preset': 'slow',  # Optimizado de veryslow
                    'tune': 'animation',
                    'profile': 'high',
                    'level': '4.1',
                    'x264_params': 'aq-mode=3:psy-rd=1.0:bframes=5:ref=5',
                    'audio_codec': 'aac',
                    'audio_bitrate': '64k',
                    'technique': 'animation_ultra',
                    'two_pass': True
                }
            ])
            
        else:
            # General: ultra-agresivo
            base_crf = 32 if difficulty < 7 else 30
            settings.extend([
                {
                    'codec': 'libx264',
                    'crf': base_crf,
                    'preset': 'slow',  # Optimizado de veryslow
                    'tune': None,
                    'profile': 'high',
                    'level': '4.1',
                    'x264_params': 'aq-mode=3:psy-rd=1.2:bframes=4:ref=4',  # ref reducido
                    'audio_codec': 'aac',
                    'audio_bitrate': '96k',
                    'technique': 'ultra_aggressive',
                    'two_pass': True
                }
            ])
        
        # Agregar variantes con H.265 para máxima eficiencia
        if difficulty < 8:
            h265_crf = base_crf + 2  # H.265 puede usar CRF ligeramente mayor
            settings.append({
                'codec': 'libx265',
                'crf': h265_crf,
                'preset': 'medium',  # Optimizado de slow
                'tune': None,
                'x265_params': 'aq-mode=3:psy-rd=1.5:bframes=4:ref=3:ctu=32',  # Optimizado
                'audio_codec': 'aac',
                'audio_bitrate': '96k',
                'technique': 'h265_ultra',
                'two_pass': True
            })
        
        # Configuración EXTREMA para máximo ahorro
        if difficulty < 6:
            settings.append({
                'codec': 'libx264',
                'crf': 35,  # CRF muy alto - máxima compresión
                'preset': 'slow',  # Optimizado de veryslow
                'tune': None,
                'profile': 'high',
                'level': '4.1',
                'x264_params': 'aq-mode=3:psy-rd=0.5:bframes=5:ref=5:me=umh',  # tesa -> umh (mucho más rápido)
                'audio_codec': 'aac',
                'audio_bitrate': '64k',
                'technique': 'extreme_compression',
                'two_pass': True
            })
        
        # Ajustes según aprendizaje previo
        pattern_key = f"{content_type}_{difficulty}"
        if pattern_key in self.learning_data['optimal_crfs']:
            learned_crf = self.learning_data['optimal_crfs'][pattern_key]
            # Ajustar CRF aprendido hacia arriba para más compresión
            for s in settings:
                s['crf'] = min(35, learned_crf + 3)
        
        return settings
    
    def compress_ultra(self, input_path, output_path, settings):
        """Compresión ultra-avanzada - single-pass optimizado"""
        if not self.ffmpeg_available:
            return False, "FFmpeg no disponible"
        
        try:
            # Construir comando ultra-optimizado
            cmd = ['ffmpeg', '-i', input_path]
            
            # Codec video
            cmd.extend(['-c:v', settings['codec']])
            cmd.extend(['-crf', str(settings['crf'])])
            cmd.extend(['-preset', settings['preset']])
            
            # Tune si existe
            if settings.get('tune'):
                cmd.extend(['-tune', settings['tune']])
            
            # Profile y level para H.264
            if settings['codec'] == 'libx264':
                cmd.extend(['-profile:v', settings['profile']])
                cmd.extend(['-level', settings['level']])
            
            # Parámetros avanzados
            if 'x264_params' in settings and settings['codec'] == 'libx264':
                cmd.extend(['-x264-params', settings['x264_params']])
            elif 'x265_params' in settings and settings['codec'] == 'libx265':
                cmd.extend(['-x265-params', settings['x265_params']])
            
            # Audio optimizado
            cmd.extend(['-c:a', settings['audio_codec']])
            cmd.extend(['-b:a', settings['audio_bitrate']])
            
            # Optimizaciones finales
            cmd.extend([
                '-movflags', '+faststart',
                '-pix_fmt', 'yuv420p',
                '-colorspace', 'bt709',
                '-color_primaries', 'bt709',
                '-color_trc', 'bt709',
                '-max_muxing_queue_size', '1024',
                '-y'
            ])
            
            cmd.append(output_path)
            
            # Ejecutar con logging
            print(f"Compresión ultra [{settings['technique']}]: CRF={settings['crf']}")
            
            process = subprocess.Popen(
                cmd, 
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                universal_newlines=True,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            stdout, stderr = process.communicate()
            
            if process.returncode == 0:
                if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    return True, f"Éxito: {settings['technique']}"
                else:
                    return False, "Archivo no creado"
            else:
                print(f"Error: {stderr[:200]}")
                return False, f"Error: {stderr[:200]}"
                
        except Exception as e:
            return False, f"Excepción: {str(e)}"
    
    def compress_single_pass(self, input_path, output_path, settings):
        """Fallback a single-pass si two-pass falla"""
        try:
            cmd = ['ffmpeg', '-i', input_path]
            
            # Codec video
            cmd.extend(['-c:v', settings['codec']])
            cmd.extend(['-crf', str(settings['crf'])])
            cmd.extend(['-preset', settings['preset']])
            
            # Tune si existe
            if settings.get('tune'):
                cmd.extend(['-tune', settings['tune']])
            
            # Profile y level para H.264
            if settings['codec'] == 'libx264':
                cmd.extend(['-profile:v', settings['profile']])
                cmd.extend(['-level', settings['level']])
            
            # Parámetros avanzados
            if 'x264_params' in settings and settings['codec'] == 'libx264':
                cmd.extend(['-x264-params', settings['x264_params']])
            elif 'x265_params' in settings and settings['codec'] == 'libx265':
                cmd.extend(['-x265-params', settings['x265_params']])
            
            # Audio
            cmd.extend(['-c:a', settings['audio_codec']])
            cmd.extend(['-b:a', settings['audio_bitrate']])
            
            # Optimizaciones
            cmd.extend([
                '-movflags', '+faststart',
                '-pix_fmt', 'yuv420p',
                '-y'
            ])
            
            cmd.append(output_path)
            
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                stdin=subprocess.DEVNULL,
                **self._subprocess_hidden_window_kwargs(),
            )
            
            if process.returncode == 0:
                return True, f"Single-pass: {settings['technique']}"
            else:
                return False, process.stderr[:200]
                
        except Exception as e:
            return False, str(e)
    
    def analyze_and_compress_ultra(self, video_path, output_dir=None):
        """Proceso completo ultra-avanzado"""
        if not self.ffmpeg_available:
            return None
        
        # Análisis ultra-detallado
        print("Analizando video con IA ultra-avanzada...")
        features = self.analyze_video_ultra(video_path)
        
        if not features:
            return None
        
        print(f"Contenido detectado: {features['content_type']}")
        print(f"Dificultad de compresión: {features['compression_difficulty']}/10")
        
        # Obtener configuraciones optimizadas
        settings_list = self.get_ultra_settings(features)
        
        # Probar configuraciones
        best_result = None
        original_size = features['size']
        
        for i, settings in enumerate(settings_list):
            print(f"Probando configuración {i+1}/{len(settings_list)}: {settings['technique']}")
            
            # Archivo temporal
            with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
                tmp_path = tmp.name
            
            # Comprimir
            success, message = self.compress_ultra(video_path, tmp_path, settings)
            
            if success:
                compressed_size = os.path.getsize(tmp_path)
                savings = (1 - compressed_size / original_size) * 100
                
                if not best_result or savings > best_result['savings_percent']:
                    best_result = {
                        'settings': settings,
                        'temp_path': tmp_path,
                        'savings_percent': savings,
                        'original_size': original_size,
                        'compressed_size': compressed_size,
                        'features': features,
                        'technique': settings['technique']
                    }
                    
                    # Aprendizaje: guardar CRF óptimo
                    pattern_key = f"{features['content_type']}_{features['compression_difficulty']}"
                    self.learning_data['optimal_crfs'][pattern_key] = settings['crf']
            else:
                try:
                    os.unlink(tmp_path)
                except:
                    pass
        
        # Guardar resultado permanente
        if best_result and output_dir:
            base_name = Path(video_path).stem
            technique_suffix = best_result['technique'].replace('_', '-')
            final_path = os.path.join(output_dir, f"{base_name}_ultra-{technique_suffix}.mp4")
            
            shutil.move(best_result['temp_path'], final_path)
            best_result['output_path'] = final_path
            
            # Actualizar aprendizaje
            self.update_learning_ultra(video_path, best_result)
        
        return best_result
    
    def update_learning_ultra(self, original_path, result):
        """Actualiza sistema de aprendizaje ultra-avanzado"""
        self.learning_data['total_videos_processed'] += 1
        self.learning_data['total_bytes_saved'] += result['original_size'] - result['compressed_size']
        
        # Guardar en historial
        self.learning_data['compression_history'].append({
            'timestamp': time.time(),
            'content_type': result['features']['content_type'],
            'technique': result['technique'],
            'savings': result['savings_percent'],
            'difficulty': result['features']['compression_difficulty'],
            'crf': result['settings']['crf']
        })
        
        # Mantener solo últimos 1000 registros
        if len(self.learning_data['compression_history']) > 1000:
            self.learning_data['compression_history'] = self.learning_data['compression_history'][-1000:]
        
        self.save_learning_data()
        print(f"Aprendizaje actualizado: {result['technique']} ({result['savings_percent']:.1f}%)")

# Función de prueba
if __name__ == "__main__":
    compressor = UltraVideoCompressorAI()
    
    if not compressor.ffmpeg_available:
        print("FFmpeg no está instalado.")
    else:
        print("Sistema Ultra-Avanzado de Compresión de Videos listo!")
        print("Técnicas experimentales activadas.")
