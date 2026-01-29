import os
import io
import re
import html
import zipfile
import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path

try:
    from PIL import Image
except Exception:
    Image = None

try:
    from PIL import ImageTk
    PIL_IMAGETK_AVAILABLE = True
except Exception:
    ImageTk = None
    PIL_IMAGETK_AVAILABLE = False


class DocReaderMixin:
    def create_document_reader_tab(self):
        def _tr(s):
            try:
                if hasattr(self, '_t'):
                    return self._t(s)
            except Exception:
                pass
            return s

        try:
            for child in self.doc_reader_frame.winfo_children():
                child.destroy()
        except:
            pass

        colors = {}
        try:
            if hasattr(self, 'get_current_colors'):
                colors = self.get_current_colors() or {}
        except Exception:
            colors = {}
        bg = colors.get('frame_bg', colors.get('bg', 'white'))
        fg = colors.get('fg', '#111111')
        text_bg = colors.get('list_bg', '#f5f5f5')
        text_fg = colors.get('list_fg', fg)

        main_frame = tk.Frame(self.doc_reader_frame, bg=bg)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        header = tk.Frame(main_frame, bg=bg)
        header.pack(fill=tk.X, pady=(0, 10))

        tk.Label(header, text=_tr("Lector de documentos"), bg=bg, fg=fg, font=('Arial', 14, 'bold')).pack(side=tk.LEFT)
        ttk.Button(header, text=_tr("Abrir documento"), command=self._docreader_open, style='CompressorText.TButton').pack(side=tk.RIGHT)

        try:
            self.docreader_path_var = tk.StringVar(value='')
        except:
            self.docreader_path_var = None

        try:
            path_text = tk.Label(main_frame, textvariable=self.docreader_path_var, bg=bg, fg=colors.get('muted_fg', '#555555'), anchor='w')
        except:
            path_text = tk.Label(main_frame, text='', bg=bg, fg=colors.get('muted_fg', '#555555'), anchor='w')
        path_text.pack(fill=tk.X, pady=(0, 10))

        text_frame = tk.Frame(main_frame, bg=bg)
        text_frame.pack(fill=tk.BOTH, expand=True)
        self.docreader_text = tk.Text(text_frame, wrap='word', bg=text_bg, fg=text_fg, font=('Courier', 10))
        yscroll = ttk.Scrollbar(text_frame, orient='vertical', command=self.docreader_text.yview)
        self.docreader_text.configure(yscrollcommand=yscroll.set)
        self.docreader_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.docreader_inline_images = []
        self.docreader_text_image_refs = []

        self._docreader_set_text("")

    def _docreader_set_text(self, content):
        try:
            if not hasattr(self, 'docreader_text') or self.docreader_text is None:
                return
            self.docreader_text.config(state=tk.NORMAL)
            self.docreader_text.delete('1.0', tk.END)
            self.docreader_text.insert('1.0', content if content is not None else '')
            try:
                self._docreader_insert_inline_images()
            except:
                pass
            self.docreader_text.config(state=tk.DISABLED)
        except:
            pass

    def _docreader_open(self):
        try:
            def _tr(s):
                try:
                    if hasattr(self, '_t'):
                        return self._t(s)
                except Exception:
                    pass
                return s

            path = filedialog.askopenfilename(
                title=_tr("Abrir documento"),
                filetypes=[
                    (_tr("Documentos"), "*.pdf *.txt *.log *.json *.xml *.csv *.html *.htm *.docx *.ultra *.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                    ("PDF", "*.pdf"),
                    ("Office", "*.docx"),
                    ("ULTRA", "*.ultra"),
                    (_tr("Imágenes"), "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                    (_tr("Todos"), "*.*")
                ]
            )
        except:
            path = ''
        if not path:
            return

        try:
            if getattr(self, 'docreader_path_var', None) is not None:
                self.docreader_path_var.set(path)
        except:
            pass

        self._docreader_render_document(path)

    def _docreader_render_document(self, path):
        try:
            if not getattr(self, 'docreader_text', None):
                return
            self.docreader_text.config(state=tk.NORMAL)
            self.docreader_text.delete('1.0', tk.END)
            try:
                self.docreader_text_image_refs = []
            except:
                pass
        except:
            return

        content = ''
        try:
            ext = Path(path).suffix.lower()
        except:
            ext = ''

        try:
            if ext == '.pdf':
                with open(path, 'rb') as f:
                    pdf_b = f.read()
                self._docreader_render_pdf_in_order(pdf_b, os.path.basename(path))
                self.docreader_text.config(state=tk.DISABLED)
                return
        except Exception as e:
            try:
                content = f"{(self._t('No se pudo leer PDF:') if hasattr(self, '_t') else 'No se pudo leer PDF:')} {e}"
            except:
                content = (self._t("No se pudo leer PDF") if hasattr(self, '_t') else "No se pudo leer PDF")

        try:
            content = self._docreader_load_content(path)
        except Exception as e:
            try:
                content = f"{(self._t('No se pudo leer documento:') if hasattr(self, '_t') else 'No se pudo leer documento:')} {e}"
            except:
                content = (self._t("No se pudo leer documento") if hasattr(self, '_t') else "No se pudo leer documento")

        try:
            if ext == '.ultra':
                try:
                    with open(path, 'rb') as f:
                        ub = f.read()
                    restored = None
                    try:
                        restored = self.ai._ultra_unpack_bytes(ub)
                    except:
                        restored = None
                    if restored and isinstance(restored, dict) and restored.get('payload') is not None:
                        meta = restored.get('meta') or {}
                        payload = restored.get('payload')
                        oext = ''
                        try:
                            if isinstance(meta, dict):
                                oext = str(meta.get('e') or meta.get('original_ext') or '').strip().lower()
                        except:
                            oext = ''
                        try:
                            is_pdf = (oext == '.pdf') or (isinstance(payload, (bytes, bytearray)) and bytes(payload[:5]) == b'%PDF-')
                        except:
                            is_pdf = False
                        if is_pdf:
                            self._docreader_render_pdf_in_order(payload, os.path.basename(path) + " (restaurado)")
                            self.docreader_text.config(state=tk.DISABLED)
                            return
                except:
                    pass
        except:
            pass

        try:
            self.docreader_text.insert('1.0', content if content is not None else '')
            try:
                self._docreader_insert_inline_images()
            except:
                pass
        except:
            pass
        try:
            self.docreader_text.config(state=tk.DISABLED)
        except:
            pass

    def _docreader_render_pdf_in_order(self, pdf_bytes, display_name=''):
        try:
            def _tr(s):
                try:
                    if hasattr(self, '_t'):
                        return self._t(s)
                except Exception:
                    pass
                return s

            try:
                import sys
                from pathlib import Path

                candidate_dirs = []
                try:
                    meipass = getattr(sys, '_MEIPASS', None)
                    if meipass:
                        candidate_dirs.append(Path(meipass))
                except Exception:
                    pass
                try:
                    candidate_dirs.append(Path(sys.executable).resolve().parent)
                except Exception:
                    pass

                for base in candidate_dirs:
                    try:
                        internal_dir = base / '_internal'
                        if internal_dir.is_dir():
                            p = str(internal_dir)
                            if p not in sys.path:
                                sys.path.insert(0, p)
                            try:
                                pymupdf_dir = internal_dir / 'pymupdf'
                                if pymupdf_dir.is_dir() and hasattr(os, 'add_dll_directory'):
                                    os.add_dll_directory(str(pymupdf_dir))
                            except Exception:
                                pass
                    except Exception:
                        pass

                import fitz
            except Exception:
                try:
                    import pymupdf as fitz
                except Exception:
                    fitz = None
            if fitz is None:
                try:
                    self.docreader_text.insert(tk.END, _tr("PyMuPDF (fitz) no está disponible para renderizar el PDF.\n"))
                except:
                    pass
                return

            try:
                if not PIL_IMAGETK_AVAILABLE:
                    self.docreader_text.insert(tk.END, _tr("Pillow/ImageTk no está disponible para renderizar el PDF.\n"))
                    return
            except:
                pass

            b = pdf_bytes if isinstance(pdf_bytes, (bytes, bytearray)) else b''
            if not b:
                return
            doc = fitz.open(stream=b, filetype='pdf')

            try:
                page_count = int(getattr(doc, 'page_count', 0) or 0)
            except:
                page_count = 0

            max_pages = 10
            scale = 1.5
            try:
                scale = float(os.environ.get('DOCREADER_PDF_SCALE', '1.5') or '1.5')
            except:
                scale = 1.5
            if scale <= 0:
                scale = 1.0

            for pi in range(0, min(page_count, max_pages)):
                try:
                    page = doc.load_page(pi)
                except:
                    continue

                # Render visual (mantiene flechas, posiciones, texto al lado de imágenes)
                try:
                    mtx = fitz.Matrix(scale, scale)
                    pix = page.get_pixmap(matrix=mtx, alpha=False)
                    mode = 'RGB'
                    try:
                        nn = int(getattr(pix, 'n', 3) or 3)
                    except:
                        nn = 3
                    if nn == 1:
                        mode = 'L'
                    elif nn == 4:
                        mode = 'RGBA'
                    else:
                        mode = 'RGB'
                    im = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
                    try:
                        im2 = im.copy()
                        im2.thumbnail((1200, 1600))
                    except:
                        im2 = im
                    photo = ImageTk.PhotoImage(im2)
                    try:
                        self.docreader_text_image_refs.append(photo)
                    except:
                        pass
                    self.docreader_text.image_create(tk.END, image=photo)
                    self.docreader_text.insert(tk.END, "\n")
                except:
                    pass

            try:
                doc.close()
            except:
                pass
        except:
            return

    def _docreader_load_content(self, path):
        try:
            self._docreader_clear_images()
        except:
            pass

        try:
            self.docreader_inline_images = []
        except:
            pass

        try:
            ext = Path(path).suffix.lower()
        except:
            ext = ''

        try:
            size = os.path.getsize(path)
        except:
            size = 0

        if ext == '.ultra':
            try:
                with open(path, 'rb') as f:
                    b = f.read()
                restored = None
                try:
                    restored = self.ai._ultra_unpack_bytes(b)
                except:
                    restored = None
                if restored and isinstance(restored, dict) and restored.get('payload') is not None:
                    meta = restored.get('meta') or {}
                    payload = restored.get('payload')
                    orig_ext = ''
                    try:
                        if isinstance(meta, dict):
                            orig_ext = str(meta.get('e') or meta.get('original_ext') or '').strip()
                    except:
                        orig_ext = ''
                    try:
                        header = f"Archivo ULTRA ({size:,} bytes)\nContenido original: {orig_ext or 'desconocido'}\n\n"
                    except:
                        header = "Archivo ULTRA\n\n"

                    try:
                        oext = str(orig_ext or '').lower().strip()
                    except:
                        oext = ''
                    try:
                        is_pdf = (oext == '.pdf') or (isinstance(payload, (bytes, bytearray)) and bytes(payload[:5]) == b'%PDF-')
                    except:
                        is_pdf = False

                    if is_pdf:
                        try:
                            imgs = self._docreader_extract_images_from_pdf_bytes(payload)
                            self._docreader_set_images(imgs)
                            try:
                                self.docreader_inline_images = imgs
                            except:
                                pass
                            try:
                                if (not imgs) and getattr(self, 'docreader_img_status', None) is not None:
                                    self.docreader_img_status.config(text='(Para ver imágenes del PDF instalá PyMuPDF / fitz)')
                            except:
                                pass
                        except:
                            pass
                        return header + self._docreader_pdf_text_from_bytes(payload, os.path.basename(path) + " (restaurado)")

                    try:
                        is_docx = (oext == '.docx')
                    except:
                        is_docx = False
                    if is_docx:
                        try:
                            imgs = self._docreader_extract_images_from_docx_bytes(payload)
                            self._docreader_set_images(imgs)
                            try:
                                self.docreader_inline_images = imgs
                            except:
                                pass
                        except:
                            pass
                        return header + self._docreader_docx_text_from_bytes(payload, os.path.basename(path) + " (restaurado)")

                    try:
                        oext2 = str(orig_ext or '').lower().strip()
                    except:
                        oext2 = ''
                    try:
                        is_img = oext2 in ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')
                    except:
                        is_img = False
                    if is_img:
                        try:
                            imgs = self._docreader_extract_images_from_image_bytes(payload)
                            self._docreader_set_images(imgs)
                            try:
                                self.docreader_inline_images = imgs
                            except:
                                pass
                        except:
                            pass

                    return header + self._docreader_render_bytes(payload, orig_ext)
            except Exception as e:
                return f"No se pudo leer .ultra: {e}"

        if ext == '.pdf':
            try:
                with open(path, 'rb') as f:
                    pdf_b = f.read()
                try:
                    imgs = self._docreader_extract_images_from_pdf_bytes(pdf_b)
                    self._docreader_set_images(imgs)
                    try:
                        self.docreader_inline_images = imgs
                    except:
                        pass
                    try:
                        if (not imgs) and getattr(self, 'docreader_img_status', None) is not None:
                            self.docreader_img_status.config(text='(Para ver imágenes del PDF instalá PyMuPDF / fitz)')
                    except:
                        pass
                except:
                    pass
                return self._docreader_pdf_text_from_bytes(pdf_b, os.path.basename(path))
            except Exception as e:
                return f"No se pudo leer PDF: {e}"

        if ext in ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'):
            try:
                with open(path, 'rb') as f:
                    data = f.read()
                try:
                    imgs = self._docreader_extract_images_from_image_bytes(data)
                    self._docreader_set_images(imgs)
                    try:
                        self.docreader_inline_images = imgs
                    except:
                        pass
                except:
                    pass
                try:
                    im = None
                    try:
                        im = Image.open(io.BytesIO(data))
                        im.load()
                    except:
                        im = None
                    if im is not None:
                        return f"Imagen: {os.path.basename(path)}\nFormato: {im.format or ''}\nTamaño: {im.size[0]}x{im.size[1]}\n\n"
                except:
                    pass
                return f"Imagen: {os.path.basename(path)}\n\n"
            except Exception as e:
                return f"No se pudo leer imagen: {e}"

        if ext == '.docx':
            try:
                try:
                    imgs = self._docreader_extract_images_from_docx_path(path)
                    self._docreader_set_images(imgs)
                    try:
                        self.docreader_inline_images = imgs
                    except:
                        pass
                except:
                    pass
                with zipfile.ZipFile(path, 'r') as z:
                    xml = None
                    try:
                        xml = z.read('word/document.xml')
                    except:
                        xml = None
                if not xml:
                    return "DOCX: no se pudo leer word/document.xml"
                try:
                    s = xml.decode('utf-8', errors='ignore')
                except:
                    s = str(xml)
                try:
                    s = s.replace('</w:p>', '\n')
                except:
                    pass
                try:
                    s = re.sub(r'<[^>]+>', ' ', s)
                except:
                    pass
                try:
                    s = html.unescape(s)
                except:
                    pass
                try:
                    s = re.sub(r'[ \t\r]+', ' ', s)
                except:
                    pass
                try:
                    return f"DOCX: {os.path.basename(path)} ({size:,} bytes)\n\n{s.strip()}\n"
                except:
                    return s
            except Exception as e:
                return f"No se pudo leer DOCX: {e}"

        try:
            with open(path, 'rb') as f:
                data = f.read()
        except Exception as e:
            return f"No se pudo abrir archivo: {e}"

        return self._docreader_render_bytes(data, ext)

    def _docreader_insert_inline_images(self):
        try:
            imgs = getattr(self, 'docreader_inline_images', None) or []
            if not imgs:
                return
            if not PIL_IMAGETK_AVAILABLE:
                return
            if not getattr(self, 'docreader_text', None):
                return

            try:
                self.docreader_text_image_refs = []
            except:
                pass

            self.docreader_text.insert(tk.END, "\n\n--- Imágenes ---\n")
            limit = 10
            count = 0
            for im in imgs:
                if im is None:
                    continue
                count += 1
                if count > limit:
                    break
                show = im
                try:
                    show = im.copy()
                    show.thumbnail((900, 900))
                except:
                    show = im
                try:
                    photo = ImageTk.PhotoImage(show)
                except:
                    continue
                try:
                    self.docreader_text_image_refs.append(photo)
                except:
                    pass
                try:
                    self.docreader_text.image_create(tk.END, image=photo)
                    self.docreader_text.insert(tk.END, "\n")
                except:
                    continue
        except:
            return

    def _docreader_clear_images(self):
        try:
            self.docreader_images = []
            self.docreader_image_index = 0
        except:
            pass
        try:
            if getattr(self, 'docreader_img_canvas', None) is not None:
                self.docreader_img_canvas.delete('all')
                self.docreader_img_canvas.configure(scrollregion=(0, 0, 0, 0))
        except:
            pass
        try:
            self.docreader_img_tk = None
            self.docreader_img_canvas_image_id = None
        except:
            pass
        try:
            if getattr(self, 'docreader_img_status', None) is not None:
                self.docreader_img_status.config(text='(sin imágenes)')
        except:
            pass

    def _docreader_set_images(self, pil_images):
        try:
            if not pil_images:
                self._docreader_clear_images()
                return
            self.docreader_images = [im for im in pil_images if im is not None]
            self.docreader_image_index = 0
            self._docreader_show_image_at_index(0)
        except:
            self._docreader_clear_images()

    def _docreader_show_image_at_index(self, idx):
        try:
            if not getattr(self, 'docreader_images', None):
                self._docreader_clear_images()
                return
            if idx < 0:
                idx = 0
            if idx >= len(self.docreader_images):
                idx = len(self.docreader_images) - 1
            self.docreader_image_index = idx
            im = self.docreader_images[idx]
            if im is None:
                self._docreader_clear_images()
                return
            if not PIL_IMAGETK_AVAILABLE:
                try:
                    self.docreader_img_status.config(text='(Para ver imágenes instalá Pillow con ImageTk)')
                except:
                    pass
                return

            try:
                w = int(im.size[0])
                h = int(im.size[1])
            except:
                w, h = 0, 0

            show = im
            try:
                max_w = 1600
                max_h = 1200
                if w > max_w or h > max_h:
                    show = im.copy()
                    show.thumbnail((max_w, max_h))
            except:
                show = im

            self.docreader_img_tk = ImageTk.PhotoImage(show)
            c = self.docreader_img_canvas
            c.delete('all')
            self.docreader_img_canvas_image_id = c.create_image(0, 0, anchor='nw', image=self.docreader_img_tk)
            c.configure(scrollregion=(0, 0, self.docreader_img_tk.width(), self.docreader_img_tk.height()))
            try:
                self.docreader_img_status.config(text=f"Imagen {idx+1}/{len(self.docreader_images)} | {w}x{h}")
            except:
                pass
        except:
            self._docreader_clear_images()

    def _docreader_prev_image(self):
        try:
            if not getattr(self, 'docreader_images', None):
                return
            self._docreader_show_image_at_index(int(getattr(self, 'docreader_image_index', 0) or 0) - 1)
        except:
            pass

    def _docreader_next_image(self):
        try:
            if not getattr(self, 'docreader_images', None):
                return
            self._docreader_show_image_at_index(int(getattr(self, 'docreader_image_index', 0) or 0) + 1)
        except:
            pass

    def _docreader_extract_images_from_image_bytes(self, img_bytes):
        try:
            im = Image.open(io.BytesIO(img_bytes if isinstance(img_bytes, (bytes, bytearray)) else b''))
            im.load()
            return [im]
        except:
            return []

    def _docreader_extract_images_from_docx_path(self, docx_path):
        try:
            with zipfile.ZipFile(docx_path, 'r') as z:
                names = []
                try:
                    names = [n for n in z.namelist() if str(n).lower().startswith('word/media/')]
                except:
                    names = []
                names = sorted(names)
                out = []
                for n in names:
                    try:
                        b = z.read(n)
                        im = Image.open(io.BytesIO(b))
                        im.load()
                        out.append(im)
                    except:
                        continue
                return out
        except:
            return []

    def _docreader_extract_images_from_docx_bytes(self, docx_bytes):
        try:
            z = zipfile.ZipFile(io.BytesIO(docx_bytes if isinstance(docx_bytes, (bytes, bytearray)) else b''), 'r')
            names = []
            try:
                names = [n for n in z.namelist() if str(n).lower().startswith('word/media/')]
            except:
                names = []
            names = sorted(names)
            out = []
            for n in names:
                try:
                    b = z.read(n)
                    im = Image.open(io.BytesIO(b))
                    im.load()
                    out.append(im)
                except:
                    continue
            try:
                z.close()
            except:
                pass
            return out
        except:
            return []

    def _docreader_extract_images_from_pdf_bytes(self, pdf_bytes):
        try:
            try:
                import fitz
            except Exception:
                try:
                    import pymupdf as fitz
                except Exception:
                    fitz = None
            if fitz is None:
                return []
            b = pdf_bytes if isinstance(pdf_bytes, (bytes, bytearray)) else b''
            if not b:
                return []
            doc = fitz.open(stream=b, filetype='pdf')
            out = []
            try:
                n = int(doc.page_count or 0)
            except:
                n = 0
            limit = 3
            for i in range(0, min(n, limit)):
                try:
                    page = doc.load_page(i)
                    pix = page.get_pixmap(alpha=False)
                    mode = 'RGB'
                    try:
                        nn = int(getattr(pix, 'n', 3) or 3)
                    except:
                        nn = 3
                    if nn == 1:
                        mode = 'L'
                    elif nn == 4:
                        mode = 'RGBA'
                    else:
                        mode = 'RGB'
                    im = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
                    out.append(im)
                except:
                    continue
            try:
                doc.close()
            except:
                pass
            return out
        except:
            return []

    def _docreader_pdf_text_from_bytes(self, pdf_bytes, display_name=''):
        try:
            PdfReader = None
            try:
                from PyPDF2 import PdfReader as _PdfReader
                PdfReader = _PdfReader
            except Exception:
                try:
                    from pypdf2 import PdfReader as _PdfReader
                    PdfReader = _PdfReader
                except Exception:
                    PdfReader = None
            if PdfReader is None:
                return "PyPDF2 no está disponible para leer PDFs."

            try:
                r = PdfReader(io.BytesIO(pdf_bytes if isinstance(pdf_bytes, (bytes, bytearray)) else b''))
            except Exception as e:
                return f"No se pudo abrir PDF desde memoria: {e}"

            out = []
            try:
                out.append(f"PDF: {display_name or 'documento'}\n")
            except:
                out.append("PDF\n")

            pages = getattr(r, 'pages', None)
            if not pages:
                out.append("\n(No se detectaron páginas)\n")
                return ''.join(out)

            for i, page in enumerate(pages):
                try:
                    t = page.extract_text() or ''
                except:
                    t = ''
                if t:
                    out.append(f"\n--- Página {i+1} ---\n")
                    out.append(t)
            if len(out) <= 1:
                out.append("\n(No se pudo extraer texto del PDF)\n")
            return ''.join(out)
        except Exception as e:
            return f"No se pudo leer PDF: {e}"

    def _docreader_docx_text_from_bytes(self, docx_bytes, display_name=''):
        try:
            try:
                z = zipfile.ZipFile(io.BytesIO(docx_bytes if isinstance(docx_bytes, (bytes, bytearray)) else b''), 'r')
            except Exception as e:
                return f"No se pudo abrir DOCX desde memoria: {e}"
            xml = None
            try:
                xml = z.read('word/document.xml')
            except:
                xml = None
            try:
                z.close()
            except:
                pass
            if not xml:
                return "DOCX: no se pudo leer word/document.xml"
            try:
                s = xml.decode('utf-8', errors='ignore')
            except:
                s = str(xml)
            try:
                s = s.replace('</w:p>', '\n')
            except:
                pass
            try:
                s = re.sub(r'<[^>]+>', ' ', s)
            except:
                pass
            try:
                s = html.unescape(s)
            except:
                pass
            try:
                s = re.sub(r'[ \t\r]+', ' ', s)
            except:
                pass
            try:
                return f"DOCX: {display_name or 'documento'}\n\n{s.strip()}\n"
            except:
                return s
        except Exception as e:
            return f"No se pudo leer DOCX: {e}"

    def _docreader_render_bytes(self, data, ext):
        try:
            if data is None:
                return ''
            if not isinstance(data, (bytes, bytearray)):
                try:
                    data = bytes(data)
                except:
                    data = str(data).encode('utf-8', errors='ignore')
        except:
            data = b''

        try:
            ext_s = str(ext or '').strip().lower()
        except:
            ext_s = ''

        force_text = False
        try:
            force_text = ext_s in ('.txt', '.log', '.csv', '.json', '.xml', '.html', '.htm')
        except:
            force_text = False

        try:
            sample = bytes(data[:4096])
        except:
            sample = b''

        bom_enc = None
        try:
            if sample.startswith(b'\xef\xbb\xbf'):
                bom_enc = 'utf-8-sig'
            elif sample.startswith(b'\xff\xfe\x00\x00'):
                bom_enc = 'utf-32'
            elif sample.startswith(b'\x00\x00\xfe\xff'):
                bom_enc = 'utf-32'
            elif sample.startswith(b'\xff\xfe'):
                bom_enc = 'utf-16'
            elif sample.startswith(b'\xfe\xff'):
                bom_enc = 'utf-16'
        except:
            bom_enc = None

        if force_text or bom_enc:
            text = ''
            encs = []
            try:
                if bom_enc:
                    encs.append(bom_enc)
            except:
                pass
            encs.extend(['utf-8', 'utf-16', 'utf-16-le', 'utf-16-be', 'cp1252', 'latin-1'])
            for enc in encs:
                try:
                    text = data.decode(enc, errors='replace')
                    break
                except:
                    continue
            if len(text) > 1_000_000:
                text = text[:1_000_000] + "\n\n(Contenido truncado)\n"
            return text

        is_binary = False
        try:
            if b'\x00' in sample:
                is_binary = True
            elif sample:
                bad = 0
                for c in sample:
                    if c in (9, 10, 13):
                        continue
                    if c < 32 or c == 127:
                        bad += 1
                is_binary = (bad / max(1, len(sample))) > 0.20
        except:
            is_binary = False

        if not is_binary:
            try:
                text = data.decode('utf-8', errors='ignore')
            except:
                try:
                    text = data.decode('latin-1', errors='ignore')
                except:
                    text = ''
            if len(text) > 1_000_000:
                text = text[:1_000_000] + "\n\n(Contenido truncado)\n"
            return text

        try:
            size = int(len(data) or 0)
        except:
            size = 0
        try:
            header = f"Archivo binario {ext or ''} ({size:,} bytes)\n\nVista previa hex (primeros 4096 bytes):\n"
        except:
            header = "Archivo binario\n"

        try:
            h = sample.hex()
        except:
            h = ''
        lines = []
        for i in range(0, len(h), 32):
            chunk = h[i:i+32]
            lines.append(chunk)
        return header + '\n'.join(lines)
