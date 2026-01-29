import os
import io
import json
import shutil
import subprocess
import threading
import time
import zipfile
import sys
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import ttk

from pathlib import Path

from PIL import Image

from tkinter import filedialog, messagebox


class CompressionMixin:
    def _ultra_low_resource_enabled(self):
        try:
            v = str(os.environ.get('ULTRA_LOW_RESOURCE', '') or '').strip().lower()
            if v in ('1', 'true', 'yes', 'y', 'on'):
                return True
            if v in ('0', 'false', 'no', 'n', 'off'):
                return False
        except Exception:
            pass
        try:
            if bool(getattr(sys, 'frozen', False)):
                return True
        except Exception:
            pass
        return False

    def _compress_image_to_ico_result(self, file_path, max_size=256):
        try:
            original_size = int(os.path.getsize(file_path) or 0)
        except Exception:
            original_size = 0
        try:
            img = Image.open(file_path)
        except Exception:
            return None
        try:
            if img.mode not in ('RGBA', 'RGB'):
                img = img.convert('RGBA')
        except Exception:
            try:
                img = img.convert('RGBA')
            except Exception:
                pass
        try:
            ms = int(max_size or 256)
        except Exception:
            ms = 256
        if ms < 16:
            ms = 16
        if ms > 512:
            ms = 512
        try:
            img.thumbnail((ms, ms), Image.LANCZOS)
        except Exception:
            try:
                img.thumbnail((ms, ms))
            except Exception:
                pass
        try:
            final_max = int(max(img.size) or 0)
        except Exception:
            final_max = 0
        if final_max <= 0:
            return None
        sizes = []
        for s in (16, 24, 32, 48, 64, 96, 128, 256):
            if s <= ms and s <= final_max:
                sizes.append((s, s))
        if not sizes:
            sizes = [(max(1, final_max), max(1, final_max))]
        try:
            buf = io.BytesIO()
            img.save(buf, format='ICO', sizes=sizes)
            data = buf.getvalue()
        except Exception:
            try:
                buf = io.BytesIO()
                img.save(buf, format='ICO')
                data = buf.getvalue()
            except Exception:
                return None
        try:
            compressed_size = int(len(data) or 0)
        except Exception:
            compressed_size = 0
        sp = 0.0
        if original_size > 0:
            try:
                sp = 100.0 * (1.0 - (float(compressed_size) / float(original_size)))
            except Exception:
                sp = 0.0
        return {
            'success': True,
            'format': 'ICO',
            'data': data,
            'original_size': original_size,
            'compressed_size': compressed_size,
            'savings_percent': sp,
        }

    def _start_recent_queue_poller(self):
        try:
            if bool(getattr(self, '_recent_queue_poller_started', False)):
                return
        except Exception:
            pass
        try:
            setattr(self, '_recent_queue_poller_started', True)
        except Exception:
            pass
        try:
            d = 250
            try:
                if self._ultra_low_resource_enabled():
                    d = 1000
            except Exception:
                d = 250
            self.root.after(d, self._recent_queue_poller_tick)
        except Exception:
            pass

    def _recent_queue_poller_tick(self):
        try:
            if getattr(self, 'root', None) is None:
                return
        except Exception:
            return

        lock = None
        try:
            lock = getattr(self, '_open_location_queue_lock', None)
        except Exception:
            lock = None
        q = None
        try:
            q = getattr(self, '_open_location_queue', None)
        except Exception:
            q = None
        if not q:
            try:
                d = 500
                try:
                    if self._ultra_low_resource_enabled():
                        d = 1500
                except Exception:
                    d = 500
                self.root.after(d, self._recent_queue_poller_tick)
            except Exception:
                pass
            return

        q_len = 0
        try:
            q_len = int(len(q) or 0)
        except Exception:
            q_len = 0
        max_items = 8
        try:
            if q_len > 40:
                max_items = 32
            elif q_len > 16:
                max_items = 16
        except Exception:
            max_items = 8

        processed = 0
        while processed < max_items:
            next_path = None
            if lock is not None:
                try:
                    with lock:
                        if q:
                            next_path = q.pop(0)
                except Exception:
                    next_path = None
            else:
                try:
                    if q:
                        next_path = q.pop(0)
                except Exception:
                    next_path = None

            if not next_path:
                break
            try:
                self._recent_files_add(next_path)
            except Exception:
                pass
            processed += 1

        try:
            d = 250
            try:
                if not q:
                    d = 500
                    if self._ultra_low_resource_enabled():
                        d = 1500
                else:
                    if self._ultra_low_resource_enabled():
                        d = 350
            except Exception:
                d = 250
            self.root.after(d, self._recent_queue_poller_tick)
        except Exception:
            pass

    def _app_config_path(self):
        fn = 'app_config.json'
        try:
            fn = str(getattr(self, 'config_file', 'app_config.json') or 'app_config.json')
        except Exception:
            fn = 'app_config.json'
        if not fn:
            fn = 'app_config.json'
        try:
            if os.path.isabs(fn):
                return fn
        except Exception:
            pass
        try:
            if hasattr(self, '_resolve_config_file_path'):
                resolved = self._resolve_config_file_path()
                try:
                    resolved = str(resolved or '').strip()
                except Exception:
                    resolved = ''
                if resolved:
                    try:
                        setattr(self, 'config_file', resolved)
                    except Exception:
                        pass
                    try:
                        if os.path.isabs(resolved):
                            return resolved
                    except Exception:
                        pass
        except Exception:
            pass
        base_dir = None
        try:
            if bool(getattr(sys, 'frozen', False)):
                base_dir = os.path.dirname(sys.executable)
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
        except Exception:
            base_dir = os.getcwd()
        try:
            cand = os.path.join(base_dir, 'data', fn)
            if cand and os.path.exists(cand):
                return cand
        except Exception:
            pass
        try:
            cand = os.path.join(base_dir, '_internal', 'data', fn)
            if cand and os.path.exists(cand):
                return cand
        except Exception:
            pass
        try:
            return os.path.join(base_dir, fn)
        except Exception:
            return fn

    def _app_config_read(self):
        cfg = {}
        fn = self._app_config_path()
        try:
            if os.path.exists(fn):
                with open(fn, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
        except Exception:
            cfg = {}
        if not isinstance(cfg, dict):
            cfg = {}
        return cfg

    def _app_config_write(self, cfg):
        try:
            if not isinstance(cfg, dict):
                return
        except Exception:
            return
        fn = self._app_config_path()
        try:
            try:
                os.makedirs(os.path.dirname(fn), exist_ok=True)
            except Exception:
                pass
            with open(fn, 'w', encoding='utf-8') as f:
                json.dump(cfg, f, ensure_ascii=False)
        except Exception:
            pass

    def _recent_files_load(self):
        cfg = {}
        try:
            cfg = self._app_config_read()
        except Exception:
            cfg = {}

        rec_cfg = []
        try:
            rec_cfg = (cfg or {}).get('recent_files')
        except Exception:
            rec_cfg = []
        if not isinstance(rec_cfg, list):
            rec_cfg = []

        try:
            ai = getattr(self, 'ai', None)
        except Exception:
            ai = None

        data = None
        try:
            data = getattr(ai, 'learning_data', None)
        except Exception:
            data = None

        rec = []
        try:
            if isinstance(data, dict):
                rec = data.get('recent_files')
        except Exception:
            rec = []

        if not isinstance(rec, list):
            rec = []
            try:
                if isinstance(data, dict):
                    data['recent_files'] = rec
            except Exception:
                pass

        merged = []
        seen = set()
        for it in (rec_cfg or []) + (rec or []):
            try:
                p = str((it or {}).get('path') or '').strip()
            except Exception:
                p = ''
            if not p:
                continue
            try:
                if not os.path.exists(p):
                    continue
            except Exception:
                continue
            try:
                k = os.path.abspath(p).lower()
            except Exception:
                k = p
            if k in seen:
                continue
            seen.add(k)
            if isinstance(it, dict):
                merged.append(it)
            else:
                merged.append({'path': p, 'ts': 0.0, 'meta': {}})

        try:
            max_items = int(str(os.environ.get('ULTRA_RECENT_MAX', '250') or '250').strip())
        except Exception:
            max_items = 250
        try:
            max_items = max(20, min(2000, int(max_items)))
        except Exception:
            max_items = 250
        try:
            del merged[max_items:]
        except Exception:
            pass

        try:
            self._recent_files = merged
        except Exception:
            pass

        try:
            if isinstance(data, dict):
                data['recent_files'] = merged
        except Exception:
            pass

        try:
            if hasattr(self, '_recent_files_refresh'):
                self.root.after(0, self._recent_files_refresh)
        except Exception:
            pass

    def _recent_files_save_now(self):
        try:
            cfg = self._app_config_read()
        except Exception:
            cfg = {}
        try:
            cfg['recent_files'] = list(getattr(self, '_recent_files', None) or [])
        except Exception:
            try:
                cfg['recent_files'] = []
            except Exception:
                pass
        try:
            self._app_config_write(cfg)
        except Exception:
            pass
        try:
            ai = getattr(self, 'ai', None)
        except Exception:
            ai = None
        try:
            if ai is not None and hasattr(ai, 'save_all_data'):
                ai.save_all_data()
        except Exception:
            pass

    def _recent_files_schedule_save(self):
        try:
            after_id = getattr(self, '_recent_files_save_after_id', None)
        except Exception:
            after_id = None

        if after_id is not None:
            try:
                self.root.after_cancel(after_id)
            except Exception:
                pass

        try:
            after_id = self.root.after(700, self._recent_files_save_now)
            setattr(self, '_recent_files_save_after_id', after_id)
        except Exception:
            pass

    def _recent_files_clear(self):
        try:
            setattr(self, '_recent_files', [])
        except Exception:
            pass
        try:
            ai = getattr(self, 'ai', None)
        except Exception:
            ai = None
        try:
            data = getattr(ai, 'learning_data', None)
        except Exception:
            data = None
        try:
            if isinstance(data, dict):
                data['recent_files'] = []
        except Exception:
            pass
        try:
            if hasattr(self, '_recent_files_refresh'):
                self.root.after(0, self._recent_files_refresh)
        except Exception:
            pass
        try:
            self._recent_files_schedule_save()
        except Exception:
            pass

    def _queue_persistence_load(self):
        try:
            if bool(getattr(self, '_queue_persist_loading', False)):
                return
        except Exception:
            pass
        try:
            setattr(self, '_queue_persist_loading', True)
        except Exception:
            pass
        try:
            try:
                cfg = self._app_config_read()
            except Exception:
                cfg = {}

            q = []
            try:
                q = (cfg or {}).get('compress_queue')
            except Exception:
                q = []
            if not isinstance(q, list):
                q = []

            new_list = []
            seen = set()
            for p in (q or []):
                try:
                    p = str(p or '').strip()
                except Exception:
                    p = ''
                if not p:
                    continue
                try:
                    p = os.path.abspath(p)
                except Exception:
                    pass
                try:
                    if not os.path.exists(p):
                        continue
                except Exception:
                    continue
                try:
                    k = os.path.abspath(p).lower()
                except Exception:
                    k = p
                if k in seen:
                    continue
                seen.add(k)
                new_list.append(p)

            try:
                max_items = int(str(os.environ.get('ULTRA_QUEUE_MAX', '500') or '500').strip())
            except Exception:
                max_items = 500
            try:
                max_items = max(10, min(5000, int(max_items)))
            except Exception:
                max_items = 500
            try:
                del new_list[max_items:]
            except Exception:
                pass

            try:
                self.files_to_compress[:] = list(new_list)
            except Exception:
                try:
                    self.files_to_compress = list(new_list)
                except Exception:
                    pass

            tree = getattr(self, 'files_tree', None)
            if tree is not None:
                try:
                    for item in tree.get_children():
                        tree.delete(item)
                except Exception:
                    pass

                for p in (new_list or []):
                    size = "N/A"
                    try:
                        if os.path.isdir(p):
                            size_bytes = int(self._dir_size_bytes(p) or 0)
                            size = self._format_size(size_bytes)
                        else:
                            size = self._format_size(os.path.getsize(p))
                    except Exception:
                        size = "N/A"

                    item_id = str(len(tree.get_children()) + 1)
                    try:
                        tree.insert(
                            '',
                            'end',
                            iid=item_id,
                            text=item_id,
                            values=(os.path.basename(p), size, (self._t("Pendiente") if hasattr(self, '_t') else "Pendiente")),
                        )
                    except Exception:
                        pass

            try:
                self.compress_btn.config(state="normal" if self.files_to_compress else "disabled")
            except Exception:
                pass
        finally:
            try:
                setattr(self, '_queue_persist_loading', False)
            except Exception:
                pass

    def _queue_persistence_save_now(self):
        try:
            cfg = self._app_config_read()
        except Exception:
            cfg = {}
        try:
            cfg['compress_queue'] = list(getattr(self, 'files_to_compress', None) or [])
        except Exception:
            try:
                cfg['compress_queue'] = []
            except Exception:
                pass
        try:
            self._app_config_write(cfg)
        except Exception:
            pass

    def _queue_persistence_schedule_save(self):
        try:
            if bool(getattr(self, '_queue_persist_loading', False)):
                return
        except Exception:
            pass

        try:
            after_id = getattr(self, '_queue_save_after_id', None)
        except Exception:
            after_id = None

        if after_id is not None:
            try:
                self.root.after_cancel(after_id)
            except Exception:
                pass

        try:
            after_id = self.root.after(700, self._queue_persistence_save_now)
            setattr(self, '_queue_save_after_id', after_id)
        except Exception:
            pass

    def _force_replace_with_output(self, result_dict, original_path):
        try:
            if not isinstance(result_dict, dict):
                return result_dict
        except Exception:
            return result_dict

        try:
            original_path = str(original_path or '').strip()
        except Exception:
            original_path = ''

        try:
            op = str(result_dict.get('output_path') or '').strip()
        except Exception:
            op = ''

        if not original_path or not op:
            try:
                if original_path and (not result_dict.get('original_path')):
                    result_dict['original_path'] = original_path
            except Exception:
                pass
            return result_dict

        try:
            if not os.path.isfile(op):
                return result_dict
        except Exception:
            return result_dict

        try:
            if not result_dict.get('original_path'):
                result_dict['original_path'] = original_path
        except Exception:
            pass

        try:
            new_out = self._replace_original_with_output(original_path, op)
            if new_out:
                result_dict['output_path'] = new_out
        except Exception:
            pass

        return result_dict

    def _progress_pulse_start(self, base_value, cap_value):
        try:
            base_value = float(base_value)
        except Exception:
            base_value = 0.0
        try:
            cap_value = float(cap_value)
        except Exception:
            cap_value = base_value

        try:
            token = int(getattr(self, '_progress_pulse_token', 0) or 0) + 1
        except Exception:
            token = 1
        try:
            setattr(self, '_progress_pulse_token', token)
        except Exception:
            pass

        try:
            setattr(self, '_progress_pulse_base', base_value)
            setattr(self, '_progress_pulse_cap', cap_value)
            setattr(self, '_progress_pulse_value', base_value)
        except Exception:
            pass

        def _tick(tk=token):
            try:
                if int(getattr(self, '_progress_pulse_token', 0) or 0) != int(tk):
                    return

                try:
                    b = float(getattr(self, '_progress_pulse_base', base_value) or base_value)
                except Exception:
                    b = base_value
                try:
                    c = float(getattr(self, '_progress_pulse_cap', cap_value) or cap_value)
                except Exception:
                    c = cap_value

                try:
                    v = float(getattr(self, '_progress_pulse_value', b) or b)
                except Exception:
                    v = b

                if c <= b + 0.5:
                    v = b
                else:
                    v = v + 0.9
                    if v > c:
                        v = b

                try:
                    setattr(self, '_progress_pulse_value', v)
                except Exception:
                    pass

                try:
                    self.progress.config(value=v)
                except Exception:
                    pass

                try:
                    self.root.after(80, _tick)
                except Exception:
                    pass
            except Exception:
                return

        try:
            self.root.after(0, _tick)
        except Exception:
            pass

    def _progress_pulse_stop(self):
        try:
            token = int(getattr(self, '_progress_pulse_token', 0) or 0) + 1
        except Exception:
            token = 1
        try:
            setattr(self, '_progress_pulse_token', token)
        except Exception:
            pass

    def _replace_original_with_output(self, original_path, output_path):
        try:
            original_path = str(original_path or '').strip()
        except Exception:
            original_path = ''
        try:
            output_path = str(output_path or '').strip()
        except Exception:
            output_path = ''

        if (not original_path) or (not output_path):
            return output_path

        try:
            if os.path.abspath(original_path).lower() == os.path.abspath(output_path).lower():
                return output_path
        except Exception:
            if original_path == output_path:
                return output_path

        try:
            if not os.path.isfile(output_path):
                return output_path
        except Exception:
            return output_path

        try:
            if int(os.path.getsize(output_path) or 0) <= 0:
                return output_path
        except Exception:
            pass

        orig_dir = ''
        try:
            orig_dir = os.path.dirname(os.path.normpath(original_path))
        except Exception:
            orig_dir = ''
        if not orig_dir:
            return output_path

        try:
            out_ext = os.path.splitext(output_path)[1]
        except Exception:
            out_ext = ''
        try:
            orig_root, orig_ext = os.path.splitext(original_path)
        except Exception:
            orig_root, orig_ext = original_path, ''

        if (out_ext or '').lower() == (orig_ext or '').lower():
            desired = original_path
        else:
            desired = (orig_root or original_path) + (out_ext or '')

        # Mover primero el output al destino y recién ahí eliminar/reemplazar el original.
        try:
            try:
                if os.path.isfile(desired) and os.path.abspath(desired).lower() != os.path.abspath(output_path).lower():
                    os.remove(desired)
            except Exception:
                pass

            try:
                os.replace(output_path, desired)
            except Exception:
                try:
                    shutil.move(output_path, desired)
                except Exception:
                    return output_path

            try:
                if os.path.isfile(original_path) and os.path.abspath(original_path).lower() != os.path.abspath(desired).lower():
                    os.remove(original_path)
            except Exception:
                pass

            return desired
        except Exception:
            return output_path

    def _ntfs_uncompact_path(self, target_path):
        try:
            target_path = str(target_path or '').strip()
        except Exception:
            target_path = ''
        if not target_path:
            return False, ''
        try:
            if os.path.isdir(target_path):
                cmd = ['compact.exe', '/u', f'/s:{target_path}', '/i', '/f']
            else:
                cmd = ['compact.exe', '/u', '/i', '/f', target_path]
            r = subprocess.run(cmd, check=True, capture_output=True, text=True, errors='ignore', stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            out = (r.stdout or '').strip()
            tail = (out[-350:] if len(out) > 350 else out)
            return True, tail
        except Exception:
            return False, ''

    def _find_upx_exe(self):
        try:
            base_dir = None
            try:
                if bool(getattr(sys, 'frozen', False)):
                    base_dir = getattr(sys, '_MEIPASS', None) or os.path.dirname(sys.executable)
                else:
                    base_dir = os.path.dirname(os.path.abspath(__file__))
            except Exception:
                base_dir = os.getcwd()

            candidates = []
            try:
                candidates.append(os.path.join(base_dir, 'upx.exe'))
                candidates.append(os.path.join(base_dir, 'bin', 'upx', 'upx.exe'))
                candidates.append(os.path.join(base_dir, 'bin', 'upx.exe'))
            except Exception:
                pass

            for c in candidates:
                try:
                    if c and os.path.isfile(c):
                        return c
                except Exception:
                    pass

            try:
                p = shutil.which('upx') or shutil.which('upx.exe')
                if p and os.path.isfile(p):
                    return p
            except Exception:
                pass
        except Exception:
            pass
        return None

    def _optimize_executable(self, file_path, prefer_ntfs_only=False):
        try:
            file_path = str(file_path or '').strip()
        except Exception:
            file_path = ''
        if not file_path or (not os.path.isfile(file_path)):
            return False, 'Ruta inválida', 0

        ext = ''
        try:
            ext = os.path.splitext(file_path)[1].lower()
        except Exception:
            ext = ''
        if ext not in ('.exe', '.dll'):
            return False, 'No es .exe/.dll', 0

        def _size_on_disk(p):
            try:
                if hasattr(self, '_file_size_on_disk_bytes'):
                    return int(self._file_size_on_disk_bytes(p) or 0)
            except Exception:
                pass
            try:
                return int(os.path.getsize(p) or 0)
            except Exception:
                return 0

        before = _size_on_disk(file_path)

        # 1) Intentar UPX (si está disponible)
        upx = None
        try:
            if not bool(prefer_ntfs_only):
                upx = self._find_upx_exe()
        except Exception:
            upx = None
        if upx:
            bak = None
            try:
                d = os.path.dirname(os.path.normpath(file_path))
                bdir = os.path.join(d, '.ultra_tmp_upx')
                os.makedirs(bdir, exist_ok=True)
                bak = os.path.join(bdir, os.path.basename(file_path) + '.bak')
                try:
                    if os.path.exists(bak):
                        os.unlink(bak)
                except Exception:
                    pass
                shutil.copy2(file_path, bak)
            except Exception:
                bak = None

            ok = False
            msg = ''
            try:
                cmd = [upx, '--best', '--lzma', '-q', file_path]
                r = subprocess.run(cmd, capture_output=True, text=True, errors='ignore', timeout=180, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                ok = (r.returncode == 0)
                msg = ((r.stdout or r.stderr or '')[:200] or '').strip()
            except Exception as e:
                ok = False
                msg = str(e)[:200]

            after = _size_on_disk(file_path)
            saved = 0
            try:
                saved = max(0, int(before) - int(after))
            except Exception:
                saved = 0

            if ok and saved > 0:
                try:
                    if bak and os.path.exists(bak):
                        os.unlink(bak)
                except Exception:
                    pass
                try:
                    if bak:
                        shutil.rmtree(os.path.dirname(bak), ignore_errors=True)
                except Exception:
                    pass
                return True, 'UPX', saved

            # Revertir si no ganó o falló
            try:
                if bak and os.path.exists(bak):
                    shutil.copy2(bak, file_path)
            except Exception:
                pass
            try:
                if bak and os.path.exists(bak):
                    os.unlink(bak)
            except Exception:
                pass
            try:
                if bak:
                    shutil.rmtree(os.path.dirname(bak), ignore_errors=True)
            except Exception:
                pass

        # 2) Fallback seguro: NTFS LZX (reduce tamaño en disco instalado)
        ok2, _tail = self._ntfs_compact_lzx_path(file_path)
        after2 = _size_on_disk(file_path)
        saved2 = 0
        try:
            saved2 = max(0, int(before) - int(after2))
        except Exception:
            saved2 = 0
        if ok2 and saved2 > 0:
            return True, 'NTFS-LZX', saved2
        if ok2:
            return True, 'NTFS-LZX', 0
        return False, 'No se pudo optimizar', 0

    def _ask_video_compression_mode(self):
        try:
            root = self.root
        except Exception:
            root = None
        if root is None:
            return 'max'

        result = {'mode': None}
        dlg = None
        try:
            dlg = tk.Toplevel(root)
            dlg.title('Compresión de video')
            try:
                dlg.transient(root)
            except Exception:
                pass
            try:
                dlg.grab_set()
            except Exception:
                pass

            frm = ttk.Frame(dlg, padding=16)
            frm.pack(fill=tk.BOTH, expand=True)

            ttk.Label(
                frm,
                text=(
                    'Elegí el modo de compresión para VIDEO:\n\n'
                    'Compresión mínima: salida compatible (MP4 + H.264 + AAC)\n'
                    'Compresión máxima: como siempre (más reducción, puede cambiar codec)'
                ),
                justify=tk.LEFT
            ).pack(anchor='w', pady=(0, 12))

            btns = ttk.Frame(frm)
            btns.pack(fill=tk.X)

            def _choose(m):
                result['mode'] = m
                try:
                    dlg.destroy()
                except Exception:
                    pass

            ttk.Button(btns, text='Compresión mínima', command=lambda: _choose('min'), style='CompressorText.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True)
            ttk.Button(btns, text='Compresión máxima', command=lambda: _choose('max'), style='CompressorText.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

            try:
                dlg.protocol('WM_DELETE_WINDOW', lambda: _choose('max'))
            except Exception:
                pass
            try:
                dlg.bind('<Escape>', lambda _e: _choose('max'))
            except Exception:
                pass

            try:
                dlg.update_idletasks()
                w = dlg.winfo_width()
                h = dlg.winfo_height()
                sw = dlg.winfo_screenwidth()
                sh = dlg.winfo_screenheight()
                x = int((sw - w) / 2)
                y = int((sh - h) / 2)
                dlg.geometry(f'+{x}+{y}')
            except Exception:
                pass

            root.wait_window(dlg)
        except Exception:
            try:
                if dlg is not None:
                    dlg.destroy()
            except Exception:
                pass
            return 'max'

        return result.get('mode') or 'max'

    def _ntfs_compact_lzx_path(self, target_path):
        try:
            target_path = str(target_path or '').strip()
        except Exception:
            target_path = ''
        if not target_path:
            return False, ''

        try:
            if os.path.isdir(target_path):
                cmd = ['compact.exe', '/c', f'/s:{target_path}', '/i', '/f', '/exe:lzx']
            else:
                cmd = ['compact.exe', '/c', '/i', '/f', '/exe:lzx', target_path]
            r = subprocess.run(cmd, check=True, capture_output=True, text=True, errors='ignore', stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            out = (r.stdout or '').strip()
            tail = (out[-350:] if len(out) > 350 else out)
            return True, tail
        except Exception:
            return False, ''

    def _compress_audio_standalone(self, src_path, out_dir, out_pref_override=None):
        try:
            src_path = str(src_path or '').strip()
        except Exception:
            src_path = ''
        if not src_path or not os.path.isfile(src_path):
            return None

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
        if not ffmpeg:
            return None

        try:
            bitrate = str(os.environ.get('ULTRA_AUDIO_BITRATE', '96k') or '96k').strip()
        except Exception:
            bitrate = '96k'

        max_mode = True
        try:
            v = str(os.environ.get('ULTRA_AUDIO_MAX', '1') or '1').strip().lower()
            if v in ('0', 'false', 'no', 'off'):
                max_mode = False
        except Exception:
            max_mode = True

        bitrate_list = []
        try:
            raw = str(os.environ.get('ULTRA_AUDIO_BITRATE_LIST', '') or '').strip()
            if raw:
                for part in raw.replace(';', ',').split(','):
                    part = (part or '').strip()
                    if part:
                        bitrate_list.append(part)
        except Exception:
            bitrate_list = []
        if not bitrate_list and bool(max_mode):
            bitrate_list = ['64k', '48k', '32k']
        if bitrate and bitrate not in bitrate_list:
            bitrate_list.insert(0, bitrate)
        try:
            seen = set()
            bitrate_list = [b for b in bitrate_list if not (b in seen or seen.add(b))]
        except Exception:
            pass

        def _probe_duration_seconds(fp):
            if not ffprobe:
                return None
            try:
                cmd = [ffprobe, '-v', 'error', '-show_entries', 'format=duration',
                       '-of', 'default=noprint_wrappers=1:nokey=1', fp]
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=12, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                if r.returncode != 0:
                    return None
                s = (r.stdout or '').strip()
                if not s:
                    return None
                return float(s)
            except Exception:
                return None

        def _probe_audio_info(fp):
            if not ffprobe:
                return {}
            try:
                cmd = [
                    ffprobe,
                    '-v', 'error',
                    '-select_streams', 'a:0',
                    '-show_entries', 'stream=codec_name,channels,sample_rate,bit_rate:format=bit_rate',
                    '-of', 'json',
                    fp
                ]
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=12, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                if r.returncode != 0:
                    return {}
                import json
                data = json.loads(r.stdout or '{}')
                stream = (data.get('streams') or [{}])[0] if isinstance(data.get('streams'), list) else {}
                fmt = data.get('format') or {}
                info = {}
                try:
                    info['codec'] = str(stream.get('codec_name') or '').strip().lower()
                except Exception:
                    info['codec'] = ''
                try:
                    info['channels'] = int(stream.get('channels') or 0)
                except Exception:
                    info['channels'] = 0
                try:
                    info['sample_rate'] = int(stream.get('sample_rate') or 0)
                except Exception:
                    info['sample_rate'] = 0
                br = None
                try:
                    br = int(stream.get('bit_rate') or 0) or None
                except Exception:
                    br = None
                if br is None:
                    try:
                        br = int(fmt.get('bit_rate') or 0) or None
                    except Exception:
                        br = None
                info['bit_rate'] = br
                return info
            except Exception:
                return {}
        sr = 0
        ch = 0
        try:
            sr = int(os.environ.get('ULTRA_AUDIO_SR', '0') or 0)
        except Exception:
            sr = 0
        try:
            ch = int(os.environ.get('ULTRA_AUDIO_CHANNELS', '0') or 0)
        except Exception:
            ch = 0

        if bool(max_mode):
            try:
                if int(sr or 0) <= 0:
                    sr = 24000
            except Exception:
                pass
            try:
                if int(ch or 0) <= 0:
                    ch = 1
            except Exception:
                pass

        out_pref = None
        try:
            if out_pref_override is not None:
                out_pref = str(out_pref_override or '').strip().lower()
        except Exception:
            out_pref = None
        if not out_pref:
            try:
                out_pref = str(os.environ.get('ULTRA_AUDIO_OUT_FORMAT', 'opus') or 'opus').strip().lower()
            except Exception:
                out_pref = 'opus'

        base = os.path.splitext(os.path.basename(src_path))[0]
        base = base or 'audio'

        try:
            orig_size = int(os.path.getsize(src_path) or 0)
        except Exception:
            orig_size = 0
        if orig_size <= 0:
            return None

        allow_bigger = str(os.environ.get('ULTRA_AUDIO_ALLOW_BIGGER', '0') or '0').strip().lower() in ('1', 'true', 'yes', 'on')

        src_dur = None
        try:
            src_dur = _probe_duration_seconds(src_path)
        except Exception:
            src_dur = None

        audio_info = {}
        try:
            audio_info = _probe_audio_info(src_path)
        except Exception:
            audio_info = {}

        try:
            if int(sr or 0) <= 0:
                v = int(audio_info.get('sample_rate') or 0)
                if v > 0:
                    sr = v
        except Exception:
            pass
        try:
            if int(ch or 0) <= 0:
                v = int(audio_info.get('channels') or 0)
                if v > 0:
                    ch = v
        except Exception:
            pass

        formats = []
        opus_app = 'audio'
        try:
            if int(ch or 0) == 1:
                if int(sr or 0) <= 24000:
                    opus_app = 'voip'
        except Exception:
            opus_app = 'audio'
        if out_pref in ('opus', 'oggopus'):
            formats.append(('.opus', 'libopus', ['-vbr', 'on', '-compression_level', '10', '-application', opus_app, '-frame_duration', '60']))
        if out_pref in ('ogg', 'vorbis'):
            formats.append(('.ogg', 'libvorbis', []))
        if out_pref in ('mp3', 'lame'):
            formats.append(('.mp3', 'libmp3lame', []))
        if out_pref in ('aac', 'm4a'):
            formats.append(('.m4a', 'aac', []))
        if not formats:
            formats = [
                ('.opus', 'libopus', ['-vbr', 'on', '-compression_level', '10', '-application', opus_app, '-frame_duration', '60']),
                ('.ogg', 'libvorbis', []),
                ('.mp3', 'libmp3lame', []),
                ('.m4a', 'aac', [])
            ]

        if bool(max_mode) and (not str(os.environ.get('ULTRA_AUDIO_BITRATE_LIST', '') or '').strip()):
            try:
                ob = audio_info.get('bit_rate')
                if ob:
                    ob = int(ob)
                else:
                    ob = None
            except Exception:
                ob = None
            if ob is not None:
                try:
                    ob_k = max(1, int(round(float(ob) / 1000.0)))
                except Exception:
                    ob_k = None
                if ob_k is not None:
                    if ob_k <= 80:
                        bitrate_list = ['48k', '32k']
                    elif ob_k <= 128:
                        bitrate_list = ['64k', '48k', '32k']
                    else:
                        bitrate_list = ['96k', '64k', '48k', '32k']
                    try:
                        if int(ch or 0) == 1:
                            bitrate_list = bitrate_list + ['24k', '16k']
                    except Exception:
                        pass
                    try:
                        if bitrate and bitrate not in bitrate_list:
                            bitrate_list.insert(0, bitrate)
                    except Exception:
                        pass
                    try:
                        seen = set()
                        bitrate_list = [b for b in bitrate_list if not (b in seen or seen.add(b))]
                    except Exception:
                        pass

        max_tries = 8
        try:
            max_tries = int(os.environ.get('ULTRA_AUDIO_MAX_TRIES', '8') or 8)
        except Exception:
            max_tries = 8
        if max_tries < 1:
            max_tries = 1
        if max_tries > 32:
            max_tries = 32

        best_smaller = None
        best_any = None
        temps = []
        tries = 0
        for out_ext, codec, extra_args in formats:
            for br in (bitrate_list or [bitrate]):
                tries += 1
                if tries > max_tries:
                    break

                out_path = self._unique_output_path(out_dir, f"{base}_ultra{out_ext}")
                try:
                    root, ext = os.path.splitext(out_path)
                    tmp_out = root + f".ultra_tmp_{tries}" + ext
                except Exception:
                    tmp_out = out_path + f".ultra_tmp_{tries}" + out_ext

                try:
                    if os.path.exists(tmp_out):
                        os.unlink(tmp_out)
                except Exception:
                    pass

                cmd = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-i', src_path,
                       '-map_metadata', '0', '-vn', '-map', '0:a:0?', '-c:a', codec, '-b:a', str(br)]
                if int(sr or 0) > 0:
                    cmd += ['-ar', str(int(sr))]
                if int(ch or 0) > 0:
                    cmd += ['-ac', str(int(ch))]
                try:
                    cmd += list(extra_args or [])
                except Exception:
                    pass
                if out_ext == '.m4a':
                    cmd += ['-movflags', '+faststart']
                cmd += [tmp_out]

                ok = False
                try:
                    r = subprocess.run(cmd, capture_output=True, text=True, errors='ignore', timeout=3600, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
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

                out_dur = None
                try:
                    out_dur = _probe_duration_seconds(tmp_out)
                except Exception:
                    out_dur = None
                if src_dur is not None and out_dur is not None:
                    try:
                        if abs(float(src_dur) - float(out_dur)) > 2.0:
                            os.unlink(tmp_out)
                            continue
                    except Exception:
                        pass

                try:
                    new_size = int(os.path.getsize(tmp_out) or 0)
                except Exception:
                    new_size = 0
                if new_size <= 0:
                    try:
                        os.unlink(tmp_out)
                    except Exception:
                        pass
                    continue
                temps.append(tmp_out)
                if (best_any is None) or (int(new_size) < int(best_any.get('compressed_size', 1 << 60))):
                    best_any = {
                        'tmp_out': tmp_out,
                        'out_path': out_path,
                        'out_ext': out_ext,
                        'compressed_size': int(new_size)
                    }
                if int(new_size) < int(orig_size):
                    if (best_smaller is None) or (int(new_size) < int(best_smaller.get('compressed_size', 1 << 60))):
                        best_smaller = {
                            'tmp_out': tmp_out,
                            'out_path': out_path,
                            'out_ext': out_ext,
                            'compressed_size': int(new_size)
                        }

            if tries > max_tries:
                break

        best = best_smaller if best_smaller is not None else (best_any if allow_bigger else None)
        if not best:
            try:
                for t in temps:
                    try:
                        if os.path.exists(t):
                            os.unlink(t)
                    except Exception:
                        pass
            except Exception:
                pass
            return None

        try:
            for t in temps:
                if t != best.get('tmp_out'):
                    try:
                        if os.path.exists(t):
                            os.unlink(t)
                    except Exception:
                        pass
        except Exception:
            pass

        try:
            if os.path.exists(best.get('out_path')):
                os.unlink(best.get('out_path'))
        except Exception:
            pass

        try:
            os.replace(best.get('tmp_out'), best.get('out_path'))
        except Exception:
            try:
                shutil.move(best.get('tmp_out'), best.get('out_path'))
            except Exception:
                try:
                    if os.path.exists(best.get('tmp_out')):
                        os.unlink(best.get('tmp_out'))
                except Exception:
                    pass
                return None

        try:
            compressed_size = int(os.path.getsize(best.get('out_path')) or 0)
        except Exception:
            compressed_size = int(best.get('compressed_size') or 0)
        bytes_saved = max(0, orig_size - compressed_size)
        savings_percent = (bytes_saved / orig_size * 100) if orig_size > 0 else 0.0
        compression_ratio = (compressed_size / orig_size) * 100 if orig_size > 0 else 0.0

        fmt = str(best.get('out_ext') or '').replace('.', '').upper()
        return {
            'success': True,
            'original_path': src_path,
            'output_path': best.get('out_path'),
            'original_size': orig_size,
            'compressed_size': compressed_size,
            'bytes_saved': bytes_saved,
            'savings_percent': savings_percent,
            'compression_ratio': compression_ratio,
            'format': fmt,
            'method': 'AUDIO'
        }

    def _unique_output_path(self, out_dir, filename):
        try:
            out_dir = str(out_dir or '').strip()
        except Exception:
            out_dir = ''
        if not out_dir:
            out_dir = os.getcwd()

        try:
            os.makedirs(out_dir, exist_ok=True)
        except Exception:
            pass

        try:
            cand = os.path.join(out_dir, filename)
            if not os.path.exists(cand):
                return cand
        except Exception:
            cand = None

        base, ext = os.path.splitext(filename)
        i = 1
        while True:
            try:
                cand = os.path.join(out_dir, f"{base} ({i}){ext}")
                if not os.path.exists(cand):
                    return cand
            except Exception:
                pass
            i += 1

    def _archive_folder(self, folder_path, output_dir, archive_base_name=None):
        """Empaqueta una carpeta en .7z (si hay 7z) o .zip (fallback)."""
        if not folder_path or not os.path.isdir(folder_path):
            return None
        if not output_dir:
            return None
        try:
            os.makedirs(output_dir, exist_ok=True)
        except:
            return None

        base_name = archive_base_name or os.path.basename(os.path.normpath(folder_path))
        base_name = base_name.strip() or 'carpeta'

        seven_zip = self._find_7z_exe()
        if seven_zip:
            out_path = os.path.join(output_dir, f"{base_name}.7z")
            try:
                # Evitar conflictos
                if os.path.exists(out_path):
                    i = 1
                    while True:
                        cand = os.path.join(output_dir, f"{base_name} ({i}).7z")
                        if not os.path.exists(cand):
                            out_path = cand
                            break
                        i += 1
            except:
                pass

            try:
                parent_dir = os.path.dirname(os.path.normpath(folder_path))
                folder_name = os.path.basename(os.path.normpath(folder_path))
                cmd = [
                    seven_zip,
                    'a',
                    '-t7z',
                    out_path,
                    folder_name,
                    '-mx=9',
                    '-m0=lzma2',
                    '-mmt=on',
                    '-bb0',
                    '-ms=on'
                ]
                subprocess.run(cmd, cwd=parent_dir, check=True, capture_output=True, stdin=subprocess.DEVNULL)
                return out_path
            except Exception as e:
                try:
                    print(f"7z falló, usando zip: {e}")
                except:
                    pass

        # Fallback zip
        out_path = os.path.join(output_dir, f"{base_name}.zip")
        try:
            if os.path.exists(out_path):
                i = 1
                while True:
                    cand = os.path.join(output_dir, f"{base_name} ({i}).zip")
                    if not os.path.exists(cand):
                        out_path = cand
                        break
                    i += 1
        except:
            pass

        try:
            if hasattr(self, 'ai') and self.ai is not None:
                if hasattr(self.ai, '_ultra_zip_folder_to_zip_rust'):
                    ok = bool(self.ai._ultra_zip_folder_to_zip_rust(folder_path, out_path))
                    if ok and os.path.isfile(out_path):
                        return out_path
        except Exception:
            pass

        try:
            with zipfile.ZipFile(out_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
                base_folder = os.path.basename(os.path.normpath(folder_path))
                for root, _, files in os.walk(folder_path):
                    for fn in files:
                        fp = os.path.join(root, fn)
                        rel = os.path.relpath(fp, folder_path)
                        arcname = os.path.join(base_folder, rel)
                        try:
                            zf.write(fp, arcname)
                        except:
                            pass
            return out_path
        except:
            return None

    def add_files(self):
        files = filedialog.askopenfilenames(
            title="Seleccionar archivos",
            filetypes=[
                ("Todos los archivos soportados", "*.jpg *.jpeg *.jpe *.jfif *.png *.bmp *.gif *.tif *.tiff *.webp *.avif *.heic *.heif *.svg *.tga *.ico *.jp2 *.j2k *.jxl *.mp4 *.m4v *.mkv *.avi *.mov *.wmv *.flv *.webm *.mpg *.mpeg *.ts *.m2ts *.mts *.3gp *.3g2 *.ogv *.vob *.m2v *.mxf *.asf *.f4v *.rm *.rmvb *.mp3 *.ogg *.opus *.wav *.flac *.m4a *.aac *.wma *.aiff *.aif *.aifc *.alac *.caf *.mka *.mp2 *.m4b *.amr *.ac3 *.dts *.mid *.midi *.txt *.md *.rtf *.doc *.docx *.odt *.ppt *.pptx *.odp *.xls *.xlsx *.ods *.pdf *.epub *.json *.xml *.csv *.log *.html *.htm *.ini *.cfg *.yaml *.yml *.toml *.js *.css *.py *.ts *.tsx *.jsx *.java *.c *.cpp *.h *.hpp *.go *.rs *.sql *.ps1 *.bat *.sh *.zip *.rar *.7z *.tar *.gz *.tgz *.bz2 *.xz *.zst *.ultra *.exe *.dll *.msi *.apk *.package"),
                ("Imágenes", "*.jpg *.jpeg *.jpe *.jfif *.png *.bmp *.gif *.tif *.tiff *.webp *.avif *.heic *.heif *.svg *.tga *.ico *.jp2 *.j2k *.jxl"),
                ("Videos", "*.mp4 *.m4v *.mkv *.avi *.mov *.wmv *.flv *.webm *.mpg *.mpeg *.ts *.m2ts *.mts *.3gp *.3g2 *.ogv *.vob *.m2v *.mxf *.asf *.f4v *.rm *.rmvb"),
                ("Audios", "*.mp3 *.ogg *.opus *.wav *.flac *.m4a *.aac *.wma *.aiff *.aif *.aifc *.alac *.caf *.mka *.mp2 *.m4b *.amr *.ac3 *.dts *.mid *.midi"),
                ("Documentos", "*.txt *.md *.rtf *.doc *.docx *.odt *.ppt *.pptx *.odp *.xls *.xlsx *.ods *.pdf *.epub *.json *.xml *.csv *.log *.html *.htm *.ini *.cfg *.yaml *.yml *.toml *.js *.css *.py *.ts *.tsx *.jsx *.java *.c *.cpp *.h *.hpp *.go *.rs *.sql *.ps1 *.bat *.sh *.ultra"),
                ("Archivos comprimidos", "*.zip *.rar *.7z *.tar *.gz *.tgz *.bz2 *.xz *.zst"),
                ("Ejecutables/Juegos", "*.exe *.dll *.msi *.apk *.package"),
                ("Todos los archivos", "*.*")
            ]
        )

        if not files:
            return

        for file in files:
            if file in self.files_to_compress:
                continue

            try:
                self.files_to_compress.append(file)
                size = self._format_size(os.path.getsize(file))
            except Exception:
                size = "N/A"

            # Detectar tipo de archivo
            file_ext = Path(file).suffix.lower()
            video_extensions = {'.mp4', '.m4v', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mpg', '.mpeg', '.ts', '.m2ts', '.mts', '.3gp', '.3g2', '.ogv', '.vob', '.m2v', '.mxf', '.asf', '.f4v', '.rm', '.rmvb'}
            audio_extensions = {'.mp3', '.ogg', '.opus', '.wav', '.flac', '.m4a', '.aac', '.wma', '.aiff', '.aif', '.aifc', '.alac', '.caf', '.mka', '.mp2', '.m4b', '.amr', '.ac3', '.dts', '.mid', '.midi'}
            is_video = file_ext in video_extensions
            is_audio = file_ext in audio_extensions

            if file_ext in ('.exe', '.dll'):
                complexity_str = "Ejecutable (UPX)"
            elif is_video:
                # Para videos, mostrar información básica
                complexity_str = "Video"
                if self.ai.video_compressor and self.ai.video_compressor.ffmpeg_available:
                    features = self.ai.video_compressor.analyze_video(file)
                    if features:
                        duration = features.get('duration', 0)
                        resolution = f"{features.get('width', 0)}x{features.get('height', 0)}"
                        complexity_str = f"{resolution} ({duration:.1f}s)"
                    else:
                        complexity_str = "Video (no analizable)"
                else:
                    complexity_str = "Video (FFmpeg no disponible)"
            elif is_audio:
                complexity_str = "Audio"
            else:
                # Para imágenes, analizar complejidad
                try:
                    with Image.open(file) as img:
                        complexity = self.ai._calculate_visual_complexity(img)
                        complexity_str = f"{complexity:.0f}%"
                except Exception:
                    complexity_str = "N/A"

            item_id = str(len(self.files_tree.get_children()) + 1)
            self.files_tree.insert('', 'end', iid=item_id,
                                 text=item_id,
                                 values=(os.path.basename(file), size, (self._t("Pendiente") if hasattr(self, '_t') else "Pendiente")))

        self.compress_btn.config(state="normal" if self.files_to_compress else "disabled")
        try:
            self._queue_persistence_schedule_save()
        except Exception:
            pass

    def add_images(self):
        return self.add_files()

    def add_folder(self):
        folder = filedialog.askdirectory(title="Seleccionar carpeta")
        if not folder:
            return

        if folder in self.files_to_compress:
            return

        self.files_to_compress.append(folder)

        try:
            size_bytes = int(self._dir_size_bytes(folder) or 0)
            size = self._format_size(size_bytes)
        except Exception:
            size = "N/A"

        try:
            complexity_str = "Juego" if self._looks_like_game_folder(folder) else "Carpeta"
        except Exception:
            complexity_str = "Carpeta"

        item_id = str(len(self.files_tree.get_children()) + 1)
        self.files_tree.insert('', 'end', iid=item_id,
                             text=item_id,
                             values=(os.path.basename(folder), size, (self._t("Pendiente") if hasattr(self, '_t') else "Pendiente")))

        self.compress_btn.config(state="normal" if self.files_to_compress else "disabled")
        try:
            self._queue_persistence_schedule_save()
        except Exception:
            pass

    def clear_list(self):
        self.files_to_compress.clear()
        for item in self.files_tree.get_children():
            self.files_tree.delete(item)
        self.compress_btn.config(state="disabled")
        self.summary_text.delete(1.0, 'end')
        try:
            self._queue_persistence_schedule_save()
        except Exception:
            pass

    def _compress_items_to_process(self):
        tree = getattr(self, 'files_tree', None)
        paths = list(getattr(self, 'files_to_compress', []) or [])
        if tree is None or not paths:
            return []

        try:
            children = list(tree.get_children() or [])
        except Exception:
            children = []

        try:
            sel = list(tree.selection() or [])
        except Exception:
            sel = []

        use = sel if sel else children

        items = []
        for iid in use:
            try:
                idx = children.index(iid)
            except Exception:
                continue
            try:
                p = paths[idx]
            except Exception:
                continue
            if not p:
                continue
            items.append((p, iid))

        if sel and not items:
            for iid in children:
                try:
                    idx = children.index(iid)
                    p = paths[idx]
                except Exception:
                    continue
                if not p:
                    continue
                items.append((p, iid))

        return items

    def compress_images(self):
        if not self.files_to_compress:
            return

        delete_original_choice = False
        try:
            ans = None

            def ask_dialog():
                parent = None
                try:
                    parent = getattr(self, 'root', None)
                except Exception:
                    parent = None

                win = tk.Toplevel(parent) if parent is not None else tk.Toplevel()
                try:
                    win.title(self._t("Opciones de Compresión") if hasattr(self, '_t') else "Opciones de Compresión")
                except Exception:
                    pass
                try:
                    win.resizable(False, False)
                except Exception:
                    pass

                try:
                    frm = ttk.Frame(win, padding=14)
                except Exception:
                    frm = tk.Frame(win, padx=14, pady=14)
                frm.pack(fill=tk.BOTH, expand=True)

                msg = "¿Deseas BORRAR los archivos originales después de comprimir exitosamente cada uno?\n\nBorrar: Se pierden para siempre\nMantener: Más seguro\nCancelar: No comprimir nada"
                try:
                    if hasattr(self, '_t'):
                        msg = self._t(msg)
                except Exception:
                    pass
                try:
                    lab = ttk.Label(frm, text=msg, justify='left', wraplength=520)
                except Exception:
                    lab = tk.Label(frm, text=msg, justify='left', wraplength=520)
                lab.pack(anchor='w')

                btns = ttk.Frame(frm)
                btns.pack(fill=tk.X, pady=(14, 0))

                result = {'v': None}

                def choose(v):
                    try:
                        result['v'] = v
                    except Exception:
                        pass
                    try:
                        win.destroy()
                    except Exception:
                        pass

                def on_close():
                    choose(None)

                try:
                    win.protocol("WM_DELETE_WINDOW", on_close)
                except Exception:
                    pass

                cancel_txt = "Cancelar"
                keep_txt = "Mantener"
                delete_txt = "Borrar"
                try:
                    if hasattr(self, '_t'):
                        cancel_txt = self._t(cancel_txt)
                        keep_txt = self._t(keep_txt)
                        delete_txt = self._t(delete_txt)
                except Exception:
                    pass

                try:
                    ttk.Button(btns, text=cancel_txt, command=on_close).pack(side=tk.RIGHT, padx=(8, 0))
                    ttk.Button(btns, text=keep_txt, command=lambda: choose(False)).pack(side=tk.RIGHT, padx=(8, 0))
                    ttk.Button(btns, text=delete_txt, command=lambda: choose(True)).pack(side=tk.RIGHT)
                except Exception:
                    tk.Button(btns, text=cancel_txt, command=on_close).pack(side=tk.RIGHT, padx=(8, 0))
                    tk.Button(btns, text=keep_txt, command=lambda: choose(False)).pack(side=tk.RIGHT, padx=(8, 0))
                    tk.Button(btns, text=delete_txt, command=lambda: choose(True)).pack(side=tk.RIGHT)

                try:
                    win.update_idletasks()
                    w = int(win.winfo_width() or 560)
                    h = int(win.winfo_height() or 240)
                    sw = int(win.winfo_screenwidth() or 800)
                    sh = int(win.winfo_screenheight() or 600)
                    x = max(0, int((sw - w) / 2))
                    y = max(0, int((sh - h) / 3))
                    win.geometry(f"{w}x{h}+{x}+{y}")
                except Exception:
                    pass

                try:
                    if parent is not None:
                        win.transient(parent)
                except Exception:
                    pass
                try:
                    win.grab_set()
                except Exception:
                    pass
                try:
                    if parent is not None:
                        parent.wait_window(win)
                    else:
                        win.wait_window()
                except Exception:
                    pass
                try:
                    return result.get('v', None)
                except Exception:
                    return None

            ans = ask_dialog()
            if ans is None:
                return
            delete_original_choice = bool(ans)
        except Exception:
            delete_original_choice = False

        output_dir = None

        auto_ai_enabled = True

        video_mode = 'max'

        items = None
        try:
            items = self._compress_items_to_process()
        except Exception:
            items = None

        try:
            self.progress.config(value=0)
            self.progress_label.config(text=(self._t("Iniciando...") if hasattr(self, '_t') else "Iniciando..."))
        except Exception:
            pass

        self.compress_btn.config(state="disabled")
        threading.Thread(target=self._compress_worker, args=(output_dir, auto_ai_enabled, video_mode, delete_original_choice, items), daemon=True).start()

    def _maybe_delete_original(self, original_path, result, delete_flag):
        try:
            if not delete_flag:
                return
            if not result or not result.get('success'):
                return
            
            output_path = result.get('output_path')
            if not output_path or not os.path.exists(output_path):
                return
            
            # Check if paths are the same (in-place compression)
            try:
                if os.path.abspath(original_path).lower() == os.path.abspath(output_path).lower():
                    return
            except:
                if original_path == output_path:
                    return

            # Delete original
            if os.path.isfile(original_path):
                os.remove(original_path)
        except Exception:
            pass

    def _open_explorer_select(self, path):
        try:
            path = str(path or '').strip()
        except Exception:
            path = ''
        if not path:
            return
        try:
            path = os.path.normpath(path)
        except Exception:
            pass
        exists = False
        is_dir = False
        try:
            exists = bool(os.path.exists(path))
        except Exception:
            exists = False
        if exists:
            try:
                is_dir = bool(os.path.isdir(path))
            except Exception:
                is_dir = False

        if is_dir:
            try:
                os.startfile(path)
                return
            except Exception:
                return

        target_dir = ''
        try:
            target_dir = os.path.dirname(os.path.normpath(path))
        except Exception:
            target_dir = ''

        if not exists:
            try:
                if target_dir and os.path.isdir(target_dir):
                    os.startfile(target_dir)
                    return
            except Exception:
                return
            return

        try:
            subprocess.Popen(['explorer.exe', '/select,', path], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        except Exception:
            pass
        try:
            subprocess.Popen(['explorer.exe', f'/select,{path}'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        except Exception:
            pass
        try:
            if target_dir and os.path.isdir(target_dir):
                os.startfile(target_dir)
        except Exception:
            pass

    def _recent_files_add(self, path, meta=None):
        try:
            path = str(path or '').strip()
        except Exception:
            path = ''
        if not path:
            return
        try:
            if not os.path.exists(path):
                return
        except Exception:
            return

        try:
            rec = getattr(self, '_recent_files', None)
            if rec is None:
                rec = []
                setattr(self, '_recent_files', rec)
        except Exception:
            rec = []
            try:
                setattr(self, '_recent_files', rec)
            except Exception:
                pass

        try:
            ai = getattr(self, 'ai', None)
        except Exception:
            ai = None
        try:
            data = getattr(ai, 'learning_data', None)
        except Exception:
            data = None
        try:
            if isinstance(data, dict):
                data['recent_files'] = rec
        except Exception:
            pass

        ts = 0.0
        try:
            ts = float(time.time())
        except Exception:
            ts = 0.0

        entry = {'path': path, 'ts': ts, 'meta': (meta or {})}
        try:
            low = os.path.abspath(path).lower()
        except Exception:
            low = path

        try:
            new_rec = []
            for it in rec:
                try:
                    p2 = str((it or {}).get('path') or '')
                except Exception:
                    p2 = ''
                if not p2:
                    continue
                try:
                    if os.path.abspath(p2).lower() == low:
                        continue
                except Exception:
                    if p2 == path:
                        continue
                new_rec.append(it)
            new_rec.insert(0, entry)
            try:
                max_items = int(str(os.environ.get('ULTRA_RECENT_MAX', '250') or '250').strip())
            except Exception:
                max_items = 250
            try:
                max_items = max(20, min(2000, int(max_items)))
            except Exception:
                max_items = 250
            del new_rec[max_items:]
            rec[:] = new_rec
        except Exception:
            try:
                rec.insert(0, entry)
            except Exception:
                pass

        try:
            if hasattr(self, '_recent_files_refresh'):
                self.root.after(0, self._recent_files_refresh)
        except Exception:
            pass
        try:
            self._recent_files_schedule_save()
        except Exception:
            pass

    def _enqueue_open_location_prompt(self, output_path):
        try:
            output_path = str(output_path or '').strip()
        except Exception:
            output_path = ''
        if not output_path:
            return
        try:
            lock = getattr(self, '_open_location_queue_lock', None)
            if lock is None:
                lock = threading.Lock()
                setattr(self, '_open_location_queue_lock', lock)
        except Exception:
            lock = None

        try:
            q = getattr(self, '_open_location_queue', None)
            if q is None:
                q = []
                setattr(self, '_open_location_queue', q)
        except Exception:
            q = []
            try:
                setattr(self, '_open_location_queue', q)
            except Exception:
                pass

        if lock is not None:
            try:
                with lock:
                    q.append(output_path)
            except Exception:
                return
        else:
            try:
                q.append(output_path)
            except Exception:
                return

        try:
            if threading.current_thread() is threading.main_thread():
                self.root.after(50, self._process_open_location_queue)
        except Exception:
            pass

    def _process_open_location_queue(self):
        try:
            if bool(getattr(self, '_open_location_prompt_active', False)):
                return
        except Exception:
            return

        try:
            lock = getattr(self, '_open_location_queue_lock', None)
        except Exception:
            lock = None

        try:
            q = getattr(self, '_open_location_queue', None) or []
        except Exception:
            q = []

        next_path = None
        if lock is not None:
            try:
                with lock:
                    if q:
                        next_path = q.pop(0)
            except Exception:
                next_path = None
        else:
            try:
                if q:
                    next_path = q.pop(0)
            except Exception:
                next_path = None

        if not next_path:
            return

        try:
            self._recent_files_add(next_path)
        except Exception:
            pass

        try:
            self.root.after(50, self._process_open_location_queue)
        except Exception:
            pass

    def _parallel_workers_for_files(self, paths):
        cpu = 2
        try:
            cpu = int(os.cpu_count() or 2)
        except Exception:
            cpu = 2

        max_workers = 1
        try:
            env_workers = 0
            try:
                env_workers = int(str(os.environ.get('ULTRA_PARALLEL_WORKERS', '0') or '0').strip())
            except Exception:
                env_workers = 0

            if env_workers > 0:
                max_workers = env_workers
            else:
                if cpu <= 2:
                    max_workers = 1
                elif cpu <= 4:
                    max_workers = 2
                elif cpu <= 8:
                    max_workers = 4
                elif cpu <= 12:
                    max_workers = 5
                else:
                    max_workers = 6
        except Exception:
            max_workers = 2

        try:
            if self._ultra_low_resource_enabled():
                max_workers = int(min(int(max_workers or 1), 2))
                if cpu <= 4:
                    max_workers = 1
        except Exception:
            pass
        if max_workers < 1:
            max_workers = 1

        try:
            any_video = False
            video_exts = {'.mp4', '.m4v', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mpg', '.mpeg', '.ts', '.m2ts', '.mts', '.3gp', '.3g2', '.ogv', '.vob', '.m2v', '.mxf', '.asf', '.f4v', '.rm', '.rmvb'}
            for p in (paths or []):
                try:
                    ext = Path(str(p or '')).suffix.lower()
                    if ext in video_exts:
                        any_video = True
                        break
                except Exception:
                    continue
            if any_video:
                env_video_workers = 0
                try:
                    env_video_workers = int(str(os.environ.get('ULTRA_PARALLEL_VIDEO_WORKERS', '0') or '0').strip())
                except Exception:
                    env_video_workers = 0

                if env_video_workers > 0:
                    max_workers = min(max_workers, env_video_workers)
                else:
                    max_workers = min(max_workers, 3)
        except Exception:
            pass

        try:
            n = len(paths or [])
            if n > 0:
                max_workers = max(1, min(int(max_workers), int(n)))
        except Exception:
            pass

        try:
            max_workers = max(1, min(int(max_workers), 8))
        except Exception:
            max_workers = 1

        return max_workers

    def _compress_worker_parallel_files(self, output_dir, auto_ai_enabled=True, video_mode='max', delete_original=False, items=None):
        if items is None:
            try:
                all_items = list(self.files_tree.get_children())
            except Exception:
                all_items = []
            items = list(zip(self.files_to_compress, all_items))

        total_files = len(items or [])
        self.compression_results.clear()

        start_ts = None
        try:
            start_ts = time.time()
        except Exception:
            start_ts = None

        try:
            self.root.after(0, lambda: self.progress.config(value=0))
            self.root.after(0, lambda: self._progress_pulse_start(0.0, 99.0))
            self.root.after(0, lambda t=total_files: self.progress_label.config(text=(self._t(f"Procesando 0/{t}") if hasattr(self, '_t') else f"Procesando 0/{t}")))
        except Exception:
            pass

        try:
            items = list(items or [])
        except Exception:
            items = []

        try:
            results_lock = getattr(self, '_compression_results_lock', None)
            if results_lock is None:
                results_lock = threading.Lock()
                setattr(self, '_compression_results_lock', results_lock)
        except Exception:
            results_lock = threading.Lock()

        done_lock = threading.Lock()
        done_count = {'v': 0}

        def mark_done():
            done = 0
            try:
                with done_lock:
                    done_count['v'] = int(done_count.get('v', 0) or 0) + 1
                    done = int(done_count['v'])
            except Exception:
                done = 0

            eta2 = ''
            try:
                if start_ts is not None and total_files > 0 and done > 0 and done < total_files:
                    elapsed = max(0.0, float(time.time() - start_ts))
                    avg = elapsed / float(done)
                    remaining = max(0.0, avg * float(total_files - done))
                    rs = int(round(remaining))
                    h = rs // 3600
                    m = (rs % 3600) // 60
                    s = rs % 60
                    if h > 0:
                        eta2 = f" - ETA {h:02d}:{m:02d}:{s:02d}"
                    else:
                        eta2 = f" - ETA {m:02d}:{s:02d}"
            except Exception:
                eta2 = ''

            try:
                self.root.after(0, lambda d=done, t=total_files, e=eta2: self.progress_label.config(text=(self._t(f"Procesando {d}/{t}{e}") if hasattr(self, '_t') else f"Procesando {d}/{t}{e}")))
            except Exception:
                pass

        def compress_one(i, file_path, item_id):
            item_start_ts = None
            try:
                item_start_ts = time.time()
            except Exception:
                item_start_ts = None

            try:
                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Analizando...') if hasattr(self, '_t') else 'Analizando...')))
            except Exception:
                pass

            item_output_dir = None
            try:
                item_output_dir = str(output_dir or '').strip() if output_dir else None
            except Exception:
                item_output_dir = None
            if not item_output_dir:
                try:
                    item_output_dir = os.path.dirname(os.path.normpath(file_path))
                except Exception:
                    item_output_dir = os.getcwd()

            file_ext = Path(file_path).suffix.lower()
            video_extensions = {'.mp4', '.m4v', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mpg', '.mpeg', '.ts', '.m2ts', '.mts', '.3gp', '.3g2', '.ogv', '.vob', '.m2v', '.mxf', '.asf', '.f4v', '.rm', '.rmvb'}
            document_extensions = {'.txt', '.md', '.rtf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx', '.pdf', '.epub', '.json', '.xml', '.csv', '.log', '.html', '.htm', '.ini', '.cfg', '.yaml', '.yml', '.toml', '.js', '.css', '.py', '.ts', '.tsx', '.jsx', '.java', '.c', '.cpp', '.h', '.hpp', '.go', '.rs', '.sql', '.ps1', '.bat', '.sh', '.ultra',
                   '.zip', '.rar', '.7z', '.tar', '.gz', '.tgz', '.bz2', '.xz'}
            image_extensions = {'.jpg', '.jpeg', '.jpe', '.jfif', '.png', '.bmp', '.gif', '.tif', '.tiff', '.webp', '.avif', '.heic', '.heif', '.svg', '.tga', '.ico', '.jp2', '.j2k', '.jxl'}
            audio_extensions = {'.mp3', '.ogg', '.opus', '.wav', '.flac', '.m4a', '.aac', '.wma', '.aiff', '.aif', '.aifc', '.alac', '.caf', '.mka', '.mp2', '.m4b', '.amr', '.ac3', '.dts', '.mid', '.midi'}
            game_like_ext = {
                '.exe', '.dll', '.pak', '.pck', '.rpa', '.rgssad', '.rgss2a', '.rgss3a', '.bundle', '.unity3d', '.assets',
                '.bank', '.bik', '.wem', '.fsb', '.vpk', '.xp3', '.package'
            }
            is_video = file_ext in video_extensions
            is_document = file_ext in document_extensions
            is_image = file_ext in image_extensions
            is_audio = file_ext in audio_extensions

            try:
                if file_ext == '.package':
                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Compactando .package (NTFS LZX)...') if hasattr(self, '_t') else 'Compactando .package (NTFS LZX)...')))
                    before = 0
                    after = 0
                    try:
                        if hasattr(self, '_file_size_on_disk_bytes'):
                            before = int(self._file_size_on_disk_bytes(file_path) or 0)
                        else:
                            before = int(os.path.getsize(file_path) or 0)
                    except Exception:
                        before = 0

                    ok, tail = self._ntfs_compact_lzx_path(file_path)

                    try:
                        if hasattr(self, '_file_size_on_disk_bytes'):
                            after = int(self._file_size_on_disk_bytes(file_path) or 0)
                        else:
                            after = int(os.path.getsize(file_path) or 0)
                    except Exception:
                        after = 0

                    bytes_saved = 0
                    try:
                        bytes_saved = max(0, int(before) - int(after))
                    except Exception:
                        bytes_saved = 0
                    savings_percent = (bytes_saved / before * 100) if before > 0 else 0.0
                    compression_ratio = (after / before) * 100 if before > 0 else 0.0

                    rdict = {
                        'success': bool(ok),
                        'original_path': file_path,
                        'output_path': file_path,
                        'original_size': before,
                        'compressed_size': after,
                        'bytes_saved': bytes_saved,
                        'savings_percent': savings_percent,
                        'compression_ratio': compression_ratio,
                        'format': 'PACKAGE',
                        'method': 'NTFS-LZX'
                    }
                    try:
                        if item_start_ts is not None:
                            rdict['compression_time'] = float(time.time() - item_start_ts)
                    except Exception:
                        pass
                    if tail:
                        rdict['compact_tail'] = tail

                    try:
                        with results_lock:
                            self.compression_results.append(rdict)
                    except Exception:
                        pass
                    try:
                        self._telemetry_record(rdict, 'PACKAGE')
                    except Exception:
                        pass
                    self._maybe_delete_original(file_path, rdict, delete_original)

                    before_s = ''
                    after_s = ''
                    try:
                        before_s = self._format_size(before)
                    except Exception:
                        before_s = str(before)
                    try:
                        after_s = self._format_size(after)
                    except Exception:
                        after_s = str(after)
                    status_txt = f"✓ {savings_percent:.1f}% ({before_s}→{after_s})"
                    self.root.after(0, lambda idx=item_id, st=status_txt, ok=ok: self.files_tree.set(idx, 'Estado', st if ok else ((self._t("✗ Error compact .package") if hasattr(self, '_t') else "✗ Error compact .package"))))
                    if ok:
                        self._enqueue_open_location_prompt(file_path)
                    return

                if is_video:
                    video_ui = {
                        'last_update_ts': 0.0,
                    }
                    error_displayed = False

                    def _video_progress_cb(payload):
                        try:
                            now = time.time()
                        except Exception:
                            now = 0.0
                        try:
                            if now and (now - float(video_ui.get('last_update_ts') or 0.0)) < 0.2:
                                return
                        except Exception:
                            pass
                        try:
                            video_ui['last_update_ts'] = now
                        except Exception:
                            pass
                        pct = None
                        try:
                            pct = (payload or {}).get('percent')
                            if pct is not None:
                                pct = float(pct)
                        except Exception:
                            pct = None
                        if pct is None:
                            return
                        try:
                            self.root.after(0, lambda idx=item_id, p=pct: self.files_tree.set(idx, 'Estado', f"Video: {p:.0f}%"))
                        except Exception:
                            pass

                    video_action = 'ai_best'
                    try:
                        v = getattr(self, '_video_action_var', None)
                        if v is not None:
                            if hasattr(v, 'get'):
                                video_action = str(v.get() or '').strip()
                            else:
                                video_action = str(v or '').strip()
                    except Exception:
                        video_action = 'ai_best'

                    result = None
                    if video_action == 'keep_codec':
                        self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Comprimiendo video (mantener codec)...') if hasattr(self, '_t') else 'Comprimiendo video (mantener codec)...')))
                        try:
                            result = self.ai.compress_video_keep_codec(file_path, item_output_dir, progress_cb=_video_progress_cb)
                        except Exception as e:
                            msg = ''
                            try:
                                msg = str(e).strip()
                            except Exception:
                                msg = ''
                            if msg:
                                try:
                                    msg = msg[:140]
                                except Exception:
                                    pass
                                try:
                                    self.root.after(0, lambda idx=item_id, m=msg: self.files_tree.set(idx, 'Estado', f"✗ {m}"))
                                    error_displayed = True
                                except Exception:
                                    pass
                            result = None
                    elif video_action in ('mp4_solo', 'mkv_solo', 'avi_solo'):
                        self.root.after(0, lambda idx=item_id, va=video_action: self.files_tree.set(idx, 'Estado', f"{(self._t('Comprimiendo video') if hasattr(self, '_t') else 'Comprimiendo video')} ({va})..."))
                        try:
                            result = self.ai.convert_video_format(file_path, item_output_dir, video_action, progress_cb=_video_progress_cb)
                        except Exception as e:
                            msg = ''
                            try:
                                msg = str(e).strip()
                            except Exception:
                                msg = ''
                            if msg:
                                try:
                                    msg = msg[:140]
                                except Exception:
                                    pass
                                try:
                                    self.root.after(0, lambda idx=item_id, m=msg: self.files_tree.set(idx, 'Estado', f"✗ {m}"))
                                    error_displayed = True
                                except Exception:
                                    pass
                            result = None
                    else:
                        err = ''
                        try:
                            vc = getattr(self.ai, 'video_compressor', None)
                            uvc = getattr(self.ai, 'ultra_video_compressor', None)
                            if not ((vc and getattr(vc, 'ffmpeg_available', False)) or (uvc and getattr(uvc, 'ffmpeg_available', False))):
                                err = 'FFmpeg no disponible'
                        except Exception:
                            pass

                        def _try_call(fn):
                            nonlocal err
                            try:
                                return fn()
                            except Exception as e:
                                try:
                                    err = str(e).strip() or err
                                except Exception:
                                    pass
                                return None

                        want_min = str(video_mode or 'max').strip().lower() == 'min'
                        if want_min:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Comprimiendo video (mínima)...') if hasattr(self, '_t') else 'Comprimiendo video (mínima)...')))
                            result = _try_call(lambda: self.ai.compress_video_minimal_compatible(file_path, item_output_dir, progress_cb=_video_progress_cb))
                            if not result:
                                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Reintentando video (IA)...') if hasattr(self, '_t') else 'Reintentando video (IA)...')))
                                result = _try_call(lambda: self.ai.compress_video_normal(file_path, item_output_dir, progress_cb=_video_progress_cb))
                        else:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Comprimiendo video (IA)...') if hasattr(self, '_t') else 'Comprimiendo video (IA)...')))
                            result = _try_call(lambda: self.ai.compress_video_normal(file_path, item_output_dir, progress_cb=_video_progress_cb))
                            if not result:
                                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Reintentando video (mínima)...') if hasattr(self, '_t') else 'Reintentando video (mínima)...')))
                                result = _try_call(lambda: self.ai.compress_video_minimal_compatible(file_path, item_output_dir, progress_cb=_video_progress_cb))

                        if not result:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Reintentando video (mantener codec)...') if hasattr(self, '_t') else 'Reintentando video (mantener codec)...')))
                            result = _try_call(lambda: self.ai.compress_video_keep_codec(file_path, item_output_dir, progress_cb=_video_progress_cb))

                        if (not result) and err:
                            try:
                                msg = str(err).strip()
                            except Exception:
                                msg = ''
                            if msg:
                                try:
                                    msg = msg[:140]
                                except Exception:
                                    pass
                                try:
                                    self.root.after(0, lambda idx=item_id, m=msg: self.files_tree.set(idx, 'Estado', f"✗ {m}"))
                                    error_displayed = True
                                except Exception:
                                    pass

                    if result:
                        try:
                            if item_start_ts is not None:
                                result['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass
                        try:
                            with results_lock:
                                self.compression_results.append(result)
                        except Exception:
                            pass
                        try:
                            self._telemetry_record(result, 'VIDEO')
                        except Exception:
                            pass
                        self._maybe_delete_original(file_path, result, delete_original)
                        orig_s = ''
                        comp_s = ''
                        sp = 0.0
                        try:
                            orig_s = self._format_size(int(result.get('original_size') or 0))
                        except Exception:
                            orig_s = str(result.get('original_size') or '')
                        try:
                            comp_s = self._format_size(int(result.get('compressed_size') or 0))
                        except Exception:
                            comp_s = str(result.get('compressed_size') or '')
                        try:
                            sp = float(result.get('savings_percent') or 0.0)
                        except Exception:
                            sp = 0.0
                        status_txt = f"✓ {sp:.1f}% ({orig_s}→{comp_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                        try:
                            if result.get('success') and result.get('output_path'):
                                self._enqueue_open_location_prompt(result.get('output_path'))
                        except Exception:
                            pass
                    else:
                        if not error_displayed:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('✗ Error: compresión de video falló') if hasattr(self, '_t') else '✗ Error: compresión de video falló')))
                    return

                if is_audio:
                    try:
                        self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Comprimiendo audio') if hasattr(self, '_t') else 'Comprimiendo audio')))
                    except Exception:
                        pass
                    out_pref = None
                    try:
                        v = getattr(self, '_audio_action_var', None)
                        if v is not None:
                            if hasattr(v, 'get'):
                                out_pref = str(v.get() or '').strip()
                            else:
                                out_pref = str(v or '').strip()
                    except Exception:
                        out_pref = None
                    result = None
                    try:
                        result = self._compress_audio_standalone(file_path, item_output_dir, out_pref_override=out_pref)
                    except Exception:
                        result = None

                    if result:
                        try:
                            if item_start_ts is not None:
                                result['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass
                        try:
                            with results_lock:
                                self.compression_results.append(result)
                        except Exception:
                            pass
                        try:
                            self._telemetry_record(result, 'AUDIO')
                        except Exception:
                            pass
                        self._maybe_delete_original(file_path, result, delete_original)
                        orig_s = ''
                        comp_s = ''
                        sp = 0.0
                        try:
                            orig_s = self._format_size(int(result.get('original_size') or 0))
                        except Exception:
                            orig_s = str(result.get('original_size') or '')
                        try:
                            comp_s = self._format_size(int(result.get('compressed_size') or 0))
                        except Exception:
                            comp_s = str(result.get('compressed_size') or '')
                        try:
                            sp = float(result.get('savings_percent') or 0.0)
                        except Exception:
                            sp = 0.0
                        status_txt = f"✓ {sp:.1f}% ({orig_s}→{comp_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                        try:
                            if result.get('success') and result.get('output_path'):
                                self._enqueue_open_location_prompt(result.get('output_path'))
                        except Exception:
                            pass
                    else:
                        self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('✗ Error: compresión de audio falló') if hasattr(self, '_t') else '✗ Error: compresión de audio falló')))
                    return

                if is_document:
                    doc_action = 'ai_best'
                    try:
                        v = getattr(self, '_document_action_var', None)
                        if v is not None:
                            if hasattr(v, 'get'):
                                doc_action = str(v.get() or '').strip()
                            else:
                                doc_action = str(v or '').strip()
                    except Exception:
                        doc_action = 'ai_best'

                    force_ultra = (doc_action == 'doc_ultra')
                    force_pdf = (doc_action == 'doc_pdf')
                    force_djvu = (doc_action == 'doc_djvu')

                    env_prev = {}
                    try:
                        for k in ('ULTRA_PDF_FORCE_DJVU', 'ULTRA_PDF_TO_DJVU'):
                            env_prev[k] = os.environ.get(k)
                    except Exception:
                        env_prev = {}
                    try:
                        if force_djvu:
                            os.environ['ULTRA_PDF_FORCE_DJVU'] = '1'
                            os.environ['ULTRA_PDF_TO_DJVU'] = '1'
                        elif force_pdf:
                            os.environ['ULTRA_PDF_FORCE_DJVU'] = '0'
                            os.environ['ULTRA_PDF_TO_DJVU'] = '0'
                    except Exception:
                        pass

                    result = None
                    try:
                        result = self.ai.compress_document_extreme(file_path, item_output_dir, force_ultra=force_ultra)
                    except Exception:
                        result = None

                    try:
                        for k, v in env_prev.items():
                            if v is None:
                                try:
                                    if k in os.environ:
                                        del os.environ[k]
                                except Exception:
                                    pass
                            else:
                                try:
                                    os.environ[k] = str(v)
                                except Exception:
                                    pass
                    except Exception:
                        pass

                    if result:
                        try:
                            if file_ext in ('.zip', '.rar', '.7z', '.tar', '.gz') or file_ext in game_like_ext:
                                rep = self._game_inverse_report_text(file_path)
                                if rep:
                                    result['analysis_report'] = rep
                        except Exception:
                            pass
                        try:
                            if item_start_ts is not None:
                                result['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass
                        try:
                            with results_lock:
                                self.compression_results.append(result)
                        except Exception:
                            pass
                        try:
                            self._telemetry_record(result, 'DOCUMENT')
                        except Exception:
                            pass
                        self._maybe_delete_original(file_path, result, delete_original)
                        orig_s = ''
                        comp_s = ''
                        sp = 0.0
                        try:
                            orig_s = self._format_size(int(result.get('original_size') or 0))
                        except Exception:
                            orig_s = str(result.get('original_size') or '')
                        try:
                            comp_s = self._format_size(int(result.get('compressed_size') or 0))
                        except Exception:
                            comp_s = str(result.get('compressed_size') or '')
                        try:
                            sp = float(result.get('savings_percent') or 0.0)
                        except Exception:
                            sp = 0.0
                        status_txt = f"✓ {sp:.1f}% ({orig_s}→{comp_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                        try:
                            if result.get('success') and result.get('output_path'):
                                self._enqueue_open_location_prompt(result.get('output_path'))
                        except Exception:
                            pass
                    else:
                        self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t("✗ Error: compresión de documento falló") if hasattr(self, '_t') else "✗ Error: compresión de documento falló")))
                    return

                result = None
                if is_image:
                    image_action = 'ai_best'
                    try:
                        v = getattr(self, '_image_action_var', None)
                        if v is not None:
                            if hasattr(v, 'get'):
                                image_action = str(v.get() or '').strip()
                            else:
                                image_action = str(v or '').strip()
                    except Exception:
                        image_action = 'ai_best'

                    img_fmt = None
                    try:
                        if image_action == 'img_webp':
                            img_fmt = 'WEBP'
                        elif image_action == 'img_jpeg':
                            img_fmt = 'JPEG'
                        elif image_action == 'img_png':
                            img_fmt = 'PNG'
                    except Exception:
                        img_fmt = None

                    try:
                        if image_action == 'img_ico':
                            result = self._compress_image_to_ico_result(file_path)
                        elif img_fmt:
                            result = self.ai.compress_image_to_format(file_path, img_fmt)
                        else:
                            result = self.ai.analyze_and_compress_experimental(file_path)
                    except Exception:
                        result = None

                if result:
                    base_name = os.path.splitext(os.path.basename(file_path))[0]
                    output_path = self._unique_output_path(item_output_dir, f"{base_name}_ultra.{result['format'].lower()}")

                    with open(output_path, 'wb') as f:
                        f.write(result['data'])

                    result['original_path'] = file_path
                    result['output_path'] = output_path
                    try:
                        if item_start_ts is not None:
                            result['compression_time'] = float(time.time() - item_start_ts)
                    except Exception:
                        pass

                    try:
                        with results_lock:
                            self.compression_results.append(result)
                    except Exception:
                        pass
                    try:
                        self._telemetry_record(result, 'IMAGE')
                    except Exception:
                        pass
                    self._maybe_delete_original(file_path, result, delete_original)

                    orig_s = ''
                    comp_s = ''
                    sp = 0.0
                    try:
                        orig_s = self._format_size(int(result.get('original_size') or 0))
                    except Exception:
                        orig_s = str(result.get('original_size') or '')
                    try:
                        comp_s = self._format_size(int(result.get('compressed_size') or 0))
                    except Exception:
                        comp_s = str(result.get('compressed_size') or '')
                    try:
                        sp = float(result.get('savings_percent') or 0.0)
                    except Exception:
                        sp = 0.0
                    status_txt = f"✓ {sp:.1f}% ({orig_s}→{comp_s})"
                    self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                    self._enqueue_open_location_prompt(output_path)
                    return

                if is_image:
                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('✗ No se pudo comprimir imagen') if hasattr(self, '_t') else '✗ No se pudo comprimir imagen')))
                    return

                seven = self._find_7z_exe()
                if not seven:
                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('✗ No se pudo comprimir') if hasattr(self, '_t') else '✗ No se pudo comprimir')))
                    return

                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Empaquetando (7z)...') if hasattr(self, '_t') else 'Empaquetando (7z)...')))
                try:
                    original_size = int(os.path.getsize(file_path) or 0)
                except Exception:
                    original_size = 0
                base = os.path.splitext(os.path.basename(file_path))[0] or 'archivo'
                out_path = self._unique_output_path(item_output_dir, f"{base}.7z")
                try:
                    cmd = [seven, 'a', '-t7z', out_path, os.path.basename(file_path), '-mx=9', '-m0=lzma2', '-mmt=on', '-bb0', '-ms=on']
                    subprocess.run(cmd, cwd=os.path.dirname(os.path.normpath(file_path)), check=True, capture_output=True, stdin=subprocess.DEVNULL)
                    try:
                        compressed_size = int(os.path.getsize(out_path) or 0)
                    except Exception:
                        compressed_size = 0
                    bytes_saved = max(0, original_size - compressed_size)
                    savings_percent = (bytes_saved / original_size * 100) if original_size > 0 else 0.0
                    compression_ratio = (compressed_size / original_size) * 100 if original_size > 0 else 0.0
                    rdict = {
                        'success': True,
                        'original_path': file_path,
                        'output_path': out_path,
                        'original_size': original_size,
                        'compressed_size': compressed_size,
                        'bytes_saved': bytes_saved,
                        'savings_percent': savings_percent,
                        'compression_ratio': compression_ratio,
                        'format': '7Z',
                        'method': 'PACK-FILE'
                    }
                    try:
                        if item_start_ts is not None:
                            rdict['compression_time'] = float(time.time() - item_start_ts)
                    except Exception:
                        pass
                    try:
                        if file_ext in game_like_ext:
                            rep = self._game_inverse_report_text(file_path)
                            if rep:
                                rdict['analysis_report'] = rep
                    except Exception:
                        pass
                    try:
                        with results_lock:
                            self.compression_results.append(rdict)
                    except Exception:
                        pass
                    try:
                        self._telemetry_record(rdict, 'PACK')
                    except Exception:
                        pass
                    self._maybe_delete_original(file_path, rdict, delete_original)
                    orig_s = ''
                    comp_s = ''
                    try:
                        orig_s = self._format_size(int(original_size or 0))
                    except Exception:
                        orig_s = str(original_size)
                    try:
                        comp_s = self._format_size(int(compressed_size or 0))
                    except Exception:
                        comp_s = str(compressed_size)
                    status_txt = f"✓ {savings_percent:.1f}% ({orig_s}→{comp_s})"
                    self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                    self._enqueue_open_location_prompt(out_path)
                    return
                except Exception:
                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('✗ Error empaquetando') if hasattr(self, '_t') else '✗ Error empaquetando')))
                    return
            except Exception as e:
                error_msg = f"Error: {str(e)[:20]}"
                try:
                    self.root.after(0, lambda idx=item_id, msg=error_msg: self.files_tree.set(idx, 'Estado', msg))
                except Exception:
                    pass
            finally:
                mark_done()

        max_workers = self._parallel_workers_for_files([p for p, _ in items])

        try:
            with ThreadPoolExecutor(max_workers=max_workers) as ex:
                futures = []
                for i, (file_path, item_id) in enumerate(items):
                    futures.append(ex.submit(compress_one, i, file_path, item_id))
                for f in futures:
                    try:
                        f.result()
                    except Exception:
                        pass
        except Exception:
            pass

        try:
            self.root.after(0, self._progress_pulse_stop)
        except Exception:
            pass
        try:
            self.root.after(0, lambda: self.progress.config(value=100))
        except Exception:
            pass

        self.root.after(0, self._compression_complete)

    def _compress_worker(self, output_dir, auto_ai_enabled=True, video_mode='max', delete_original=False, items=None):
        if items is None:
            try:
                all_items = list(self.files_tree.get_children())
            except Exception:
                all_items = []
            items = list(zip(self.files_to_compress, all_items))

        try:
            items = list(items or [])
        except Exception:
            items = []

        total_files = len(items)
        self.compression_results.clear()

        try:
            if total_files > 1:
                all_files = True
                for p, _iid in list(items):
                    try:
                        if os.path.isdir(p):
                            all_files = False
                            break
                    except Exception:
                        continue
                if all_files:
                    self._compress_worker_parallel_files(output_dir, auto_ai_enabled, video_mode, delete_original, items=items)
                    return
        except Exception:
            pass

        start_ts = None
        try:
            start_ts = time.time()
        except Exception:
            start_ts = None

        for i, (file_path, item_id) in enumerate(items):
            item_start_ts = None
            try:
                item_start_ts = time.time()
            except Exception:
                item_start_ts = None
            base_p = 0.0
            next_p = 0.0
            cap_p = 0.0
            try:
                if total_files > 0:
                    base_p = (float(i) / float(total_files)) * 100.0
                    next_p = (float(i + 1) / float(total_files)) * 100.0
                cap_p = min(100.0, max(base_p, (base_p + ((next_p - base_p) * 0.95))))
                if cap_p <= base_p + 0.5:
                    cap_p = min(100.0, max(base_p, next_p - 0.5))
            except Exception:
                base_p = 0.0
                next_p = 0.0
                cap_p = 0.0

            try:
                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Analizando...') if hasattr(self, '_t') else 'Analizando...')))
                self.root.after(0, lambda p=base_p: self.progress.config(value=p))
                self.root.after(0, lambda b=base_p, c=cap_p: self._progress_pulse_start(b, c))

                eta_str = ' - ETA calculando...'
                try:
                    if start_ts is not None and total_files > 0 and i > 0:
                        elapsed = max(0.0, float(time.time() - start_ts))
                        avg = elapsed / float(i)
                        remaining = max(0.0, avg * float(total_files - i))
                        rs = int(round(remaining))
                        h = rs // 3600
                        m = (rs % 3600) // 60
                        s = rs % 60
                        if h > 0:
                            eta_str = f" - ETA {h:02d}:{m:02d}:{s:02d}"
                        else:
                            eta_str = f" - ETA {m:02d}:{s:02d}"
                except Exception:
                    eta_str = ' - ETA calculando...'
                self.root.after(0, lambda c=i+1, t=total_files, e=eta_str: self.progress_label.config(text=(self._t(f"Procesando {c}/{t}{e}") if hasattr(self, '_t') else f"Procesando {c}/{t}{e}")))

                analysis_report = ''

                item_output_dir = None
                try:
                    item_output_dir = str(output_dir or '').strip() if output_dir else None
                except Exception:
                    item_output_dir = None
                if not item_output_dir:
                    try:
                        if os.path.isdir(file_path):
                            item_output_dir = os.path.dirname(os.path.normpath(file_path))
                        else:
                            item_output_dir = os.path.dirname(os.path.normpath(file_path))
                    except Exception:
                        item_output_dir = os.getcwd()

                if os.path.isdir(file_path):
                    is_game = False
                    try:
                        is_game = bool(self._looks_like_game_folder(file_path))
                    except Exception:
                        is_game = False

                    if is_game and bool(auto_ai_enabled):
                        try:
                            analysis_report = self._game_inverse_report_text(file_path)
                        except Exception:
                            analysis_report = ''

                        self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Optimizando juego (IA)...') if hasattr(self, '_t') else 'Optimizando juego (IA)...')))
                        self.root.after(0, lambda c=i+1, t=total_files:
                                       self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Optimizando juego (IA)...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Optimizando juego (IA)...")))
                        try:
                            disk_before = int(self._dir_size_on_disk_bytes(file_path) or 0)
                        except Exception:
                            disk_before = 0

                        removed = 0
                        removed_bytes = 0
                        aggressive_3d_count = 0
                        aggressive_3d_saved = 0
                        aggressive_3d_backup = ''
                        
                        # Paso 1: Limpieza de Debug Files (.pdb, .dmp)
                        try:
                            if hasattr(self, '_remove_debug_files_recursive'):
                                self.root.after(0, lambda c=i+1, t=total_files:
                                               self.progress_label.config(text=f"Procesando {c}/{t} - Borrando .pdb/.dmp..."))
                                r, b = self._remove_debug_files_recursive(file_path)
                                removed += r
                                removed_bytes += b
                        except Exception:
                            pass

                        # Paso 2: Limpiar Redistributables (Deep Clean)
                        try:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Limpiando basura...') if hasattr(self, '_t') else 'Limpiando basura...')))
                            self.root.after(0, lambda c=i+1, t=total_files:
                                           self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Limpiando basura...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Limpiando basura...")))
                            if hasattr(self, '_clean_redistributables'):
                                r_redist, b_redist = self._clean_redistributables(file_path)
                                if r_redist > 0:
                                    removed += r_redist
                                    removed_bytes += b_redist
                        except Exception:
                            pass

                        # Paso 2b: Limpiar cachés regenerables (3D engines) - seguro
                        try:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Limpiando cachés (3D)...') if hasattr(self, '_t') else 'Limpiando cachés (3D)...')))
                            self.root.after(0, lambda c=i+1, t=total_files:
                                           self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Limpiando cachés (3D)...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Limpiando cachés (3D)...")))
                            if hasattr(self, '_clean_engine_caches'):
                                c_cnt, c_bytes = self._clean_engine_caches(file_path)
                                if c_cnt > 0:
                                    removed += c_cnt
                                if c_bytes > 0:
                                    removed_bytes += c_bytes
                        except Exception:
                            pass

                        # Paso 3: Deduplicación (Hard Links)
                        try:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Deduplicando...') if hasattr(self, '_t') else 'Deduplicando...')))
                            self.root.after(0, lambda c=i+1, t=total_files:
                                           self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Deduplicando...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Deduplicando...")))
                            if hasattr(self, '_optimize_deduplication'):
                                dedup_count, dedup_saved = self._optimize_deduplication(file_path)
                                if dedup_saved > 0:
                                    removed_bytes += dedup_saved
                        except Exception:
                            pass

                        # Paso 4: Optimizar ejecutables (UPX Multithreaded)
                        upx_count = 0
                        upx_saved = 0
                        try:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Optimizando ejecutables...') if hasattr(self, '_t') else 'Optimizando ejecutables...')))
                            self.root.after(0, lambda c=i+1, t=total_files:
                                           self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Optimizando ejecutables (UPX)...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Optimizando ejecutables (UPX)...")))
                            if hasattr(self, '_process_executables_recursive'):
                                upx_count, upx_saved = self._process_executables_recursive(file_path)
                        except Exception:
                            pass

                        # Optimizar scripts (Ingeniería Inversa Lite)
                        try:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Optimizando scripts...') if hasattr(self, '_t') else 'Optimizando scripts...')))
                            self.root.after(0, lambda c=i+1, t=total_files:
                                           self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Optimizando scripts...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Optimizando scripts...")))
                            # Usamos getattr para evitar error si GameOptMixin no está presente (aunque debería)
                            if hasattr(self, '_optimize_game_scripts'):
                                proc_scripts, saved_scripts = self._optimize_game_scripts(file_path)
                        except Exception:
                            pass

                        # Optimizar Assets (Imágenes)
                        try:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Optimizando assets...') if hasattr(self, '_t') else 'Optimizando assets...')))
                            self.root.after(0, lambda c=i+1, t=total_files:
                                           self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Optimizando assets...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Optimizando assets...")))
                            if hasattr(self, '_optimize_game_assets'):
                                proc_assets, saved_assets = self._optimize_game_assets(file_path)
                        except Exception:
                            pass

                        # Paso 4b: 3D agresivo (lossy) - opt-in
                        try:
                            if hasattr(self, '_is_3d_aggressive_enabled') and hasattr(self, '_optimize_3d_aggressive_media'):
                                if self._is_3d_aggressive_enabled():
                                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Optimizando 3D (agresivo)...') if hasattr(self, '_t') else 'Optimizando 3D (agresivo)...')))
                                    self.root.after(0, lambda c=i+1, t=total_files:
                                                   self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Optimizando 3D (agresivo)...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Optimizando 3D (agresivo)...")))
                                    c3d, b3d, bkp = self._optimize_3d_aggressive_media(file_path)
                                    try:
                                        aggressive_3d_count = int(c3d or 0)
                                    except Exception:
                                        aggressive_3d_count = 0
                                    try:
                                        aggressive_3d_saved = int(b3d or 0)
                                    except Exception:
                                        aggressive_3d_saved = 0
                                    try:
                                        aggressive_3d_backup = str(bkp or '')
                                    except Exception:
                                        aggressive_3d_backup = ''
                        except Exception:
                            pass

                        self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Compactando (NTFS)...') if hasattr(self, '_t') else 'Compactando (NTFS)...')))
                        self.root.after(0, lambda c=i+1, t=total_files:
                                       self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Compactando (NTFS)...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Compactando (NTFS)...")))
                        compact_ok = False
                        compact_tail = ''
                        try:
                            cmd = ['compact.exe', '/c', f'/s:{file_path}', '/i', '/f', '/exe:lzx']
                            r = subprocess.run(cmd, check=True, capture_output=True, text=True, errors='ignore')
                            out = (r.stdout or '').strip()
                            compact_tail = (out[-350:] if len(out) > 350 else out)
                            compact_ok = True
                        except Exception:
                            compact_ok = False

                        try:
                            disk_after = int(self._dir_size_on_disk_bytes(file_path) or 0)
                        except Exception:
                            disk_after = 0

                        bytes_saved = 0
                        try:
                            bytes_saved = max(0, int(disk_before) - int(disk_after))
                        except Exception:
                            bytes_saved = 0
                        savings_percent = (bytes_saved / disk_before * 100) if disk_before > 0 else 0.0
                        compression_ratio = (disk_after / disk_before) * 100 if disk_before > 0 else 0.0

                        rdict = {
                            'success': True,
                            'original_path': file_path,
                            'output_path': file_path,
                            'original_size': disk_before,
                            'compressed_size': disk_after,
                            'bytes_saved': bytes_saved,
                            'savings_percent': savings_percent,
                            'compression_ratio': compression_ratio,
                            'format': 'N/A',
                            'method': 'GAME-OPT'
                        }
                        try:
                            if item_start_ts is not None:
                                rdict['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass
                        if analysis_report:
                            rdict['analysis_report'] = analysis_report
                        if removed or removed_bytes:
                            rdict['removed_debug_files'] = int(removed)
                            rdict['removed_debug_bytes'] = int(removed_bytes)
                        if aggressive_3d_count or aggressive_3d_saved:
                            rdict['aggressive_3d_files'] = int(aggressive_3d_count)
                            rdict['aggressive_3d_saved_bytes'] = int(aggressive_3d_saved)
                        if aggressive_3d_backup:
                            rdict['aggressive_3d_backup'] = aggressive_3d_backup

                        self.compression_results.append(rdict)
                        try:
                            self._telemetry_record(self.compression_results[-1], 'GAME')
                        except Exception:
                            pass
                        
                        self._maybe_delete_original(file_path, self.compression_results[-1], delete_original)

                        before_s = ''
                        after_s = ''
                        try:
                            before_s = self._format_size(disk_before)
                        except Exception:
                            before_s = str(disk_before)
                        try:
                            after_s = self._format_size(disk_after)
                        except Exception:
                            after_s = str(disk_after)
                        status_txt = f"✓ {savings_percent:.1f}% ({before_s}→{after_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                        continue

                    # Modo 100% automático y seguro: las carpetas se optimizan EN EL LUGAR (no se empaquetan en .zip/.7z)
                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Compactando carpeta (NTFS)...') if hasattr(self, '_t') else 'Compactando carpeta (NTFS)...')))
                    self.root.after(0, lambda c=i+1, t=total_files:
                                   self.progress_label.config(text=(self._t(f"Procesando {c}/{t} - Compactando carpeta (NTFS)...") if hasattr(self, '_t') else f"Procesando {c}/{t} - Compactando carpeta (NTFS)...")))

                    try:
                        disk_before = int(self._dir_size_on_disk_bytes(file_path) or 0)
                    except Exception:
                        disk_before = 0

                    compact_ok = False
                    compact_tail = ''
                    try:
                        cmd = ['compact.exe', '/c', f'/s:{file_path}', '/i', '/f', '/exe:lzx']
                        r = subprocess.run(cmd, check=True, capture_output=True, text=True, errors='ignore')
                        out = (r.stdout or '').strip()
                        compact_tail = (out[-350:] if len(out) > 350 else out)
                        compact_ok = True
                    except Exception:
                        compact_ok = False

                    try:
                        disk_after = int(self._dir_size_on_disk_bytes(file_path) or 0)
                    except Exception:
                        disk_after = 0

                    bytes_saved = 0
                    try:
                        bytes_saved = max(0, int(disk_before) - int(disk_after))
                    except Exception:
                        bytes_saved = 0
                    savings_percent = (bytes_saved / disk_before * 100) if disk_before > 0 else 0.0
                    compression_ratio = (disk_after / disk_before) * 100 if disk_before > 0 else 0.0

                    rdict = {
                        'success': True,
                        'original_path': file_path,
                        'output_path': file_path,
                        'original_size': disk_before,
                        'compressed_size': disk_after,
                        'bytes_saved': bytes_saved,
                        'savings_percent': savings_percent,
                        'compression_ratio': compression_ratio,
                        'format': 'N/A',
                        'method': 'FOLDER-NTFS'
                    }
                    try:
                        if item_start_ts is not None:
                            rdict['compression_time'] = float(time.time() - item_start_ts)
                    except Exception:
                        pass
                    if compact_tail:
                        rdict['compact_tail'] = compact_tail
                    rdict['compact_ok'] = bool(compact_ok)

                    self.compression_results.append(rdict)
                    try:
                        self._telemetry_record(rdict, 'FOLDER')
                    except Exception:
                        pass

                    self._maybe_delete_original(file_path, rdict, delete_original)

                    before_s = ''
                    after_s = ''
                    try:
                        before_s = self._format_size(disk_before)
                    except Exception:
                        before_s = str(disk_before)
                    try:
                        after_s = self._format_size(disk_after)
                    except Exception:
                        after_s = str(disk_after)
                    status_txt = f"✓ {savings_percent:.1f}% ({before_s}→{after_s})"
                    self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                    continue

                file_ext = Path(file_path).suffix.lower()
                video_extensions = {'.mp4', '.m4v', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mpg', '.mpeg', '.ts', '.m2ts', '.mts', '.3gp', '.3g2', '.ogv', '.vob', '.m2v', '.mxf', '.asf', '.f4v', '.rm', '.rmvb'}
                document_extensions = {'.txt', '.md', '.rtf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx', '.pdf', '.epub', '.json', '.xml', '.csv', '.log', '.html', '.htm', '.ini', '.cfg', '.yaml', '.yml', '.toml', '.js', '.css', '.py', '.ts', '.tsx', '.jsx', '.java', '.c', '.cpp', '.h', '.hpp', '.go', '.rs', '.sql', '.ps1', '.bat', '.sh', '.ultra',
                       '.zip', '.rar', '.7z', '.tar', '.gz', '.tgz', '.bz2', '.xz'}
                image_extensions = {'.jpg', '.jpeg', '.jpe', '.jfif', '.png', '.bmp', '.gif', '.tif', '.tiff', '.webp', '.avif', '.heic', '.heif', '.svg', '.tga', '.ico', '.jp2', '.j2k', '.jxl'}
                audio_extensions = {'.mp3', '.ogg', '.opus', '.wav', '.flac', '.m4a', '.aac', '.wma', '.aiff', '.aif', '.aifc', '.alac', '.caf', '.mka', '.mp2', '.m4b', '.amr', '.ac3', '.dts', '.mid', '.midi'}
                game_like_ext = {
                    '.exe', '.dll', '.pak', '.pck', '.rpa', '.rgssad', '.rgss2a', '.rgss3a', '.bundle', '.unity3d', '.assets',
                    '.bank', '.bik', '.wem', '.fsb', '.vpk', '.xp3', '.package'
                }
                is_video = file_ext in video_extensions
                is_document = file_ext in document_extensions
                is_image = file_ext in image_extensions
                is_audio = file_ext in audio_extensions

                if file_ext == '.package':
                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Compactando .package (NTFS LZX)...') if hasattr(self, '_t') else 'Compactando .package (NTFS LZX)...')))
                    before = 0
                    after = 0
                    try:
                        if hasattr(self, '_file_size_on_disk_bytes'):
                            before = int(self._file_size_on_disk_bytes(file_path) or 0)
                        else:
                            before = int(os.path.getsize(file_path) or 0)
                    except Exception:
                        before = 0

                    ok, tail = self._ntfs_compact_lzx_path(file_path)

                    try:
                        if hasattr(self, '_file_size_on_disk_bytes'):
                            after = int(self._file_size_on_disk_bytes(file_path) or 0)
                        else:
                            after = int(os.path.getsize(file_path) or 0)
                    except Exception:
                        after = 0

                    bytes_saved = 0
                    try:
                        bytes_saved = max(0, int(before) - int(after))
                    except Exception:
                        bytes_saved = 0
                    savings_percent = (bytes_saved / before * 100) if before > 0 else 0.0
                    compression_ratio = (after / before) * 100 if before > 0 else 0.0

                    rdict = {
                        'success': bool(ok),
                        'original_path': file_path,
                        'output_path': file_path,
                        'original_size': before,
                        'compressed_size': after,
                        'bytes_saved': bytes_saved,
                        'savings_percent': savings_percent,
                        'compression_ratio': compression_ratio,
                        'format': 'PACKAGE',
                        'method': 'NTFS-LZX'
                    }
                    try:
                        if item_start_ts is not None:
                            rdict['compression_time'] = float(time.time() - item_start_ts)
                    except Exception:
                        pass
                    if tail:
                        rdict['compact_tail'] = tail
                    self.compression_results.append(rdict)
                    try:
                        self._telemetry_record(rdict, 'PACKAGE')
                    except Exception:
                        pass
                    
                    self._maybe_delete_original(file_path, rdict, delete_original)

                    before_s = ''
                    after_s = ''
                    try:
                        before_s = self._format_size(before)
                    except Exception:
                        before_s = str(before)
                    try:
                        after_s = self._format_size(after)
                    except Exception:
                        after_s = str(after)
                    status_txt = f"✓ {savings_percent:.1f}% ({before_s}→{after_s})"
                    self.root.after(0, lambda idx=item_id, st=status_txt, ok=ok: self.files_tree.set(idx, 'Estado', st if ok else ((self._t("✗ Error compact .package") if hasattr(self, '_t') else "✗ Error compact .package"))))
                    continue

                if is_video:
                    video_ui = {
                        'pulse_stopped': False,
                        'attempt': 0,
                        'max_tries': None,
                        'technique': '',
                        'codec': '',
                        'last_update_ts': 0.0,
                        'last_percent': None,
                    }
                    error_displayed = False

                    def _video_progress_cb(payload):
                        try:
                            now = time.time()
                        except Exception:
                            now = 0.0
                        try:
                            if now and (now - float(video_ui.get('last_update_ts') or 0.0)) < 0.15:
                                return
                        except Exception:
                            pass
                        try:
                            video_ui['last_update_ts'] = now
                        except Exception:
                            pass

                        try:
                            phase = str((payload or {}).get('phase') or '').strip().lower()
                        except Exception:
                            phase = ''

                        if phase == 'attempt':
                            try:
                                video_ui['attempt'] = int((payload or {}).get('attempt') or 0)
                            except Exception:
                                video_ui['attempt'] = 0
                            try:
                                video_ui['max_tries'] = (payload or {}).get('max_tries')
                            except Exception:
                                video_ui['max_tries'] = None
                            try:
                                video_ui['technique'] = str((payload or {}).get('technique') or '').strip()
                            except Exception:
                                video_ui['technique'] = ''
                            try:
                                video_ui['codec'] = str((payload or {}).get('codec') or '').strip()
                            except Exception:
                                video_ui['codec'] = ''

                            try:
                                tech = video_ui.get('technique') or video_ui.get('codec') or 'ffmpeg'
                            except Exception:
                                tech = 'ffmpeg'

                            try:
                                self.root.after(0, lambda idx=item_id, t=tech: self.files_tree.set(idx, 'Estado', f"Video: {t}..."))
                            except Exception:
                                pass

                            try:
                                self.root.after(0, lambda c=i+1, t=total_files, tech=tech: self.progress_label.config(text=f"Procesando {c}/{t} - Video: {tech}..."))
                            except Exception:
                                pass
                            return

                        if phase != 'encode':
                            return

                        if not bool(video_ui.get('pulse_stopped')):
                            try:
                                self.root.after(0, self._progress_pulse_stop)
                            except Exception:
                                pass
                            try:
                                video_ui['pulse_stopped'] = True
                            except Exception:
                                pass

                        pct = None
                        try:
                            pct = (payload or {}).get('percent')
                            if pct is not None:
                                pct = float(pct)
                        except Exception:
                            pct = None
                        if pct is not None:
                            try:
                                video_ui['last_percent'] = pct
                            except Exception:
                                pass

                        eta_s = None
                        try:
                            eta_s = (payload or {}).get('eta_s')
                            if eta_s is not None:
                                eta_s = float(eta_s)
                        except Exception:
                            eta_s = None

                        speed_s = ''
                        try:
                            speed_s = str((payload or {}).get('speed') or '').strip()
                        except Exception:
                            speed_s = ''
                        fps_s = ''
                        try:
                            fps_s = str((payload or {}).get('fps') or '').strip()
                        except Exception:
                            fps_s = ''

                        eta_txt = ''
                        try:
                            if eta_s is not None and eta_s >= 0:
                                rs = int(round(eta_s))
                                h = rs // 3600
                                m = (rs % 3600) // 60
                                s = rs % 60
                                if h > 0:
                                    eta_txt = f"ETA {h:02d}:{m:02d}:{s:02d}"
                                else:
                                    eta_txt = f"ETA {m:02d}:{s:02d}"
                        except Exception:
                            eta_txt = ''

                        try:
                            v = float(pct or 0.0) / 100.0 if pct is not None else None
                        except Exception:
                            v = None
                        if v is not None:
                            try:
                                pval = float(base_p) + (float(cap_p) - float(base_p)) * max(0.0, min(1.0, v))
                                self.root.after(0, lambda pv=pval: self.progress.config(value=pv))
                            except Exception:
                                pass

                        tech = ''
                        try:
                            tech = str(video_ui.get('technique') or '') or str(video_ui.get('codec') or '')
                        except Exception:
                            tech = ''
                        parts = []
                        if pct is not None:
                            parts.append(f"{pct:.1f}%")
                        if eta_txt:
                            parts.append(eta_txt)
                        if speed_s:
                            parts.append(speed_s)
                        if fps_s:
                            parts.append(f"{fps_s}fps")
                        extra = (' - ' + ' - '.join(parts)) if parts else ''

                        try:
                            if tech:
                                self.root.after(0, lambda c=i+1, t=total_files, e=extra, tech=tech: self.progress_label.config(text=f"Procesando {c}/{t} - Video: {tech}{e}"))
                            else:
                                self.root.after(0, lambda c=i+1, t=total_files, e=extra: self.progress_label.config(text=f"Procesando {c}/{t} - Video{e}"))
                        except Exception:
                            pass

                        try:
                            if pct is not None:
                                self.root.after(0, lambda idx=item_id, p=pct: self.files_tree.set(idx, 'Estado', f"Video: {p:.0f}%"))
                        except Exception:
                            pass

                    video_action = 'ai_best'
                    try:
                        v = getattr(self, '_video_action_var', None)
                        if v is not None:
                            if hasattr(v, 'get'):
                                video_action = str(v.get() or '').strip()
                            else:
                                video_action = str(v or '').strip()
                    except Exception:
                        video_action = 'ai_best'

                    result = None
                    if video_action == 'keep_codec':
                        self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Comprimiendo video (mantener codec)...') if hasattr(self, '_t') else 'Comprimiendo video (mantener codec)...')))
                        try:
                            result = self.ai.compress_video_keep_codec(file_path, item_output_dir, progress_cb=_video_progress_cb)
                        except Exception as e:
                            msg = ''
                            try:
                                msg = str(e).strip()
                            except Exception:
                                msg = ''
                            if msg:
                                try:
                                    msg = msg[:140]
                                except Exception:
                                    pass
                                try:
                                    self.root.after(0, lambda idx=item_id, m=msg: self.files_tree.set(idx, 'Estado', f"✗ {m}"))
                                    error_displayed = True
                                except Exception:
                                    pass
                            result = None
                    elif video_action in ('mp4_solo', 'mkv_solo', 'avi_solo'):
                        self.root.after(0, lambda idx=item_id, va=video_action: self.files_tree.set(idx, 'Estado', f"{(self._t('Comprimiendo video') if hasattr(self, '_t') else 'Comprimiendo video')} ({va})..."))
                        try:
                            result = self.ai.convert_video_format(file_path, item_output_dir, video_action, progress_cb=_video_progress_cb)
                        except Exception as e:
                            msg = ''
                            try:
                                msg = str(e).strip()
                            except Exception:
                                msg = ''
                            if msg:
                                try:
                                    msg = msg[:140]
                                except Exception:
                                    pass
                                try:
                                    self.root.after(0, lambda idx=item_id, m=msg: self.files_tree.set(idx, 'Estado', f"✗ {m}"))
                                    error_displayed = True
                                except Exception:
                                    pass
                            result = None
                    else:
                        err = ''
                        try:
                            vc = getattr(self.ai, 'video_compressor', None)
                            uvc = getattr(self.ai, 'ultra_video_compressor', None)
                            if not ((vc and getattr(vc, 'ffmpeg_available', False)) or (uvc and getattr(uvc, 'ffmpeg_available', False))):
                                err = 'FFmpeg no disponible'
                        except Exception:
                            pass

                        def _try_call(fn):
                            nonlocal err
                            try:
                                return fn()
                            except Exception as e:
                                try:
                                    err = str(e).strip() or err
                                except Exception:
                                    pass
                                return None

                        want_min = str(video_mode or 'max').strip().lower() == 'min'
                        if want_min:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Comprimiendo video (mínima)...') if hasattr(self, '_t') else 'Comprimiendo video (mínima)...')))
                            result = _try_call(lambda: self.ai.compress_video_minimal_compatible(file_path, item_output_dir, progress_cb=_video_progress_cb))
                            if not result:
                                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Reintentando video (IA)...') if hasattr(self, '_t') else 'Reintentando video (IA)...')))
                                result = _try_call(lambda: self.ai.compress_video_normal(file_path, item_output_dir, progress_cb=_video_progress_cb))
                        else:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Comprimiendo video (IA)...') if hasattr(self, '_t') else 'Comprimiendo video (IA)...')))
                            result = _try_call(lambda: self.ai.compress_video_normal(file_path, item_output_dir, progress_cb=_video_progress_cb))
                            if not result:
                                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Reintentando video (mínima)...') if hasattr(self, '_t') else 'Reintentando video (mínima)...')))
                                result = _try_call(lambda: self.ai.compress_video_minimal_compatible(file_path, item_output_dir, progress_cb=_video_progress_cb))

                        if not result:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Reintentando video (mantener codec)...') if hasattr(self, '_t') else 'Reintentando video (mantener codec)...')))
                            result = _try_call(lambda: self.ai.compress_video_keep_codec(file_path, item_output_dir, progress_cb=_video_progress_cb))

                        if (not result) and err:
                            try:
                                msg = str(err).strip()
                            except Exception:
                                msg = ''
                            if msg:
                                try:
                                    msg = msg[:140]
                                except Exception:
                                    pass
                                try:
                                    self.root.after(0, lambda idx=item_id, m=msg: self.files_tree.set(idx, 'Estado', f"✗ {m}"))
                                    error_displayed = True
                                except Exception:
                                    pass

                    if result:
                        try:
                            if item_start_ts is not None:
                                result['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass
                        self.compression_results.append(result)
                        try:
                            self._telemetry_record(result, 'VIDEO')
                        except:
                            pass
                        self._maybe_delete_original(file_path, result, delete_original)
                        orig_s = ''
                        comp_s = ''
                        sp = 0.0
                        try:
                            orig_s = self._format_size(int(result.get('original_size') or 0))
                        except Exception:
                            orig_s = str(result.get('original_size') or '')
                        try:
                            comp_s = self._format_size(int(result.get('compressed_size') or 0))
                        except Exception:
                            comp_s = str(result.get('compressed_size') or '')
                        try:
                            sp = float(result.get('savings_percent') or 0.0)
                        except Exception:
                            sp = 0.0
                        status_txt = f"✓ {sp:.1f}% ({orig_s}→{comp_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                    else:
                        if not error_displayed:
                            self.root.after(0, lambda idx=item_id:
                                           self.files_tree.set(idx, 'Estado', (self._t("✗ Error: compresión de video falló") if hasattr(self, '_t') else "✗ Error: compresión de video falló")))
                elif is_audio:
                    audio_action = 'ai_best'
                    try:
                        v = getattr(self, '_audio_action_var', None)
                        if v is not None:
                            if hasattr(v, 'get'):
                                audio_action = str(v.get() or '').strip()
                            else:
                                audio_action = str(v or '').strip()
                    except Exception:
                        audio_action = 'ai_best'

                    out_pref = None
                    try:
                        if audio_action == 'audio_opus':
                            out_pref = 'opus'
                        elif audio_action == 'audio_mp3':
                            out_pref = 'mp3'
                        elif audio_action == 'audio_ogg':
                            out_pref = 'ogg'
                        elif audio_action == 'audio_aac':
                            out_pref = 'm4a'
                    except Exception:
                        out_pref = None

                    status_suffix = ''
                    try:
                        if out_pref:
                            status_suffix = f" ({out_pref})"
                    except Exception:
                        status_suffix = ''

                    self.root.after(0, lambda idx=item_id, s=status_suffix: self.files_tree.set(idx, 'Estado', f"{(self._t('Comprimiendo audio') if hasattr(self, '_t') else 'Comprimiendo audio')}{s}..."))
                    result = None
                    try:
                        result = self._compress_audio_standalone(file_path, item_output_dir, out_pref_override=out_pref)
                    except Exception:
                        result = None

                    if result:
                        try:
                            if item_start_ts is not None:
                                result['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass
                        self.compression_results.append(result)
                        try:
                            self._telemetry_record(result, 'AUDIO')
                        except Exception:
                            pass
                        self._maybe_delete_original(file_path, result, delete_original)
                        orig_s = ''
                        comp_s = ''
                        sp = 0.0
                        try:
                            orig_s = self._format_size(int(result.get('original_size') or 0))
                        except Exception:
                            orig_s = str(result.get('original_size') or '')
                        try:
                            comp_s = self._format_size(int(result.get('compressed_size') or 0))
                        except Exception:
                            comp_s = str(result.get('compressed_size') or '')
                        try:
                            sp = float(result.get('savings_percent') or 0.0)
                        except Exception:
                            sp = 0.0
                        status_txt = f"✓ {sp:.1f}% ({orig_s}→{comp_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                    else:
                        self.root.after(0, lambda idx=item_id:
                                       self.files_tree.set(idx, 'Estado', (self._t("✗ Error: compresión de audio falló") if hasattr(self, '_t') else "✗ Error: compresión de audio falló")))
                elif file_ext in ('.exe', '.dll'):
                    # Optimización de ejecutables
                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Optimizando (UPX)...') if hasattr(self, '_t') else 'Optimizando (UPX)...')))
                    ok, msg, saved = self._optimize_executable(file_path)

                    original_size = 0
                    compressed_size = 0
                    try:
                        how = str(msg or '').strip().upper()
                    except Exception:
                        how = ''

                    if how == 'NTFS-LZX':
                        # Para NTFS, medir tamaño real en disco (no cambia el tamaño lógico)
                        try:
                            if hasattr(self, '_file_size_on_disk_bytes'):
                                compressed_size = int(self._file_size_on_disk_bytes(file_path) or 0)
                                original_size = int(compressed_size) + int(saved or 0)
                            else:
                                compressed_size = int(os.path.getsize(file_path) or 0)
                                original_size = int(compressed_size) + int(saved or 0)
                        except Exception:
                            compressed_size = 0
                            original_size = int(saved or 0)
                    else:
                        try:
                            original_size = int(os.path.getsize(file_path) or 0) + int(saved or 0)
                            compressed_size = int(original_size) - int(saved or 0)
                        except Exception:
                            original_size = int(saved or 0)
                            compressed_size = 0

                    if ok:
                        savings_percent = (saved / original_size * 100) if original_size > 0 else 0.0

                        rdict = {
                            'success': True,
                            'original_path': file_path,
                            'output_path': file_path,
                            'original_size': original_size,
                            'compressed_size': compressed_size,
                            'bytes_saved': saved,
                            'savings_percent': savings_percent,
                            'compression_ratio': (compressed_size / original_size * 100) if original_size > 0 else 0.0,
                            'format': 'EXE',
                            'method': str(msg or 'UPX')
                        }
                        try:
                            if item_start_ts is not None:
                                rdict['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass
                        self.compression_results.append(rdict)

                        try:
                            self._telemetry_record(rdict, 'EXE')
                        except Exception:
                            pass
                        
                        self._maybe_delete_original(file_path, rdict, delete_original)

                        orig_s = ''
                        comp_s = ''
                        try:
                            orig_s = self._format_size(int(original_size or 0))
                        except Exception:
                            orig_s = str(original_size)
                        try:
                            comp_s = self._format_size(int(compressed_size or 0))
                        except Exception:
                            comp_s = str(compressed_size)
                        status_txt = f"✓ {savings_percent:.1f}% ({orig_s}→{comp_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                    else:
                        self.root.after(0, lambda idx=item_id, m=msg:
                                       self.files_tree.set(idx, 'Estado', f"✗ {m}"))

                elif is_document:
                    doc_action = 'ai_best'
                    try:
                        v = getattr(self, '_document_action_var', None)
                        if v is not None:
                            if hasattr(v, 'get'):
                                doc_action = str(v.get() or '').strip()
                            else:
                                doc_action = str(v or '').strip()
                    except Exception:
                        doc_action = 'ai_best'

                    force_ultra = (doc_action == 'doc_ultra')
                    force_pdf = (doc_action == 'doc_pdf')
                    force_djvu = (doc_action == 'doc_djvu')

                    env_prev = {}
                    try:
                        for k in ('ULTRA_PDF_FORCE_DJVU', 'ULTRA_PDF_TO_DJVU'):
                            env_prev[k] = os.environ.get(k)
                    except Exception:
                        env_prev = {}
                    try:
                        if force_djvu:
                            os.environ['ULTRA_PDF_FORCE_DJVU'] = '1'
                            os.environ['ULTRA_PDF_TO_DJVU'] = '1'
                        elif force_pdf:
                            os.environ['ULTRA_PDF_FORCE_DJVU'] = '0'
                            os.environ['ULTRA_PDF_TO_DJVU'] = '0'
                    except Exception:
                        pass

                    print("Usando compresión EXTREMA de documentos con IA")
                    result = self.ai.compress_document_extreme(file_path, item_output_dir)

                    try:
                        for k, v in (env_prev or {}).items():
                            if v is None:
                                try:
                                    if k in os.environ:
                                        del os.environ[k]
                                except Exception:
                                    pass
                            else:
                                try:
                                    os.environ[k] = v
                                except Exception:
                                    pass
                    except Exception:
                        pass

                    if result and (force_pdf or force_djvu):
                        try:
                            base_name = Path(file_path).stem
                        except Exception:
                            base_name = os.path.splitext(os.path.basename(file_path))[0]
                        desired_ext = '.pdf' if force_pdf else '.djvu'
                        desired_path = os.path.join(item_output_dir, f"{base_name}_OPTIMIZED{desired_ext}")
                        try:
                            if os.path.isfile(desired_path):
                                result['output_path'] = desired_path
                                try:
                                    result['compressed_size'] = int(os.path.getsize(desired_path) or 0)
                                except Exception:
                                    pass
                                try:
                                    orig = int(result.get('original_size') or 0)
                                    out = int(result.get('compressed_size') or 0)
                                    result['bytes_saved'] = max(0, orig - out)
                                    result['savings_percent'] = (result['bytes_saved'] / orig * 100.0) if orig > 0 else 0.0
                                    result['compression_ratio'] = (out / orig * 100.0) if orig > 0 else 0.0
                                except Exception:
                                    pass
                                try:
                                    result['format'] = desired_ext.lstrip('.').upper()
                                except Exception:
                                    pass
                        except Exception:
                            pass

                    if result and force_ultra:
                        try:
                            base_name = Path(file_path).stem
                        except Exception:
                            base_name = os.path.splitext(os.path.basename(file_path))[0]
                        ultra_path = os.path.join(item_output_dir, f"{base_name}_OPTIMIZED.ultra")
                        if not os.path.isfile(ultra_path):
                            payload_path = None
                            try:
                                payload_path = str(result.get('output_path') or '').strip()
                            except Exception:
                                payload_path = None
                            if payload_path and os.path.isfile(payload_path) and (not payload_path.lower().endswith('.ultra')):
                                try:
                                    with open(payload_path, 'rb') as f:
                                        payload = f.read()
                                except Exception:
                                    payload = None
                                try:
                                    ultra_path = self._unique_output_path(item_output_dir, os.path.basename(ultra_path))
                                except Exception:
                                    pass

                                ok = False
                                try:
                                    ext = os.path.splitext(payload_path)[1].lower() or '.bin'
                                except Exception:
                                    ext = '.bin'
                                try:
                                    if hasattr(self.ai, '_ultra_pack_file_to_path_rust'):
                                        ok = bool(self.ai._ultra_pack_file_to_path_rust(payload_path, ultra_path, {'e': ext}))
                                except Exception:
                                    ok = False

                                if (not ok) and payload:
                                    try:
                                        ultra_bytes = self.ai._ultra_pack_bytes(payload, {'e': ext})
                                    except Exception:
                                        ultra_bytes = None
                                    if ultra_bytes:
                                        try:
                                            with open(ultra_path, 'wb') as f:
                                                f.write(ultra_bytes)
                                        except Exception:
                                            pass

                        if os.path.isfile(ultra_path):
                            try:
                                result['output_path'] = ultra_path
                                try:
                                    out = int(os.path.getsize(ultra_path) or 0)
                                    result['compressed_size'] = out
                                except Exception:
                                    out = int(result.get('compressed_size') or 0)
                                try:
                                    orig = int(result.get('original_size') or 0)
                                    result['bytes_saved'] = max(0, orig - out)
                                    result['savings_percent'] = (result['bytes_saved'] / orig * 100.0) if orig > 0 else 0.0
                                    result['compression_ratio'] = (out / orig * 100.0) if orig > 0 else 0.0
                                except Exception:
                                    pass
                                try:
                                    result['format'] = 'ULTRA'
                                except Exception:
                                    pass
                                try:
                                    result['method'] = 'DOCUMENTO-ULTRA'
                                except Exception:
                                    pass
                            except Exception:
                                pass

                    if result:
                        try:
                            if file_ext in ('.zip', '.rar', '.7z', '.tar', '.gz') or file_ext in game_like_ext:
                                rep = self._game_inverse_report_text(file_path)
                                if rep:
                                    result['analysis_report'] = rep
                        except Exception:
                            pass
                        try:
                            if item_start_ts is not None:
                                result['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass
                        self.compression_results.append(result)
                        try:
                            self._telemetry_record(result, 'DOCUMENT')
                        except:
                            pass
                        orig_s = ''
                        comp_s = ''
                        sp = 0.0
                        try:
                            orig_s = self._format_size(int(result.get('original_size') or 0))
                        except Exception:
                            orig_s = str(result.get('original_size') or '')
                        try:
                            comp_s = self._format_size(int(result.get('compressed_size') or 0))
                        except Exception:
                            comp_s = str(result.get('compressed_size') or '')
                        try:
                            sp = float(result.get('savings_percent') or 0.0)
                        except Exception:
                            sp = 0.0
                        status_txt = f"✓ {sp:.1f}% ({orig_s}→{comp_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                    else:
                        self.root.after(0, lambda idx=item_id:
                                       self.files_tree.set(idx, 'Estado', (self._t("✗ Error: compresión de documento falló") if hasattr(self, '_t') else "✗ Error: compresión de documento falló")))
                else:
                    result = None
                    if is_image:
                        image_action = 'ai_best'
                        try:
                            v = getattr(self, '_image_action_var', None)
                            if v is not None:
                                if hasattr(v, 'get'):
                                    image_action = str(v.get() or '').strip()
                                else:
                                    image_action = str(v or '').strip()
                        except Exception:
                            image_action = 'ai_best'

                        img_fmt = None
                        try:
                            if image_action == 'img_webp':
                                img_fmt = 'WEBP'
                            elif image_action == 'img_jpeg':
                                img_fmt = 'JPEG'
                            elif image_action == 'img_png':
                                img_fmt = 'PNG'
                        except Exception:
                            img_fmt = None

                        try:
                            if image_action == 'img_ico':
                                result = self._compress_image_to_ico_result(file_path)
                            elif img_fmt:
                                result = self.ai.compress_image_to_format(file_path, img_fmt)
                            else:
                                result = self.ai.analyze_and_compress_experimental(file_path)
                        except Exception:
                            result = None

                    if result:
                        base_name = os.path.splitext(os.path.basename(file_path))[0]
                        output_path = self._unique_output_path(item_output_dir, f"{base_name}_ultra.{result['format'].lower()}")

                        with open(output_path, 'wb') as f:
                            f.write(result['data'])

                        result['original_path'] = file_path
                        result['output_path'] = output_path
                        try:
                            if item_start_ts is not None:
                                result['compression_time'] = float(time.time() - item_start_ts)
                        except Exception:
                            pass

                        self.compression_results.append(result)

                        try:
                            self._telemetry_record(result, 'IMAGE')
                        except:
                            pass

                        self._maybe_delete_original(file_path, result, delete_original)

                        orig_s = ''
                        comp_s = ''
                        sp = 0.0
                        try:
                            orig_s = self._format_size(int(result.get('original_size') or 0))
                        except Exception:
                            orig_s = str(result.get('original_size') or '')
                        try:
                            comp_s = self._format_size(int(result.get('compressed_size') or 0))
                        except Exception:
                            comp_s = str(result.get('compressed_size') or '')
                        try:
                            sp = float(result.get('savings_percent') or 0.0)
                        except Exception:
                            sp = 0.0
                        status_txt = f"✓ {sp:.1f}% ({orig_s}→{comp_s})"
                        self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                    else:
                        if is_image:
                            self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('✗ No se pudo comprimir imagen') if hasattr(self, '_t') else '✗ No se pudo comprimir imagen')))
                        else:
                            seven = self._find_7z_exe()
                            if not seven:
                                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('✗ No se pudo comprimir') if hasattr(self, '_t') else '✗ No se pudo comprimir')))
                            else:
                                self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('Empaquetando (7z)...') if hasattr(self, '_t') else 'Empaquetando (7z)...')))
                                try:
                                    original_size = int(os.path.getsize(file_path) or 0)
                                except Exception:
                                    original_size = 0
                                base = os.path.splitext(os.path.basename(file_path))[0] or 'archivo'
                                out_path = self._unique_output_path(item_output_dir, f"{base}.7z")
                                try:
                                    cmd = [seven, 'a', '-t7z', out_path, os.path.basename(file_path), '-mx=9', '-m0=lzma2', '-mmt=on', '-bb0', '-ms=on']
                                    subprocess.run(cmd, cwd=os.path.dirname(os.path.normpath(file_path)), check=True, capture_output=True, stdin=subprocess.DEVNULL)
                                    try:
                                        compressed_size = int(os.path.getsize(out_path) or 0)
                                    except Exception:
                                        compressed_size = 0
                                    bytes_saved = max(0, original_size - compressed_size)
                                    savings_percent = (bytes_saved / original_size * 100) if original_size > 0 else 0.0
                                    compression_ratio = (compressed_size / original_size) * 100 if original_size > 0 else 0.0
                                    rdict = {
                                        'success': True,
                                        'original_path': file_path,
                                        'output_path': out_path,
                                        'original_size': original_size,
                                        'compressed_size': compressed_size,
                                        'bytes_saved': bytes_saved,
                                        'savings_percent': savings_percent,
                                        'compression_ratio': compression_ratio,
                                        'format': '7Z',
                                        'method': 'PACK-FILE'
                                    }
                                    try:
                                        if item_start_ts is not None:
                                            rdict['compression_time'] = float(time.time() - item_start_ts)
                                    except Exception:
                                        pass
                                    try:
                                        if file_ext in game_like_ext:
                                            rep = self._game_inverse_report_text(file_path)
                                            if rep:
                                                rdict['analysis_report'] = rep
                                    except Exception:
                                        pass
                                    self.compression_results.append(rdict)
                                    try:
                                        self._telemetry_record(rdict, 'PACK')
                                    except Exception:
                                        pass
                                    self._maybe_delete_original(file_path, rdict, delete_original)
                                    orig_s = ''
                                    comp_s = ''
                                    try:
                                        orig_s = self._format_size(int(original_size or 0))
                                    except Exception:
                                        orig_s = str(original_size)
                                    try:
                                        comp_s = self._format_size(int(compressed_size or 0))
                                    except Exception:
                                        comp_s = str(compressed_size)
                                    status_txt = f"✓ {savings_percent:.1f}% ({orig_s}→{comp_s})"
                                    self.root.after(0, lambda idx=item_id, st=status_txt: self.files_tree.set(idx, 'Estado', st))
                                except Exception:
                                    self.root.after(0, lambda idx=item_id: self.files_tree.set(idx, 'Estado', (self._t('✗ Error empaquetando') if hasattr(self, '_t') else '✗ Error empaquetando')))
            except Exception as e:
                error_msg = f"Error: {str(e)[:20]}"
                self.root.after(0, lambda idx=item_id, msg=error_msg:
                               self.files_tree.set(idx, 'Estado', msg))
            finally:
                try:
                    self.root.after(0, self._progress_pulse_stop)
                except Exception:
                    pass
                try:
                    self.root.after(0, lambda p=next_p: self.progress.config(value=p))
                except Exception:
                    pass

                eta2 = ''
                try:
                    completed = int(i + 1)
                    if start_ts is not None and total_files > 0 and completed > 0 and completed < total_files:
                        elapsed = max(0.0, float(time.time() - start_ts))
                        avg = elapsed / float(completed)
                        remaining = max(0.0, avg * float(total_files - completed))
                        rs = int(round(remaining))
                        h = rs // 3600
                        m = (rs % 3600) // 60
                        s = rs % 60
                        if h > 0:
                            eta2 = f" - ETA {h:02d}:{m:02d}:{s:02d}"
                        else:
                            eta2 = f" - ETA {m:02d}:{s:02d}"
                except Exception:
                    eta2 = ''
                try:
                    self.root.after(0, lambda c=i+1, t=total_files, e=eta2: self.progress_label.config(text=(self._t(f"Procesando {c}/{t}{e}") if hasattr(self, '_t') else f"Procesando {c}/{t}{e}")))
                except Exception:
                    pass

        self.root.after(0, self._compression_complete)

    def _compression_complete(self):
        self.progress.config(value=100)
        self.progress_label.config(text=(self._t("¡Compresión experimental completada!") if hasattr(self, '_t') else "¡Compresión experimental completada!"))

        # Normalizar resultados para evitar KeyError en UI/export.
        for r in self.compression_results:
            try:
                if 'bytes_saved' not in r:
                    try:
                        r['bytes_saved'] = max(0, r.get('original_size', 0) - r.get('compressed_size', 0))
                    except:
                        r['bytes_saved'] = 0

                if 'savings_percent' not in r:
                    try:
                        if r.get('original_size', 0) > 0:
                            r['savings_percent'] = (r['bytes_saved'] / r['original_size']) * 100
                        else:
                            r['savings_percent'] = 0.0
                    except:
                        r['savings_percent'] = 0.0

                if 'compression_ratio' not in r:
                    try:
                        if r.get('original_size', 0) > 0:
                            r['compression_ratio'] = (r.get('compressed_size', 0) / r['original_size']) * 100
                        else:
                            r['compression_ratio'] = 0.0
                    except:
                        r['compression_ratio'] = 0.0

                if 'format' not in r:
                    try:
                        op = r.get('output_path') or ''
                        r['format'] = os.path.splitext(op)[1].lstrip('.').upper() if op else 'N/A'
                    except:
                        r['format'] = 'N/A'

                if 'method' not in r:
                    try:
                        r['method'] = r.get('technique', 'Unknown')
                    except:
                        r['method'] = 'Unknown'
            except:
                pass

        try:
            for r in list(self.compression_results or []):
                try:
                    if not isinstance(r, dict):
                        continue
                except Exception:
                    continue
                try:
                    if ('success' in r) and (not bool(r.get('success'))):
                        continue
                except Exception:
                    pass
                op = ''
                try:
                    op = str(r.get('output_path') or '').strip()
                except Exception:
                    op = ''
                if not op:
                    continue
                meta = {}
                try:
                    meta = {
                        'original_path': r.get('original_path'),
                        'format': r.get('format'),
                        'method': r.get('method'),
                        'original_size': r.get('original_size'),
                        'compressed_size': r.get('compressed_size'),
                    }
                except Exception:
                    meta = {}
                try:
                    self._recent_files_add(op, meta=meta)
                except Exception:
                    pass
            try:
                if hasattr(self, '_recent_files_save_now'):
                    self._recent_files_save_now()
            except Exception:
                pass
        except Exception:
            pass

        self.update_summary()
        self.update_results_display()

        self.compress_btn.config(state="normal")

        total_saved = sum(r['bytes_saved'] for r in self.compression_results)
        messagebox.showinfo("Experimental Completado",
                          f"Se procesaron {len(self.compression_results)} archivos\n"
                          f"Ahorro total experimental: {self._format_size(total_saved)}")

        try:
            self.root.after(50, self._process_open_location_queue)
        except Exception:
            pass

        self.ai.save_all_data()

    def update_summary(self):
        self.summary_text.delete(1.0, 'end')

        if not self.compression_results:
            self.summary_text.insert('end', "No hay resultados experimentales")
            return

        total_original = sum(r['original_size'] for r in self.compression_results)
        total_compressed = sum(r['compressed_size'] for r in self.compression_results)
        total_saved = total_original - total_compressed

        # Calcular ratio promedio evitando KeyError
        ratios = []
        methods = []
        for r in self.compression_results:
            if 'compression_ratio' in r:
                ratios.append(r['compression_ratio'])
            else:
                # Calcular ratio si no existe
                ratio = (r['compressed_size'] / r['original_size']) * 100
                ratios.append(ratio)

            # Obtener método
            if 'method' in r:
                methods.append(r['method'])
            else:
                methods.append(r.get('technique', 'Unknown'))

        avg_ratio = sum(ratios) / len(ratios) if ratios else 0
        unique_methods = len(set(methods))

        summary = f"""
Resultados Experimentales:
Archivos: {len(self.compression_results)}
Original: {self._format_size(total_original)}
Comprimido: {self._format_size(total_compressed)}
Ahorro: {self._format_size(total_saved)}
Reducción: {100-avg_ratio:.1f}%
Técnicas usadas: {unique_methods}
"""
        self.summary_text.insert('end', summary)

        try:
            for r in self.compression_results:
                rep = r.get('analysis_report')
                if not rep:
                    continue
                try:
                    name = os.path.basename(r.get('original_path') or '')
                except Exception:
                    name = ''
                self.summary_text.insert('end', f"\n--- IA (Juego): {name} ---\n")
                self.summary_text.insert('end', rep + "\n")
        except Exception:
            pass

    def update_results_display(self):
        try:
            if not hasattr(self, 'results_tree') or self.results_tree is None:
                return
        except Exception:
            return

        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        for i, result in enumerate(self.compression_results):
            try:
                ratio = result['compression_ratio']
            except:
                try:
                    ratio = (result['compressed_size'] / result['original_size']) * 100
                except:
                    ratio = 0.0
            self.results_tree.insert('', 'end', iid=str(i),
                                   text=str(i+1),
                                   values=(
                                       os.path.basename(result['original_path']),
                                       self._format_size(result['original_size']),
                                       self._format_size(result['compressed_size']),
                                       f"{ratio:.1f}%",
                                       f"{result['savings_percent']:.1f}%",
                                       result['format'],
                                       result['method'][:30]
                                   ))

    def update_ai_stats(self):
        # Actualizar estadísticas de IA
        pass

    def export_stats(self):
        """Exporta estadísticas a CSV"""
        if not self.compression_results:
            messagebox.showwarning("Sin datos", "No hay resultados para exportar")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )

        if filename:
            import csv
            with open(filename, 'w', newline='') as csvfile:
                fieldnames = ['Imagen', 'Original', 'Comprimido', 'Ratio', 'Ahorro', 'Formato', 'Técnica']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for result in self.compression_results:
                    try:
                        ratio = result['compression_ratio']
                    except:
                        try:
                            ratio = (result['compressed_size'] / result['original_size']) * 100
                        except:
                            ratio = 0.0
                    writer.writerow({
                        'Imagen': os.path.basename(result['original_path']),
                        'Original': result['original_size'],
                        'Comprimido': result['compressed_size'],
                        'Ratio': f"{ratio:.1f}%",
                        'Ahorro': f"{result['savings_percent']:.1f}%",
                        'Formato': result['format'],
                        'Técnica': result['method']
                    })

            messagebox.showinfo("Exportado", f"Estadísticas exportadas a {filename}")
