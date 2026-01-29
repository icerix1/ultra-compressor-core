import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import subprocess
import shutil
import json
import time

try:
    import vlc
    AUDIO_VLC_AVAILABLE = True
except Exception:
    vlc = None
    AUDIO_VLC_AVAILABLE = False


class UiTabsMixin:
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

    def _format_time(self, seconds):
        try:
            s = float(seconds or 0.0)
        except Exception:
            s = 0.0
        if s <= 0:
            return '00:00'
        m = int(s // 60)
        sec = int(s % 60)
        return f"{m:02d}:{sec:02d}"

    def _retro_hud_pulse_tick(self):
        return

    def create_notebook(self):
        self.compression_frame = ttk.Frame(self.root, padding=10)
        self.compression_frame.pack(fill=tk.BOTH, expand=True)
        self.create_compression_widgets()

    def create_compression_widgets(self):
        main_frame = ttk.Frame(self.compression_frame, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        try:
            self.compression_notebook = ttk.Notebook(main_frame, style='Rounded.TNotebook')
        except Exception:
            self.compression_notebook = ttk.Notebook(main_frame)
        self.compression_notebook.pack(fill=tk.BOTH, expand=True)

        # Pestaña de compresión
        self.compress_frame = ttk.Frame(self.compression_notebook)
        self.compression_notebook.add(self.compress_frame, text=(self._t("Comprimir Experimental") if hasattr(self, "_t") else "Comprimir Experimental"))
        self.create_compress_tab()

        self.recent_files_frame = ttk.Frame(self.compression_notebook)
        self.compression_notebook.add(self.recent_files_frame, text=(self._t("Archivos recientes") if hasattr(self, "_t") else "Archivos recientes"))

        # Pestaña de reproductor de audio
        self.audio_player_frame = ttk.Frame(self.compression_notebook)
        self.compression_notebook.add(self.audio_player_frame, text=(self._t("Reproductor audio") if hasattr(self, "_t") else "Reproductor audio"))

        # Pestaña de reproductor de videos
        self.player_frame = ttk.Frame(self.compression_notebook)
        self.compression_notebook.add(self.player_frame, text=(self._t("Reproductor Video") if hasattr(self, "_t") else "Reproductor Video"))

        self.doc_reader_frame = ttk.Frame(self.compression_notebook)
        self.compression_notebook.add(self.doc_reader_frame, text=(self._t("Lector documentos") if hasattr(self, "_t") else "Lector documentos"))
        try:
            self._tab_lazy_built = set()
        except Exception:
            self._tab_lazy_built = set()

        def _ensure_tab_built():
            try:
                nb = getattr(self, 'compression_notebook', None)
            except Exception:
                nb = None
            if nb is None:
                return
            try:
                cur = nb.select()
            except Exception:
                cur = None
            if not cur:
                return
            try:
                if cur in self._tab_lazy_built:
                    return
            except Exception:
                pass

            try:
                if cur == str(self.recent_files_frame):
                    self.create_recent_files_tab()
                    self._tab_lazy_built.add(cur)
                    try:
                        if hasattr(self, 'apply_language'):
                            self.apply_language()
                    except Exception:
                        pass
                    return
            except Exception:
                pass
            try:
                if cur == str(self.audio_player_frame):
                    self.create_audio_player_tab()
                    self._tab_lazy_built.add(cur)
                    try:
                        if hasattr(self, 'apply_language'):
                            self.apply_language()
                    except Exception:
                        pass
                    return
            except Exception:
                pass
            try:
                if cur == str(self.player_frame):
                    try:
                        self.create_player_tab()
                    except Exception:
                        pass
                    self._tab_lazy_built.add(cur)
                    try:
                        if hasattr(self, 'apply_language'):
                            self.apply_language()
                    except Exception:
                        pass
                    return
            except Exception:
                pass
            try:
                if cur == str(self.doc_reader_frame):
                    self.create_document_reader_tab()
                    self._tab_lazy_built.add(cur)
                    try:
                        if hasattr(self, 'apply_language'):
                            self.apply_language()
                    except Exception:
                        pass
                    return
            except Exception:
                pass

        try:
            self.compression_notebook.bind('<<NotebookTabChanged>>', lambda _e: _ensure_tab_built())
        except Exception:
            pass
        try:
            self.root.after(0, _ensure_tab_built)
        except Exception:
            pass

    def create_recent_files_tab(self):
        container = ttk.Frame(self.recent_files_frame, padding=20)
        container.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(container)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right = ttk.Frame(container, width=360)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        right.pack_propagate(False)

        ttk.Label(left, text=(self._t("Archivos comprimidos recientemente:") if hasattr(self, "_t") else "Archivos comprimidos recientemente:")).pack(anchor='w', pady=(0, 10))

        toolbar = ttk.Frame(left)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        try:
            self._recent_search_var = tk.StringVar()
        except Exception:
            self._recent_search_var = None

        ttk.Label(toolbar, text=(self._t('Buscar:') if hasattr(self, '_t') else 'Buscar:')).pack(side=tk.LEFT)
        ttk.Entry(toolbar, width=30, textvariable=self._recent_search_var).pack(side=tk.LEFT, padx=(8, 18))

        try:
            self._recent_sort_key = getattr(self, '_recent_sort_key', 'modified') or 'modified'
        except Exception:
            self._recent_sort_key = 'modified'
        try:
            self._recent_sort_dir = getattr(self, '_recent_sort_dir', 'desc') or 'desc'
        except Exception:
            self._recent_sort_dir = 'desc'
        try:
            self._recent_filter_type = getattr(self, '_recent_filter_type', 'all') or 'all'
        except Exception:
            self._recent_filter_type = 'all'

        sort_btn = ttk.Menubutton(toolbar, text=(self._t('Ordenar ▾') if hasattr(self, '_t') else 'Ordenar ▾'))
        sort_menu = tk.Menu(sort_btn, tearoff=0)
        sort_menu.add_command(label=(self._t('Nombre') if hasattr(self, '_t') else 'Nombre'), command=lambda: self._recent_set_sort('name', None))
        sort_menu.add_command(label=(self._t('Tamaño') if hasattr(self, '_t') else 'Tamaño'), command=lambda: self._recent_set_sort('size', None))
        sort_menu.add_command(label=(self._t('Modificado') if hasattr(self, '_t') else 'Modificado'), command=lambda: self._recent_set_sort('modified', None))
        sort_menu.add_separator()
        sort_menu.add_command(label=(self._t('Ascendente') if hasattr(self, '_t') else 'Ascendente'), command=lambda: self._recent_set_sort(None, 'asc'))
        sort_menu.add_command(label=(self._t('Descendente') if hasattr(self, '_t') else 'Descendente'), command=lambda: self._recent_set_sort(None, 'desc'))
        try:
            sort_btn.config(menu=sort_menu)
        except Exception:
            try:
                sort_btn['menu'] = sort_menu
            except Exception:
                pass
        sort_btn.menu = sort_menu
        try:
            sort_btn.configure(style='CompressorText.TMenubutton')
        except Exception:
            pass
        sort_btn.pack(side=tk.LEFT, padx=(0, 10))

        filter_btn = ttk.Menubutton(toolbar, text=(self._t('Filtrar ▾') if hasattr(self, '_t') else 'Filtrar ▾'))
        filter_menu = tk.Menu(filter_btn, tearoff=0)
        filter_menu.add_command(label=(self._t('Todos') if hasattr(self, '_t') else 'Todos'), command=lambda: self._recent_set_filter_type('all'))
        filter_menu.add_command(label=(self._t('Videos') if hasattr(self, '_t') else 'Videos'), command=lambda: self._recent_set_filter_type('video'))
        filter_menu.add_command(label=(self._t('Imágenes') if hasattr(self, '_t') else 'Imágenes'), command=lambda: self._recent_set_filter_type('image'))
        filter_menu.add_command(label=(self._t('Documentos') if hasattr(self, '_t') else 'Documentos'), command=lambda: self._recent_set_filter_type('document'))
        filter_menu.add_command(label='.exe', command=lambda: self._recent_set_filter_type('exe'))
        filter_menu.add_command(label=(self._t('Otros') if hasattr(self, '_t') else 'Otros'), command=lambda: self._recent_set_filter_type('other'))
        try:
            filter_btn.config(menu=filter_menu)
        except Exception:
            try:
                filter_btn['menu'] = filter_menu
            except Exception:
                pass
        filter_btn.menu = filter_menu
        try:
            filter_btn.configure(style='CompressorText.TMenubutton')
        except Exception:
            pass
        filter_btn.pack(side=tk.LEFT)

        try:
            if self._recent_search_var is not None and hasattr(self._recent_search_var, 'trace_add'):
                self._recent_search_var.trace_add('write', lambda *_a: self._recent_filters_schedule_apply())
            elif self._recent_search_var is not None:
                self._recent_search_var.trace('w', lambda *_a: self._recent_filters_schedule_apply())
        except Exception:
            pass

        columns = ('_path', 'Nombre', 'Tamaño', 'Modificado')
        self._recent_tree = ttk.Treeview(left, columns=columns, show='headings', height=18)
        try:
            self._recent_tree.configure(displaycolumns=('Nombre', 'Tamaño', 'Modificado'))
        except Exception:
            pass
        self._recent_tree.heading('Nombre', text='Nombre')
        self._recent_tree.heading('Tamaño', text='Tamaño')
        self._recent_tree.heading('Modificado', text='Modificado')
        try:
            self._recent_tree.heading('Nombre', text=(self._t('Nombre') if hasattr(self, '_t') else 'Nombre'))
            self._recent_tree.heading('Tamaño', text=(self._t('Tamaño') if hasattr(self, '_t') else 'Tamaño'))
            self._recent_tree.heading('Modificado', text=(self._t('Modificado') if hasattr(self, '_t') else 'Modificado'))
        except Exception:
            pass
        self._recent_tree.column('_path', width=0, stretch=False)
        self._recent_tree.column('Nombre', width=320, anchor='w')
        self._recent_tree.column('Tamaño', width=120, anchor='w')
        self._recent_tree.column('Modificado', width=190, anchor='w')

        v_scrollbar = ttk.Scrollbar(left, orient='vertical', command=self._recent_tree.yview)
        h_scrollbar = ttk.Scrollbar(left, orient='horizontal', command=self._recent_tree.xview)
        self._recent_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self._recent_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        try:
            self._recent_tree.bind('<<TreeviewSelect>>', lambda _e: self._recent_on_select())
            self._recent_tree.bind('<Double-Button-1>', lambda _e: self._recent_open_location())
        except Exception:
            pass

        info = ttk.Labelframe(right, text=(self._t("Acciones") if hasattr(self, "_t") else "Acciones"))
        info.pack(fill=tk.X)

        self._recent_selected_label = ttk.Label(info, text=((self._t("Archivo:") if hasattr(self, "_t") else "Archivo:") + " -"))
        self._recent_selected_label.pack(anchor='w', padx=10, pady=(10, 4))
        self._recent_selected_path_label = ttk.Label(info, text=((self._t("Ubicación:") if hasattr(self, "_t") else "Ubicación:") + " -"), wraplength=320, justify='left')
        self._recent_selected_path_label.pack(anchor='w', padx=10, pady=(0, 10))

        self._recent_open_btn = ttk.Button(info, text=(self._t("Abrir ubicación") if hasattr(self, "_t") else "Abrir ubicación"), command=self._recent_open_location, style='CompressorText.TButton')
        try:
            self._recent_open_btn.configure(state=tk.DISABLED)
        except Exception:
            pass
        self._recent_open_btn.pack(fill=tk.X, padx=10, pady=(0, 10))

        self._recent_clear_btn = ttk.Button(
            info,
            text=(self._t("Limpiar") if hasattr(self, "_t") else "Limpiar"),
            command=(getattr(self, '_recent_files_clear', None) or (lambda: None)),
            style='CompressorText.TButton',
        )
        self._recent_clear_btn.pack(fill=tk.X, padx=10, pady=(0, 10))

        try:
            if getattr(self, '_recent_files', None) is None:
                setattr(self, '_recent_files', [])
        except Exception:
            pass

        self._recent_item_path_by_id = {}
        try:
            if hasattr(self, '_recent_files_load'):
                self._recent_files_load()
        except Exception:
            pass
        self._recent_files_refresh()

    def _recent_entry_kind(self, filename):
        try:
            ext = os.path.splitext(str(filename or '').strip().lower())[1]
        except Exception:
            ext = ''
        video_exts = {
            '.mp4', '.m4v', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mpg', '.mpeg', '.ts', '.m2ts', '.mts', '.3gp', '.3g2', '.ogv',
            '.vob', '.m2v', '.mxf', '.asf', '.f4v', '.rm', '.rmvb',
        }
        image_exts = {
            '.jpg', '.jpeg', '.jpe', '.jfif', '.png', '.bmp', '.gif', '.tif', '.tiff', '.webp', '.avif', '.heic', '.heif', '.svg', '.tga', '.ico', '.jp2', '.j2k', '.jxl',
        }
        doc_exts = {
            '.txt', '.md', '.rtf', '.doc', '.docx', '.odt', '.ppt', '.pptx', '.odp', '.xls', '.xlsx', '.ods', '.pdf', '.epub',
            '.json', '.xml', '.csv', '.log', '.html', '.htm', '.ini', '.cfg', '.yaml', '.yml', '.toml',
            '.js', '.css', '.py', '.ts', '.tsx', '.jsx', '.java', '.c', '.cpp', '.h', '.hpp', '.go', '.rs', '.sql', '.ps1', '.bat', '.sh', '.ultra',
        }
        if ext == '.exe':
            return 'exe'
        if ext in video_exts:
            return 'video'
        if ext in image_exts:
            return 'image'
        if ext in doc_exts:
            return 'document'
        return 'other'

    def _recent_matches_filter_type(self, kind, filter_code):
        try:
            fc = str(filter_code or '').strip().lower() or 'all'
        except Exception:
            fc = 'all'
        if fc == 'all':
            return True
        if fc == 'video':
            return kind == 'video'
        if fc == 'image':
            return kind == 'image'
        if fc == 'document':
            return kind == 'document'
        if fc == 'exe':
            return kind == 'exe'
        if fc == 'other':
            return kind not in ('video', 'image', 'document', 'exe')
        return True

    def _recent_set_sort(self, key=None, direction=None):
        try:
            if key:
                self._recent_sort_key = str(key).strip().lower()
        except Exception:
            pass
        try:
            if direction:
                self._recent_sort_dir = str(direction).strip().lower()
        except Exception:
            pass
        try:
            self._recent_filters_schedule_apply(0)
        except Exception:
            pass

    def _recent_set_filter_type(self, type_code):
        try:
            self._recent_filter_type = str(type_code or '').strip().lower() or 'all'
        except Exception:
            self._recent_filter_type = 'all'
        try:
            self._recent_filters_schedule_apply(0)
        except Exception:
            pass

    def _recent_filters_schedule_apply(self, delay_ms=250):
        try:
            if not hasattr(self, 'root') or self.root is None:
                return
        except Exception:
            return
        existing = None
        try:
            existing = getattr(self, '_recent_filter_after_id', None)
        except Exception:
            existing = None
        if existing:
            try:
                self.root.after_cancel(existing)
            except Exception:
                pass
        try:
            d = int(delay_ms or 0)
        except Exception:
            d = 0
        if d < 0:
            d = 0
        try:
            self._recent_filter_after_id = self.root.after(d, self._recent_apply_filters_and_render)
        except Exception:
            try:
                self._recent_apply_filters_and_render()
            except Exception:
                pass

    def _recent_apply_filters_and_render(self):
        tree = getattr(self, '_recent_tree', None)
        if tree is None:
            return False

        entries = []
        try:
            entries = list(getattr(self, '_recent_entries_all', []) or [])
        except Exception:
            entries = []

        q = ''
        try:
            v = getattr(self, '_recent_search_var', None)
            if v is not None and hasattr(v, 'get'):
                q = str(v.get() or '').strip().lower()
        except Exception:
            q = ''

        try:
            sort_key = str(getattr(self, '_recent_sort_key', 'modified') or 'modified').strip().lower()
        except Exception:
            sort_key = 'modified'
        try:
            sort_dir = str(getattr(self, '_recent_sort_dir', 'desc') or 'desc').strip().lower()
        except Exception:
            sort_dir = 'desc'
        try:
            filter_type = str(getattr(self, '_recent_filter_type', 'all') or 'all').strip().lower()
        except Exception:
            filter_type = 'all'

        out = []
        for e in entries:
            try:
                name = str(e.get('name') or '').strip()
            except Exception:
                name = ''
            if not name:
                continue
            if q:
                try:
                    if q not in name.lower():
                        continue
                except Exception:
                    pass
            k = self._recent_entry_kind(name)
            if not self._recent_matches_filter_type(k, filter_type):
                continue
            out.append(e)

        reverse = (sort_dir == 'desc')

        def keyfunc(e):
            if sort_key == 'size':
                try:
                    return int(e.get('size') or 0)
                except Exception:
                    return 0
            if sort_key in ('modified', 'mtime', 'date'):
                try:
                    return float(e.get('mtime') or 0.0)
                except Exception:
                    return 0.0
            try:
                return str(e.get('name') or '').lower()
            except Exception:
                return ''

        try:
            out.sort(key=keyfunc, reverse=reverse)
        except Exception:
            pass

        try:
            for iid in tree.get_children():
                tree.delete(iid)
        except Exception:
            pass

        try:
            self._recent_item_path_by_id = {}
        except Exception:
            self._recent_item_path_by_id = {}

        for e in out:
            p = ''
            try:
                p = str(e.get('path') or '').strip()
            except Exception:
                p = ''
            if not p:
                continue
            try:
                name = str(e.get('name') or '').strip()
            except Exception:
                name = ''
            size = 0
            try:
                size = int(e.get('size') or 0)
            except Exception:
                size = 0
            mtime = 0.0
            try:
                mtime = float(e.get('mtime') or 0.0)
            except Exception:
                mtime = 0.0

            size_txt = ''
            try:
                if hasattr(self, '_format_size'):
                    size_txt = self._format_size(size)
                else:
                    size_txt = str(size)
            except Exception:
                size_txt = str(size)

            mod_txt = ''
            try:
                if mtime:
                    mod_txt = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mtime))
            except Exception:
                mod_txt = ''

            iid = None
            try:
                iid = tree.insert('', 'end', values=(p, name, size_txt, mod_txt))
            except Exception:
                iid = None
            if iid:
                try:
                    self._recent_item_path_by_id[iid] = p
                except Exception:
                    pass

        self._recent_on_select()
        return True

    def _recent_files_refresh(self):
        tree = getattr(self, '_recent_tree', None)
        if tree is None:
            return

        rec = []
        try:
            rec = list(getattr(self, '_recent_files', None) or [])
        except Exception:
            rec = []

        entries = []
        for it in rec:
            try:
                p = str((it or {}).get('path') or '').strip()
            except Exception:
                p = ''
            if not p:
                continue
            try:
                name = os.path.basename(p) or p
            except Exception:
                name = p
            size = 0
            try:
                if os.path.isfile(p):
                    size = int(os.path.getsize(p) or 0)
            except Exception:
                size = 0
            mtime = 0.0
            try:
                if os.path.exists(p):
                    mtime = float(os.path.getmtime(p) or 0.0)
            except Exception:
                mtime = 0.0
            entries.append({'path': p, 'name': name, 'size': size, 'mtime': mtime})

        try:
            self._recent_entries_all = list(entries or [])
        except Exception:
            self._recent_entries_all = []

        try:
            self._recent_apply_filters_and_render()
        except Exception:
            pass

    def _recent_get_selected_path(self):
        tree = getattr(self, '_recent_tree', None)
        if tree is None:
            return ''
        sel = []
        try:
            sel = list(tree.selection() or [])
        except Exception:
            sel = []
        if not sel:
            return ''
        iid = sel[0]
        p = ''
        try:
            p = str((getattr(self, '_recent_item_path_by_id', {}) or {}).get(iid) or '').strip()
        except Exception:
            p = ''
        if p:
            return p
        try:
            vals = tree.item(iid, 'values') or ()
            if len(vals) >= 1:
                return str(vals[0] or '').strip()
        except Exception:
            pass
        return ''

    def _recent_on_select(self):
        p = self._recent_get_selected_path()
        if not p:
            try:
                self._recent_selected_label.configure(text=((self._t("Archivo:") if hasattr(self, "_t") else "Archivo:") + " -"))
                self._recent_selected_path_label.configure(text=((self._t("Ubicación:") if hasattr(self, "_t") else "Ubicación:") + " -"))
            except Exception:
                pass
            try:
                self._recent_open_btn.configure(state=tk.DISABLED)
            except Exception:
                pass
            return

        try:
            self._recent_selected_label.configure(text=((self._t("Archivo:") if hasattr(self, "_t") else "Archivo:") + " " + (os.path.basename(p) or p)))
            self._recent_selected_path_label.configure(text=((self._t("Ubicación:") if hasattr(self, "_t") else "Ubicación:") + " " + str(p)))
        except Exception:
            pass
        try:
            self._recent_open_btn.configure(state=tk.NORMAL)
        except Exception:
            pass

    def _recent_open_location(self):
        p = self._recent_get_selected_path()
        if not p:
            return
        try:
            if hasattr(self, '_open_explorer_select'):
                self._open_explorer_select(p)
                return
        except Exception:
            pass
        pp = ''
        try:
            pp = os.path.normpath(p)
        except Exception:
            pp = p

        exists = False
        is_dir = False
        try:
            exists = bool(os.path.exists(pp))
        except Exception:
            exists = False
        if exists:
            try:
                is_dir = bool(os.path.isdir(pp))
            except Exception:
                is_dir = False

        if is_dir:
            try:
                os.startfile(pp)
            except Exception:
                pass
            return

        d = ''
        try:
            d = os.path.dirname(pp)
        except Exception:
            d = ''

        if not exists:
            try:
                if d and os.path.isdir(d):
                    os.startfile(d)
            except Exception:
                pass
            return

        try:
            subprocess.Popen(['explorer.exe', '/select,', pp])
            return
        except Exception:
            pass
        try:
            subprocess.Popen(['explorer.exe', f'/select,{pp}'])
            return
        except Exception:
            pass
        try:
            if d:
                os.startfile(d)
        except Exception:
            pass

    def create_reconversion_tab(self):
        container = ttk.Frame(self.reconversion_frame, padding=20)
        container.pack(fill=tk.BOTH, expand=True)

        top = ttk.Frame(container)
        top.pack(fill=tk.X)

        try:
            self._reconv_path_var = tk.StringVar(value='')
        except Exception:
            self._reconv_path_var = None

        ttk.Label(top, text="Archivo:").pack(side=tk.LEFT)
        path_entry = ttk.Entry(top, textvariable=self._reconv_path_var, width=80)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 10))

        ttk.Button(top, text="Seleccionar", command=self._reconv_select_file, style='CompressorText.TButton').pack(side=tk.LEFT)
        ttk.Button(top, text="Abrir carpeta", command=self._reconv_open_folder, style='CompressorText.TButton').pack(side=tk.LEFT, padx=(10, 0))

        actions = ttk.Labelframe(container, text="Acciones")
        actions.pack(fill=tk.X, pady=(16, 0))

        row = ttk.Frame(actions)
        row.pack(fill=tk.X, padx=10, pady=10)
        ttk.Button(row, text="Reconversión automática", command=self._reconv_auto, style='CompressorText.TButton').pack(side=tk.LEFT)

        logf = ttk.Labelframe(container, text="Salida")
        logf.pack(fill=tk.BOTH, expand=True, pady=(16, 0))

        self._reconv_log_text = tk.Text(logf, height=14, wrap='word')
        self._reconv_log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=10)
        sb = ttk.Scrollbar(logf, orient=tk.VERTICAL, command=self._reconv_log_text.yview)
        sb.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)
        try:
            self._reconv_log_text.configure(yscrollcommand=sb.set)
        except Exception:
            pass

        self._reconv_log("Listo. Elegí un archivo y tocá 'Reconversión automática'.")

    def _reconv_log(self, msg):
        try:
            t = time.strftime('%H:%M:%S')
        except Exception:
            t = ''
        try:
            line = f"[{t}] {msg}\n" if t else (str(msg) + "\n")
        except Exception:
            line = str(msg) + "\n"
        try:
            self._reconv_log_text.insert('end', line)
            self._reconv_log_text.see('end')
        except Exception:
            pass

    def _reconv_get_selected(self):
        try:
            if self._reconv_path_var is None:
                return ''
            return str(self._reconv_path_var.get() or '').strip()
        except Exception:
            return ''

    def _reconv_set_selected(self, path):
        try:
            if self._reconv_path_var is not None:
                self._reconv_path_var.set(str(path or ''))
        except Exception:
            pass

    def _reconv_select_file(self):
        filetypes = [
            ('Todos', '*.*'),
            ('Ultra', '*.ultra'),
            ('Videos', '*.mp4 *.m4v *.mkv *.avi *.mov *.wmv *.flv *.webm *.mpg *.mpeg *.ts *.m2ts *.mts *.3gp *.3g2 *.ogv *.vob *.m2v *.mxf *.asf *.f4v *.rm *.rmvb'),
            ('Audios', '*.mp3 *.wav *.flac *.ogg *.opus *.m4a *.aac *.wma *.aiff *.aif *.aifc *.alac *.caf *.mka *.mp2 *.m4b *.amr *.ac3 *.dts *.mid *.midi'),
            ('Imágenes', '*.jpg *.jpeg *.jpe *.jfif *.png *.bmp *.gif *.tif *.tiff *.webp *.avif *.heic *.heif *.svg *.tga *.ico *.jp2 *.j2k *.jxl'),
            ('Documentos', '*.txt *.md *.rtf *.doc *.docx *.odt *.ppt *.pptx *.odp *.xls *.xlsx *.ods *.pdf *.epub *.json *.xml *.csv *.log *.html *.htm *.ini *.cfg *.yaml *.yml *.toml'),
            ('Comprimidos', '*.zip *.rar *.7z *.tar *.gz *.tgz *.bz2 *.xz *.zst'),
            ('Ejecutables', '*.exe *.dll *.msi *.apk'),
        ]
        try:
            p = filedialog.askopenfilename(title='Seleccionar archivo', filetypes=filetypes)
        except Exception:
            p = ''
        if not p:
            return
        try:
            p = os.path.abspath(p)
        except Exception:
            pass
        self._reconv_set_selected(p)
        self._reconv_log(f"Seleccionado: {p}")

    def _reconv_open_folder(self):
        p = self._reconv_get_selected()
        if not p:
            return
        try:
            if hasattr(self, '_open_explorer_select'):
                self._open_explorer_select(p)
                return
        except Exception:
            pass
        pp = ''
        try:
            pp = os.path.normpath(p)
        except Exception:
            pp = p
        exists = False
        is_dir = False
        try:
            exists = bool(os.path.exists(pp))
        except Exception:
            exists = False
        if exists:
            try:
                is_dir = bool(os.path.isdir(pp))
            except Exception:
                is_dir = False

        if is_dir:
            try:
                os.startfile(pp)
            except Exception:
                pass
            return
        d = ''
        try:
            d = os.path.dirname(pp)
        except Exception:
            d = ''
        if not exists:
            try:
                if d and os.path.isdir(d):
                    os.startfile(d)
            except Exception:
                pass
            return
        try:
            subprocess.Popen(['explorer.exe', '/select,', pp])
            return
        except Exception:
            pass
        try:
            subprocess.Popen(['explorer.exe', f'/select,{pp}'])
            return
        except Exception:
            pass
        try:
            if d:
                os.startfile(d)
        except Exception:
            pass

    def _reconv_auto(self):
        p = self._reconv_get_selected()
        if not p:
            return
        try:
            p = os.path.abspath(str(p or '').strip())
        except Exception:
            p = str(p or '').strip()
        if not p:
            return

        try:
            if not os.path.exists(p):
                self._reconv_log("El archivo no existe.")
                return
        except Exception:
            return

        self._reconv_log("Procesando...")

        try:
            if os.path.isfile(p) and p.lower().endswith('.ultra'):
                self._reconv_extract_ultra()
                return
        except Exception:
            pass

        uncompact_ok = False
        uncompact_tail = ''
        try:
            uncompact_ok, uncompact_tail = self._ntfs_uncompact_path(p)
        except Exception:
            uncompact_ok, uncompact_tail = False, ''
        if uncompact_ok:
            self._reconv_log("NTFS-LZX deshecho correctamente.")
            if uncompact_tail:
                self._reconv_log(uncompact_tail)

        try:
            if not os.path.isfile(p):
                if uncompact_ok:
                    return
                self._reconv_log("No se encontró una reconversión aplicable.")
                return
        except Exception:
            return

        ext = ''
        try:
            ext = os.path.splitext(p)[1].lower()
        except Exception:
            ext = ''
        is_audio = ext in ('.mp3', '.wav', '.flac', '.ogg', '.opus', '.m4a', '.aac', '.wma', '.aiff', '.aif', '.aifc', '.alac', '.caf', '.mka', '.mp2', '.m4b', '.amr', '.ac3', '.dts', '.mid', '.midi')
        is_video = ext in ('.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpg', '.mpeg', '.ts', '.m2ts', '.mts', '.3gp', '.3g2', '.ogv', '.vob', '.m2v', '.mxf', '.asf', '.f4v', '.rm', '.rmvb')

        if not (is_audio or is_video):
            if uncompact_ok:
                return
            self._reconv_log("No se encontró una reconversión aplicable.")
            return

        entry = None
        try:
            entry = self._reconv_find_result_entry(p)
        except Exception:
            entry = None

        meta = None
        try:
            meta = (entry or {}).get('metadata') if isinstance(entry, dict) else None
        except Exception:
            meta = None
        if not isinstance(meta, dict):
            meta = {}

        orig_container = ''
        try:
            orig_container = str(
                meta.get('original_container')
                or meta.get('original_ext')
                or meta.get('container')
                or ''
            ).strip()
        except Exception:
            orig_container = ''
        if orig_container and not orig_container.startswith('.'):
            orig_container = '.' + orig_container

        ffmpeg = None
        try:
            ffmpeg = self._resolve_tool_exe(('ffmpeg.exe', 'ffmpeg'), os.path.join('bin', 'ffmpeg'))
        except Exception:
            ffmpeg = None

        if ffmpeg and orig_container:
            try:
                if ext and ext != orig_container.lower():
                    base = ''
                    try:
                        base = str((entry or {}).get('original_path') or '').strip()
                    except Exception:
                        base = ''
                    try:
                        base = os.path.splitext(os.path.basename(base or p))[0]
                    except Exception:
                        base = os.path.splitext(os.path.basename(p))[0]

                    outp = ''
                    try:
                        outp = os.path.join(os.path.dirname(os.path.normpath(p)), base + orig_container)
                    except Exception:
                        outp = base + orig_container
                    outp = self._reconv_unique_path(outp)

                    cmd = [ffmpeg, '-y', '-i', p, '-map', '0', '-c', 'copy']
                    try:
                        if outp.lower().endswith('.mp4') or outp.lower().endswith('.m4a'):
                            cmd.extend(['-movflags', '+faststart'])
                    except Exception:
                        pass
                    cmd.append(outp)

                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                    if r.returncode == 0 and os.path.exists(outp) and os.path.getsize(outp) > 0:
                        self._reconv_log(f"Generado: {outp}")
                        return
            except Exception:
                pass

        if ffmpeg:
            try:
                self._reconv_remux_copy()
                return
            except Exception:
                pass

        if uncompact_ok:
            return
        self._reconv_log("No se pudo reconvertir automáticamente.")

    def _reconv_find_result_entry(self, target_path):
        try:
            target_path = os.path.abspath(str(target_path or '').strip())
        except Exception:
            target_path = str(target_path or '').strip()
        if not target_path:
            return None

        try:
            needle = target_path.lower()
        except Exception:
            needle = target_path

        results = None
        try:
            results = getattr(self, 'compression_results', None)
        except Exception:
            results = None
        if not results or not isinstance(results, list):
            return None

        for r in reversed(results):
            try:
                if not isinstance(r, dict):
                    continue
            except Exception:
                continue

            op = ''
            ip = ''
            try:
                op = str(r.get('output_path') or '').strip()
            except Exception:
                op = ''
            try:
                ip = str(r.get('original_path') or '').strip()
            except Exception:
                ip = ''

            for cand in (op, ip):
                if not cand:
                    continue
                try:
                    c2 = os.path.abspath(cand).lower()
                except Exception:
                    try:
                        c2 = cand.lower()
                    except Exception:
                        c2 = cand
                if c2 == needle:
                    return r

        return None

    def _reconv_unique_path(self, path):
        try:
            path = str(path or '').strip()
        except Exception:
            path = ''
        if not path:
            return path
        try:
            if not os.path.exists(path):
                return path
        except Exception:
            return path

        root, ext = os.path.splitext(path)
        for i in range(1, 10000):
            cand = f"{root}_{i}{ext}"
            try:
                if not os.path.exists(cand):
                    return cand
            except Exception:
                continue
        return path

    def _reconv_restore_original(self):
        p = self._reconv_get_selected()
        if not p:
            return
        try:
            if not os.path.isfile(p):
                self._reconv_log("El archivo no existe.")
                return
        except Exception:
            return

        try:
            if p.lower().endswith('.ultra'):
                self._reconv_log("Para .ultra usá 'Extraer .ultra'.")
                return
        except Exception:
            pass

        entry = None
        try:
            entry = self._reconv_find_result_entry(p)
        except Exception:
            entry = None

        meta = None
        try:
            meta = (entry or {}).get('metadata') if isinstance(entry, dict) else None
        except Exception:
            meta = None
        if not isinstance(meta, dict):
            meta = {}

        orig_container = ''
        try:
            orig_container = str(
                meta.get('original_container')
                or meta.get('original_ext')
                or meta.get('container')
                or ''
            ).strip()
        except Exception:
            orig_container = ''
        if orig_container and not orig_container.startswith('.'):
            orig_container = '.' + orig_container

        if not orig_container:
            self._reconv_log("No hay metadata de origen disponible para este archivo en esta sesión.")
            return

        try:
            in_ext = os.path.splitext(p)[1].lower()
        except Exception:
            in_ext = ''
        if in_ext and in_ext == orig_container.lower():
            self._reconv_log("Ya está en el contenedor original según metadata.")
            return

        ffmpeg = None
        try:
            ffmpeg = self._resolve_tool_exe(('ffmpeg.exe', 'ffmpeg'), os.path.join('bin', 'ffmpeg'))
        except Exception:
            ffmpeg = None
        if not ffmpeg:
            self._reconv_log("FFmpeg no está disponible.")
            return

        base = ''
        try:
            base = str((entry or {}).get('original_path') or '').strip()
        except Exception:
            base = ''
        try:
            base = os.path.splitext(os.path.basename(base or p))[0]
        except Exception:
            base = os.path.splitext(os.path.basename(p))[0]

        outp = ''
        try:
            outp = os.path.join(os.path.dirname(os.path.normpath(p)), base + orig_container)
        except Exception:
            outp = base + orig_container
        outp = self._reconv_unique_path(outp)

        cmd = [ffmpeg, '-y', '-i', p, '-map', '0', '-c', 'copy']
        try:
            if outp.lower().endswith('.mp4') or outp.lower().endswith('.m4a'):
                cmd.extend(['-movflags', '+faststart'])
        except Exception:
            pass
        cmd.append(outp)

        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
            if r.returncode == 0 and os.path.exists(outp) and os.path.getsize(outp) > 0:
                self._reconv_log(f"Generado: {outp}")
                return
        except Exception:
            pass

        self._reconv_log("No se pudo restaurar el contenedor original sin re-encode.")

    def _reconv_extract_ultra(self):
        p = self._reconv_get_selected()
        if not p:
            return
        try:
            if not p.lower().endswith('.ultra'):
                self._reconv_log("Seleccioná un archivo .ultra para extraer.")
                return
        except Exception:
            return

        try:
            with open(p, 'rb') as f:
                b = f.read()
        except Exception as e:
            self._reconv_log(f"No se pudo leer: {e}")
            return

        restored = None
        try:
            restored = self.ai._ultra_unpack_bytes(b)
        except Exception:
            restored = None
        if not restored or not isinstance(restored, dict) or restored.get('payload') is None:
            self._reconv_log("No se pudo desempacar el .ultra (faltan herramientas o está corrupto).")
            return

        meta = restored.get('meta') or {}
        payload = restored.get('payload')

        orig_ext = ''
        try:
            if isinstance(meta, dict):
                orig_ext = str(meta.get('e') or meta.get('original_ext') or '').strip()
        except Exception:
            orig_ext = ''
        if orig_ext and not orig_ext.startswith('.'):
            orig_ext = '.' + orig_ext

        try:
            base = os.path.splitext(os.path.basename(p))[0]
        except Exception:
            base = 'restored'
        try:
            outp = os.path.join(os.path.dirname(os.path.normpath(p)), base + (orig_ext or '.bin'))
        except Exception:
            outp = (base + (orig_ext or '.bin'))
        outp = self._reconv_unique_path(outp)

        try:
            with open(outp, 'wb') as f:
                f.write(payload)
            self._reconv_log(f"Extraído: {outp}")
        except Exception as e:
            self._reconv_log(f"Error escribiendo salida: {e}")

    def _reconv_uncompact(self):
        p = self._reconv_get_selected()
        if not p:
            return
        ok = False
        tail = ''
        try:
            ok, tail = self._ntfs_uncompact_path(p)
        except Exception:
            ok, tail = False, ''
        if ok:
            self._reconv_log("NTFS-LZX deshecho correctamente.")
            if tail:
                self._reconv_log(tail)
        else:
            self._reconv_log("No se pudo deshacer NTFS-LZX (compact.exe falló o no aplica).")

    def _reconv_remux_copy(self):
        p = self._reconv_get_selected()
        if not p:
            return
        try:
            if not os.path.isfile(p):
                self._reconv_log("El archivo no existe.")
                return
        except Exception:
            return

        ffmpeg = None
        try:
            ffmpeg = self._resolve_tool_exe(('ffmpeg.exe', 'ffmpeg'), os.path.join('bin', 'ffmpeg'))
        except Exception:
            ffmpeg = None
        if not ffmpeg:
            self._reconv_log("FFmpeg no está disponible.")
            return

        ext = ''
        try:
            ext = os.path.splitext(p)[1].lower()
        except Exception:
            ext = ''
        is_audio = ext in ('.mp3', '.wav', '.flac', '.ogg', '.opus', '.m4a', '.aac', '.wma', '.aiff', '.aif', '.aifc', '.alac', '.caf', '.mka', '.mp2', '.m4b', '.amr', '.ac3', '.dts', '.mid', '.midi')
        is_video = ext in ('.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpg', '.mpeg', '.ts', '.m2ts', '.mts', '.3gp', '.3g2', '.ogv', '.vob', '.m2v', '.mxf', '.asf', '.f4v', '.rm', '.rmvb')

        if not (is_audio or is_video):
            self._reconv_log("Este archivo no parece ser audio/video para remux.")
            return

        base = os.path.splitext(p)[0]
        out_try = []
        if is_video:
            out_try = [base + '_compatible.mp4', base + '_compatible.mkv']
        else:
            out_try = [base + '_compatible.m4a', base + '_compatible.wav']

        for outp in out_try:
            outp = self._reconv_unique_path(outp)
            cmd = [ffmpeg, '-y', '-i', p]
            if outp.lower().endswith('.wav'):
                cmd.extend(['-vn', '-c:a', 'pcm_s16le'])
            else:
                cmd.extend(['-map', '0', '-c', 'copy'])
                if outp.lower().endswith('.mp4') or outp.lower().endswith('.m4a'):
                    cmd.extend(['-movflags', '+faststart'])
            cmd.append(outp)
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL, **self._subprocess_hidden_window_kwargs())
                if r.returncode == 0 and os.path.exists(outp) and os.path.getsize(outp) > 0:
                    self._reconv_log(f"Generado: {outp}")
                    return
            except Exception:
                pass

        self._reconv_log("No se pudo remuxear sin re-encode (puede requerir recodificación).")

    def create_audio_player_tab(self):
        container = ttk.Frame(self.audio_player_frame, padding=20)
        container.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(container)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right = ttk.Frame(container, width=360)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        right.pack_propagate(False)

        ttk.Label(left, text=(self._t("Playlist audio:") if hasattr(self, "_t") else "Playlist audio:")).pack(anchor='w', pady=(0, 10))
        self._audio_listbox = tk.Listbox(left, height=18)
        self._audio_listbox.pack(fill=tk.BOTH, expand=True)
        try:
            self._audio_listbox.bind('<Double-Button-1>', lambda _e: self._audio_play_selected())
        except Exception:
            pass

        list_btns = ttk.Frame(left)
        list_btns.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(list_btns, text=(self._t("Agregar") if hasattr(self, "_t") else "Agregar"), command=self._audio_add_files, style='CompressorText.TButton').pack(side=tk.LEFT)
        ttk.Button(list_btns, text=(self._t("Quitar") if hasattr(self, "_t") else "Quitar"), command=self._audio_remove_selected, style='CompressorText.TButton').pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(list_btns, text=(self._t("Limpiar") if hasattr(self, "_t") else "Limpiar"), command=self._audio_clear, style='CompressorText.TButton').pack(side=tk.LEFT, padx=(10, 0))

        info = ttk.Labelframe(right, text=(self._t("Reproductor audio") if hasattr(self, "_t") else "Reproductor audio"))
        info.pack(fill=tk.X)

        self._audio_now_label = ttk.Label(info, text=(self._t("Sin audio cargado") if hasattr(self, "_t") else "Sin audio cargado"))
        self._audio_now_label.pack(anchor='w', padx=10, pady=(10, 6))

        controls = ttk.Frame(info)
        controls.pack(fill=tk.X, padx=10, pady=(0, 10))

        self._audio_play_btn = ttk.Button(controls, text="▶ Play", command=self._audio_toggle_play, style='CompressorText.TButton')
        self._audio_play_btn.pack(side=tk.LEFT)
        self._audio_stop_btn = ttk.Button(controls, text="■ Stop", command=self._audio_stop, style='CompressorText.TButton')
        self._audio_stop_btn.pack(side=tk.LEFT, padx=(10, 0))

        self._audio_progress_var = tk.DoubleVar(value=0.0)
        self._audio_progress = ttk.Scale(info, from_=0, to=100, variable=self._audio_progress_var, orient=tk.HORIZONTAL)
        self._audio_progress.pack(fill=tk.X, padx=10, pady=(0, 8))
        try:
            self._audio_progress.bind('<ButtonRelease-1>', self._audio_on_seek_release)
        except Exception:
            pass

        bottom = ttk.Frame(info)
        bottom.pack(fill=tk.X, padx=10, pady=(0, 10))

        self._audio_time_label = ttk.Label(bottom, text="00:00 / 00:00")
        self._audio_time_label.pack(side=tk.LEFT)

        vol_frame = ttk.Frame(bottom)
        vol_frame.pack(side=tk.RIGHT)
        ttk.Label(vol_frame, text=(self._t("Volumen:") if hasattr(self, "_t") else "Volumen:")).pack(side=tk.LEFT)
        self._audio_volume = tk.IntVar(value=100)
        self._audio_volume_scale = ttk.Scale(vol_frame, from_=0, to=100, orient=tk.HORIZONTAL, length=120, command=self._audio_set_volume, variable=self._audio_volume)
        self._audio_volume_scale.pack(side=tk.LEFT, padx=(6, 0))

        self._audio_instance = None
        self._audio_player = None
        self._audio_media = None
        self._audio_is_playing = False
        self._audio_path_by_index = []
        self._audio_current_path = ''
        self._audio_ffplay = None
        self._audio_ffplay_exe = self._resolve_tool_exe(('ffplay.exe', 'ffplay'), os.path.join('bin', 'ffmpeg'))
        self._audio_mpv_exe = self._resolve_tool_exe(('mpv.exe', 'mpv'), os.path.join('bin', 'mpv'))
        self._audio_duration_s = 0.0

        if AUDIO_VLC_AVAILABLE:
            try:
                self._audio_instance = vlc.Instance('--no-video')
                self._audio_player = self._audio_instance.media_player_new()
                self._audio_player.audio_set_volume(100)
            except Exception:
                self._audio_instance = None
                self._audio_player = None

        if not self._audio_player:
            if self._audio_mpv_exe:
                self._audio_now_label.configure(text=(self._t("VLC no disponible: se intentará mpv") if hasattr(self, "_t") else "VLC no disponible: se intentará mpv"))
            else:
                self._audio_now_label.configure(text=(self._t("VLC no disponible: se intentará ffplay") if hasattr(self, "_t") else "VLC no disponible: se intentará ffplay"))

        try:
            if not hasattr(self, '_audio_tick_started'):
                self._audio_tick_started = True
                d = 250
                try:
                    if self._ultra_low_resource_enabled():
                        d = 1000
                except Exception:
                    d = 250
                self.root.after(d, self._audio_tick)
        except Exception:
            pass

    def _audio_add_files(self):
        filetypes = [
            ((self._t('Audio') if hasattr(self, '_t') else 'Audio'), '*.mp3 *.wav *.flac *.ogg *.opus *.m4a *.aac *.wma *.aiff *.aif *.alac'),
            ('Ultra outputs', '*_ultra.* *.ultra*'),
            ((self._t('Todos') if hasattr(self, '_t') else 'Todos'), '*.*')
        ]
        paths = []
        try:
            paths = list(filedialog.askopenfilenames(title=(self._t('Agregar audio') if hasattr(self, '_t') else 'Agregar audio'), filetypes=filetypes) or [])
        except Exception:
            paths = []
        if not paths:
            return
        for p in paths:
            try:
                p2 = os.path.abspath(p)
            except Exception:
                p2 = p
            if not p2:
                continue
            try:
                self._audio_path_by_index.append(p2)
                self._audio_listbox.insert(tk.END, os.path.basename(p2))
            except Exception:
                pass

    def _audio_remove_selected(self):
        try:
            sel = list(self._audio_listbox.curselection() or [])
        except Exception:
            sel = []
        if not sel:
            return
        for i in sorted(sel, reverse=True):
            try:
                self._audio_listbox.delete(i)
            except Exception:
                pass
            try:
                if 0 <= i < len(self._audio_path_by_index):
                    self._audio_path_by_index.pop(i)
            except Exception:
                pass

    def _audio_clear(self):
        try:
            self._audio_listbox.delete(0, tk.END)
        except Exception:
            pass
        try:
            self._audio_path_by_index = []
        except Exception:
            pass

    def _audio_play_selected(self):
        try:
            sel = list(self._audio_listbox.curselection() or [])
        except Exception:
            sel = []
        if not sel:
            return
        idx = int(sel[0])
        try:
            path = self._audio_path_by_index[idx]
        except Exception:
            path = None
        if path:
            self._audio_load(path)
            self._audio_play()

    def _audio_load(self, path):
        self._audio_stop()
        try:
            self._audio_current_path = str(path or '')
        except Exception:
            self._audio_current_path = ''
        try:
            self._audio_now_label.configure(text=f"{os.path.basename(path)}")
        except Exception:
            pass

        self._audio_duration_s = 0.0
        if self._audio_player and self._audio_instance:
            try:
                self._audio_media = self._audio_instance.media_new(path)
                self._audio_player.set_media(self._audio_media)
                self._audio_player.play()
                self._audio_player.pause()
                try:
                    self._audio_duration_s = float(self._audio_player.get_length() or 0) / 1000.0
                except Exception:
                    self._audio_duration_s = 0.0
            except Exception:
                self._audio_media = None

        try:
            if self._audio_duration_s and self._audio_duration_s > 0:
                self._audio_progress.configure(to=self._audio_duration_s)
                self._audio_time_label.configure(text=f"00:00 / {self._format_time(self._audio_duration_s)}")
            else:
                self._audio_progress.configure(to=100.0)
                self._audio_time_label.configure(text="00:00 / 00:00")
        except Exception:
            pass

    def _audio_play(self):
        try:
            if (not self._audio_current_path) and hasattr(self, '_audio_listbox'):
                sel = list(self._audio_listbox.curselection() or [])
                if sel:
                    self._audio_play_selected()
                    return
        except Exception:
            pass

        if self._audio_player:
            try:
                self._audio_player.play()
                self._audio_is_playing = True
                self._audio_play_btn.configure(text=(self._t('⏸ Pausa') if hasattr(self, '_t') else '⏸ Pausa'))
            except Exception:
                self._audio_is_playing = False
        else:
            try:
                self._audio_stop_ffplay()
                if not self._audio_current_path:
                    return
                if self._audio_mpv_exe:
                    self._audio_ffplay = subprocess.Popen(
                        [
                            self._audio_mpv_exe,
                            '--no-terminal',
                            '--force-window=no',
                            '--keep-open=no',
                            '--no-video',
                            self._audio_current_path,
                        ],
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        **self._subprocess_hidden_window_kwargs(),
                    )
                else:
                    if not self._audio_ffplay_exe:
                        raise RuntimeError('mpv/ffplay no disponible')
                    self._audio_ffplay = subprocess.Popen(
                        [
                            self._audio_ffplay_exe,
                            '-nodisp',
                            '-autoexit',
                            '-loglevel',
                            'warning',
                            self._audio_current_path,
                        ],
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        **self._subprocess_hidden_window_kwargs(),
                    )
            except Exception:
                try:
                    messagebox.showerror((self._t('Error') if hasattr(self, '_t') else 'Error'), (self._t('No se pudo reproducir audio (VLC/mpv/ffplay no disponible)') if hasattr(self, '_t') else 'No se pudo reproducir audio (VLC/mpv/ffplay no disponible)'))
                except Exception:
                    pass

    def _audio_toggle_play(self):
        try:
            if not self._audio_player:
                self._audio_play()
                return
            if not self._audio_media:
                self._audio_play()
                return
            if self._audio_is_playing:
                self._audio_player.pause()
                self._audio_is_playing = False
                self._audio_play_btn.configure(text=(self._t('▶ Play') if hasattr(self, '_t') else '▶ Play'))
            else:
                self._audio_player.play()
                self._audio_is_playing = True
                self._audio_play_btn.configure(text=(self._t('⏸ Pausa') if hasattr(self, '_t') else '⏸ Pausa'))
        except Exception:
            pass

    def _audio_stop_ffplay(self):
        try:
            if self._audio_ffplay is not None and self._audio_ffplay.poll() is None:
                self._audio_ffplay.terminate()
        except Exception:
            pass
        self._audio_ffplay = None

    def _audio_stop(self):
        try:
            self._audio_stop_ffplay()
        except Exception:
            pass
        try:
            if self._audio_player:
                self._audio_player.stop()
        except Exception:
            pass
        self._audio_is_playing = False
        try:
            self._audio_play_btn.configure(text=(self._t('▶ Play') if hasattr(self, '_t') else '▶ Play'))
        except Exception:
            pass
        try:
            self._audio_progress_var.set(0.0)
        except Exception:
            pass

    def _audio_on_seek_release(self, _event):
        if not self._audio_player:
            return
        try:
            t = float(self._audio_progress_var.get() or 0.0)
            self._audio_player.set_time(int(t * 1000.0))
        except Exception:
            pass

    def _audio_set_volume(self, value):
        try:
            v = int(float(value))
        except Exception:
            v = 100
        if self._audio_player:
            try:
                self._audio_player.audio_set_volume(v)
            except Exception:
                pass

    def _audio_tick(self):
        playing = False
        try:
            playing = bool(getattr(self, '_audio_is_playing', False))
        except Exception:
            playing = False
        if not playing:
            try:
                if self._audio_player and hasattr(self._audio_player, 'is_playing'):
                    playing = bool(self._audio_player.is_playing())
            except Exception:
                playing = False
        if not playing:
            try:
                if self._audio_ffplay is not None and self._audio_ffplay.poll() is None:
                    playing = True
            except Exception:
                playing = False

        try:
            if playing and self._audio_player:
                cur = float(self._audio_player.get_time() or 0) / 1000.0
                total = float(self._audio_player.get_length() or 0) / 1000.0
                if total > 0:
                    self._audio_progress.configure(to=total)
                    self._audio_progress_var.set(cur)
                    self._audio_time_label.configure(text=f"{self._format_time(cur)} / {self._format_time(total)}")
                    if cur >= total - 0.4:
                        self._audio_is_playing = False
                        self._audio_play_btn.configure(text='▶ Play')
        except Exception:
            pass
        try:
            d = 250
            try:
                if not playing:
                    d = 1000
                    if self._ultra_low_resource_enabled():
                        d = 2000
            except Exception:
                d = 250
            self.root.after(d, self._audio_tick)
        except Exception:
            pass

    def create_compress_tab(self):
        # Similar a la versión anterior pero con info actualizada
        container = ttk.Frame(self.compress_frame, padding=20)
        container.pack(fill=tk.BOTH, expand=True)
        try:
            if hasattr(self, '_start_recent_queue_poller'):
                self._start_recent_queue_poller()
        except Exception:
            pass

        # Panel izquierdo
        left_panel = ttk.Frame(container)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ttk.Label(left_panel, text=(self._t("Archivos para compresión experimental:") if hasattr(self, "_t") else "Archivos para compresión experimental:")).pack(anchor='w', pady=(0, 10))

        # Botones
        btn_frame = ttk.Frame(left_panel)
        btn_frame.pack(fill=tk.X, pady=(0, 10))

        add_btn = ttk.Menubutton(btn_frame, text=(self._t("Agregar ▾") if hasattr(self, "_t") else "Agregar ▾"))
        add_menu = tk.Menu(add_btn, tearoff=0)
        add_menu.add_command(label=(self._t("Archivos...") if hasattr(self, "_t") else "Archivos..."), command=self.add_files)
        add_menu.add_command(label=(self._t("Carpeta...") if hasattr(self, "_t") else "Carpeta..."), command=self.add_folder)
        try:
            add_btn.config(menu=add_menu)
        except Exception:
            try:
                add_btn['menu'] = add_menu
            except Exception:
                pass
        add_btn.menu = add_menu
        try:
            add_btn.configure(style='CompressorText.TMenubutton')
        except Exception:
            pass
        add_btn.pack(side=tk.LEFT, padx=(0, 10))

        clear_btn = ttk.Button(btn_frame, text=(self._t("Limpiar") if hasattr(self, "_t") else "Limpiar"), command=self.clear_list, style='CompressorText.TButton')
        clear_btn.pack(side=tk.LEFT)
        
        select_all_btn = ttk.Button(btn_frame, text=(self._t("Seleccionar todo") if hasattr(self, "_t") else "Seleccionar todo"), command=getattr(self, '_compress_select_all', None) or (lambda: None))
        try:
            select_all_btn.configure(style='CompressorText.TButton')
        except Exception:
            pass
        select_all_btn.pack(side=tk.LEFT, padx=(10, 0))

        # Lista de archivos
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill=tk.BOTH, expand=True)

        columns = ('Archivo', 'Tamaño', 'Estado')
        self.files_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

        for col in columns:
            self.files_tree.heading(col, text=(self._t(col) if hasattr(self, "_t") else col))

        self.files_tree.column('Archivo', width=260)
        self.files_tree.column('Tamaño', width=95)
        self.files_tree.column('Estado', width=180)

        tree_container = ttk.Frame(list_frame)
        tree_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.files_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Panel derecho
        right_panel = ttk.Frame(container, width=350)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        right_panel.pack_propagate(False)

        self._compress_opts_frame = ttk.Labelframe(right_panel, text=(self._t("Opciones por tipo") if hasattr(self, "_t") else "Opciones por tipo"))
        self._compress_opts_frame.pack(fill=tk.X, pady=(0, 12))

        self._compress_selected_type_label = ttk.Label(self._compress_opts_frame, text=(self._t("Tipo: -") if hasattr(self, "_t") else "Tipo: -"))
        self._compress_selected_type_label.pack(anchor='w', padx=10, pady=(8, 0))
        self._compress_selected_name_label = ttk.Label(self._compress_opts_frame, text=(self._t("Archivo: -") if hasattr(self, "_t") else "Archivo: -"))
        self._compress_selected_name_label.pack(anchor='w', padx=10, pady=(2, 8))

        self._video_opts_frame = ttk.Frame(self._compress_opts_frame)
        self._video_action_var = tk.StringVar(value='ai_best')

        ttk.Label(self._video_opts_frame, text=(self._t("Video:") if hasattr(self, "_t") else "Video:")).pack(anchor='w', padx=10, pady=(2, 6))
        ttk.Radiobutton(
            self._video_opts_frame,
            text=(self._t("Compresión IA (Mejor)") if hasattr(self, "_t") else "Compresión IA (Mejor)"),
            value='ai_best',
            variable=self._video_action_var,
            command=getattr(self, '_compress_on_video_action_change', None),
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._video_opts_frame,
            text=(self._t("Compresión (Compatibilidad 100%)") if hasattr(self, "_t") else "Compresión (Compatibilidad 100%)"),
            value='keep_codec',
            variable=self._video_action_var,
            command=getattr(self, '_compress_on_video_action_change', None),
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._video_opts_frame,
            text=(self._t("Cambiar formato a MP4") if hasattr(self, "_t") else "Cambiar formato a MP4"),
            value='mp4_solo',
            variable=self._video_action_var,
            command=getattr(self, '_compress_on_video_action_change', None),
        ).pack(anchor='w', padx=10, pady=2)

        ttk.Radiobutton(
            self._video_opts_frame,
            text=(self._t("Cambiar formato a MKV") if hasattr(self, "_t") else "Cambiar formato a MKV"),
            value='mkv_solo',
            variable=self._video_action_var,
            command=getattr(self, '_compress_on_video_action_change', None),
        ).pack(anchor='w', padx=10, pady=2)

        ttk.Radiobutton(
            self._video_opts_frame,
            text=(self._t("Cambiar formato a AVI") if hasattr(self, "_t") else "Cambiar formato a AVI"),
            value='avi_solo',
            variable=self._video_action_var,
            command=getattr(self, '_compress_on_video_action_change', None),
        ).pack(anchor='w', padx=10, pady=2)

        self._image_opts_frame = ttk.Frame(self._compress_opts_frame)
        self._image_action_var = tk.StringVar(value='ai_best')
        ttk.Label(self._image_opts_frame, text=(self._t("Imagen:") if hasattr(self, "_t") else "Imagen:")).pack(anchor='w', padx=10, pady=(2, 6))
        ttk.Radiobutton(
            self._image_opts_frame,
            text=(self._t("Compresión IA (Mejor)") if hasattr(self, "_t") else "Compresión IA (Mejor)"),
            value='ai_best',
            variable=self._image_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._image_opts_frame,
            text=(self._t("Convertir + comprimir a WEBP") if hasattr(self, "_t") else "Convertir + comprimir a WEBP"),
            value='img_webp',
            variable=self._image_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._image_opts_frame,
            text=(self._t("Convertir + comprimir a JPG (JPEG)") if hasattr(self, "_t") else "Convertir + comprimir a JPG (JPEG)"),
            value='img_jpeg',
            variable=self._image_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._image_opts_frame,
            text=(self._t("Convertir + comprimir a PNG") if hasattr(self, "_t") else "Convertir + comprimir a PNG"),
            value='img_png',
            variable=self._image_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._image_opts_frame,
            text=(self._t("Convertir + comprimir a ICO (.ico)") if hasattr(self, "_t") else "Convertir + comprimir a ICO (.ico)"),
            value='img_ico',
            variable=self._image_action_var,
        ).pack(anchor='w', padx=10, pady=2)

        self._audio_opts_frame = ttk.Frame(self._compress_opts_frame)
        self._audio_action_var = tk.StringVar(value='ai_best')
        ttk.Label(self._audio_opts_frame, text=(self._t("Audio:") if hasattr(self, "_t") else "Audio:")).pack(anchor='w', padx=10, pady=(2, 6))
        ttk.Radiobutton(
            self._audio_opts_frame,
            text=(self._t("Compresión IA (Mejor)") if hasattr(self, "_t") else "Compresión IA (Mejor)"),
            value='ai_best',
            variable=self._audio_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._audio_opts_frame,
            text=(self._t("Convertir + comprimir a OPUS") if hasattr(self, "_t") else "Convertir + comprimir a OPUS"),
            value='audio_opus',
            variable=self._audio_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._audio_opts_frame,
            text=(self._t("Convertir + comprimir a MP3") if hasattr(self, "_t") else "Convertir + comprimir a MP3"),
            value='audio_mp3',
            variable=self._audio_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._audio_opts_frame,
            text=(self._t("Convertir + comprimir a OGG") if hasattr(self, "_t") else "Convertir + comprimir a OGG"),
            value='audio_ogg',
            variable=self._audio_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._audio_opts_frame,
            text=(self._t("Convertir + comprimir a M4A (AAC)") if hasattr(self, "_t") else "Convertir + comprimir a M4A (AAC)"),
            value='audio_aac',
            variable=self._audio_action_var,
        ).pack(anchor='w', padx=10, pady=2)

        self._doc_opts_frame = ttk.Frame(self._compress_opts_frame)
        self._document_action_var = tk.StringVar(value='ai_best')
        ttk.Label(self._doc_opts_frame, text=(self._t("Documento:") if hasattr(self, "_t") else "Documento:")).pack(anchor='w', padx=10, pady=(2, 6))
        ttk.Radiobutton(
            self._doc_opts_frame,
            text=(self._t("Compresión IA (Mejor)") if hasattr(self, "_t") else "Compresión IA (Mejor)"),
            value='ai_best',
            variable=self._document_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._doc_opts_frame,
            text=(self._t("Forzar salida ULTRA (.ultra)") if hasattr(self, "_t") else "Forzar salida ULTRA (.ultra)"),
            value='doc_ultra',
            variable=self._document_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        self._doc_pdf_opts_frame = ttk.Frame(self._doc_opts_frame)
        self._doc_pdf_opts_frame.pack(fill=tk.X, expand=True) # Ensure frame is packed
        ttk.Radiobutton(
            self._doc_pdf_opts_frame,
            text=(self._t("Convertir + comprimir a PDF") if hasattr(self, "_t") else "Convertir + comprimir a PDF"),
            value='doc_pdf',
            variable=self._document_action_var,
        ).pack(anchor='w', padx=10, pady=2)
        ttk.Radiobutton(
            self._doc_pdf_opts_frame,
            text=(self._t("Convertir + comprimir a DJVU") if hasattr(self, "_t") else "Convertir + comprimir a DJVU"),
            value='doc_djvu',
            variable=self._document_action_var,
        ).pack(anchor='w', padx=10, pady=(0, 2))

        # Botón comprimir
        self.compress_btn = ttk.Button(right_panel, text=(self._t("Iniciar Compresión") if hasattr(self, "_t") else "Iniciar Compresión"), command=self.compress_images, style='CompressorText.TButton')
        try:
            self.compress_btn.configure(state=tk.DISABLED)
        except Exception:
            pass
        self.compress_btn.pack(pady=20)

        try:
            self.files_tree.bind('<<TreeviewSelect>>', getattr(self, '_compress_on_files_tree_select', lambda _e: None))
        except Exception:
            pass

        # Progreso
        progress_frame = ttk.Frame(right_panel)
        progress_frame.pack(fill=tk.X, pady=10)

        self.progress = ttk.Progressbar(progress_frame, mode='determinate', length=300, style='Horizontal.TProgressbar')
        self.progress.pack(fill=tk.X)

        self.progress_label = ttk.Label(progress_frame, text="")
        self.progress_label.pack(anchor='w', pady=(4, 0))

        # Resumen (Oculto)
        self.summary_frame = ttk.Frame(right_panel)
        # self.summary_frame.pack(fill=tk.X, pady=20)

        self.summary_text = tk.Text(self.summary_frame, height=1, width=1)
        # self.summary_text.pack(padx=10, pady=10)
        try:
            if hasattr(self, '_queue_persistence_load'):
                self._queue_persistence_load()
        except Exception:
            pass

    def _compress_select_all(self):
        tree = getattr(self, 'files_tree', None)
        if tree is None:
            return
        try:
            ids = tree.get_children()
        except Exception:
            ids = ()
        if not ids:
            return
        try:
            tree.selection_set(ids)
        except Exception:
            try:
                tree.selection_add(ids)
            except Exception:
                pass
        try:
            if hasattr(self, '_compress_on_files_tree_select'):
                self._compress_on_files_tree_select(None)
        except Exception:
            pass

    def _compress_on_video_action_change(self):
        return

    def _compress_on_files_tree_select(self, _event=None):
        def _tr(s):
            try:
                if hasattr(self, '_translate_text'):
                    return self._translate_text(s)
            except Exception:
                pass
            return s

        try:
            sel = self.files_tree.selection()
        except Exception:
            sel = ()
        if not sel:
            try:
                self._compress_selected_type_label.configure(text=_tr("Tipo: -"))
                self._compress_selected_name_label.configure(text=_tr("Archivo: -"))
            except Exception:
                pass
            try:
                self._video_opts_frame.pack_forget()
            except Exception:
                pass
            try:
                self._image_opts_frame.pack_forget()
            except Exception:
                pass
            try:
                self._audio_opts_frame.pack_forget()
            except Exception:
                pass
            try:
                self._doc_opts_frame.pack_forget()
            except Exception:
                pass
            return

        video_exts = ('.mp4', '.m4v', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.mpg', '.mpeg', '.ts', '.m2ts', '.mts', '.3gp', '.3g2', '.ogv')
        audio_exts = ('.mp3', '.ogg', '.opus', '.wav', '.flac', '.m4a', '.aac', '.wma', '.aiff', '.aif', '.aifc', '.alac', '.caf')
        image_exts = ('.jpg', '.jpeg', '.jpe', '.jfif', '.png', '.bmp', '.gif', '.tif', '.tiff', '.webp', '.avif')
        doc_exts = ('.txt', '.md', '.rtf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx', '.pdf', '.epub', '.json', '.xml', '.csv', '.log', '.html', '.htm', '.ini', '.cfg', '.yaml', '.yml', '.toml', '.js', '.css', '.py', '.ts', '.tsx', '.jsx', '.java', '.c', '.cpp', '.h', '.hpp', '.go', '.rs', '.sql', '.ps1', '.bat', '.sh', '.ultra', '.zip', '.rar', '.7z', '.tar', '.gz', '.tgz', '.bz2', '.xz')

        have_video = False
        have_audio = False
        have_image = False
        have_document = False
        have_pdf = False
        names = []

        for iid in sel:
            idx = None
            try:
                idx = int(str(iid)) - 1
            except Exception:
                idx = None

            path = ''
            if idx is not None:
                try:
                    if 0 <= idx < len(self.files_to_compress):
                        path = str(self.files_to_compress[idx] or '')
                except Exception:
                    path = ''
            if not path:
                continue

            try:
                names.append(os.path.basename(os.path.normpath(path)))
            except Exception:
                names.append(str(path))

            try:
                if os.path.isdir(path):
                    continue
                ext = os.path.splitext(path)[1].lower()
                if ext in video_exts:
                    have_video = True
                elif ext in audio_exts:
                    have_audio = True
                elif ext in image_exts:
                    have_image = True
                elif ext in doc_exts:
                    have_document = True
                    if ext == '.pdf':
                        have_pdf = True
            except Exception:
                continue

        types = []
        if have_video:
            types.append(_tr("Video"))
        if have_audio:
            types.append(_tr("Audio"))
        if have_image:
            types.append(_tr("Imagen"))
        if have_document:
            types.append(_tr("Documento"))

        try:
            if types:
                if len(types) == 1:
                    self._compress_selected_type_label.configure(text=f"{_tr('Tipo:')} {types[0]}")
                else:
                    self._compress_selected_type_label.configure(text=f"{_tr('Tipos:')} {', '.join(types)}")
            else:
                self._compress_selected_type_label.configure(text=_tr("Tipo: -"))
        except Exception:
            pass

        try:
            n = len(sel)
            if n == 1 and names:
                self._compress_selected_name_label.configure(text=f"{_tr('Archivo:')} {names[0]}")
            else:
                self._compress_selected_name_label.configure(text=f"{_tr('Seleccionados:')} {n}")
        except Exception:
            pass

        try:
            self._video_opts_frame.pack_forget()
        except Exception:
            pass
        try:
            self._image_opts_frame.pack_forget()
        except Exception:
            pass
        try:
            self._audio_opts_frame.pack_forget()
        except Exception:
            pass
        try:
            self._doc_opts_frame.pack_forget()
        except Exception:
            pass

        if have_video:
            try:
                self._video_opts_frame.pack(fill=tk.X, padx=0, pady=(0, 0))
            except Exception:
                pass
        if have_image:
            try:
                self._image_opts_frame.pack(fill=tk.X, padx=0, pady=(0, 0))
            except Exception:
                pass
        if have_audio:
            try:
                self._audio_opts_frame.pack(fill=tk.X, padx=0, pady=(0, 0))
            except Exception:
                pass
        if have_document:
            try:
                self._doc_opts_frame.pack(fill=tk.X, padx=0, pady=(0, 0))
            except Exception:
                pass
            try:
                if have_pdf:
                    if not self._doc_pdf_opts_frame.winfo_ismapped():
                        self._doc_pdf_opts_frame.pack(fill=tk.X, padx=0, pady=(0, 6))
                else:
                    self._doc_pdf_opts_frame.pack_forget()
            except Exception:
                try:
                    self._doc_pdf_opts_frame.pack_forget()
                except Exception:
                    pass

    def create_techniques_tab(self):
        """Pestaña que muestra las técnicas experimentales"""
        main_frame = ttk.Frame(self.techniques_frame, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="Técnicas Experimentales Activas").pack(pady=20)

        techniques_text = """
🧬 TÉCNICAS DE ANÁLISIS AVANZADO:
• Detección de complejidad visual
• Análisis de densidad de bordes
• Estimación de nivel de ruido
• Detección de regiones de texto
• Detección de rostros (tonos piel)
• Análisis de gradientes de color
• Cálculo de harmonía cromática

🔬 TÉCNICAS DE COMPRESIÓN EXPERIMENTAL:
• Cuantización con dithering Floyd-Steinberg
• Resize-then-upscale inteligente
• AVIF con optimización de tiles
• WebP con segmentación avanzada
• JPEG estilo Mozjpeg
• PNG con paletas adaptativas
• Eliminación de metadatos avanzada

🧠 APRENDIZAJE CONTINUO:
• Base de datos de patrones
• Optimización de parámetros
• Servicio en segundo plano 24/7
• Sistema tray integrado
• Simulación de descubrimiento
        """

        text_widget = tk.Text(main_frame, height=20, width=80)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert('1.0', techniques_text)
        text_widget.config(state=tk.DISABLED)

    def create_results_tab(self):
        """Pestaña de resultados mejorada"""
        main_frame = ttk.Frame(self.results_frame, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(main_frame)
        header.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(header, text="Resultados de Compresión Experimental").pack(side=tk.LEFT)

        export_btn = ttk.Button(header, text="Exportar Estadísticas", command=self.export_stats, style='CompressorText.TButton')
        export_btn.pack(side=tk.RIGHT)

        # Tabla de resultados
        columns = ('Imagen', 'Original', 'Comprimido', 'Ratio', 'Ahorro', 'Formato', 'Técnica')
        self.results_tree = ttk.Treeview(main_frame, columns=columns, show='tree headings', height=20)

        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=120)

        v_scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.results_tree.yview)
        h_scrollbar = ttk.Scrollbar(main_frame, orient='horizontal', command=self.results_tree.xview)
        self.results_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
