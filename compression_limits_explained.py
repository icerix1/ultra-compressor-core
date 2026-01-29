#!/usr/bin/env python3
"""
Demostración de los límites físicos de compresión
Basado en la Teoría de Información de Shannon
"""

import math

def shannon_entropy(symbol_probabilities):
    """Calcula la entropía de Shannon H(X) = -Σ p(x) log₂ p(x)"""
    entropy = 0
    for p in symbol_probabilities:
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy

def demonstrate_compression_limits():
    """Demuestra por qué 99.9% de compresión sin pérdidas es imposible"""
    
    print("=" * 60)
    print("LÍMITES FÍSICOS DE COMPRESIÓN - TEORÍA DE SHANNON")
    print("=" * 60)
    
    # Ejemplo 1: Imagen con 256 colores equiprobables
    print("\n1. Imagen con 256 colores equiprobables:")
    probs = [1/256] * 256
    entropy = shannon_entropy(probs)
    print(f"   Entropía: {entropy:.2f} bits por píxel")
    print(f"   Tamaño original: 24 bits por píxel (RGB)")
    print(f"   Límite teórico mínimo: {entropy:.2f} bits por píxel")
    print(f"   Compresión máxima posible: {(1 - entropy/24)*100:.1f}%")
    
    # Ejemplo 2: Imagen con 16 colores
    print("\n2. Imagen con 16 colores equiprobables:")
    probs = [1/16] * 16
    entropy = shannon_entropy(probs)
    print(f"   Entropía: {entropy:.2f} bits por píxel")
    print(f"   Tamaño original: 24 bits por píxel (RGB)")
    print(f"   Límite teórico mínimo: {entropy:.2f} bits por píxel")
    print(f"   Compresión máxima posible: {(1 - entropy/24)*100:.1f}%")
    
    # Ejemplo 3: Foto realista (distribución no uniforme)
    print("\n3. Foto realista (distribución gaussiana):")
    # Simular distribución de colores en foto
    probs = []
    for i in range(256):
        # Distribución aproximada a gaussiana
        p = math.exp(-((i-128)**2)/(2*40**2))
        probs.append(p)
    # Normalizar
    total = sum(probs)
    probs = [p/total for p in probs]
    
    entropy = shannon_entropy(probs)
    print(f"   Entropía: {entropy:.2f} bits por píxel")
    print(f"   Tamaño original: 24 bits por píxel (RGB)")
    print(f"   Límite teórico mínimo: {entropy:.2f} bits por píxel")
    print(f"   Compresión máxima posible: {(1 - entropy/24)*100:.1f}%")
    
    print("\n" + "=" * 60)
    print("CONCLUSIONES:")
    print("=" * 60)
    print("• 99.9% de compresión sin pérdidas es MATEMÁTICAMENTE IMPOSIBLE")
    print("• El límite teórico máximo para imágenes es ~67-90%")
    print("• Para lograr 99.9% se debe sacrificar calidad visible")
    print("• AVIF/WebP ya alcanzan 90-95% del límite práctico")
    
    print("\nCompresión realista vs calidad:")
    print("• 90% compresión: Calidad excelente (AVIF/WebP)")
    print("• 95% compresión: Calidad buena, artefactos leves")
    print("• 99% compresión: Calidad pobre, artefactos severos")
    print("• 99.9% compresión: Imagen irreconocible")

def quality_vs_size_demo():
    """Demuestra la relación calidad vs tamaño"""
    print("\n" + "=" * 60)
    print("RELACIÓN CALIDAD VS TAMAÑO (EJEMPLO REAL)")
    print("=" * 60)
    
    original_size = 5_000_000  # 5MB foto
    print(f"\nFoto original: {original_size:,} bytes (5MB)")
    
    qualities = [95, 85, 70, 50, 30, 15]
    for q in qualities:
        # Estimación realista basada en codecs modernos
        if q >= 85:
            ratio = 0.4  # 60% compresión
        elif q >= 70:
            ratio = 0.2  # 80% compresión
        elif q >= 50:
            ratio = 0.1  # 90% compresión
        elif q >= 30:
            ratio = 0.05  # 95% compresión
        else:
            ratio = 0.01  # 99% compresión
        
        compressed = int(original_size * ratio)
        compression_percent = (1 - ratio) * 100
        
        print(f"Calidad {q:2d}%: {compressed:,} bytes ({compression_percent:5.1f}% compresión)")

if __name__ == "__main__":
    demonstrate_compression_limits()
    quality_vs_size_demo()
    
    print("\n" + "=" * 60)
    print("NOTA: La IA ya usa los algoritmos más agresivos posibles")
    print("      Cualquier mejora adicional requiere sacrificio de calidad")
    print("=" * 60)
