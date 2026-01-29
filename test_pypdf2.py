import sys
print(f"Python: {sys.executable}")

try:
    from PyPDF2 import PdfReader, PdfWriter
    print("✓ PyPDF2 importado correctamente")
    
    # Crear un PDF simple de prueba
    from PyPDF2 import PdfWriter
    import io
    
    writer = PdfWriter()
    # No añadimos páginas, solo probamos que funcione
    
    output = io.BytesIO()
    writer.write(output)
    
    print(f"✓ PyPDF2 funciona - tamaño: {len(output.getvalue())} bytes")
    
except ImportError as e:
    print(f"✗ Error importando PyPDF2: {e}")
    
    # Intentar instalar
    import subprocess
    print("Intentando instalar PyPDF2...")
    subprocess.run([sys.executable, "-m", "pip", "install", "PyPDF2"])
    
    # Probar de nuevo
    try:
        from PyPDF2 import PdfReader, PdfWriter
        print("✓ PyPDF2 instalado y funcionando")
    except ImportError as e2:
        print(f"✗ Aún no funciona: {e2}")
