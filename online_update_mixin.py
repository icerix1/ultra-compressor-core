import json
import os
import hashlib
import shutil
import sys
import threading
import time
import urllib.parse
import urllib.request
import zipfile


class OnlineUpdateMixin:
    def _online_update_init(self):
        self._online_update_enable = False
        self._online_update_urls = []
        self._online_update_interval_seconds = 600
        try:
            self._online_update_enable = str(os.environ.get('ULTRA_ONLINE_UPDATE_ENABLE', '0')).strip().lower() in ('1', 'true', 'yes', 'on')
        except:
            self._online_update_enable = False
        try:
            base = getattr(self, '_telemetry_interval_seconds', 600)
            self._online_update_interval_seconds = int(float(os.environ.get('ULTRA_ONLINE_UPDATE_INTERVAL_SECONDS', str(base)) or str(base)))
        except:
            try:
                self._online_update_interval_seconds = int(getattr(self, '_telemetry_interval_seconds', 600) or 600)
            except:
                self._online_update_interval_seconds = 600
        if self._online_update_interval_seconds < 60:
            self._online_update_interval_seconds = 60
        try:
            raw_urls = str(os.environ.get('ULTRA_ONLINE_UPDATE_URLS', '') or '').strip()
            if raw_urls:
                self._online_update_urls = [u.strip() for u in raw_urls.split(',') if u.strip()]
        except:
            self._online_update_urls = []

        self._app_update_enable = False
        self._app_update_manifest_url = ''
        self._app_update_autocheck = False
        self._app_update_in_progress = False
        self._app_update_last_check_ts = 0.0
        self._app_update_interval_seconds = 6 * 60 * 60
        try:
            self._app_update_enable = str(os.environ.get('ULTRA_APP_UPDATE_ENABLE', '1')).strip().lower() in ('1', 'true', 'yes', 'on')
        except Exception:
            self._app_update_enable = False
        try:
            if not bool(getattr(sys, 'frozen', False)):
                self._app_update_enable = False
        except Exception:
            pass
        try:
            self._app_update_manifest_url = str(os.environ.get('ULTRA_APP_UPDATE_MANIFEST_URL', '') or '').strip()
        except Exception:
            self._app_update_manifest_url = ''
        if not self._app_update_manifest_url:
            self._app_update_manifest_url = 'https://icerix1.github.io/portal-empresarial/apps/UltraCompressorApp/latest.json'
        try:
            self._app_update_autocheck = str(os.environ.get('ULTRA_APP_UPDATE_AUTOCHECK', '1')).strip().lower() in ('1', 'true', 'yes', 'on')
        except Exception:
            self._app_update_autocheck = False
        try:
            self._app_update_interval_seconds = int(float(os.environ.get('ULTRA_APP_UPDATE_INTERVAL_SECONDS', str(self._app_update_interval_seconds)) or str(self._app_update_interval_seconds)))
        except Exception:
            self._app_update_interval_seconds = 6 * 60 * 60
        if self._app_update_interval_seconds < 5 * 60:
            self._app_update_interval_seconds = 5 * 60

    def _online_update_schedule(self):
        try:
            if not self._online_update_enable:
                return
            if not self._online_update_urls:
                return
            ms = int(self._online_update_interval_seconds * 1000)
            if ms < 60_000:
                ms = 60_000
            self.root.after(ms, self._online_update_tick)
        except:
            pass

    def _online_update_tick(self):
        try:
            if not self._online_update_enable:
                return
            if not self._online_update_urls:
                return

            def _worker(urls):
                sources = []

                allowed_exts = ['.json', '.pdf']
                try:
                    raw_exts = str(os.environ.get('ULTRA_ONLINE_GITHUB_EXTS', '') or '').strip()
                    if raw_exts:
                        allowed_exts = [e.strip().lower() for e in raw_exts.split(',') if e.strip()]
                except:
                    allowed_exts = ['.json', '.pdf']

                max_bytes = 10 * 1024 * 1024
                try:
                    max_bytes = int(float(os.environ.get('ULTRA_ONLINE_GITHUB_MAX_BYTES', str(max_bytes)) or str(max_bytes)))
                except:
                    max_bytes = 10 * 1024 * 1024
                if max_bytes < 16 * 1024:
                    max_bytes = 16 * 1024

                def _fetch_json(u):
                    try:
                        req = urllib.request.Request(u, headers={'User-Agent': 'UltraIA/1.0'})
                        with urllib.request.urlopen(req, timeout=10) as r:
                            data = r.read(max_bytes)
                        try:
                            return json.loads(data.decode('utf-8', errors='ignore') or '{}')
                        except:
                            return None
                    except:
                        return None

                def _fetch_text(u):
                    try:
                        req = urllib.request.Request(u, headers={'User-Agent': 'UltraIA/1.0'})
                        with urllib.request.urlopen(req, timeout=10) as r:
                            data = r.read(max_bytes)
                        try:
                            return data.decode('utf-8', errors='ignore')
                        except:
                            return ''
                    except:
                        return ''

                def _fetch_bytes(u):
                    try:
                        req = urllib.request.Request(u, headers={'User-Agent': 'UltraIA/1.0'})
                        with urllib.request.urlopen(req, timeout=20) as r:
                            return r.read(max_bytes)
                    except:
                        return b''

                def _analyze_pdf_bytes(pdf_b):
                    info = {}
                    try:
                        info['bytes'] = int(len(pdf_b) or 0)
                    except:
                        info['bytes'] = 0
                    try:
                        import fitz
                    except Exception:
                        fitz = None
                    if fitz is None:
                        try:
                            info['fitz'] = False
                        except:
                            pass
                        return info
                    try:
                        doc = fitz.open(stream=(pdf_b if isinstance(pdf_b, (bytes, bytearray)) else b''), filetype='pdf')
                    except:
                        return info
                    try:
                        info['fitz'] = True
                    except:
                        pass
                    try:
                        info['pages'] = int(getattr(doc, 'page_count', 0) or 0)
                    except:
                        info['pages'] = 0
                    text_len = 0
                    img_count = 0
                    try:
                        limit = min(int(info.get('pages') or 0), 3)
                    except:
                        limit = 3
                    for i in range(0, max(0, limit)):
                        try:
                            p = doc.load_page(i)
                        except:
                            continue
                        try:
                            t = p.get_text('text')
                            text_len += int(len(t) or 0)
                        except:
                            pass
                        try:
                            img_count += int(len(p.get_images(full=True) or []) or 0)
                        except:
                            pass
                    try:
                        info['text_len_sample'] = int(text_len)
                    except:
                        pass
                    try:
                        info['images_sample'] = int(img_count)
                    except:
                        pass
                    try:
                        doc.close()
                    except:
                        pass
                    return info

                def _github_expand_repo(repo_url, allowed_exts_local):
                    out = []
                    try:
                        pu = urllib.parse.urlparse(repo_url)
                        if str(pu.netloc or '').lower() != 'github.com':
                            return out
                        parts = [p for p in str(pu.path or '').split('/') if p]
                        if len(parts) < 2:
                            return out
                        owner = parts[0]
                        repo = parts[1]
                        base_api = f"https://api.github.com/repos/{owner}/{repo}/contents"
                        paths = ['', 'presets', 'data', 'configs']
                        for pth in paths:
                            api = base_api + (('/' + pth) if pth else '')
                            req = urllib.request.Request(api, headers={'User-Agent': 'UltraIA/1.0'})
                            try:
                                with urllib.request.urlopen(req, timeout=10) as r:
                                    data = r.read(1024 * 1024)
                            except:
                                continue
                            try:
                                listing = json.loads(data.decode('utf-8', errors='ignore') or 'null')
                            except:
                                listing = None
                            if isinstance(listing, dict):
                                listing = [listing]
                            if not isinstance(listing, list):
                                continue
                            for it in listing:
                                if not isinstance(it, dict):
                                    continue
                                try:
                                    if str(it.get('type') or '').lower() != 'file':
                                        continue
                                except:
                                    continue
                                name = ''
                                try:
                                    name = str(it.get('name') or '')
                                except:
                                    name = ''
                                allow = False
                                try:
                                    nl = name.lower()
                                    for ex in (allowed_exts_local or []):
                                        exl = str(ex or '').strip().lower()
                                        if exl and nl.endswith(exl):
                                            allow = True
                                            break
                                except:
                                    allow = False
                                if not allow:
                                    continue
                                dl = ''
                                try:
                                    dl = str(it.get('download_url') or '')
                                except:
                                    dl = ''
                                if not dl:
                                    continue

                                try:
                                    sz = int(it.get('size') or 0)
                                except:
                                    sz = 0
                                if sz and sz > max_bytes:
                                    continue
                                out.append(dl)
                                if len(out) >= 20:
                                    return out
                    except:
                        return out
                    return out

                expanded = []
                for u in urls:
                    try:
                        su = str(u).strip()
                    except:
                        continue
                    if not su:
                        continue
                    if not (su.lower().startswith('https://') or su.lower().startswith('http://')):
                        continue
                    try:
                        pu = urllib.parse.urlparse(su)
                    except:
                        pu = None
                    if pu is not None and str(pu.netloc or '').lower() == 'github.com':
                        expanded.extend(_github_expand_repo(su, allowed_exts))
                    else:
                        expanded.append(su)

                seen = set()
                expanded2 = []
                for u in expanded:
                    if u in seen:
                        continue
                    seen.add(u)
                    expanded2.append(u)
                    if len(expanded2) >= 30:
                        break

                for u in expanded2:
                    try:
                        ul = str(u).lower()
                        if ul.endswith('.json'):
                            obj = _fetch_json(u)
                            if obj is None:
                                raise RuntimeError('invalid json')
                            sources.append({'url': u, 'kind': 'json', 'data': obj})
                            obj2 = obj
                        elif ul.endswith('.txt') or ul.endswith('.md'):
                            txt = _fetch_text(u)
                            if txt is None:
                                txt = ''
                            sources.append({'url': u, 'kind': 'text', 'data': txt})
                            obj2 = txt
                        elif ul.endswith('.pdf'):
                            b = _fetch_bytes(u)
                            if not b:
                                raise RuntimeError('empty pdf')
                            meta = _analyze_pdf_bytes(b)
                            sources.append({'url': u, 'kind': 'pdf', 'data': meta})
                            obj2 = meta
                        else:
                            continue
                        try:
                            n = 0
                            if isinstance(obj2, dict):
                                n = len(obj2)
                            elif isinstance(obj2, list):
                                n = len(obj2)
                            else:
                                n = int(len(str(obj2) or ''))
                            print(f"ONLINE_UPDATE: ok url={u} items={n}")
                        except:
                            pass
                    except Exception as e:
                        try:
                            print(f"ONLINE_UPDATE: fail url={u} err={str(e)[:120]}")
                        except:
                            pass

                if sources:
                    try:
                        self.ai.online_presets = {'ts': time.time(), 'sources': sources}
                    except:
                        pass

                    try:
                        if hasattr(self, 'ai') and self.ai and hasattr(self.ai, 'register_online_presets'):
                            self.ai.register_online_presets(self.ai.online_presets)
                    except:
                        pass

            threading.Thread(target=_worker, args=(list(self._online_update_urls),), daemon=True).start()
        except:
            pass
        try:
            self._online_update_schedule()
        except:
            pass

    def _app_version_string(self):
        try:
            v = str(os.environ.get('ULTRA_APP_VERSION', '') or '').strip()
        except Exception:
            v = ''
        if v:
            return v
        try:
            v = str(getattr(self, 'APP_VERSION', '') or '').strip()
        except Exception:
            v = ''
        if v:
            return v
        try:
            v = str(getattr(self, '__version__', '') or '').strip()
        except Exception:
            v = ''
        if v:
            return v
        return '0.0.0'

    @staticmethod
    def _app_parse_version(v):
        try:
            s = str(v or '').strip()
        except Exception:
            s = ''
        if not s:
            return (0, 0, 0, '')
        t = s
        if t.lower().startswith('v') and len(t) > 1:
            t = t[1:]
        suffix = ''
        core = t
        try:
            for sep in ('+', '-'):
                if sep in core:
                    core, suffix = core.split(sep, 1)
                    break
        except Exception:
            core = t
            suffix = ''
        nums = []
        for part in str(core).replace('_', '.').split('.'):
            part = str(part or '').strip()
            if not part:
                continue
            try:
                nums.append(int(part))
            except Exception:
                break
        while len(nums) < 3:
            nums.append(0)
        if len(nums) > 3:
            nums = nums[:3]
        return (nums[0], nums[1], nums[2], str(suffix or ''))

    def _app_is_newer_version(self, remote_v, local_v):
        rv = self._app_parse_version(remote_v)
        lv = self._app_parse_version(local_v)
        try:
            if rv[:3] != lv[:3]:
                return rv[:3] > lv[:3]
        except Exception:
            pass
        try:
            rs = str(rv[3] or '')
            ls = str(lv[3] or '')
        except Exception:
            rs = ''
            ls = ''
        if not rs and ls:
            return True
        return False

    def _app_update_schedule(self):
        try:
            if not self._app_update_enable or not self._app_update_manifest_url:
                return
            if not self._app_update_autocheck:
                return
            first = False
            try:
                first = float(getattr(self, '_app_update_last_check_ts', 0.0) or 0.0) <= 0.0
            except Exception:
                first = True

            if first:
                ms = 20_000
                try:
                    ms = int(float(os.environ.get('ULTRA_APP_UPDATE_STARTUP_DELAY_MS', str(ms)) or str(ms)))
                except Exception:
                    ms = 20_000
                if ms < 2_000:
                    ms = 2_000
            else:
                ms = int(self._app_update_interval_seconds * 1000)
                if ms < 300_000:
                    ms = 300_000
            if hasattr(self, 'root') and self.root is not None:
                self.root.after(ms, self._app_update_tick)
        except Exception:
            pass

    def _app_update_tick(self):
        try:
            if not self._app_update_enable or not self._app_update_manifest_url:
                return
        except Exception:
            return
        try:
            self._app_update_check_async(manual=False)
        except Exception:
            pass
        try:
            self._app_update_schedule()
        except Exception:
            pass

    def _app_update_check_async(self, manual=False):
        try:
            if not self._app_update_enable or not self._app_update_manifest_url:
                return False
            if self._app_update_in_progress:
                return False
        except Exception:
            return False

        def _worker(url, manual_local):
            try:
                try:
                    self._app_update_in_progress = True
                except Exception:
                    pass

                max_bytes = 50 * 1024 * 1024
                try:
                    max_bytes = int(float(os.environ.get('ULTRA_APP_UPDATE_MAX_BYTES', str(max_bytes)) or str(max_bytes)))
                except Exception:
                    max_bytes = 50 * 1024 * 1024
                if max_bytes < 2 * 1024 * 1024:
                    max_bytes = 2 * 1024 * 1024

                req = urllib.request.Request(str(url), headers={'User-Agent': 'UltraIA/1.0'})
                with urllib.request.urlopen(req, timeout=15) as r:
                    data = r.read(max_bytes)
                try:
                    manifest = json.loads((data or b'{}').decode('utf-8', errors='ignore') or '{}')
                except Exception:
                    manifest = None

                if not isinstance(manifest, dict):
                    if manual_local:
                        self._app_update_ui_notify("No pude leer el manifest de actualización.")
                    return

                remote_version = ''
                try:
                    remote_version = str(manifest.get('version') or '').strip()
                except Exception:
                    remote_version = ''
                local_version = self._app_version_string()

                if not remote_version:
                    if manual_local:
                        self._app_update_ui_notify("El manifest no tiene 'version'.")
                    return

                if not self._app_is_newer_version(remote_version, local_version):
                    if manual_local:
                        self._app_update_ui_notify(f"Ya estás en la última versión ({local_version}).")
                    return

                pkg = None
                try:
                    pkg = manifest.get('package')
                except Exception:
                    pkg = None
                if not isinstance(pkg, dict):
                    if manual_local:
                        self._app_update_ui_notify("El manifest no tiene 'package'.")
                    return

                pkg_url = ''
                pkg_sha = ''
                try:
                    pkg_url = str(pkg.get('url') or '').strip()
                except Exception:
                    pkg_url = ''
                try:
                    pkg_sha = str(pkg.get('sha256') or '').strip().lower()
                except Exception:
                    pkg_sha = ''

                if not pkg_url:
                    if manual_local:
                        self._app_update_ui_notify("El manifest no tiene 'package.url'.")
                    return

                notes = ''
                try:
                    notes = str(manifest.get('notes') or '').strip()
                except Exception:
                    notes = ''

                ok = self._app_update_ui_confirm(remote_version, notes)
                if not ok:
                    return

                self._app_update_download_and_apply(pkg_url, pkg_sha, remote_version)
            except Exception as e:
                if manual_local:
                    self._app_update_ui_notify(f"Error buscando updates: {str(e)[:180]}")
            finally:
                try:
                    self._app_update_last_check_ts = time.time()
                except Exception:
                    pass
                try:
                    self._app_update_in_progress = False
                except Exception:
                    pass

        threading.Thread(target=_worker, args=(self._app_update_manifest_url, bool(manual)), daemon=True).start()
        return True

    def _app_update_ui_notify(self, msg):
        try:
            import tkinter.messagebox as messagebox
        except Exception:
            messagebox = None
        if messagebox is None:
            return
        try:
            if hasattr(self, 'root') and self.root is not None:
                self.root.after(0, lambda: messagebox.showinfo("Actualización", str(msg or '')))
        except Exception:
            pass

    def _app_update_ui_confirm(self, remote_version, notes):
        try:
            silent = str(os.environ.get('ULTRA_APP_UPDATE_SILENT', '') or '').strip().lower() in ('1', 'true', 'yes', 'on')
        except Exception:
            silent = False
        if silent:
            return True
        try:
            import tkinter.messagebox as messagebox
        except Exception:
            messagebox = None
        if messagebox is None:
            return False
        msg = f"Hay una actualización disponible: {remote_version}\n\n¿Actualizar ahora?"
        if notes:
            msg = msg + f"\n\n{notes}"
        out = {'v': None}

        def _ask():
            try:
                out['v'] = bool(messagebox.askyesno("Actualización", msg))
            except Exception:
                out['v'] = False

        try:
            if hasattr(self, 'root') and self.root is not None:
                self.root.after(0, _ask)
                for _ in range(0, 200):
                    time.sleep(0.05)
                    if out.get('v') is not None:
                        break
        except Exception:
            try:
                out['v'] = bool(messagebox.askyesno("Actualización", msg))
            except Exception:
                out['v'] = False
        return bool(out.get('v'))

    def _app_update_download_and_apply(self, pkg_url, pkg_sha256, remote_version):
        try:
            if not bool(getattr(__import__('sys'), 'frozen', False)):
                self._app_update_ui_notify("El auto-update está pensado para el .exe compilado (modo frozen).")
                return False
        except Exception:
            pass

        try:
            import sys
            exe_path = os.path.abspath(sys.executable)
            exe_dir = os.path.dirname(exe_path)
        except Exception:
            self._app_update_ui_notify("No pude resolver el directorio del ejecutable.")
            return False

        can_write = False
        try:
            test_path = os.path.join(exe_dir, f".__ultra_write_test_{int(time.time())}.tmp")
            with open(test_path, 'wb') as f:
                f.write(b'1')
            os.remove(test_path)
            can_write = True
        except Exception:
            can_write = False
        if not can_write:
            self._app_update_ui_notify("No tengo permisos de escritura en la carpeta de la app. Ejecutá desde una carpeta donde tengas permisos (por ejemplo Escritorio).")
            return False

        tmp_root = None
        try:
            tmp_root = os.path.join(os.environ.get('TEMP') or os.environ.get('TMP') or exe_dir, 'UltraCompressorApp_Update')
        except Exception:
            tmp_root = os.path.join(exe_dir, 'UltraCompressorApp_Update')
        try:
            os.makedirs(tmp_root, exist_ok=True)
        except Exception:
            pass

        zip_path = os.path.join(tmp_root, 'package.zip')
        extract_dir = os.path.join(tmp_root, 'extract')
        try:
            if os.path.isdir(extract_dir):
                shutil.rmtree(extract_dir, ignore_errors=True)
        except Exception:
            pass
        try:
            os.makedirs(extract_dir, exist_ok=True)
        except Exception:
            pass

        max_bytes = 600 * 1024 * 1024
        try:
            max_bytes = int(float(os.environ.get('ULTRA_APP_UPDATE_PKG_MAX_BYTES', str(max_bytes)) or str(max_bytes)))
        except Exception:
            max_bytes = 600 * 1024 * 1024
        if max_bytes < 50 * 1024 * 1024:
            max_bytes = 50 * 1024 * 1024

        h = hashlib.sha256()
        downloaded = 0
        try:
            req = urllib.request.Request(str(pkg_url), headers={'User-Agent': 'UltraIA/1.0'})
            with urllib.request.urlopen(req, timeout=30) as r:
                with open(zip_path, 'wb') as f:
                    while True:
                        chunk = r.read(1024 * 256)
                        if not chunk:
                            break
                        downloaded += int(len(chunk) or 0)
                        if downloaded > max_bytes:
                            raise RuntimeError("El paquete es demasiado grande.")
                        f.write(chunk)
                        h.update(chunk)
        except Exception as e:
            self._app_update_ui_notify(f"No pude descargar el update: {str(e)[:180]}")
            return False

        digest = ''
        try:
            digest = h.hexdigest().lower()
        except Exception:
            digest = ''
        if pkg_sha256:
            if digest != str(pkg_sha256).lower():
                self._app_update_ui_notify("El update descargado no pasó la verificación (sha256).")
                return False

        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                zf.extractall(extract_dir)
        except Exception as e:
            self._app_update_ui_notify(f"No pude descomprimir el update: {str(e)[:180]}")
            return False

        new_app_dir = None
        try:
            candidates = []
            for root, dirs, files in os.walk(extract_dir):
                try:
                    if 'UltraCompressorApp.exe' in files:
                        candidates.append(root)
                except Exception:
                    pass
            if candidates:
                candidates.sort(key=lambda p: len(str(p)))
                new_app_dir = candidates[0]
        except Exception:
            new_app_dir = None

        if not new_app_dir:
            self._app_update_ui_notify("El ZIP no contiene UltraCompressorApp.exe.")
            return False

        base_name = os.path.basename(exe_dir.rstrip('\\/')) or 'UltraCompressorApp'
        parent_dir = os.path.dirname(exe_dir.rstrip('\\/')) or exe_dir
        dst_name = base_name
        src_name = base_name + "_new"

        staged_dir = os.path.join(parent_dir, src_name)
        try:
            if os.path.isdir(staged_dir):
                shutil.rmtree(staged_dir, ignore_errors=True)
        except Exception:
            pass

        try:
            shutil.copytree(new_app_dir, staged_dir)
        except Exception as e:
            self._app_update_ui_notify(f"No pude preparar la actualización: {str(e)[:180]}")
            return False

        exe_name = os.path.basename(exe_path) or 'UltraCompressorApp.exe'
        try:
            if not os.path.isfile(os.path.join(staged_dir, exe_name)):
                if os.path.isfile(os.path.join(staged_dir, 'UltraCompressorApp.exe')):
                    exe_name = 'UltraCompressorApp.exe'
        except Exception:
            pass

        bat_path = os.path.join(tmp_root, 'apply_update.bat')
        try:
            old_name = dst_name + "_old"
            lines = []
            lines.append("@echo off")
            lines.append("setlocal enableextensions")
            lines.append(f"set \"PARENT={parent_dir}\"")
            lines.append(f"set \"DST={dst_name}\"")
            lines.append(f"set \"SRC={src_name}\"")
            lines.append(f"set \"OLD={old_name}\"")
            lines.append("pushd \"%PARENT%\"")
            lines.append(":wait_rename")
            lines.append("2>nul ren \"%DST%\" \"%OLD%\"")
            lines.append("if errorlevel 1 (")
            lines.append("  timeout /t 1 /nobreak >nul")
            lines.append("  goto wait_rename")
            lines.append(")")
            lines.append("2>nul ren \"%SRC%\" \"%DST%\"")
            lines.append("2>nul rmdir /s /q \"%OLD%\"")
            lines.append(f"start \"\" \"%PARENT%\\%DST%\\{exe_name}\"")
            lines.append("popd")
            lines.append("endlocal")
            with open(bat_path, 'w', encoding='utf-8', errors='ignore') as f:
                f.write("\r\n".join(lines) + "\r\n")
        except Exception as e:
            self._app_update_ui_notify(f"No pude preparar el instalador: {str(e)[:180]}")
            return False

        try:
            import subprocess
            cf = int(getattr(subprocess, 'CREATE_NO_WINDOW', 0) or 0)
            subprocess.Popen([bat_path], cwd=tmp_root, creationflags=cf)
        except Exception:
            try:
                os.startfile(bat_path)
            except Exception as e:
                self._app_update_ui_notify(f"No pude ejecutar el update: {str(e)[:180]}")
                return False

        try:
            self._app_update_ui_notify(f"Actualizando a {remote_version}. La app se va a reiniciar.")
        except Exception:
            pass
        try:
            if hasattr(self, 'root') and self.root is not None:
                self.root.after(250, lambda: self.root.destroy())
        except Exception:
            pass
        try:
            import sys
            sys.exit(0)
        except Exception:
            try:
                os._exit(0)
            except Exception:
                pass
        return True
