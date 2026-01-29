import tkinter as tk
from tkinter import ttk
import tkinter.font as tkfont
import json
import os
import sys
 
class ThemeMixin:
    def __init__(self):
        self.dark_mode = False
        self.theme = 'formal'
        self.language = 'es'
        try:
            self._rounded_tab_images = None
        except Exception:
            pass
        try:
            self._app_icon_applied = False
        except Exception:
            pass
        try:
            self._app_icon_images = None
        except Exception:
            pass
        self.colors = {
            'light': {
                'bg': '#f0f0f0',
                'fg': 'black',
                'entry_bg': 'white',
                'entry_fg': 'black',
                'list_bg': 'white',
                'list_fg': 'black',
                'btn_bg': '#e1e1e1',
                'btn_fg': 'black',
                'frame_bg': '#f0f0f0',
                'highlight': '#2196F3'
            },
            'dark': {
                'bg': '#2b2b2b',
                'fg': '#e0e0e0',
                'entry_bg': '#3c3f41',
                'entry_fg': '#e0e0e0',
                'list_bg': '#3c3f41',
                'list_fg': '#e0e0e0',
                'btn_bg': '#404040',
                'btn_fg': '#e0e0e0',
                'frame_bg': '#2b2b2b',
                'highlight': '#528bff'
            },
            'formal': {
                'bg': '#f5f6f8',
                'fg': '#111111',
                'entry_bg': 'white',
                'entry_fg': '#111111',
                'list_bg': 'white',
                'list_fg': '#111111',
                'btn_bg': '#f0f0f0',
                'btn_fg': '#111111',
                'frame_bg': '#f5f6f8',
                'highlight': '#0078D4',
                'highlight2': '#005A9E'
            }
        }
        self.config_file = self._resolve_config_file_path()

    def _app_resource_search_dirs(self):
        dirs = []
        try:
            if bool(getattr(sys, 'frozen', False)):
                try:
                    exe_dir = os.path.dirname(sys.executable)
                except Exception:
                    exe_dir = None
                if exe_dir:
                    dirs.append(exe_dir)
                    dirs.append(os.path.join(exe_dir, 'zz_internal'))
                    dirs.append(os.path.join(exe_dir, '_internal'))
                try:
                    meipass = getattr(sys, '_MEIPASS', None)
                except Exception:
                    meipass = None
                if meipass:
                    dirs.append(meipass)
        except Exception:
            pass
        try:
            here = os.path.dirname(os.path.abspath(__file__))
        except Exception:
            here = None
        if here:
            dirs.append(here)
            dirs.append(os.path.dirname(here))
        try:
            dirs.append(os.getcwd())
        except Exception:
            pass
        out = []
        seen = set()
        for d in dirs:
            try:
                d2 = os.path.abspath(str(d or ''))
            except Exception:
                d2 = str(d or '')
            if not d2:
                continue
            if d2 in seen:
                continue
            try:
                seen.add(d2)
            except Exception:
                pass
            out.append(d2)
        return out

    def _app_find_resource(self, names):
        if isinstance(names, (str, bytes)):
            names = [names]
        dirs = self._app_resource_search_dirs()
        for d in dirs:
            for nm in (names or []):
                try:
                    p = os.path.join(d, str(nm))
                except Exception:
                    p = ''
                try:
                    if p and os.path.isfile(p):
                        return p
                except Exception:
                    pass
        return ''

    def apply_app_icon(self):
        root = getattr(self, 'root', None)
        if root is None:
            return False
        preferred = 'UltraCompressorApp'
        try:
            if bool(getattr(sys, 'frozen', False)):
                preferred = os.path.splitext(os.path.basename(sys.executable or ''))[0] or preferred
            else:
                preferred = os.path.splitext(os.path.basename(sys.argv[0] or ''))[0] or preferred
        except Exception:
            preferred = 'UltraCompressorApp'

        if 'nube' in str(preferred).lower():
            ico_names = ('UltraNubeR2.ico', 'UltraCompressorApp.ico', 'app.ico', 'icon.ico')
            png_names = ('UltraNubeR2.png', 'UltraCompressorApp.png', 'app.png', 'icon.png')
        else:
            ico_names = ('UltraCompressorApp.ico', 'UltraNubeR2.ico', 'app.ico', 'icon.ico')
            png_names = ('UltraCompressorApp.png', 'UltraNubeR2.png', 'app.png', 'icon.png')

        ico = self._app_find_resource(ico_names)
        if ico:
            try:
                root.iconbitmap(ico)
                self._app_icon_images = None
                return True
            except Exception:
                pass
        png = self._app_find_resource(png_names)
        if png:
            try:
                img = tk.PhotoImage(file=png, master=root)
                root.iconphoto(True, img)
                self._app_icon_images = [img]
                return True
            except Exception:
                pass
            try:
                from PIL import Image, ImageTk
                im = Image.open(png)
                img = ImageTk.PhotoImage(im, master=root)
                root.iconphoto(True, img)
                self._app_icon_images = [img]
                return True
            except Exception:
                pass
        return False

    def _resolve_config_file_path(self):
        try:
            env_file = str(os.environ.get('ULTRA_CONFIG_FILE') or '').strip()
        except Exception:
            env_file = ''
        if env_file:
            try:
                return os.path.abspath(env_file)
            except Exception:
                return env_file

        try:
            if bool(getattr(sys, 'frozen', False)):
                exe_dir = None
                try:
                    exe_dir = os.path.dirname(sys.executable)
                except Exception:
                    exe_dir = None
                if exe_dir:
                    cand = None
                    try:
                        cand = os.path.join(exe_dir, 'app_config.json')
                    except Exception:
                        cand = None
                    if cand:
                        can_write = True
                        probe = None
                        try:
                            probe = os.path.join(exe_dir, '__ultra_write_probe__.tmp')
                        except Exception:
                            probe = None
                        if probe:
                            try:
                                with open(probe, 'w', encoding='utf-8') as _f:
                                    _f.write('')
                                try:
                                    os.remove(probe)
                                except Exception:
                                    pass
                            except Exception:
                                can_write = False
                        if can_write:
                            return cand
        except Exception:
            pass

        base_dir = None
        try:
            base_dir = str(os.environ.get('ULTRA_CONFIG_DIR') or '').strip()
        except Exception:
            base_dir = ''
        if not base_dir:
            try:
                base_dir = os.environ.get('APPDATA') or os.environ.get('LOCALAPPDATA')
            except Exception:
                base_dir = None
            if not base_dir:
                try:
                    base_dir = os.path.expanduser('~')
                except Exception:
                    base_dir = os.getcwd()
            try:
                base_dir = os.path.join(base_dir, 'UltraCompressorApp')
            except Exception:
                pass

        try:
            os.makedirs(base_dir, exist_ok=True)
        except Exception:
            pass

        cfg_path = None
        try:
            cfg_path = os.path.join(base_dir, 'app_config.json')
        except Exception:
            cfg_path = 'app_config.json'

        try:
            if not os.path.exists(cfg_path):
                legacy = None
                try:
                    if bool(getattr(sys, 'frozen', False)):
                        legacy = os.path.join(os.path.dirname(sys.executable), 'app_config.json')
                    else:
                        legacy = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app_config.json')
                except Exception:
                    legacy = None
                if legacy and os.path.isfile(legacy):
                    try:
                        with open(legacy, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        if isinstance(data, dict):
                            with open(cfg_path, 'w', encoding='utf-8') as f:
                                json.dump(data, f, ensure_ascii=False)
                    except Exception:
                        pass
        except Exception:
            pass

        return cfg_path
 
    def _first_run_choose_language(self):
        root = None
        try:
            root = getattr(self, 'root', None)
        except Exception:
            root = None
        if root is None:
            return 'en'

        chosen = {'lang': None}
        win = None
        try:
            win = tk.Toplevel(root)
        except Exception:
            return 'en'

        try:
            win.title("Idioma / Language")
        except Exception:
            pass
        try:
            win.resizable(False, False)
        except Exception:
            pass
        try:
            win.transient(root)
        except Exception:
            pass
        try:
            win.grab_set()
        except Exception:
            pass

        container = ttk.Frame(win, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        ttk.Label(container, text="Elegí idioma / Choose language").pack(anchor='w')
        ttk.Label(container, text="Este ajuste se guarda y se puede cambiar después.").pack(anchor='w', pady=(6, 0))
        ttk.Label(container, text="This setting is saved and can be changed later.").pack(anchor='w')

        btns = ttk.Frame(container)
        btns.pack(fill=tk.X, pady=(14, 0))

        def _pick(lang):
            try:
                chosen['lang'] = lang
            except Exception:
                pass
            try:
                win.destroy()
            except Exception:
                pass

        ttk.Button(btns, text="Español", command=lambda: _pick('es')).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btns, text="English", command=lambda: _pick('en')).pack(side=tk.LEFT)

        try:
            win.update_idletasks()
        except Exception:
            pass
        try:
            w = int(win.winfo_reqwidth())
            h = int(win.winfo_reqheight())
            x = int(root.winfo_rootx() + (root.winfo_width() // 2) - (w // 2))
            y = int(root.winfo_rooty() + (root.winfo_height() // 2) - (h // 2))
            win.geometry(f"+{x}+{y}")
        except Exception:
            pass
        try:
            root.wait_window(win)
        except Exception:
            pass

        try:
            lang = str(chosen.get('lang') or '').strip().lower()
        except Exception:
            lang = ''
        if lang not in ('es', 'en'):
            lang = 'en'
        return lang

    def load_theme_config(self):
        try:
            self.dark_mode = False
            self.theme = 'formal'
        except Exception:
            pass

        config = {}
        has_config_file = False
        try:
            has_config_file = bool(os.path.exists(self.config_file))
        except Exception:
            has_config_file = False

        if has_config_file:
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            except Exception:
                config = {}

        try:
            lang = str((config or {}).get('language') or '').strip().lower()
        except Exception:
            lang = ''

        if lang in ('es', 'en'):
            try:
                self.language = lang
            except Exception:
                pass
            return

        try:
            self.language = self._first_run_choose_language()
        except Exception:
            try:
                self.language = 'en'
            except Exception:
                pass

        try:
            self.save_theme_config()
        except Exception:
            pass

    def save_theme_config(self):
        try:
            config = {}
            if os.path.exists(self.config_file):
                try:
                    with open(self.config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                except:
                    pass

            config['theme'] = 'formal'
            config['dark_mode'] = False
            try:
                config['language'] = str(getattr(self, 'language', 'es') or 'es').strip().lower()
            except Exception:
                config['language'] = 'es'
            
            try:
                os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            except Exception:
                pass
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f)
        except:
            pass

    def set_theme(self, theme_name):
        self.theme = 'formal'
        self.dark_mode = False
        self.apply_theme()
        self.save_theme_config()

    def toggle_theme(self):
        self.theme = 'formal'
        self.dark_mode = False
        self.apply_theme()
        self.save_theme_config()

    def get_current_colors(self):
        try:
            return self.colors['formal']
        except Exception:
            return self.colors.get('dark') or self.colors.get('light')

    def _choose_retro_font_family(self):
        try:
            fams = set(tkfont.families(self.root))
        except Exception:
            fams = set()
        for f in ('Cascadia Mono', 'Consolas', 'Lucida Console', 'Courier New'):
            try:
                if f in fams:
                    return f
            except Exception:
                pass
        return 'Courier New'

    def apply_theme(self):
        try:
            if not bool(getattr(self, '_app_icon_applied', False)):
                self.apply_app_icon()
                self._app_icon_applied = True
        except Exception:
            pass
        colors = self.get_current_colors()

        bold_ui_font = None
        try:
            df = tkfont.nametofont('TkDefaultFont')
            bold_ui_font = (str(df.cget('family') or 'Segoe UI'), int(df.cget('size') or 10), 'bold')
        except Exception:
            bold_ui_font = ('Segoe UI', 10, 'bold')

        try:
            try:
                fam = 'Segoe UI'
                tkfont.nametofont('TkDefaultFont').configure(family=fam, size=10)
            except Exception:
                pass
            try:
                tkfont.nametofont('TkTextFont').configure(size=10)
            except Exception:
                pass
            try:
                tkfont.nametofont('TkFixedFont').configure(family='Consolas', size=10)
            except Exception:
                pass
        except Exception:
            pass
        
        # Configurar estilos ttk globalmente
        style = ttk.Style()
        try:
            names = set(style.theme_names() or [])
        except Exception:
            names = set()
        try:
            if 'clam' in names:
                style.theme_use('clam')
            elif 'vista' in names:
                style.theme_use('vista')
            elif 'xpnative' in names:
                style.theme_use('xpnative')
            else:
                style.theme_use(style.theme_use())
        except Exception:
            try:
                style.theme_use('clam')
            except Exception:
                pass
        
        style.configure(".", 
            background=colors['bg'], 
            foreground=colors['fg'],
            fieldbackground=colors['entry_bg']
        )
        
        style.configure("TLabel", background=colors['bg'], foreground=colors['fg'])
        normal_btn_bg = colors.get('entry_bg', colors.get('frame_bg', colors['bg']))
        style.configure("TButton", padding=(10, 6), font=bold_ui_font, foreground='#000000', background=normal_btn_bg)
        try:
            style.map(
                "TButton",
                foreground=[("disabled", "#000000"), ("active", "#000000"), ("pressed", "#000000")],
                background=[("pressed", normal_btn_bg), ("active", normal_btn_bg), ("!active", normal_btn_bg)],
                padding=[("pressed", (12, 8)), ("!pressed", (10, 6))],
            )
        except Exception:
            pass
        try:
            style.configure(
                "TButton",
                borderwidth=1,
                relief='flat',
                focusthickness=0,
                focuscolor=colors.get('frame_bg', colors['bg']),
                bordercolor=colors.get('highlight', '#0078D4'),
                lightcolor=colors.get('highlight', '#0078D4'),
                darkcolor=colors.get('highlight', '#0078D4'),
            )
            style.map(
                "TButton",
                bordercolor=[("active", colors.get('highlight2', colors.get('highlight', '#0078D4'))), ("focus", colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                lightcolor=[("active", colors.get('highlight2', colors.get('highlight', '#0078D4'))), ("focus", colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                darkcolor=[("active", colors.get('highlight2', colors.get('highlight', '#0078D4'))), ("focus", colors.get('highlight2', colors.get('highlight', '#0078D4')))],
            )
        except Exception:
            pass
        try:
            style.configure("TMenubutton", font=bold_ui_font, foreground='#000000')
            try:
                style.map(
                    "TMenubutton",
                    foreground=[("disabled", "#000000"), ("active", "#000000"), ("pressed", "#000000")],
                    background=[("pressed", normal_btn_bg), ("active", normal_btn_bg), ("!active", normal_btn_bg)],
                    padding=[("pressed", (12, 8)), ("!pressed", (10, 6))],
                )
            except Exception:
                pass
            try:
                style.configure(
                    "TMenubutton",
                    borderwidth=1,
                    relief='flat',
                    focusthickness=0,
                    focuscolor=colors.get('frame_bg', colors['bg']),
                    bordercolor=colors.get('highlight', '#0078D4'),
                    lightcolor=colors.get('highlight', '#0078D4'),
                    darkcolor=colors.get('highlight', '#0078D4'),
                )
                style.map(
                    "TMenubutton",
                    bordercolor=[("active", colors.get('highlight2', colors.get('highlight', '#0078D4'))), ("focus", colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                    lightcolor=[("active", colors.get('highlight2', colors.get('highlight', '#0078D4'))), ("focus", colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                    darkcolor=[("active", colors.get('highlight2', colors.get('highlight', '#0078D4'))), ("focus", colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                )
            except Exception:
                pass
        except Exception:
            pass
        style.configure("TFrame", background=colors['frame_bg'])
        style.configure("TLabelframe", background=colors['frame_bg'], foreground=colors['fg'])
        style.configure("TLabelframe.Label", background=colors['frame_bg'], foreground=colors['fg'])
        style.configure("TNotebook", background=colors.get('frame_bg', colors['bg']), borderwidth=0)
        style.configure("TNotebook.Tab", background=colors['btn_bg'], foreground=colors['btn_fg'], borderwidth=0)
        # En temas nativos (vista/xpnative) a veces el background del tab seleccionado no aplica;
        # usar foreground oscuro evita texto "blanco sobre blanco".
        style.map(
            "TNotebook.Tab",
            background=[("selected", colors.get('entry_bg', 'white')), ("active", colors.get('btn_bg', colors['bg']))],
            foreground=[("selected", colors.get('fg', '#111111')), ("active", colors.get('fg', '#111111'))]
        )

        try:
            style.configure('TEntry', fieldbackground=colors['entry_bg'], foreground=colors['entry_fg'])
        except Exception:
            pass

        try:
            style.configure('TScrollbar', background=colors.get('frame_bg', colors['bg']), troughcolor=colors.get('frame_bg', colors['bg']))
        except Exception:
            pass

        try:
            style.configure('TNotebook.Tab', padding=(14, 8))
        except Exception:
            pass

        try:
            self._apply_rounded_notebook_style(style, colors)
        except Exception:
            pass

        try:
            style.configure('Retro.Title.TLabel', background=colors.get('frame_bg', colors['bg']), foreground=colors['highlight'], font=('Segoe UI', 16, 'bold'))
            style.configure('Retro.Stat.TLabel', background=colors.get('frame_bg', colors['bg']), foreground=colors['fg'], font=('Segoe UI', 10))

            style.configure('PillOk.TLabel', background=colors.get('frame_bg', colors['bg']), foreground=colors['fg'], padding=(10, 6), font=('Segoe UI', 10, 'bold'))
            style.configure('PillWarn.TLabel', background=colors.get('frame_bg', colors['bg']), foreground=colors['fg'], padding=(10, 6), font=('Segoe UI', 10, 'bold'))

            style.configure('Accent.TButton', background=colors['highlight'], foreground='#000000', padding=(12, 8), font=bold_ui_font)
            style.map('Accent.TButton', background=[('active', colors.get('highlight2', colors['highlight'])), ('pressed', colors.get('highlight2', colors['highlight']))])
            try:
                style.configure(
                    'Accent.TButton',
                    borderwidth=1,
                    relief='flat',
                    focusthickness=0,
                    focuscolor=colors.get('frame_bg', colors['bg']),
                    bordercolor=colors.get('highlight', '#0078D4'),
                    lightcolor=colors.get('highlight', '#0078D4'),
                    darkcolor=colors.get('highlight', '#0078D4'),
                )
                style.map(
                    'Accent.TButton',
                    bordercolor=[('active', '#3a3a3a'), ('focus', '#3a3a3a')],
                    lightcolor=[('active', '#3a3a3a'), ('focus', '#3a3a3a')],
                    darkcolor=[('active', '#3a3a3a'), ('focus', '#3a3a3a')],
                )
            except Exception:
                pass

            style.configure('Accent.TMenubutton', background=colors['highlight'], foreground='#000000', padding=(12, 8), font=bold_ui_font)
            style.map('Accent.TMenubutton', background=[('active', colors.get('highlight2', colors['highlight'])), ('pressed', colors.get('highlight2', colors['highlight']))])
            try:
                style.configure(
                    'Accent.TMenubutton',
                    borderwidth=1,
                    relief='flat',
                    focusthickness=0,
                    focuscolor=colors.get('frame_bg', colors['bg']),
                    bordercolor=colors.get('highlight', '#0078D4'),
                    lightcolor=colors.get('highlight', '#0078D4'),
                    darkcolor=colors.get('highlight', '#0078D4'),
                )
                style.map(
                    'Accent.TMenubutton',
                    bordercolor=[('active', '#3a3a3a'), ('focus', '#3a3a3a')],
                    lightcolor=[('active', '#3a3a3a'), ('focus', '#3a3a3a')],
                    darkcolor=[('active', '#3a3a3a'), ('focus', '#3a3a3a')],
                )
            except Exception:
                pass

            warn_btn_bg = colors.get('entry_bg', colors.get('frame_bg', colors['bg']))
            style.configure('Warn.TButton', background=warn_btn_bg, foreground='#000000', padding=(10, 6), font=bold_ui_font)
            style.map(
                'Warn.TButton',
                background=[('active', warn_btn_bg), ('pressed', warn_btn_bg)],
                padding=[('pressed', (12, 8)), ('!pressed', (10, 6))],
            )
            try:
                style.configure(
                    'Warn.TButton',
                    borderwidth=1,
                    relief='flat',
                    focusthickness=0,
                    focuscolor=colors.get('frame_bg', colors['bg']),
                    bordercolor=colors.get('highlight', '#0078D4'),
                    lightcolor=colors.get('highlight', '#0078D4'),
                    darkcolor=colors.get('highlight', '#0078D4'),
                )
                style.map(
                    'Warn.TButton',
                    bordercolor=[('active', colors.get('highlight2', colors.get('highlight', '#0078D4'))), ('focus', colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                    lightcolor=[('active', colors.get('highlight2', colors.get('highlight', '#0078D4'))), ('focus', colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                    darkcolor=[('active', colors.get('highlight2', colors.get('highlight', '#0078D4'))), ('focus', colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                )
            except Exception:
                pass

            warn_menu_bg = colors.get('entry_bg', colors.get('frame_bg', colors['bg']))
            style.configure('Warn.TMenubutton', background=warn_menu_bg, foreground='#000000', padding=(10, 6), font=bold_ui_font)
            style.map(
                'Warn.TMenubutton',
                background=[('active', warn_menu_bg), ('pressed', warn_menu_bg)],
                padding=[('pressed', (12, 8)), ('!pressed', (10, 6))],
            )
            try:
                style.configure(
                    'Warn.TMenubutton',
                    borderwidth=1,
                    relief='flat',
                    focusthickness=0,
                    focuscolor=colors.get('frame_bg', colors['bg']),
                    bordercolor=colors.get('highlight', '#0078D4'),
                    lightcolor=colors.get('highlight', '#0078D4'),
                    darkcolor=colors.get('highlight', '#0078D4'),
                )
                style.map(
                    'Warn.TMenubutton',
                    bordercolor=[('active', colors.get('highlight2', colors.get('highlight', '#0078D4'))), ('focus', colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                    lightcolor=[('active', colors.get('highlight2', colors.get('highlight', '#0078D4'))), ('focus', colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                    darkcolor=[('active', colors.get('highlight2', colors.get('highlight', '#0078D4'))), ('focus', colors.get('highlight2', colors.get('highlight', '#0078D4')))],
                )
            except Exception:
                pass

            cloud_btn_bg = colors.get('entry_bg', colors.get('frame_bg', colors['bg']))
            style.configure('Cloud.TButton', background=cloud_btn_bg, foreground='#000000', padding=(10, 6), font=bold_ui_font)
            style.map(
                'Cloud.TButton',
                foreground=[("disabled", "#000000"), ("active", "#000000"), ("pressed", "#000000")],
                background=[("pressed", cloud_btn_bg), ("active", cloud_btn_bg), ("!active", cloud_btn_bg)],
                padding=[("pressed", (10, 6)), ("!pressed", (10, 6))],
            )
            try:
                style.configure(
                    'Cloud.TButton',
                    borderwidth=1,
                    relief='flat',
                    focusthickness=0,
                    focuscolor=colors.get('frame_bg', colors['bg']),
                    bordercolor=colors.get('highlight', '#0078D4'),
                    lightcolor=colors.get('highlight', '#0078D4'),
                    darkcolor=colors.get('highlight', '#0078D4'),
                )
            except Exception:
                pass

            style.configure('Cloud.TMenubutton', background=cloud_btn_bg, foreground='#000000', padding=(10, 6), font=bold_ui_font)
            style.map(
                'Cloud.TMenubutton',
                foreground=[("disabled", "#000000"), ("active", "#000000"), ("pressed", "#000000")],
                background=[("pressed", cloud_btn_bg), ("active", cloud_btn_bg), ("!active", cloud_btn_bg)],
                padding=[("pressed", (10, 6)), ("!pressed", (10, 6))],
            )
            try:
                style.configure(
                    'Cloud.TMenubutton',
                    borderwidth=1,
                    relief='flat',
                    focusthickness=0,
                    focuscolor=colors.get('frame_bg', colors['bg']),
                    bordercolor=colors.get('highlight', '#0078D4'),
                    lightcolor=colors.get('highlight', '#0078D4'),
                    darkcolor=colors.get('highlight', '#0078D4'),
                )
            except Exception:
                pass

            compressor_fg = colors.get('fg', '#111111')
            compressor_active_fg = colors.get('highlight', '#0078D4')
            style.configure('CompressorText.TButton', background=colors.get('frame_bg', colors['bg']), foreground=compressor_fg, padding=(0, 0), font=bold_ui_font)
            style.map(
                'CompressorText.TButton',
                foreground=[('active', compressor_active_fg), ('pressed', compressor_active_fg)],
                background=[
                    ('pressed', colors.get('frame_bg', colors['bg'])),
                    ('active', colors.get('frame_bg', colors['bg'])),
                    ('!active', colors.get('frame_bg', colors['bg'])),
                ],
                padding=[('pressed', (0, 0)), ('!pressed', (0, 0))],
            )
            try:
                style.layout('CompressorText.TButton', [('Button.label', {'sticky': 'nswe'})])
            except Exception:
                pass
            try:
                style.configure('CompressorText.TButton', borderwidth=0, relief='flat', focusthickness=0, focuscolor=colors.get('frame_bg', colors['bg']))
            except Exception:
                pass

            style.configure('CompressorText.TMenubutton', background=colors.get('frame_bg', colors['bg']), foreground=compressor_fg, padding=(0, 0), font=bold_ui_font)
            style.map(
                'CompressorText.TMenubutton',
                foreground=[('active', compressor_active_fg), ('pressed', compressor_active_fg)],
                background=[
                    ('pressed', colors.get('frame_bg', colors['bg'])),
                    ('active', colors.get('frame_bg', colors['bg'])),
                    ('!active', colors.get('frame_bg', colors['bg'])),
                ],
                padding=[('pressed', (0, 0)), ('!pressed', (0, 0))],
            )
            try:
                style.layout('CompressorText.TMenubutton', [('Menubutton.label', {'sticky': 'nswe'})])
            except Exception:
                pass
            try:
                style.configure('CompressorText.TMenubutton', borderwidth=0, relief='flat', focusthickness=0, focuscolor=colors.get('frame_bg', colors['bg']))
            except Exception:
                pass
        except Exception:
            pass

        try:
            style.configure('TCheckbutton', background=colors['frame_bg'], foreground=colors['fg'])
        except Exception:
            pass

        style.configure("Treeview", 
            background=colors['list_bg'], 
            foreground=colors['list_fg'], 
            fieldbackground=colors['list_bg']
        )
        style.map('Treeview', background=[('selected', colors['highlight'])])

        try:
            if self.theme == 'retro':
                style.configure('Treeview', rowheight=24)
                style.configure('Treeview.Heading', background=colors['frame_bg'], foreground=colors.get('highlight', colors['fg']))
        except Exception:
            pass

        try:
            style.configure('Horizontal.TProgressbar', troughcolor=colors['frame_bg'], background=colors['highlight'])
        except Exception:
            pass
        
        # Actualizar widgets tk recursivamente
        self._update_widget_colors(self.root, colors)

        try:
            if hasattr(self, '_title_label') and self._title_label is not None:
                self._title_label.configure(style='Retro.Title.TLabel')
        except Exception:
            pass

        try:
            if hasattr(self, '_theme_btn') and self._theme_btn is not None:
                self._theme_btn.configure(text='Tema')
        except Exception:
            pass

    def _apply_rounded_notebook_style(self, style, colors):
        try:
            from PIL import Image, ImageDraw, ImageTk
        except Exception:
            return False

        root = getattr(self, 'root', None)
        if root is None:
            return False

        try:
            r = 10
            h = 26
            w = 40
            bg = colors.get('btn_bg', '#f0f0f0')
            sel = colors.get('entry_bg', 'white')
            outline = colors.get('highlight', '#0078D4')

            def make(fill):
                img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
                d = ImageDraw.Draw(img)
                d.rounded_rectangle((1, 1, w - 2, h - 2), radius=r, fill=fill, outline=outline, width=1)
                return ImageTk.PhotoImage(img, master=root)

            img_norm = make(bg)
            img_sel = make(sel)
        except Exception:
            return False

        try:
            self._rounded_tab_images = (img_norm, img_sel)
        except Exception:
            pass

        try:
            style.element_create(
                "RoundedTab",
                "image",
                img_norm,
                ("selected", img_sel),
                border=(r, r, r, r),
                sticky="nsew",
            )
        except Exception:
            return False

        try:
            style.layout(
                "Rounded.TNotebook.Tab",
                [
                    (
                        "RoundedTab",
                        {
                            "sticky": "nsew",
                            "children": [
                                (
                                    "Notebook.padding",
                                    {
                                        "side": "top",
                                        "sticky": "nsew",
                                        "children": [("Notebook.label", {"side": "top", "sticky": ""})],
                                    },
                                )
                            ],
                        },
                    )
                ],
            )
        except Exception:
            return False

        try:
            style.configure("Rounded.TNotebook", background=colors.get('frame_bg', colors['bg']), borderwidth=0)
            style.configure("Rounded.TNotebook.Tab", padding=(16, 8), foreground=colors.get('btn_fg', colors.get('fg', '#111111')))
            style.map(
                "Rounded.TNotebook.Tab",
                foreground=[("selected", colors.get('fg', '#111111')), ("active", colors.get('fg', '#111111'))],
            )
        except Exception:
            pass

        return True

    def _update_widget_colors(self, widget, colors):
        try:
            # Identificar tipo de widget y aplicar colores
            w_class = widget.winfo_class()
            
            if w_class in ('Frame', 'Labelframe'):
                widget.configure(bg=colors.get('frame_bg', colors['bg']))
                try:
                    if 'highlight' in colors:
                        widget.configure(highlightbackground=colors['highlight'])
                        widget.configure(highlightcolor=colors['highlight'])
                except Exception:
                    pass
            elif w_class in ('Toplevel', 'Tk'):
                widget.configure(bg=colors['bg'])
            elif w_class == 'Label':
                widget.configure(bg=colors.get('frame_bg', colors['bg']), fg=colors['fg'])
            elif w_class == 'Button':
                widget.configure(bg=colors['btn_bg'], fg='#000000')
                try:
                    widget.configure(font=bold_ui_font)
                except Exception:
                    pass
                try:
                    widget.configure(activebackground=colors['highlight'])
                    widget.configure(activeforeground=colors['bg'])
                except Exception:
                    pass
            elif w_class == 'Menubutton':
                widget.configure(bg=colors['btn_bg'], fg='#000000')
                try:
                    widget.configure(font=bold_ui_font)
                except Exception:
                    pass
                try:
                    widget.configure(activebackground=colors['highlight'])
                    widget.configure(activeforeground=colors['bg'])
                except Exception:
                    pass
            elif w_class in ('Entry', 'Text', 'Listbox'):
                widget.configure(bg=colors['entry_bg'], fg=colors['entry_fg'], insertbackground=colors['fg'])
            elif w_class == 'Checkbutton':
                widget.configure(bg=colors.get('frame_bg', colors['bg']), fg=colors['fg'], selectcolor=colors['entry_bg'])
            elif w_class == 'Canvas':
                widget.configure(bg=colors.get('frame_bg', colors['list_bg']))
                
            # Excepciones/Personalizaciones específicas (por nombre o atributo si fuera necesario)
            # ...
            
        except:
            pass
            
        # Recursión para hijos
        for child in widget.winfo_children():
            self._update_widget_colors(child, colors)

    def _i18n_pairs(self):
        return [
            ("Compresor Ultra-IA Experimental", "Ultra-AI Experimental Compressor"),
            ("Comprimir Experimental", "Experimental Compress"),
            ("Compresión (Compatibilidad 100%)", "Compression (100% compatibility)"),
            ("Reproductor audio", "Audio Player"),
            ("Reproductor Video", "Video Player"),
            ("Lector documentos", "Document Reader"),
            ("Lector de documentos", "Document Reader"),
            ("Abrir documento", "Open document"),
            ("No se pudo leer PDF:", "Could not read PDF:"),
            ("No se pudo leer PDF", "Could not read PDF"),
            ("No se pudo leer documento:", "Could not read document:"),
            ("No se pudo leer documento", "Could not read document"),
            ("PyMuPDF (fitz) no está disponible para renderizar el PDF.\n", "PyMuPDF (fitz) is not available to render the PDF.\n"),
            ("Pillow/ImageTk no está disponible para renderizar el PDF.\n", "Pillow/ImageTk is not available to render the PDF.\n"),
            ("Archivo:", "File:"),
            ("Seleccionar", "Select"),
            ("Abrir carpeta", "Open folder"),
            ("Acciones", "Actions"),
            ("Salida", "Output"),
            ("Reconversión automática", "Auto reconvert"),
            ("Resultados de Compresión Experimental", "Experimental Compression Results"),
            ("Exportar Estadísticas", "Export Stats"),
            ("Agregar ▾", "Add ▾"),
            ("Archivos...", "Files..."),
            ("Carpeta...", "Folder..."),
            ("Limpiar", "Clear"),
            ("Playlist audio:", "Audio playlist:"),
            ("Agregar", "Add"),
            ("Quitar", "Remove"),
            ("Sin audio cargado", "No audio loaded"),
            ("▶ Play", "▶ Play"),
            ("■ Stop", "■ Stop"),
            ("Volumen:", "Volume:"),
            ("VLC no disponible: se intentará mpv", "VLC unavailable: trying mpv"),
            ("VLC no disponible: se intentará ffplay", "VLC unavailable: trying ffplay"),
            ("⏸ Pausa", "⏸ Pause"),
            ("Agregar audio", "Add audio"),
            ("No se pudo reproducir audio (VLC/mpv/ffplay no disponible)", "Could not play audio (VLC/mpv/ffplay unavailable)"),
            ("Seleccionar video", "Select video"),
            ("Todos los videos", "All videos"),
            ("Todos los archivos", "All files"),
            ("mpv no encontrado: coloca mpv.exe en ./bin/mpv/mpv.exe", "mpv not found: place mpv.exe in ./bin/mpv/mpv.exe"),
            ("Cargando:", "Loading:"),
            ("Video cargado:", "Video loaded:"),
            ("Error iniciando mpv:", "Error starting mpv:"),
            ("No se pudo controlar mpv (IPC).", "Could not control mpv (IPC)."),
            ("No se pudo hacer seek (IPC).", "Could not seek (IPC)."),
            ("mpv se cerró (code", "mpv closed (code"),
            ("Revisa bin/mpv/app_mpv.log", "Check bin/mpv/app_mpv.log"),
            ("VLC no disponible: reproducción mediante ffplay (FFmpeg)", "VLC unavailable: playback via ffplay (FFmpeg)"),
            ("❌ VLC no está disponible", "❌ VLC is not available"),
            ("Para reproducir videos con audio, necesitas instalar VLC:", "To play videos with audio, you need to install VLC:"),
            ("1. Instalar VLC Media Player:", "1. Install VLC Media Player:"),
            ("   - Descargar desde: https://www.videolan.org/vlc/", "   - Download from: https://www.videolan.org/vlc/"),
            ("   - Instalar en tu sistema", "   - Install it on your system"),
            ("2. Instalar python-vlc:", "2. Install python-vlc:"),
            ("   pip install python-vlc", "   pip install python-vlc"),
            ("3. Reiniciar la aplicación", "3. Restart the application"),
            ("El reproductor con audio (VLC) no se pudo inicializar.\n1) Instala VLC Media Player (misma arquitectura que Python: 64-bit recomendado)\n2) Instala python-vlc: pip install python-vlc\n3) Verifica que exista: C:\\Program Files\\VideoLAN\\VLC\\libvlc.dll\n4) Reinicia la app", "The audio-enabled player (VLC) could not be initialized.\n1) Install VLC Media Player (same architecture as Python: 64-bit recommended)\n2) Install python-vlc: pip install python-vlc\n3) Verify it exists: C:\\Program Files\\VideoLAN\\VLC\\libvlc.dll\n4) Restart the app"),
            ("Archivos para compresión experimental:", "Files for experimental compression:"),
            ("Opciones por tipo", "Options by type"),
            ("Video:", "Video:"),
            ("Imagen:", "Image:"),
            ("Audio:", "Audio:"),
            ("Documento:", "Document:"),
            ("Compresión IA (Mejor)", "AI Compression (Best)"),
            ("Cambiar formato a MP4", "Convert to MP4"),
            ("Cambiar formato a MKV", "Convert to MKV"),
            ("Cambiar formato a AVI", "Convert to AVI"),
            ("Convertir + comprimir a WEBP", "Convert + compress to WEBP"),
            ("Convertir + comprimir a JPG (JPEG)", "Convert + compress to JPG (JPEG)"),
            ("Convertir + comprimir a PNG", "Convert + compress to PNG"),
            ("Convertir + comprimir a ICO (.ico)", "Convert + compress to ICO (.ico)"),
            ("Convertir + comprimir a OPUS", "Convert + compress to OPUS"),
            ("Convertir + comprimir a MP3", "Convert + compress to MP3"),
            ("Convertir + comprimir a OGG", "Convert + compress to OGG"),
            ("Convertir + comprimir a M4A (AAC)", "Convert + compress to M4A (AAC)"),
            ("Forzar salida ULTRA (.ultra)", "Force ULTRA output (.ultra)"),
            ("Convertir + comprimir a PDF", "Convert + compress to PDF"),
            ("Convertir + comprimir a DJVU", "Convert + compress to DJVU"),
            ("Iniciar Compresión", "Start Compression"),
            ("Iniciando...", "Starting..."),
            ("¡Compresión experimental completada!", "Experimental compression completed!"),
            ("Opciones", "Options"),
            ("Opciones de Compresión", "Compression Options"),
            ("¿Deseas BORRAR los archivos originales después de comprimir exitosamente cada uno?\n\nBorrar: Se pierden para siempre\nMantener: Más seguro\nCancelar: No comprimir nada", "Do you want to DELETE the original files after successfully compressing each one?\n\nDelete: They are lost forever\nKeep: Safer\nCancel: Don't compress anything"),
            ("Borrar", "Delete"),
            ("Mantener", "Keep"),
            ("Cancelar", "Cancel"),
            ("Técnicas Experimentales Activas", "Active Experimental Techniques"),
            ("Abrir Video", "Open Video"),
            ("Sin video cargado", "No video loaded"),
            ("Tipo: -", "Type: -"),
            ("Archivo: -", "File: -"),
            ("Tipo:", "Type:"),
            ("Archivo:", "File:"),
            ("Video", "Video"),
            ("Audio", "Audio"),
            ("Imagen", "Image"),
            ("Documento", "Document"),
            ("Tipo: Video", "Type: Video"),
            ("Tipo: Audio", "Type: Audio"),
            ("Tipo: Imagen", "Type: Image"),
            ("Tipo: Documento", "Type: Document"),
            ("Tipos:", "Types:"),
            ("Seleccionados:", "Selected:"),
            ("Abrir ubicación", "Open location"),
            ("¿Quieres abrir la ubicación del archivo comprimido?", "Do you want to open the location of the compressed file?"),
            ("Usuario", "User"),
            ("Usuario:", "User:"),
            ("Contraseña", "Password"),
            ("Repetir (crear)", "Repeat (create)"),
            ("Ubicación (login):", "Location (login):"),
            ("Mejor=Windows/IP, IP=solo IP", "Best=Windows/IP, IP=IP only"),
            ("Mejor (Windows/IP)", "Best (Windows/IP)"),
            ("IP (solo IP)", "IP (IP only)"),
            ("Seleccionar todo", "Select all"),
            ("Buscar:", "Search:"),
            ("Ordenar ▾", "Sort ▾"),
            ("Filtrar ▾", "Filter ▾"),
            ("Ascendente", "Ascending"),
            ("Descendente", "Descending"),
            ("Todos", "All"),
            ("Videos", "Videos"),
            ("Imágenes", "Images"),
            ("Documentos", "Documents"),
            ("Otros", "Other"),
            ("Buscar:", "Search:"),
            ("Archivos recientes", "Recent files"),
            ("Archivos comprimidos recientemente:", "Recently compressed files:"),
            ("Acciones", "Actions"),
            ("Abrir ubicación", "Open location"),
            ("Ubicación", "Location"),
            ("Limpiar", "Clear"),
            ("Mejor", "best"),
            ("Mejor", "Best"),
            ("Entrar", "Login"),
            ("Crear perfil", "Create profile"),
            ("Cerrar sesión", "Logout"),
            ("⬆ Subir archivos", "⬆ Upload files"),
            ("🗑 Borrar seleccionados", "🗑 Delete selected"),
            ("Nube: iniciá sesión para ver tus archivos.", "Cloud: log in to see your files."),
            ("Listando objetos en la nube...", "Listing cloud objects..."),
            ("Auto-login: este perfil está bloqueado a otro dispositivo.", "Auto-login: this profile is locked to another device."),
            ("Auto-login: no hay ubicación guardada. Iniciá sesión una vez para guardarla.", "Auto-login: no saved location. Log in once to save it."),
            ("Auto-login: no pude obtener tu ubicación. Habilitá la ubicación de Windows.", "Auto-login: couldn't get your location. Enable Windows location."),
            ("Auto-login: ubicación no válida para este perfil.", "Auto-login: invalid location for this profile."),
            ("Tema", "Theme"),
            ("Buscar actualizaciones", "Check for updates"),
            ("Archivo", "File"),
            ("Tamaño", "Size"),
            ("Complejidad", "Complexity"),
            ("Estado", "Status"),
            ("Pendiente", "Pending"),
            ("Analizando...", "Analyzing..."),
            ("Deduplicando...", "Deduplicating..."),
            ("Optimizando juego (IA)...", "Optimizing game (AI)..."),
            ("Limpiando basura...", "Cleaning junk..."),
            ("Limpiando cachés (3D)...", "Cleaning caches (3D)..."),
            ("Optimizando ejecutables...", "Optimizing executables..."),
            ("Optimizando scripts...", "Optimizing scripts..."),
            ("Optimizando assets...", "Optimizing assets..."),
            ("Optimizando 3D (agresivo)...", "Optimizing 3D (aggressive)..."),
            ("Compactando (NTFS)...", "Compressing (NTFS)..."),
            ("Compactando carpeta (NTFS)...", "Compressing folder (NTFS)..."),
            ("Compactando .package (NTFS LZX)...", "Compressing .package (NTFS LZX)..."),
            ("Comprimiendo video (mínima)...", "Compressing video (minimal)..."),
            ("Comprimiendo video (IA)...", "Compressing video (AI)..."),
            ("Optimizando (UPX)...", "Optimizing (UPX)..."),
            ("Comprimiendo audio", "Compressing audio"),
            ("Empaquetando (7z)...", "Packing (7z)..."),
            ("✗ No se pudo comprimir imagen", "✗ Could not compress image"),
            ("✗ No se pudo comprimir", "✗ Could not compress"),
            ("✗ Error empaquetando", "✗ Packing error"),
            ("✗ Error: compresión de video falló", "✗ Error: video compression failed"),
            ("✗ Error: compresión de audio falló", "✗ Error: audio compression failed"),
            ("✗ Error: compresión de documento falló", "✗ Error: document compression failed"),
            ("✗ Error compact .package", "✗ Error compacting .package"),
            ("Nube", "Cloud"),
            ("Proveedor", "Provider"),
            ("Nombre", "Name"),
            ("Modificado", "Modified"),
            ("Conectadas", "Connected"),
            ("Cuota total", "Total quota"),
            ("Usado", "Used"),
            ("Objetos", "Objects"),
            ("N/D", "N/A"),
            ("Subidos", "Uploaded"),
            ("Borrados", "Deleted"),
            ("Fallos", "Failed"),
            ("Error nube:", "Cloud error:"),
        ]

    def _i18n_get_map(self, target_lang):
        idx = None
        try:
            idx = getattr(self, '_i18n_index', None)
        except Exception:
            idx = None
        if isinstance(idx, dict) and target_lang in idx:
            return idx.get(target_lang) or {}

        es_to_en = {}
        en_to_es = {}
        for es, en in self._i18n_pairs():
            try:
                es_s = str(es or '')
            except Exception:
                es_s = ''
            try:
                en_s = str(en or '')
            except Exception:
                en_s = ''
            if es_s and en_s:
                es_to_en[es_s] = en_s
                en_to_es[en_s] = es_s

        try:
            self._i18n_index = {'en': es_to_en, 'es': en_to_es}
        except Exception:
            pass
        if target_lang == 'en':
            return es_to_en
        return en_to_es

    def _translate_text(self, text):
        try:
            s = str(text or '')
        except Exception:
            s = ''
        try:
            lang = str(getattr(self, 'language', 'es') or 'es').strip().lower()
        except Exception:
            lang = 'es'
        mp = self._i18n_get_map(lang if lang in ('es', 'en') else 'es')
        try:
            return mp.get(s, s)
        except Exception:
            return s

    def _translate_runtime(self, text):
        try:
            s = str(text or '')
        except Exception:
            return text
        try:
            lang = str(getattr(self, 'language', 'es') or 'es').strip().lower()
        except Exception:
            lang = 'es'
        if lang not in ('es', 'en'):
            lang = 'es'

        direct = self._translate_text(s)
        if direct != s:
            return direct

        if lang == 'en':
            rules = [
                ("Listando objetos en la nube", "Listing cloud objects"),
                ("Subiendo a ", "Uploading to "),
                ("Analizando antivirus: ", "Scanning antivirus: "),
                ("Subiendo: ", "Uploading: "),
                ("Borrando: ", "Deleting: "),
                ("Subidos: ", "Uploaded: "),
                ("Borrados: ", "Deleted: "),
                ("Fallos: ", "Failed: "),
                ("Conectadas: ", "Connected: "),
                ("Cuota total: ", "Total quota: "),
                ("Usado: ", "Used: "),
                ("Objetos: ", "Objects: "),
                ("Error nube: ", "Cloud error: "),
                ("Error: ", "Error: "),
                ("Archivo: ", "File: "),
                ("Ubicación: ", "Location: "),
            ("Procesando ", "Processing "),
            ("Seleccionar todo", "Select all"),
        ]
        else:
            rules = [
                ("Listing cloud objects", "Listando objetos en la nube"),
                ("Uploading to ", "Subiendo a "),
                ("Scanning antivirus: ", "Analizando antivirus: "),
                ("Uploading: ", "Subiendo: "),
                ("Deleting: ", "Borrando: "),
                ("Uploaded: ", "Subidos: "),
                ("Deleted: ", "Borrados: "),
                ("Failed: ", "Fallos: "),
                ("Connected: ", "Conectadas: "),
                ("Total quota: ", "Cuota total: "),
                ("Used: ", "Usado: "),
                ("Objects: ", "Objetos: "),
                ("Cloud error: ", "Error nube: "),
                ("Error: ", "Error: "),
                ("File: ", "Archivo: "),
                ("Location: ", "Ubicación: "),
                ("Processing ", "Procesando "),
            ]
        out = s
        for a, b in rules:
            try:
                if out.startswith(a):
                    out = b + out[len(a):]
            except Exception:
                pass
            try:
                out = out.replace(" | " + a, " | " + b)
            except Exception:
                pass
            try:
                out = out.replace("\n" + a, "\n" + b)
            except Exception:
                pass
        return out

    def _t(self, text):
        try:
            if hasattr(self, '_translate_runtime'):
                return self._translate_runtime(text)
        except Exception:
            pass
        try:
            if hasattr(self, '_translate_text'):
                return self._translate_text(text)
        except Exception:
            pass
        return text

    def _language_button_text(self):
        try:
            lang = str(getattr(self, 'language', 'es') or 'es').strip().lower()
        except Exception:
            lang = 'es'
        return 'ES' if lang == 'en' else 'EN'

    def apply_language(self):
        root = None
        try:
            root = getattr(self, 'root', None)
        except Exception:
            root = None
        if root is None:
            return False

        def translate_menu(menu):
            if menu is None:
                return
            try:
                end = menu.index('end')
            except Exception:
                end = None
            if end is None:
                return
            try:
                end_i = int(end)
            except Exception:
                return
            for i in range(end_i + 1):
                try:
                    lab = menu.entrycget(i, 'label')
                except Exception:
                    lab = None
                if lab:
                    try:
                        menu.entryconfigure(i, label=self._translate_runtime(lab))
                    except Exception:
                        pass

        def walk(w):
            if w is None:
                return
            try:
                if isinstance(w, ttk.Notebook):
                    for tab_id in w.tabs():
                        try:
                            cur = w.tab(tab_id, 'text')
                        except Exception:
                            cur = ''
                        try:
                            w.tab(tab_id, text=self._translate_runtime(cur))
                        except Exception:
                            pass
            except Exception:
                pass

            try:
                if isinstance(w, ttk.Treeview):
                    cols = []
                    try:
                        cols = list(w.cget('columns') or [])
                    except Exception:
                        cols = []
                    for col in cols:
                        try:
                            cur = w.heading(col, 'text')
                        except Exception:
                            cur = ''
                        if cur:
                            try:
                                w.heading(col, text=self._translate_runtime(cur))
                            except Exception:
                                pass
                    try:
                        for iid in w.get_children(''):
                            try:
                                vals = w.item(iid, 'values')
                            except Exception:
                                vals = None
                            if not vals:
                                continue
                            out_vals = []
                            changed = False
                            for v in vals:
                                try:
                                    sv = str(v or '')
                                except Exception:
                                    sv = ''
                                if not sv:
                                    out_vals.append(v)
                                    continue
                                tv = self._translate_runtime(sv)
                                if tv != sv:
                                    changed = True
                                out_vals.append(tv if tv is not None else sv)
                            if changed:
                                try:
                                    w.item(iid, values=tuple(out_vals))
                                except Exception:
                                    pass
                    except Exception:
                        pass
            except Exception:
                pass

            try:
                keys = w.keys()
            except Exception:
                keys = ()
            if 'text' in keys:
                try:
                    cur = w.cget('text')
                except Exception:
                    cur = ''
                if cur:
                    try:
                        w.configure(text=self._translate_runtime(cur))
                    except Exception:
                        pass

            try:
                m = getattr(w, 'menu', None)
            except Exception:
                m = None
            if m is not None:
                translate_menu(m)
            else:
                try:
                    m2 = w.cget('menu')
                except Exception:
                    m2 = None
                if m2 is not None and isinstance(m2, tk.Menu):
                    translate_menu(m2)

            try:
                for ch in w.winfo_children():
                    walk(ch)
            except Exception:
                pass

        try:
            walk(root)
        except Exception:
            pass

        try:
            if hasattr(self, '_title_label') and self._title_label is not None:
                cur = ''
                try:
                    cur = self._title_label.cget('text')
                except Exception:
                    cur = ''
                if cur:
                    self._title_label.configure(text=self._translate_runtime(cur))
        except Exception:
            pass

        try:
            if hasattr(self, '_lang_btn') and self._lang_btn is not None:
                self._lang_btn.configure(text=self._language_button_text())
        except Exception:
            pass
        try:
            if hasattr(self, '_cloud_lang_btn') and self._cloud_lang_btn is not None:
                self._cloud_lang_btn.configure(text=self._language_button_text())
        except Exception:
            pass
        try:
            if hasattr(self, '_cloud_update_user_label'):
                self._cloud_update_user_label()
        except Exception:
            pass

        return True

    def toggle_language(self):
        try:
            cur = str(getattr(self, 'language', 'es') or 'es').strip().lower()
        except Exception:
            cur = 'es'
        try:
            self.language = ('en' if cur != 'en' else 'es')
        except Exception:
            self.language = 'es'
        try:
            self.save_theme_config()
        except Exception:
            pass
        try:
            self.apply_language()
        except Exception:
            pass
        try:
            if hasattr(self, '_cloud_update_user_label'):
                self._cloud_update_user_label()
        except Exception:
            pass
        try:
            if hasattr(self, '_compress_on_files_tree_select'):
                self._compress_on_files_tree_select(None)
        except Exception:
            pass
        try:
            if hasattr(self, '_cloud_refresh_location_mode_ui'):
                self._cloud_refresh_location_mode_ui()
        except Exception:
            pass
        try:
            if hasattr(self, '_cloud_set_status') and hasattr(self, 'cloud_status') and self.cloud_status is not None:
                try:
                    cur_txt = self.cloud_status.cget('text')
                except Exception:
                    cur_txt = ''
                if cur_txt:
                    try:
                        self._cloud_set_status(cur_txt)
                    except Exception:
                        pass
        except Exception:
            pass
        return True
