import os
import shutil
import subprocess
import tempfile
import threading
import hashlib
import time
import tkinter as tk
import sys
from tkinter import ttk, filedialog, messagebox
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class GameOptMixin:
    def _game_opt_detect_engine(self, folder_path):
        try:
            folder_path = str(folder_path or '').strip()
        except Exception:
            folder_path = ''
        if not folder_path:
            return 'Desconocido'
        try:
            if os.path.isfile(folder_path):
                folder_path = os.path.dirname(os.path.normpath(folder_path))
        except Exception:
            pass
        if not folder_path or (not os.path.isdir(folder_path)):
            return 'Desconocido'

        # Sims 4 (instalación)
        try:
            for root_dir, dirs, files in os.walk(folder_path):
                base_depth = os.path.abspath(folder_path).count(os.sep)
                try:
                    depth = os.path.abspath(root_dir).count(os.sep) - base_depth
                except Exception:
                    depth = 0
                if depth > 4:
                    try:
                        dirs[:] = []
                    except Exception:
                        pass
                    continue

                for fn in files:
                    low = (fn or '').lower()
                    if low in ('ts4_x64.exe', 'ts4.exe'):
                        return 'The Sims 4'
                    if low in ('unityplayer.dll', 'gameassembly.dll'):
                        return 'Unity'
                    if low in ('ue4game.exe', 'unrealengine.exe'):
                        return 'Unreal'
                    if low.endswith(('.rgssad', '.rgss2a', '.rgss3a')):
                        return 'RPG Maker'
                    if low.endswith('.rpa') or low == 'renpy.exe':
                        return "Ren'Py"
                    if low == 'data.win':
                        return 'GameMaker'
                    if low.endswith('.pck'):
                        return 'Godot'
                    if low.endswith('.love'):
                        return 'LÖVE'
        except Exception:
            pass

        # Sims 4 (carpeta de usuario / Documentos)
        try:
            lt = os.path.join(folder_path, 'localthumbcache.package')
            mods = os.path.join(folder_path, 'Mods')
            if os.path.isfile(lt) or os.path.isdir(mods):
                # heurística extra
                return 'The Sims 4'
        except Exception:
            pass

        return 'Desconocido'

    def _clean_engine_caches(self, folder_path):
        try:
            folder_path = str(folder_path or '').strip()
        except Exception:
            folder_path = ''
        if not folder_path or (not os.path.isdir(folder_path)):
            return 0, 0

        try:
            eng = self._game_opt_detect_engine(folder_path)
        except Exception:
            eng = 'Desconocido'

        removed = 0
        removed_bytes = 0

        def _rm_file(p):
            nonlocal removed, removed_bytes
            try:
                if not os.path.isfile(p):
                    return
                try:
                    removed_bytes += int(os.path.getsize(p) or 0)
                except Exception:
                    pass
                os.remove(p)
                removed += 1
            except Exception:
                pass

        def _rm_dir(p):
            nonlocal removed, removed_bytes
            try:
                if not os.path.isdir(p):
                    return
                try:
                    for root_dir, _, files in os.walk(p):
                        for fn in files:
                            fp = os.path.join(root_dir, fn)
                            try:
                                removed_bytes += int(os.path.getsize(fp) or 0)
                            except Exception:
                                pass
                            removed += 1
                except Exception:
                    pass
                shutil.rmtree(p, ignore_errors=True)
            except Exception:
                pass

        # Sims 4 caches (muy seguros)
        if eng == 'The Sims 4':
            try:
                _rm_file(os.path.join(folder_path, 'localthumbcache.package'))
                _rm_file(os.path.join(folder_path, 'avatarcache.package'))
                _rm_file(os.path.join(folder_path, 'lastException.txt'))
                _rm_file(os.path.join(folder_path, 'lastCrash.txt'))
                _rm_file(os.path.join(folder_path, 'lastUIException.txt'))
                _rm_file(os.path.join(folder_path, 'notify.glob'))

                _rm_dir(os.path.join(folder_path, 'cache'))
                _rm_dir(os.path.join(folder_path, 'cachestr'))
                _rm_dir(os.path.join(folder_path, 'onlinethumbnailcache'))
            except Exception:
                pass

        # Unreal / Unity / generic caches (conservador)
        try:
            candidates = []
            candidates += [
                os.path.join(folder_path, 'DerivedDataCache'),
                os.path.join(folder_path, 'Intermediate'),
                os.path.join(folder_path, 'Saved', 'Logs'),
                os.path.join(folder_path, 'Saved', 'Crashes'),
                os.path.join(folder_path, 'Saved', 'CrashDumps'),
                os.path.join(folder_path, 'Saved', 'ShaderCache'),
                os.path.join(folder_path, 'CrashDumps'),
                os.path.join(folder_path, 'Logs'),
                os.path.join(folder_path, 'ShaderCache'),
                os.path.join(folder_path, 'GPUCache'),
                os.path.join(folder_path, 'Code Cache'),
            ]
            for p in candidates:
                _rm_dir(p)
        except Exception:
            pass

        return removed, removed_bytes

    def _process_executables_recursive(self, folder_path):
        try:
            folder_path = str(folder_path or '').strip()
        except Exception:
            folder_path = ''
        if not folder_path or (not os.path.isdir(folder_path)):
            return 0, 0

        try:
            eng = self._game_opt_detect_engine(folder_path)
        except Exception:
            eng = 'Desconocido'
        sims4_safe = (eng == 'The Sims 4')

        files = []
        try:
            base_depth = os.path.abspath(folder_path).count(os.sep)
        except Exception:
            base_depth = 0
        try:
            for root_dir, dirs, fns in os.walk(folder_path):
                try:
                    low_root = (root_dir or '').replace('\\', '/').lower()
                    if '/.ultra_backup_3d_' in low_root:
                        dirs[:] = []
                        continue
                    if 'easyanticheat' in low_root or 'battleye' in low_root:
                        dirs[:] = []
                        continue
                except Exception:
                    pass

                try:
                    depth = os.path.abspath(root_dir).count(os.sep) - base_depth
                except Exception:
                    depth = 0
                if depth > 8:
                    try:
                        dirs[:] = []
                    except Exception:
                        pass
                    continue

                for fn in fns:
                    ext = os.path.splitext(fn)[1].lower()
                    if ext not in ('.exe', '.dll'):
                        continue
                    fp = os.path.join(root_dir, fn)
                    files.append(fp)
        except Exception:
            files = []

        processed = 0
        saved_bytes = 0

        # Paralelo liviano
        try:
            from concurrent.futures import ThreadPoolExecutor
            max_workers = 4
            try:
                max_workers = int(os.environ.get('ULTRA_UPX_THREADS', '4') or 4)
            except Exception:
                max_workers = 4
            max_workers = max(1, min(8, int(max_workers)))

            def _do_one(fp):
                try:
                    if hasattr(self, '_optimize_executable'):
                        return self._optimize_executable(fp, prefer_ntfs_only=sims4_safe)
                except Exception:
                    pass
                return False, '', 0

            with ThreadPoolExecutor(max_workers=max_workers) as ex:
                for ok, _how, saved in ex.map(_do_one, files):
                    try:
                        if ok:
                            processed += 1
                        if saved:
                            saved_bytes += int(saved)
                    except Exception:
                        pass
        except Exception:
            for fp in files:
                try:
                    ok, _how, saved = self._optimize_executable(fp, prefer_ntfs_only=sims4_safe)
                    if ok:
                        processed += 1
                    if saved:
                        saved_bytes += int(saved)
                except Exception:
                    continue

        return processed, saved_bytes

    def _is_3d_aggressive_enabled(self):
        try:
            v = str(os.environ.get('ULTRA_3D_AGGRESSIVE', '') or '').strip().lower()
            if v in ('1', 'true', 'yes', 'on', 'aggressive'):
                return True
        except Exception:
            pass
        try:
            v = str(os.environ.get('ULTRA_3D_MODE', '') or '').strip().lower()
            if v in ('aggressive', 'c'):
                return True
        except Exception:
            pass
        return False

    def _optimize_3d_aggressive_media(self, folder_path):
        folder_path = folder_path or ''
        try:
            folder_path = os.path.abspath(folder_path)
        except Exception:
            pass
        if not folder_path or not os.path.isdir(folder_path):
            return 0, 0, ''

        try:
            if not self._is_3d_aggressive_enabled():
                return 0, 0, ''
        except Exception:
            return 0, 0, ''

        ffmpeg_exe = None
        ffprobe_exe = None
        try:
            base_dir = None
            try:
                if bool(getattr(sys, 'frozen', False)):
                    base_dir = getattr(sys, '_MEIPASS', None) or os.path.dirname(sys.executable)
                else:
                    base_dir = os.path.dirname(os.path.abspath(__file__))
            except Exception:
                base_dir = os.getcwd()

            try:
                for nm in ('ffmpeg.exe', 'ffmpeg'):
                    cand = os.path.join(base_dir, nm)
                    if os.path.isfile(cand):
                        ffmpeg_exe = cand
                        break
            except Exception:
                pass
            try:
                for nm in ('ffprobe.exe', 'ffprobe'):
                    cand = os.path.join(base_dir, nm)
                    if os.path.isfile(cand):
                        ffprobe_exe = cand
                        break
            except Exception:
                pass

            if not ffmpeg_exe:
                ffmpeg_exe = shutil.which('ffmpeg') or shutil.which('ffmpeg.exe')
            if not ffprobe_exe:
                ffprobe_exe = shutil.which('ffprobe') or shutil.which('ffprobe.exe')
        except Exception:
            ffmpeg_exe = None
            ffprobe_exe = None
        if not ffmpeg_exe or not ffprobe_exe:
            return 0, 0, ''

        preset = 'slow'
        crf = 28
        audio_bitrate = '96k'
        wav_codec = 'adpcm_ima_wav'
        wav_sr = 0
        wav_ch = 0
        flac_sr = 0
        flac_ch = 0
        flac_sample_fmt = 's16'
        jpg_q = 70
        png_colors = 128
        try:
            preset = str(os.environ.get('ULTRA_3D_VIDEO_PRESET', 'slow') or 'slow').strip()
        except Exception:
            preset = 'slow'
        try:
            crf = int(os.environ.get('ULTRA_3D_VIDEO_CRF', '28') or 28)
        except Exception:
            crf = 28
        if crf < 18:
            crf = 18
        if crf > 40:
            crf = 40
        try:
            audio_bitrate = str(os.environ.get('ULTRA_3D_AUDIO_BITRATE', '96k') or '96k').strip()
        except Exception:
            audio_bitrate = '96k'
        try:
            wav_codec = str(os.environ.get('ULTRA_3D_WAV_CODEC', 'adpcm_ima_wav') or 'adpcm_ima_wav').strip()
        except Exception:
            wav_codec = 'adpcm_ima_wav'
        try:
            wav_sr = int(os.environ.get('ULTRA_3D_WAV_SR', '0') or 0)
        except Exception:
            wav_sr = 0
        try:
            wav_ch = int(os.environ.get('ULTRA_3D_WAV_CHANNELS', '0') or 0)
        except Exception:
            wav_ch = 0
        try:
            flac_sr = int(os.environ.get('ULTRA_3D_FLAC_SR', '0') or 0)
        except Exception:
            flac_sr = 0
        try:
            flac_ch = int(os.environ.get('ULTRA_3D_FLAC_CHANNELS', '0') or 0)
        except Exception:
            flac_ch = 0
        try:
            flac_sample_fmt = str(os.environ.get('ULTRA_3D_FLAC_SAMPLE_FMT', 's16') or 's16').strip()
        except Exception:
            flac_sample_fmt = 's16'
        try:
            jpg_q = int(os.environ.get('ULTRA_3D_JPEG_QUALITY', '70') or 70)
        except Exception:
            jpg_q = 70
        if jpg_q < 35:
            jpg_q = 35
        if jpg_q > 92:
            jpg_q = 92
        try:
            png_colors = int(os.environ.get('ULTRA_3D_PNG_COLORS', '128') or 128)
        except Exception:
            png_colors = 128
        if png_colors < 16:
            png_colors = 16
        if png_colors > 256:
            png_colors = 256

        try:
            ts = time.strftime('%Y%m%d_%H%M%S')
        except Exception:
            ts = 'backup'
        backup_root = os.path.join(folder_path, f".ultra_backup_3d_{ts}")
        try:
            os.makedirs(backup_root, exist_ok=True)
        except Exception:
            return 0, 0, ''

        processed = 0
        saved_bytes = 0
        replaced = []

        def _probe_duration_seconds(fp):
            try:
                cmd = [ffprobe_exe, '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', fp]
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=12, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                if r.returncode != 0:
                    return None
                s = (r.stdout or '').strip()
                if not s:
                    return None
                return float(s)
            except Exception:
                return None

        def _probe_audio_stream_basic(fp):
            try:
                cmd = [
                    ffprobe_exe, '-v', 'error',
                    '-select_streams', 'a:0',
                    '-show_entries', 'stream=codec_name,sample_rate,channels',
                    '-of', 'default=noprint_wrappers=1:nokey=0',
                    fp
                ]
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=12, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                if r.returncode != 0:
                    return None
                info = {}
                for line in (r.stdout or '').splitlines():
                    line = (line or '').strip()
                    if not line or '=' not in line:
                        continue
                    k, v = line.split('=', 1)
                    info[(k or '').strip().lower()] = (v or '').strip()
                if not info:
                    return None
                return info
            except Exception:
                return None

        def _skip_file(fp):
            low = (fp or '').replace('\\', '/').lower()
            if '/.ultra_backup_3d_' in low or low.startswith('.ultra_backup_3d_'):
                return True
            if 'easyanticheat' in low or 'battleye' in low:
                return True
            return False

        def _backup_and_replace(tmp_out, dst_final):
            nonlocal processed, saved_bytes
            try:
                orig_size = int(os.path.getsize(dst_final) or 0)
                new_size = int(os.path.getsize(tmp_out) or 0)
            except Exception:
                return False
            if new_size <= 0 or orig_size <= 0 or new_size >= orig_size:
                try:
                    os.unlink(tmp_out)
                except Exception:
                    pass
                return False

            try:
                rel = os.path.relpath(dst_final, folder_path)
            except Exception:
                rel = os.path.basename(dst_final)
            bkp_path = os.path.join(backup_root, rel)
            try:
                os.makedirs(os.path.dirname(bkp_path), exist_ok=True)
            except Exception:
                pass
            try:
                shutil.copy2(dst_final, bkp_path)
            except Exception:
                try:
                    os.unlink(tmp_out)
                except Exception:
                    pass
                return False
            try:
                os.replace(tmp_out, dst_final)
            except Exception:
                try:
                    shutil.copy2(bkp_path, dst_final)
                except Exception:
                    pass
                try:
                    os.unlink(tmp_out)
                except Exception:
                    pass
                return False

            processed += 1
            try:
                saved_bytes += max(0, int(orig_size) - int(new_size))
            except Exception:
                pass
            replaced.append((dst_final, bkp_path))
            return True

        def _rollback():
            for dst_final, bkp_path in reversed(replaced):
                try:
                    if os.path.exists(bkp_path):
                        shutil.copy2(bkp_path, dst_final)
                except Exception:
                    pass

        try:
            for root_dir, _, files in os.walk(folder_path):
                for fn in files:
                    ext = os.path.splitext(fn)[1].lower()
                    if ext not in ('.mp4', '.mkv', '.webm', '.mp3', '.ogg', '.wav', '.flac', '.jpg', '.jpeg', '.png'):
                        continue
                    fp = os.path.join(root_dir, fn)
                    if _skip_file(fp):
                        continue

                    if ext in ('.mp4', '.mkv', '.webm'):
                        tmp_out = fp + '.ultra_tmp' + ext
                        try:
                            if os.path.exists(tmp_out):
                                os.unlink(tmp_out)
                        except Exception:
                            pass
                        src_dur = _probe_duration_seconds(fp)
                        if ext == '.webm':
                            cmd = [ffmpeg_exe, '-hide_banner', '-loglevel', 'error', '-i', fp, '-map', '0', '-c', 'copy',
                                   '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', str(min(45, crf + 7)),
                                   '-c:a', 'libopus', '-b:a', audio_bitrate, '-y', tmp_out]
                        else:
                            cmd = [ffmpeg_exe, '-hide_banner', '-loglevel', 'error', '-i', fp, '-map', '0', '-c', 'copy',
                                   '-c:v', 'libx264', '-preset', preset, '-crf', str(crf),
                                   '-c:a', 'aac', '-b:a', audio_bitrate]
                            if ext == '.mp4':
                                cmd += ['-movflags', '+faststart']
                            cmd += ['-y', tmp_out]

                        ok = False
                        try:
                            tmo = 3600
                            try:
                                sz = int(os.path.getsize(fp) or 0)
                                tmo = int(max(600, min(14400, (float(sz) / (1024.0 * 1024.0)) * 10.0)))
                            except Exception:
                                tmo = 3600
                            r = subprocess.run(cmd, capture_output=True, text=True, errors='ignore', timeout=tmo, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                            ok = (r.returncode == 0)
                        except Exception:
                            ok = False
                        if not ok:
                            try:
                                if os.path.exists(tmp_out):
                                    os.unlink(tmp_out)
                            except Exception:
                                pass
                            continue

                        out_info = None
                        try:
                            out_info = _probe_audio_stream_basic(tmp_out)
                        except Exception:
                            out_info = None
                        out_codec = ''
                        try:
                            out_codec = str((out_info or {}).get('codec_name', '') or '').strip().lower()
                        except Exception:
                            out_codec = ''
                        if ext == '.wav':
                            if not out_codec.startswith('adpcm_'):
                                try:
                                    os.unlink(tmp_out)
                                except Exception:
                                    pass
                                continue
                        if ext == '.flac':
                            if out_codec != 'flac':
                                try:
                                    os.unlink(tmp_out)
                                except Exception:
                                    pass
                                continue

                        out_dur = _probe_duration_seconds(tmp_out)
                        if src_dur is not None and out_dur is not None:
                            try:
                                if abs(float(src_dur) - float(out_dur)) > 2.0:
                                    os.unlink(tmp_out)
                                    continue
                            except Exception:
                                pass
                        _backup_and_replace(tmp_out, fp)
                        continue

                    if ext in ('.mp3', '.ogg'):
                        tmp_out = fp + '.ultra_tmp' + ext
                        try:
                            if os.path.exists(tmp_out):
                                os.unlink(tmp_out)
                        except Exception:
                            pass
                        src_dur = _probe_duration_seconds(fp)
                        if ext == '.mp3':
                            cmd = [ffmpeg_exe, '-hide_banner', '-loglevel', 'error', '-i', fp, '-map', '0',
                                   '-c:a', 'libmp3lame', '-b:a', audio_bitrate, '-y', tmp_out]
                        else:
                            cmd = [ffmpeg_exe, '-hide_banner', '-loglevel', 'error', '-i', fp, '-map', '0',
                                   '-c:a', 'libvorbis', '-b:a', audio_bitrate, '-y', tmp_out]
                        ok = False
                        try:
                            r = subprocess.run(cmd, capture_output=True, text=True, errors='ignore', timeout=1800, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                            ok = (r.returncode == 0)
                        except Exception:
                            ok = False
                        if not ok:
                            try:
                                if os.path.exists(tmp_out):
                                    os.unlink(tmp_out)
                            except Exception:
                                pass
                            continue

                        out_dur = _probe_duration_seconds(tmp_out)
                        if src_dur is not None and out_dur is not None:
                            try:
                                if abs(float(src_dur) - float(out_dur)) > 2.0:
                                    os.unlink(tmp_out)
                                    continue
                            except Exception:
                                pass
                        _backup_and_replace(tmp_out, fp)
                        continue

                    if ext in ('.wav', '.flac'):
                        tmp_out = fp + '.ultra_tmp' + ext
                        try:
                            if os.path.exists(tmp_out):
                                os.unlink(tmp_out)
                        except Exception:
                            pass
                        src_dur = _probe_duration_seconds(fp)

                        info = None
                        try:
                            info = _probe_audio_stream_basic(fp)
                        except Exception:
                            info = None
                        try:
                            codec_name = str((info or {}).get('codec_name', '') or '').strip().lower()
                        except Exception:
                            codec_name = ''
                        if ext == '.wav':
                            pass
                        else:
                            pass

                        if ext == '.wav':
                            cmd = [ffmpeg_exe, '-hide_banner', '-loglevel', 'error', '-i', fp,
                                   '-map_metadata', '0', '-map', '0:a:0', '-vn', '-sn', '-dn',
                                   '-c:a', wav_codec]
                            if int(wav_sr or 0) > 0:
                                cmd += ['-ar', str(int(wav_sr))]
                            if int(wav_ch or 0) > 0:
                                cmd += ['-ac', str(int(wav_ch))]
                            cmd += ['-y', tmp_out]
                        else:
                            cmd = [ffmpeg_exe, '-hide_banner', '-loglevel', 'error', '-i', fp,
                                   '-map_metadata', '0', '-map', '0:a:0', '-vn', '-sn', '-dn',
                                   '-c:a', 'flac', '-compression_level', '12']
                            if int(flac_sr or 0) > 0:
                                cmd += ['-ar', str(int(flac_sr))]
                            try:
                                if flac_sample_fmt:
                                    cmd += ['-sample_fmt', str(flac_sample_fmt)]
                            except Exception:
                                pass
                            if int(flac_ch or 0) > 0:
                                cmd += ['-ac', str(int(flac_ch))]
                            cmd += ['-y', tmp_out]

                        ok = False
                        try:
                            r = subprocess.run(cmd, capture_output=True, text=True, errors='ignore', timeout=1800, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                            ok = (r.returncode == 0)
                        except Exception:
                            ok = False
                        if not ok:
                            try:
                                if os.path.exists(tmp_out):
                                    os.unlink(tmp_out)
                            except Exception:
                                pass
                            continue

                        out_dur = _probe_duration_seconds(tmp_out)
                        if src_dur is not None and out_dur is not None:
                            try:
                                if abs(float(src_dur) - float(out_dur)) > 2.0:
                                    os.unlink(tmp_out)
                                    continue
                            except Exception:
                                pass
                        _backup_and_replace(tmp_out, fp)
                        continue

                    if PIL_AVAILABLE and ext in ('.jpg', '.jpeg', '.png'):
                        try:
                            orig_size = int(os.path.getsize(fp) or 0)
                        except Exception:
                            orig_size = 0
                        if orig_size <= 0:
                            continue
                        try:
                            import io
                            buf = io.BytesIO()
                            with Image.open(fp) as img:
                                if ext in ('.jpg', '.jpeg'):
                                    try:
                                        if img.mode not in ('RGB', 'L'):
                                            img = img.convert('RGB')
                                    except Exception:
                                        pass
                                    img.save(buf, format='JPEG', quality=jpg_q, optimize=True, progressive=True)
                                else:
                                    img2 = img
                                    try:
                                        if img2.mode not in ('RGB', 'RGBA', 'P', 'L', 'LA'):
                                            img2 = img2.convert('RGBA')
                                    except Exception:
                                        img2 = img
                                    has_alpha = False
                                    try:
                                        has_alpha = ('A' in img2.mode)
                                    except Exception:
                                        has_alpha = False
                                    alpha_ok = True
                                    if has_alpha:
                                        try:
                                            a = img2.getchannel('A')
                                            ac = a.getcolors(maxcolors=3)
                                            if ac is None:
                                                alpha_ok = False
                                            else:
                                                vals = set(int(v) for _, v in ac)
                                                if not vals.issubset({0, 255}):
                                                    alpha_ok = False
                                        except Exception:
                                            alpha_ok = False
                                    if not alpha_ok:
                                        continue
                                    src = img2.convert('RGBA' if has_alpha else 'RGB')
                                    q = src.quantize(colors=int(png_colors), dither=0)
                                    q.save(buf, format='PNG', optimize=True, compress_level=9)

                            cand = buf.getvalue()
                            if not cand:
                                continue
                            if int(len(cand)) >= int(orig_size):
                                continue
                            tmp_out = fp + '.ultra_tmp'
                            with open(tmp_out, 'wb') as f:
                                f.write(cand)
                            _backup_and_replace(tmp_out, fp)
                        except Exception:
                            continue

        except Exception:
            _rollback()
            return 0, 0, ''

        return processed, saved_bytes, backup_root

    def open_game_optimizer(self):
        try:
            win = tk.Toplevel(self.root)
            win.title("Optimizar Juego")
            win.geometry("900x520")
        except Exception:
            return

        try:
            win.transient(self.root)
            win.lift()
            win.focus_force()
        except Exception:
            pass

        self._game_opt_window = win
        self._game_opt_folder = tk.StringVar(value='')
        self._game_opt_backup_path = tk.StringVar(value='')
        self._game_opt_plan = None
        self._game_opt_soft_mode = tk.BooleanVar(value=True)

        top = tk.Frame(win, padx=15, pady=15)
        top.pack(fill=tk.X)

        tk.Label(top, text="Optimización de juego", font=('Arial', 16, 'bold')).pack(anchor='w')
        tk.Label(top, text="Esto puede modificar archivos del juego. Recomendado hacer backup.", fg='#555555').pack(anchor='w', pady=(5, 0))

        path_row = tk.Frame(win, padx=15, pady=10)
        path_row.pack(fill=tk.X)
        tk.Label(path_row, text="Carpeta/archivo:").pack(side=tk.LEFT)
        entry = tk.Entry(path_row, textvariable=self._game_opt_folder)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 10))
        tk.Button(path_row, text="Elegir...", command=self._game_opt_choose_folder).pack(side=tk.LEFT)

        plan_row = tk.Frame(win, padx=15, pady=10)
        plan_row.pack(fill=tk.X)
        tk.Button(plan_row, text="Analizar (IA)", command=self._game_opt_ai_analyze).pack(side=tk.LEFT, padx=(0, 8))
        tk.Button(plan_row, text="Optimizar (IA)", command=self._game_opt_ai_optimize).pack(side=tk.LEFT, padx=(0, 8))
        tk.Button(plan_row, text="Restaurar", command=self._game_opt_restore).pack(side=tk.LEFT, padx=(0, 8))

        self._game_opt_progress = ttk.Progressbar(win, mode='determinate')
        self._game_opt_progress.pack(fill=tk.X, padx=15, pady=(10, 0))
        self._game_opt_status = tk.Label(win, text="", fg='#444444')
        self._game_opt_status.pack(fill=tk.X, padx=15, pady=(5, 0))

        body = tk.Frame(win, padx=15, pady=10)
        body.pack(fill=tk.BOTH, expand=True)
        self._game_opt_text = tk.Text(body, height=15)
        self._game_opt_text.pack(fill=tk.BOTH, expand=True)

        self._game_opt_set_status("Listo. Elegí carpeta o archivo y tocá Analizar (IA) u Optimizar (IA).")

    def _game_opt_ai_optimize(self):
        target = ''
        try:
            target = self._game_opt_folder.get()
        except Exception:
            target = ''
        target = (target or '').strip()
        if not target or (not os.path.isdir(target) and not os.path.isfile(target)):
            self._game_opt_set_status("Ruta inválida")
            return

        try:
            msg = (
                "La IA va a optimizar automáticamente SIN pérdida de calidad.\n\n"
                "Acciones posibles (según lo que selecciones):\n"
                "- Borrar .pdb/.dmp (debug)\n"
                "- Optimizar ejecutables (.exe/.dll) con UPX\n"
                "- Compactar NTFS (carpetas)\n"
                "- Re-empacar .zip/.7z (archivos comprimidos)\n\n"
                "NOTA: No se crea backup automáticamente.\n\n"
                "¿Continuar?"
            )
            try:
                if self._is_3d_aggressive_enabled():
                    msg = (
                        "La IA va a optimizar automáticamente.\n\n"
                        "ADVERTENCIA: 3D agresivo (lossy) habilitado.\n"
                        "Esto puede reducir calidad (video/audio/texturas).\n"
                        "Se crea un backup por-archivo en una carpeta .ultra_backup_3d_* dentro del juego.\n\n"
                        "Acciones posibles (según lo que selecciones):\n"
                        "- Borrar .pdb/.dmp (debug)\n"
                        "- Optimizar ejecutables (.exe/.dll) con UPX\n"
                        "- Optimizar recursos (Assets)\n"
                        "- Compactar NTFS (carpetas)\n\n"
                        "¿Continuar?"
                    )
            except Exception:
                pass

            if not messagebox.askyesno("Optimizar juego (IA)", msg):
                return
        except Exception:
            pass

        def worker():
            try:
                self.root.after(0, lambda: self._game_opt_progress.config(value=0))
                try:
                    self.root.after(0, lambda: self._game_opt_backup_path.set(''))
                except Exception:
                    pass
                self.root.after(0, lambda: self._game_opt_set_status("Optimizando (IA)..."))
                self.root.after(0, lambda: self._game_opt_log("Inicio"))

                def _repack_archive_lossless(archive_path):
                    seven_zip = self._find_7z_exe()
                    if not seven_zip:
                        return False, "No se encontró 7z.exe", None

                    ext = os.path.splitext(archive_path)[1].lower()
                    if ext not in ('.zip', '.7z', '.rar'):
                        return False, f"Formato no soportado: {ext}", None

                    tmpdir = ''
                    try:
                        tmpdir = tempfile.mkdtemp(prefix='ultra_unpack_')
                    except Exception:
                        tmpdir = ''
                    if not tmpdir:
                        return False, 'No se pudo crear carpeta temporal', None

                    try:
                        cmd = [seven_zip, 'x', archive_path, '-y', f'-o{tmpdir}']
                        subprocess.run(cmd, check=True, capture_output=True, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                    except Exception as e:
                        try:
                            shutil.rmtree(tmpdir, ignore_errors=True)
                        except Exception:
                            pass
                        return False, f"Error extrayendo: {str(e)[:120]}", None

                    try:
                        eng = self._game_opt_detect_engine(tmpdir)
                        self.root.after(0, lambda e=eng: self._game_opt_log(f"Motor detectado (dentro del comprimido): {e}"))
                    except Exception:
                        pass

                    try:
                        r, b = self._remove_debug_files_recursive(tmpdir)
                        try:
                            self.root.after(0, lambda c=r, bb=b: self._game_opt_log(f"Dentro del comprimido: borrados .pdb/.dmp: {c} | {self._format_size(bb)}"))
                        except Exception:
                            pass
                    except Exception:
                        pass

                    out_dir = os.path.dirname(os.path.normpath(archive_path))
                    base = os.path.splitext(os.path.basename(archive_path))[0]

                    if ext == '.rar':
                        out_path = os.path.join(out_dir, f"{base}_optimized.7z")
                        try:
                            if os.path.exists(out_path):
                                os.remove(out_path)
                        except Exception:
                            pass
                        try:
                            cmd = [seven_zip, 'a', '-t7z', out_path, '.', '-mx=9', '-m0=lzma2', '-mmt=on', '-ms=on']
                            subprocess.run(cmd, cwd=tmpdir, check=True, capture_output=True, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                        except Exception as e:
                            try:
                                shutil.rmtree(tmpdir, ignore_errors=True)
                            except Exception:
                                pass
                            return False, f"RAR → 7z falló: {str(e)[:120]}", out_path

                        try:
                            shutil.rmtree(tmpdir, ignore_errors=True)
                        except Exception:
                            pass
                        final_out = out_path
                        try:
                            if hasattr(self, '_replace_original_with_output'):
                                final_out = self._replace_original_with_output(archive_path, out_path)
                        except Exception:
                            final_out = out_path
                        return True, f"RAR optimizado como: {final_out}", final_out

                    tmp_out = os.path.join(out_dir, f"{base}.__opt_tmp{ext}")
                    try:
                        if os.path.exists(tmp_out):
                            os.remove(tmp_out)
                    except Exception:
                        pass

                    try:
                        if ext == '.zip':
                            cmd = [seven_zip, 'a', '-tzip', tmp_out, '.', '-mx=9', '-mmt=on']
                        else:
                            cmd = [seven_zip, 'a', '-t7z', tmp_out, '.', '-mx=9', '-m0=lzma2', '-mmt=on', '-ms=on']
                        subprocess.run(cmd, cwd=tmpdir, check=True, capture_output=True, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                    except Exception as e:
                        try:
                            shutil.rmtree(tmpdir, ignore_errors=True)
                        except Exception:
                            pass
                        return False, f"Error recomprimiendo: {str(e)[:120]}", tmp_out

                    try:
                        shutil.rmtree(tmpdir, ignore_errors=True)
                    except Exception:
                        pass

                    try:
                        shutil.move(tmp_out, archive_path)
                        return True, 'Recompresión OK', archive_path
                    except Exception as e:
                        return False, f"No se pudo reemplazar el archivo: {str(e)[:120]}", tmp_out

                if os.path.isfile(target):
                    self.root.after(0, lambda: self._game_opt_log(f"Entrada: archivo {os.path.basename(target)}"))
                    self.root.after(0, lambda: self._game_opt_progress.config(value=10))

                    try:
                        size_before = int(os.path.getsize(target) or 0)
                    except Exception:
                        size_before = 0
                    self.root.after(0, lambda b=size_before: self._game_opt_log(f"Tamaño archivo (antes): {self._format_size(b)}"))

                    self.root.after(0, lambda: self._game_opt_progress.config(value=55))
                    self.root.after(0, lambda: self._game_opt_set_status("Re-empacando (lossless)..."))
                    ok2, msg2, out_path = _repack_archive_lossless(target)
                    self.root.after(0, lambda m=msg2: self._game_opt_log(m))

                    try:
                        final_path = out_path or target
                        size_after = int(os.path.getsize(final_path) or 0)
                    except Exception:
                        size_after = 0
                    saved = 0
                    try:
                        saved = max(0, int(size_before) - int(size_after))
                    except Exception:
                        saved = 0
                    self.root.after(0, lambda b=size_after: self._game_opt_log(f"Tamaño archivo (después): {self._format_size(b)}"))
                    self.root.after(0, lambda s=saved: self._game_opt_log(f"Ahorro (archivo): {self._format_size(s)}"))

                    self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                    self.root.after(0, lambda: self._game_opt_set_status("Listo"))
                    self.root.after(0, lambda: self._game_opt_log("Fin"))
                    return

                folder = target
                try:
                    engine = self._game_opt_detect_engine(folder)
                except Exception:
                    engine = 'Desconocido'
                self.root.after(0, lambda e=engine: self._game_opt_log(f"Motor detectado: {e}"))

                try:
                    disk_before = int(self._dir_size_on_disk_bytes(folder) or 0)
                except Exception:
                    disk_before = 0
                try:
                    logical_before = int(self._dir_size_bytes(folder) or 0)
                except Exception:
                    logical_before = 0
                self.root.after(0, lambda b=disk_before: self._game_opt_log(f"Tamaño en disco (antes): {self._format_size(b)}"))
                self.root.after(0, lambda b=logical_before: self._game_opt_log(f"Tamaño lógico (antes): {self._format_size(b)}"))

                self.root.after(0, lambda: self._game_opt_progress.config(value=35))
                self.root.after(0, lambda: self._game_opt_set_status("Limpiando basura (.pdb, redist)..."))
                r, b = self._remove_debug_files_recursive(folder)
                self.root.after(0, lambda c=r, bb=b: self._game_opt_log(f"Borrados .pdb/.dmp: {c} | {self._format_size(bb)}"))
                
                # Nueva Técnica 1: Limpiar Redistributables
                r_redist, b_redist = self._clean_redistributables(folder)
                if r_redist > 0:
                    self.root.after(0, lambda c=r_redist, bb=b_redist: self._game_opt_log(f"Limpieza Redistributables: {c} archivos | -{self._format_size(bb)}"))

                # Nueva Técnica 2: Deduplicación (Hard Links)
                self.root.after(0, lambda: self._game_opt_set_status("Deduplicando archivos (Hard Links)..."))
                dedup_count, dedup_saved = self._optimize_deduplication(folder)
                if dedup_count > 0:
                    self.root.after(0, lambda c=dedup_count, s=dedup_saved: self._game_opt_log(f"Deduplicación (HardLink): {c} archivos | -{self._format_size(s)}"))

                self.root.after(0, lambda: self._game_opt_progress.config(value=50))
                self.root.after(0, lambda: self._game_opt_set_status("Optimizando ejecutables (UPX)..."))
                proc_exe, saved_exe = self._process_executables_recursive(folder)
                self.root.after(0, lambda c=proc_exe, s=saved_exe: self._game_opt_log(f"Ejecutables optimizados: {c} | Ahorro: {self._format_size(s)}"))


                self.root.after(0, lambda: self._game_opt_progress.config(value=60))
                self.root.after(0, lambda: self._game_opt_set_status("Optimizando scripts (Ingeniería Inversa)..."))
                proc_scripts, saved_scripts = self._optimize_game_scripts(folder)
                self.root.after(0, lambda c=proc_scripts, s=saved_scripts: self._game_opt_log(f"Scripts optimizados: {c} | Ahorro: {self._format_size(s)}"))

                self.root.after(0, lambda: self._game_opt_progress.config(value=65))
                self.root.after(0, lambda: self._game_opt_set_status("Optimizando recursos (Assets)..."))
                proc_assets, saved_assets = self._optimize_game_assets(folder)
                self.root.after(0, lambda c=proc_assets, s=saved_assets: self._game_opt_log(f"Assets optimizados: {c} | Ahorro: {self._format_size(s)}"))

                try:
                    if self._is_3d_aggressive_enabled():
                        self.root.after(0, lambda: self._game_opt_progress.config(value=68))
                        self.root.after(0, lambda: self._game_opt_set_status("Optimizando 3D (agresivo, lossy)..."))
                        c3d, b3d, bkp = self._optimize_3d_aggressive_media(folder)
                        if c3d > 0:
                            self.root.after(0, lambda c=c3d, s=b3d: self._game_opt_log(f"3D agresivo (lossy): {c} archivos | Ahorro: {self._format_size(s)}"))
                        if bkp:
                            self.root.after(0, lambda p=bkp: self._game_opt_log(f"Backup 3D agresivo: {p}"))
                except Exception:
                    pass

                self.root.after(0, lambda: self._game_opt_progress.config(value=70))
                self.root.after(0, lambda: self._game_opt_set_status("Compactando NTFS (LZX)..."))
                try:
                    cmd = ['compact.exe', '/c', f'/s:{folder}', '/i', '/f', '/exe:lzx']
                    r = subprocess.run(cmd, check=True, capture_output=True, text=True, errors='ignore', stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                    try:
                        out = (r.stdout or '').strip()
                        err = (r.stderr or '').strip()
                        tail = (out[-350:] if len(out) > 350 else out)
                        if tail:
                            self.root.after(0, lambda t=tail: self._game_opt_log(f"compact.exe: {t}"))
                        if err:
                            self.root.after(0, lambda t=err[:250]: self._game_opt_log(f"compact.exe (stderr): {t}"))
                    except Exception:
                        pass
                    self.root.after(0, lambda: self._game_opt_log("Compactación NTFS OK"))
                except Exception as e:
                    self.root.after(0, lambda: self._game_opt_log(f"Compactación NTFS falló: {str(e)[:120]}"))

                try:
                    disk_after = int(self._dir_size_on_disk_bytes(folder) or 0)
                except Exception:
                    disk_after = 0
                try:
                    logical_after = int(self._dir_size_bytes(folder) or 0)
                except Exception:
                    logical_after = 0
                saved_disk = 0
                try:
                    saved_disk = max(0, int(disk_before) - int(disk_after))
                except Exception:
                    saved_disk = 0

                self.root.after(0, lambda b=disk_after: self._game_opt_log(f"Tamaño en disco (después): {self._format_size(b)}"))
                self.root.after(0, lambda b=logical_after: self._game_opt_log(f"Tamaño lógico (después): {self._format_size(b)}"))
                self.root.after(0, lambda s=saved_disk: self._game_opt_log(f"Ahorro real en disco: {self._format_size(s)}"))

                self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                self.root.after(0, lambda: self._game_opt_set_status("Listo"))
                self.root.after(0, lambda: self._game_opt_log("Fin"))

            except Exception as e:
                try:
                    self.root.after(0, lambda: self._game_opt_set_status(f"Error: {str(e)[:120]}"))
                    self.root.after(0, lambda: self._game_opt_log(f"Error: {e}"))
                except Exception:
                    pass

        threading.Thread(target=worker, daemon=True).start()

    def _game_opt_ai_analyze(self):
        target = ''
        try:
            target = self._game_opt_folder.get()
        except Exception:
            target = ''
        target = (target or '').strip()
        if not target or (not os.path.isdir(target) and not os.path.isfile(target)):
            self._game_opt_set_status("Ruta inválida")
            return

        def worker():
            try:
                self.root.after(0, lambda: self._game_opt_progress.config(value=0))
                self.root.after(0, lambda: self._game_opt_set_status("Analizando (IA)..."))
                self.root.after(0, lambda: self._game_opt_log("--- Análisis (IA) ---"))

                def _summarize_file_entries(entries, top_n=25):
                    total_bytes = 0
                    ext_bytes = {}
                    ext_count = {}
                    dbg_cnt = 0
                    dbg_bytes = 0

                    for p, sz in entries:
                        try:
                            szi = int(sz or 0)
                        except Exception:
                            szi = 0
                        total_bytes += szi

                        ext = os.path.splitext(p)[1].lower() if p else ''
                        if not ext:
                            ext = '(sin_ext)'
                        ext_bytes[ext] = int(ext_bytes.get(ext, 0)) + szi
                        ext_count[ext] = int(ext_count.get(ext, 0)) + 1

                        low = (p or '').lower()
                        if low.endswith('.pdb') or low.endswith('.dmp'):
                            dbg_cnt += 1
                            dbg_bytes += szi

                    largest = sorted(entries, key=lambda t: int(t[1] or 0), reverse=True)[:top_n]
                    top_ext = sorted(ext_bytes.items(), key=lambda kv: int(kv[1] or 0), reverse=True)[:15]
                    return {
                        'total_bytes': total_bytes,
                        'ext_bytes': ext_bytes,
                        'ext_count': ext_count,
                        'dbg_cnt': dbg_cnt,
                        'dbg_bytes': dbg_bytes,
                        'largest': largest,
                        'top_ext': top_ext,
                    }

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

                if os.path.isdir(target):
                    folder = target
                    try:
                        self.root.after(0, lambda p=folder: self._game_opt_log(f"Entrada: carpeta {p}"))
                    except Exception:
                        pass

                    try:
                        eng = self._game_opt_detect_engine(folder)
                    except Exception:
                        eng = 'Desconocido'
                    self.root.after(0, lambda e=eng: self._game_opt_log(f"Motor detectado: {e}"))

                    entries = []
                    try:
                        for root_dir, _, files in os.walk(folder):
                            for fn in files:
                                fp = os.path.join(root_dir, fn)
                                rel = os.path.relpath(fp, folder)
                                try:
                                    sz = int(os.path.getsize(fp) or 0)
                                except Exception:
                                    sz = 0
                                entries.append((rel, sz))
                    except Exception:
                        entries = []

                    s = _summarize_file_entries(entries)

                    self.root.after(0, lambda: self._game_opt_progress.config(value=65))
                    self.root.after(0, lambda b=int(s['total_bytes']): self._game_opt_log(f"Tamaño total (archivos): {self._format_size(b)}"))
                    self.root.after(0, lambda c=int(s['dbg_cnt']), b=int(s['dbg_bytes']): self._game_opt_log(f"Debug (.pdb/.dmp): {c} | {self._format_size(b)}"))

                    self.root.after(0, lambda: self._game_opt_log("Top archivos más pesados:"))
                    for rel, sz in s['largest']:
                        self.root.after(0, lambda r=rel, b=int(sz): self._game_opt_log(f"  {self._format_size(b)}  {r}"))

                    self.root.after(0, lambda: self._game_opt_log("Top extensiones por peso:"))
                    for ext, b in s['top_ext']:
                        try:
                            cnt = int(s['ext_count'].get(ext, 0))
                        except Exception:
                            cnt = 0
                        self.root.after(0, lambda e=ext, bb=int(b), c=cnt: self._game_opt_log(f"  {e}  {self._format_size(bb)}  ({c} archivos)"))

                    self.root.after(0, lambda: self._game_opt_log("Recomendaciones (lossless):"))
                    if int(s['dbg_cnt'] or 0) > 0:
                        self.root.after(0, lambda: self._game_opt_log("  - Podés borrar .pdb/.dmp (debug)"))
                    self.root.after(0, lambda: self._game_opt_log("  - Podés usar Compactación NTFS (compact.exe /exe:lzx) para ahorrar espacio instalado"))
                    self.root.after(0, lambda: self._game_opt_log("  - Si hay archivos duplicados grandes, hardlinks pueden ahorrar (avanzado)"))
                    self.root.after(0, lambda: self._game_opt_log("  - Videos (mp4/webm/bik): normalmente solo bajan con compresión con pérdida (no recomendado si querés calidad)"))
                    self.root.after(0, lambda: self._game_opt_log("  - En juegos con anti-cheat o assets empaquetados/firma, tocar archivos del motor puede romper el juego (se omiten rutas típicas)"))

                    self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                    self.root.after(0, lambda: self._game_opt_set_status("Análisis listo"))
                    return

                arc = target
                self.root.after(0, lambda p=arc: self._game_opt_log(f"Entrada: archivo {p}"))
                ext = os.path.splitext(arc)[1].lower()
                try:
                    fsz = int(os.path.getsize(arc) or 0)
                except Exception:
                    fsz = 0
                self.root.after(0, lambda b=fsz: self._game_opt_log(f"Tamaño del archivo: {self._format_size(b)}"))

                seven_zip = self._find_7z_exe()
                if not seven_zip:
                    self.root.after(0, lambda: self._game_opt_log("No se encontró 7z.exe, no se puede listar contenido del comprimido"))
                    self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                    self.root.after(0, lambda: self._game_opt_set_status("Análisis parcial"))
                    return

                entries = []
                paths_only = []
                try:
                    cmd = [seven_zip, 'l', '-slt', arc]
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
                except Exception as e:
                    self.root.after(0, lambda: self._game_opt_log(f"No se pudo listar contenido: {str(e)[:120]}"))
                    self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                    self.root.after(0, lambda: self._game_opt_set_status("Análisis parcial"))
                    return

                eng = _detect_engine_from_paths(paths_only)
                self.root.after(0, lambda e=eng: self._game_opt_log(f"Motor detectado (por contenido): {e}"))
                s = _summarize_file_entries(entries)

                self.root.after(0, lambda: self._game_opt_progress.config(value=70))
                self.root.after(0, lambda b=int(s['total_bytes']): self._game_opt_log(f"Tamaño total (descomprimido aprox): {self._format_size(b)}"))
                self.root.after(0, lambda c=int(s['dbg_cnt']), b=int(s['dbg_bytes']): self._game_opt_log(f"Debug (.pdb/.dmp) dentro: {c} | {self._format_size(b)}"))

                self.root.after(0, lambda: self._game_opt_log("Top archivos más pesados (dentro):"))
                for rel, sz in s['largest']:
                    self.root.after(0, lambda r=rel, b=int(sz): self._game_opt_log(f"  {self._format_size(b)}  {r}"))

                self.root.after(0, lambda: self._game_opt_log("Recomendaciones (lossless):"))
                if ext in ('.zip', '.7z'):
                    self.root.after(0, lambda: self._game_opt_log("  - Podés re-empacar el archivo (Optimizar IA)"))
                elif ext == '.rar':
                    self.root.after(0, lambda: self._game_opt_log("  - RAR suele optimizarse convirtiendo a .7z (Optimizar IA crea *_optimized.7z)"))
                if int(s['dbg_cnt'] or 0) > 0:
                    self.root.after(0, lambda: self._game_opt_log("  - Podés borrar .pdb/.dmp dentro del comprimido y re-empacar"))
                self.root.after(0, lambda: self._game_opt_log("  - Para bajar tamaño instalado, lo ideal es optimizar la carpeta instalada (compact.exe)"))

                self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                self.root.after(0, lambda: self._game_opt_set_status("Análisis listo"))

            except Exception as e:
                try:
                    self.root.after(0, lambda: self._game_opt_set_status(f"Error: {str(e)[:120]}"))
                    self.root.after(0, lambda: self._game_opt_log(f"Error: {e}"))
                except Exception:
                    pass

        threading.Thread(target=worker, daemon=True).start()

    def _game_opt_analyze(self):
        folder = ''
        try:
            folder = self._game_opt_folder.get()
        except Exception:
            folder = ''
        if not folder or not os.path.isdir(folder):
            self._game_opt_set_status("Carpeta inválida")
            return

        def worker():
            self.root.after(0, lambda: self._game_opt_progress.config(value=0))
            self.root.after(0, lambda: self._game_opt_set_status("Analizando..."))

            resources = os.path.join(folder, 'Resources')
            scan_root = resources if os.path.isdir(resources) else folder

            uhd_files = []
            try:
                for root_dir, _, files in os.walk(scan_root):
                    for fn in files:
                        if fn.lower().endswith('-uhd.png'):
                            uhd_files.append(os.path.join(root_dir, fn))
            except Exception:
                uhd_files = []

            plan = []
            total = len(uhd_files) or 1
            for i, uhd_path in enumerate(uhd_files):
                try:
                    hd_path = uhd_path[:-8] + '-hd.png'
                    if os.path.exists(hd_path):
                        # Modo suave: evitar reemplazar sheets/UI principales (muy agresivo visualmente)
                        try:
                            soft = bool(self._game_opt_soft_mode.get())
                        except Exception:
                            soft = True

                        if soft:
                            bn = os.path.basename(uhd_path).lower()
                            block = (
                                'gj_gamesheet' in bn or
                                'gj_shopsheet' in bn or
                                'gauntletsheet' in bn or
                                'iconsheet' in bn or
                                'uipanel' in bn or
                                'font' in bn
                            )
                            if block:
                                raise Exception('soft-skip')

                        try:
                            uhd_sz = os.path.getsize(uhd_path)
                        except Exception:
                            uhd_sz = 0
                        try:
                            hd_sz = os.path.getsize(hd_path)
                        except Exception:
                            hd_sz = 0
                        if hd_sz > 0 and uhd_sz > hd_sz:
                            plan.append((uhd_path, hd_path, uhd_sz, hd_sz, uhd_sz - hd_sz))
                except Exception:
                    pass

                if i % 200 == 0:
                    p = (i / total) * 100
                    self.root.after(0, lambda v=p: self._game_opt_progress.config(value=v))

            def finish():
                self._game_opt_plan = plan
                total_save = 0
                for _, _, _, _, s in plan:
                    try:
                        total_save += int(s)
                    except Exception:
                        pass
                self._game_opt_progress.config(value=100)
                self._game_opt_set_status(f"Listo. Reemplazos posibles: {len(plan)} | Ahorro aprox: {self._format_size(total_save)}")
                self._game_opt_log(f"Reemplazos posibles: {len(plan)}")
                self._game_opt_log(f"Ahorro aprox: {self._format_size(total_save)}")

                try:
                    game_key = os.path.basename(os.path.normpath(folder)) or folder
                    if not isinstance(self.game_opt_learning, dict):
                        self.game_opt_learning = {}
                    entry = self.game_opt_learning.get(game_key)
                    if not isinstance(entry, dict):
                        entry = {}
                    entry['last_analyze_replacements'] = int(len(plan))
                    entry['last_analyze_bytes_saved_estimate'] = int(total_save)
                    try:
                        entry['soft_mode'] = bool(self._game_opt_soft_mode.get())
                    except Exception:
                        entry['soft_mode'] = True
                    self.game_opt_learning[game_key] = entry
                    self._save_game_opt_learning()
                except Exception:
                    pass
            self.root.after(0, finish)

        threading.Thread(target=worker, daemon=True).start()

    def _game_opt_dedup_hardlinks(self):
        folder = ''
        try:
            folder = self._game_opt_folder.get()
        except Exception:
            folder = ''
        if not folder or not os.path.isdir(folder):
            self._game_opt_set_status("Carpeta inválida")
            return

        plan = getattr(self, '_game_opt_plan', None)
        if not plan:
            self._game_opt_set_status("Primero ejecutá Analizar")
            return

        try:
            if not messagebox.askyesno("Deduplicar", "Esto creará hardlinks entre archivos HD/UHD (ahorra espacio). ¿Continuar?"):
                return
        except Exception:
            pass

        def worker():
            self.root.after(0, lambda: self._game_opt_progress.config(value=0))
            self.root.after(0, lambda: self._game_opt_set_status("Deduplicando (hardlinks)..."))

            linked = 0
            failed = 0
            estimated_saved = 0
            total = len(plan) or 1

            for i, (uhd_path, hd_path, uhd_sz, hd_sz, save) in enumerate(plan):
                try:
                    if not os.path.exists(uhd_path) or not os.path.exists(hd_path):
                        raise Exception('missing')

                    # Reemplazar HD por hardlink a UHD (deben estar en el mismo disco)
                    try:
                        os.remove(hd_path)
                    except Exception:
                        pass
                    os.link(uhd_path, hd_path)
                    linked += 1

                    try:
                        estimated_saved += int(os.path.getsize(uhd_path))
                    except Exception:
                        pass
                except Exception:
                    failed += 1

                if i % 200 == 0:
                    p = (i / total) * 100
                    self.root.after(0, lambda v=p: self._game_opt_progress.config(value=v))

            def finish():
                self._game_opt_progress.config(value=100)
                self._game_opt_set_status(f"Hecho. Hardlinks: {linked} | Fallos: {failed}")
                self._game_opt_log(f"Hardlinks: {linked} | Fallos: {failed}")
                try:
                    game_key = os.path.basename(os.path.normpath(folder)) or folder
                    entry = self.game_opt_learning.get(game_key)
                    if not isinstance(entry, dict):
                        entry = {}
                    entry['last_dedup_hardlinks'] = int(linked)
                    self.game_opt_learning[game_key] = entry
                    self._save_game_opt_learning()
                except Exception:
                    pass

            self.root.after(0, finish)

        threading.Thread(target=worker, daemon=True).start()

    def _game_opt_restore(self):
        target = ''
        try:
            target = self._game_opt_folder.get()
        except Exception:
            target = ''
        target = (target or '').strip()
        if not target or (not os.path.isdir(target) and not os.path.isfile(target)):
            self._game_opt_set_status("Ruta inválida")
            return

        seven_zip = self._find_7z_exe()
        if not seven_zip and os.path.isdir(target):
            self._game_opt_set_status("No se encontró 7z.exe")
            return

        backup_path = ''
        try:
            backup_path = self._game_opt_backup_path.get()
        except Exception:
            backup_path = ''

        if not backup_path or not os.path.isfile(backup_path):
            try:
                backup_path = filedialog.askopenfilename(title="Seleccionar backup", filetypes=[('Todos', '*.*')])
            except Exception:
                backup_path = ''
        if not backup_path:
            return

        try:
            if not messagebox.askyesno("Restaurar", "Esto sobrescribirá archivos del juego con el backup. ¿Continuar?"):
                return
        except Exception:
            pass

        def worker():
            self.root.after(0, lambda: self._game_opt_progress.config(value=0))
            self.root.after(0, lambda: self._game_opt_set_status("Restaurando desde backup..."))

            if os.path.isfile(target):
                try:
                    shutil.copy2(backup_path, target)
                    self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                    self.root.after(0, lambda: self._game_opt_set_status("Restauración OK"))
                    self.root.after(0, lambda: self._game_opt_log("Restauración OK"))
                except Exception as e:
                    self.root.after(0, lambda: self._game_opt_set_status(f"Error restaurando: {str(e)[:120]}"))
                    self.root.after(0, lambda: self._game_opt_log(f"Error restaurando: {e}"))
                return

            try:
                parent_dir = os.path.dirname(os.path.normpath(target))
                cmd = [
                    seven_zip,
                    'x',
                    backup_path,
                    f'-o{parent_dir}',
                    '-y',
                    '-aoa'
                ]
                subprocess.run(cmd, check=True, capture_output=True, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                self.root.after(0, lambda: self._game_opt_set_status("Restauración OK"))
                self.root.after(0, lambda: self._game_opt_log("Restauración OK"))
            except Exception as e:
                self.root.after(0, lambda: self._game_opt_set_status(f"Error restaurando: {str(e)[:120]}"))
                self.root.after(0, lambda: self._game_opt_log(f"Error restaurando: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _game_opt_backup(self):
        folder = ''
        try:
            folder = self._game_opt_folder.get()
        except Exception:
            folder = ''
        if not folder or not os.path.isdir(folder):
            self._game_opt_set_status("Carpeta inválida")
            return

        seven_zip = self._find_7z_exe()
        if not seven_zip:
            self._game_opt_set_status("No se encontró 7z.exe")
            return

        try:
            default_out = os.path.join(os.path.expanduser('~'), 'Desktop')
        except Exception:
            default_out = os.getcwd()

        base = os.path.basename(os.path.normpath(folder)) or 'juego'
        out_path = os.path.join(default_out, f"{base}_backup.7z")

        def worker():
            self.root.after(0, lambda: self._game_opt_progress.config(value=0))
            self.root.after(0, lambda: self._game_opt_set_status("Creando backup .7z..."))
            try:
                parent_dir = os.path.dirname(os.path.normpath(folder))
                folder_name = os.path.basename(os.path.normpath(folder))
                cmd = [
                    seven_zip,
                    'a',
                    '-t7z',
                    out_path,
                    folder_name,
                    '-mx=9',
                    '-m0=lzma2',
                    '-mmt=on',
                    '-ms=on'
                ]
                subprocess.run(cmd, cwd=parent_dir, check=True, capture_output=True, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                self.root.after(0, lambda: self._game_opt_set_status(f"Backup OK: {out_path}"))
                self.root.after(0, lambda: self._game_opt_log(f"Backup OK: {out_path}"))
                try:
                    self._game_opt_backup_path.set(out_path)
                except Exception:
                    pass

                try:
                    game_key = os.path.basename(os.path.normpath(folder)) or folder
                    entry = self.game_opt_learning.get(game_key)
                    if not isinstance(entry, dict):
                        entry = {}
                    entry['last_backup_path'] = out_path
                    self.game_opt_learning[game_key] = entry
                    self._save_game_opt_learning()
                except Exception:
                    pass
            except Exception as e:
                self.root.after(0, lambda: self._game_opt_set_status(f"Error backup: {str(e)[:120]}"))
                self.root.after(0, lambda: self._game_opt_log(f"Error backup: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _game_opt_compact(self):
        folder = ''
        try:
            folder = self._game_opt_folder.get()
        except Exception:
            folder = ''
        if not folder or not os.path.isdir(folder):
            self._game_opt_set_status("Carpeta inválida")
            return

        def worker():
            self.root.after(0, lambda: self._game_opt_progress.config(value=0))
            self.root.after(0, lambda: self._game_opt_set_status("Compactando (LZX)..."))
            try:
                cmd = ['compact.exe', '/c', f'/s:{folder}', '/i', '/f', '/exe:lzx']
                subprocess.run(cmd, check=True, capture_output=True, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                self.root.after(0, lambda: self._game_opt_progress.config(value=100))
                self.root.after(0, lambda: self._game_opt_set_status("Compactación OK"))
                self.root.after(0, lambda: self._game_opt_log("Compactación OK"))
            except Exception as e:
                self.root.after(0, lambda: self._game_opt_set_status(f"Error compact: {str(e)[:120]}"))
                self.root.after(0, lambda: self._game_opt_log(f"Error compact: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _game_opt_apply_uhd_to_hd(self):
        folder = ''
        try:
            folder = self._game_opt_folder.get()
        except Exception:
            folder = ''
        if not folder or not os.path.isdir(folder):
            self._game_opt_set_status("Carpeta inválida")
            return

        plan = getattr(self, '_game_opt_plan', None)
        if not plan:
            self._game_opt_set_status("Primero ejecutá Analizar")
            return

        try:
            if not messagebox.askyesno("Optimizar juego", f"Se reemplazarán {len(plan)} archivos UHD por HD. ¿Continuar?"):
                return
        except Exception:
            pass

        def worker():
            self.root.after(0, lambda: self._game_opt_progress.config(value=0))
            self.root.after(0, lambda: self._game_opt_set_status("Aplicando reemplazo UHD→HD..."))

            replaced = 0
            total_save = 0
            total = len(plan) or 1
            for i, (uhd_path, hd_path, uhd_sz, hd_sz, save) in enumerate(plan):
                try:
                    shutil.copy2(hd_path, uhd_path)
                    replaced += 1
                    total_save += int(save)
                except Exception:
                    pass

                if i % 100 == 0:
                    p = (i / total) * 100
                    self.root.after(0, lambda v=p: self._game_opt_progress.config(value=v))

            def finish():
                self._game_opt_progress.config(value=100)
                self._game_opt_set_status(f"Hecho. Reemplazados: {replaced} | Ahorro aprox: {self._format_size(total_save)}")
                self._game_opt_log(f"Reemplazados: {replaced}")
                self._game_opt_log(f"Ahorro aprox: {self._format_size(total_save)}")

            self.root.after(0, finish)

        threading.Thread(target=worker, daemon=True).start()
