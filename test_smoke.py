import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def _run(cmd, timeout=180):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or ""), (p.stderr or "")


def _ensure(cond, msg):
    if not cond:
        raise SystemExit(msg)


def main():
    root = Path(tempfile.mkdtemp(prefix="ultra_smoke_"))
    in_dir = root / "in"
    out_dir = root / "out"
    in_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("SMOKE_DIR=", str(root))

    ffmpeg = shutil.which("ffmpeg") or shutil.which("ffmpeg.exe")
    print("FFMPEG=", ffmpeg or "")

    text_path = in_dir / "doc.txt"
    text_path.write_text(("hola mundo\n" * 20000), encoding="utf-8")

    zip_path = in_dir / "arc.zip"
    import zipfile

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("a.txt", "A" * 10000)
        zf.writestr("b/b.txt", "B" * 20000)

    from PIL import Image

    img_path = in_dir / "img.png"
    Image.new("RGBA", (320, 240), (30, 120, 200, 255)).save(img_path)

    pdf_path = in_dir / "scan.pdf"
    try:
        import io
        import fitz

        im = Image.effect_noise((1800, 1800), 100).convert("RGB")
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        png_bytes = buf.getvalue()

        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_image(fitz.Rect(0, 0, 595, 842), stream=png_bytes)
        pdf_bytes = doc.tobytes()
        doc.close()
        pdf_path.write_bytes(pdf_bytes)
    except Exception as e:
        print("SKIP pdf (no se pudo crear):", e)

    audio_path = in_dir / "aud.wav"
    video_path = in_dir / "vid.mp4"
    if ffmpeg:
        rc, _so, _se = _run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", "sine=frequency=1000:duration=2", "-c:a", "pcm_s16le", str(audio_path)],
            timeout=120,
        )
        _ensure(rc == 0 and audio_path.exists(), "ffmpeg no pudo crear audio")

        rc, _so, _se = _run(
            [
                ffmpeg,
                "-y",
                "-f",
                "lavfi",
                "-i",
                "testsrc=size=320x240:rate=30",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=440:sample_rate=44100",
                "-t",
                "2",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-shortest",
                str(video_path),
            ],
            timeout=180,
        )
        _ensure(rc == 0 and video_path.exists(), "ffmpeg no pudo crear video")

    from compresor_ultra_ia import ExperimentalCompressorAI

    ai = ExperimentalCompressorAI()
    results = {}

    r_txt = ai.compress_document_extreme(str(text_path), str(out_dir))
    _ensure(isinstance(r_txt, dict) and r_txt.get("success") and r_txt.get("output_path"), "falló compresión de TXT")
    _ensure(os.path.exists(r_txt["output_path"]), "salida TXT no existe")
    results["doc_txt"] = r_txt

    r_zip = ai.compress_document_extreme(str(zip_path), str(out_dir))
    _ensure(isinstance(r_zip, dict) and r_zip.get("success") and r_zip.get("output_path"), "falló compresión de ZIP")
    _ensure(os.path.exists(r_zip["output_path"]), "salida ZIP no existe")
    results["doc_zip"] = r_zip

    if pdf_path.exists():
        prev = os.environ.get("ULTRA_PDF_ALLOW_LOSSY")
        try:
            os.environ["ULTRA_PDF_ALLOW_LOSSY"] = "1"
            r_pdf = ai.compress_document_extreme(str(pdf_path), str(out_dir))
        finally:
            if prev is None:
                os.environ.pop("ULTRA_PDF_ALLOW_LOSSY", None)
            else:
                os.environ["ULTRA_PDF_ALLOW_LOSSY"] = prev

        _ensure(isinstance(r_pdf, dict) and r_pdf.get("success") and r_pdf.get("output_path"), "falló compresión de PDF")
        _ensure(os.path.exists(r_pdf["output_path"]), "salida PDF no existe")
        _ensure(int(r_pdf.get("compressed_size") or 0) <= int(r_pdf.get("original_size") or 0), "PDF creció de tamaño")
        results["doc_pdf"] = r_pdf
    else:
        print("SKIP pdf (no existe)")

    r_img = ai.analyze_and_compress_experimental(str(img_path))
    _ensure(isinstance(r_img, dict) and r_img.get("success") and r_img.get("data"), "falló compresión de imagen")
    img_out = out_dir / ("img_ultra." + str(r_img.get("format") or "bin").lower())
    img_out.write_bytes(r_img["data"])
    r_img["output_path"] = str(img_out)
    _ensure(img_out.exists() and img_out.stat().st_size > 0, "salida imagen no existe")
    results["img"] = r_img

    from compression_mixin import CompressionMixin

    class _Dummy(CompressionMixin):
        def _subprocess_hidden_window_kwargs(self):
            return {}

    if ffmpeg and audio_path.exists():
        d = _Dummy()
        r_aud = d._compress_audio_standalone(str(audio_path), str(out_dir), out_pref_override="opus")
        _ensure(isinstance(r_aud, dict) and r_aud.get("success") and r_aud.get("output_path"), "falló compresión de audio")
        _ensure(os.path.exists(r_aud["output_path"]), "salida audio no existe")
        results["audio"] = r_aud
    else:
        print("SKIP audio (ffmpeg no disponible)")

    if ffmpeg and getattr(ai, "video_compressor", None) and getattr(ai.video_compressor, "ffmpeg_available", False) and video_path.exists():
        r_vmin = ai.compress_video_minimal_compatible(str(video_path), str(out_dir))
        _ensure(isinstance(r_vmin, dict) and r_vmin.get("success") and r_vmin.get("output_path"), "falló video min")
        _ensure(os.path.exists(r_vmin["output_path"]), "salida video min no existe")
        results["video_min"] = r_vmin

        r_vnorm = ai.compress_video_normal(str(video_path), str(out_dir))
        _ensure(isinstance(r_vnorm, dict) and r_vnorm.get("success") and r_vnorm.get("output_path"), "falló video normal")
        _ensure(os.path.exists(r_vnorm["output_path"]), "salida video normal no existe")
        results["video_norm"] = r_vnorm

        r_vc = ai.convert_video_format(str(video_path), str(out_dir), "mkv_solo")
        _ensure(isinstance(r_vc, dict) and r_vc.get("success") and r_vc.get("output_path"), "falló convert mkv")
        _ensure(os.path.exists(r_vc["output_path"]), "salida convert mkv no existe")
        results["video_convert"] = r_vc
    else:
        print("SKIP video (ffmpeg/compresor no disponible)")

    print("OK")
    for k, r in results.items():
        op = str(r.get("output_path") or "")
        try:
            sp = float(r.get("savings_percent") or 0.0)
        except Exception:
            sp = 0.0
        print(f"- {k}: {sp:.1f}% -> {op}")


if __name__ == "__main__":
    main()
