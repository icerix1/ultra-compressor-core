#!/usr/bin/env python3
# Test del modo instantáneo
import sys
import importlib

# Forzar recarga completa
if 'video_compressor_extreme_ai' in sys.modules:
    del sys.modules['video_compressor_extreme_ai']

from video_compressor_extreme_ai import ExtremeVideoCompressorAI

ec = ExtremeVideoCompressorAI()
print("Método cargado:", ec.analyze_and_compress_extreme.__doc__.strip())
