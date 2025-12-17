#!/usr/bin/env python3
"""
Contador Simple de Respuestas de CAPTCHAs
Cuenta cuántas veces aparece cada respuesta y las ordena
"""

import os
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter
import re

class ContadorCaptcha:
    """Cuenta y ordena las respuestas del dataset"""
    
    def __init__(self, carpeta_dataset="dataset_captcha"):
        self.carpeta_dataset = carpeta_dataset
        self.resultados = []
        
    def cargar_dataset(self):
        """Carga y analiza los archivos del dataset"""
        print("📂 Cargando dataset...")
        
        if not os.path.exists(self.carpeta_dataset):
            print(f"❌ Error: No se encuentra la carpeta '{self.carpeta_dataset}'")
            return False
        
        archivos = os.listdir(self.carpeta_dataset)
        archivos_png = [f for f in archivos if f.endswith('.png')]
        
        if not archivos_png:
            print("❌ No se encontraron imágenes en el dataset")
            return False
        
        print(f"✅ Encontrados {len(archivos_png)} archivos PNG")
        
        # Extraer resultados de los nombres de archivo
        for archivo in archivos_png:
            # Patrón: captcha_RESULTADO.png o captcha_RESULTADO_N.png
            match = re.match(r'captcha_(-?\d+)', archivo)
            if match:
                resultado = int(match.group(1))
                self.resultados.append(resultado)
        
        print(f"✅ Procesados {len(self.resultados)} resultados válidos\n")
        return True
    
    def generar_grafico_ordenado(self, top_n=19):
        """
        Genera un gráfico de barras ordenado por frecuencia (de mayor a menor)
        con escala logarítmica
        
        Args:
            top_n: Número de respuestas más comunes a mostrar
        """
        if not self.resultados:
            print("❌ No hay datos para procesar")
            return
        
        print(f"📊 Generando gráfico ordenado (Top {top_n})...")
        
        # Contar frecuencias y ordenar de mayor a menor
        contador = Counter(self.resultados)
        top_respuestas = contador.most_common(top_n)
        
        # Preparar datos
        respuestas = [str(r[0]) for r in top_respuestas]
        frecuencias = [r[1] for r in top_respuestas]
        
        # Calcular escala logarítmica
        frecuencias_log = [np.log10(f + 1) for f in frecuencias]
        
        # Crear figura con dos gráficos
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 10))
        
        # === GRÁFICO 1: Escala LINEAL ===
        y_positions = np.arange(len(respuestas))
        colors = plt.cm.plasma(np.linspace(0.2, 0.9, len(respuestas)))
        
        bars1 = ax1.barh(y_positions, frecuencias, color=colors, 
                         edgecolor='black', linewidth=0.7, alpha=0.85)
        
        ax1.set_yticks(y_positions)
        ax1.set_yticklabels(respuestas, fontsize=11, fontweight='bold')
        ax1.set_xlabel('Cantidad de veces', fontsize=13, fontweight='bold')
        ax1.set_ylabel('Respuesta del CAPTCHA', fontsize=13, fontweight='bold')
        ax1.set_title(f'Top {top_n} Respuestas Más Frecuentes\n(Escala Lineal)', 
                     fontsize=15, fontweight='bold', pad=20)
        ax1.grid(axis='x', alpha=0.3, linestyle='--', linewidth=0.5)
        ax1.set_axisbelow(True)
        
        # Agregar etiquetas con cantidades
        for i, (bar, freq) in enumerate(zip(bars1, frecuencias)):
            width = bar.get_width()
            ax1.text(width + max(frecuencias)*0.02, bar.get_y() + bar.get_height()/2, 
                    f'{freq}',
                    ha='left', va='center', fontsize=10, fontweight='bold')
        
        # === GRÁFICO 2: Escala LOGARÍTMICA ===
        bars2 = ax2.barh(y_positions, frecuencias_log, color=colors, 
                         edgecolor='black', linewidth=0.7, alpha=0.85)
        
        ax2.set_yticks(y_positions)
        ax2.set_yticklabels(respuestas, fontsize=11, fontweight='bold')
        ax2.set_xlabel('Frecuencia (escala log₁₀)', fontsize=13, fontweight='bold')
        ax2.set_ylabel('Respuesta del CAPTCHA', fontsize=13, fontweight='bold')
        ax2.set_title(f'Top {top_n} Respuestas Más Frecuentes\n(Escala Logarítmica)', 
                     fontsize=15, fontweight='bold', pad=20)
        ax2.grid(axis='x', alpha=0.3, linestyle='--', linewidth=0.5)
        ax2.set_axisbelow(True)
        
        # Agregar etiquetas
        for i, (bar, freq, freq_log) in enumerate(zip(bars2, frecuencias, frecuencias_log)):
            width = bar.get_width()
            ax2.text(width + max(frecuencias_log)*0.02, bar.get_y() + bar.get_height()/2, 
                    f'{freq}',
                    ha='left', va='center', fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        
        # Guardar
        nombre_archivo = 'captcha_respuestas_ordenadas.png'
        plt.savefig(nombre_archivo, dpi=300, bbox_inches='tight')
        print(f"✅ Gráfico guardado como: {nombre_archivo}\n")
        
        # Mostrar tabla ordenada
        self.mostrar_tabla_ordenada(top_respuestas)
        
        plt.show()
    
    def mostrar_tabla_ordenada(self, top_respuestas):
        """Muestra una tabla ordenada de las respuestas"""
        print("="*80)
        print("📊 TABLA DE FRECUENCIAS (ORDENADA DE MAYOR A MENOR)")
        print("="*80)
        print(f"\n{'#':<5} {'Respuesta':<12} {'Veces':<10} {'Porcentaje':<12} {'Gráfico':<30}")
        print("-"*80)
        
        total = sum([r[1] for r in top_respuestas])
        
        for i, (respuesta, cantidad) in enumerate(top_respuestas, 1):
            porcentaje = (cantidad / total) * 100
            barra = "█" * int(porcentaje * 2)
            print(f"{i:<5} {respuesta:<12} {cantidad:<10} {porcentaje:>6.2f}%     {barra}")
        
        print("\n" + "="*80)
        print(f"Total de imágenes: {total}")
        print(f"Respuestas únicas: {len(top_respuestas)}")
        print("="*80 + "\n")


def main():
    """Función principal"""
    print("="*80)
    print("📊 CONTADOR DE RESPUESTAS DE CAPTCHAs")
    print("   (Ordenado por frecuencia)")
    print("="*80)
    
    # Solicitar carpeta del dataset
    carpeta = input("\n📁 Carpeta del dataset (Enter para 'dataset_captcha'): ").strip()
    if not carpeta:
        carpeta = "dataset_captcha"
    
    contador = ContadorCaptcha(carpeta)
    
    if not contador.cargar_dataset():
        return
    
    # Solicitar cuántas respuestas mostrar
    top_n = input("🔢 ¿Cuántas respuestas mostrar? (Enter para 19): ").strip()
    top_n = int(top_n) if top_n.isdigit() else 19
    
    # Generar gráfico ordenado
    contador.generar_grafico_ordenado(top_n)
    
    print("✅ Análisis completado")


if __name__ == "__main__":
    main()