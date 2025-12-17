#!/usr/bin/env python3
"""
Generador de Dataset de CAPTCHAs CIP
Captura todas las combinaciones posibles de CAPTCHAs y las guarda con el nombre de la solución
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from PIL import Image
import io
import time
import os

class GeneradorDatasetCaptcha:
    """Genera un dataset completo de CAPTCHAs"""
    
    def __init__(self):
        self.url = "https://cipvirtual.cip.org.pe/sicecolegiacionweb/externo/consultaCol/#"
        self.driver = None
        self.wait = None
        self.carpeta_dataset = "dataset_captcha"
        
        # Crear carpeta para el dataset
        if not os.path.exists(self.carpeta_dataset):
            os.makedirs(self.carpeta_dataset)
        
        print("🤖 Generador de Dataset de CAPTCHAs CIP")
        print("="*60)
    
    def iniciar_navegador(self):
        """Inicia el navegador"""
        try:
            print("\n🌐 Iniciando navegador...")
            options = webdriver.ChromeOptions()
            
            # Opciones esenciales para Linux
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            
            # Resolver problema de DevToolsActivePort
            options.add_argument('--remote-debugging-port=9222')
            options.add_argument('--disable-dev-tools')
            
            # Directorio de usuario único
            options.add_argument(f'--user-data-dir=/tmp/chrome_captcha_{int(time.time())}')
            
            # Configuración de ventana
            options.add_argument('--start-maximized')
            options.add_argument('--window-size=1920,1080')
            
            # Desactivar características innecesarias
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-notifications')
            options.add_argument('--disable-popup-blocking')
            options.add_argument('--disable-blink-features=AutomationControlled')
            
            # Configuración de logging
            options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
            options.add_experimental_option('useAutomationExtension', False)
            
            # Preferencias adicionales
            prefs = {
                'profile.default_content_setting_values.notifications': 2,
                'profile.default_content_settings.popups': 0
            }
            options.add_experimental_option('prefs', prefs)
            
            print("   Instalando/verificando ChromeDriver...")
            service = Service(ChromeDriverManager().install())
            
            print("   Iniciando Chrome...")
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, 20)
            
            print("✅ Navegador iniciado correctamente")
            return True
            
        except Exception as e:
            print(f"❌ Error al iniciar navegador: {e}")
            print("\n💡 Soluciones posibles:")
            print("   1. Asegúrate de que Chrome/Chromium esté instalado:")
            print("      sudo apt install google-chrome-stable")
            print("   2. Si usas Chromium: sudo apt install chromium-browser")
            print("   3. Actualiza ChromeDriver: pip install --upgrade webdriver-manager")
            print("   4. Cierra todas las instancias de Chrome")
            return False
    
    def navegar_a_pagina(self):
        """Navega a la página"""
        try:
            print(f"📄 Navegando a: {self.url}")
            self.driver.get(self.url)
            time.sleep(5)
            
            titulo = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Búsqueda de Colegiados')]"))
            )
            
            print("✅ Página cargada correctamente\n")
            return True
            
        except Exception as e:
            print(f"❌ Error al navegar: {e}")
            return False
    
    def capturar_captcha(self, numero_captura):
        """Captura el CAPTCHA actual y pide al usuario que ingrese la solución"""
        try:
            # Encontrar la imagen del CAPTCHA
            captcha_img = self.wait.until(
                EC.presence_of_element_located((By.ID, "imgCaptcha"))
            )
            
            # Capturar screenshot
            captcha_screenshot = captcha_img.screenshot_as_png
            captcha_image = Image.open(io.BytesIO(captcha_screenshot))
            
            # Mostrar la imagen (guardar temporalmente)
            temp_path = "captcha_temp.png"
            captcha_image.save(temp_path)
            
            print(f"\n📸 Captura #{numero_captura}")
            print(f"   Imagen guardada temporalmente en: {temp_path}")
            print("   Abre la imagen para verla o mira la ventana del navegador")
            
            # Pedir al usuario la solución
            while True:
                solucion = input("\n   ¿Cuál es la solución del CAPTCHA? (o 's' para saltar, 'q' para terminar): ").strip()
                
                if solucion.lower() == 'q':
                    return None, True  # Terminar
                
                if solucion.lower() == 's':
                    return None, False  # Saltar este
                
                if solucion.isdigit() or (solucion.startswith('-') and solucion[1:].isdigit()):
                    break
                else:
                    print("   ⚠️  Por favor ingresa solo números (pueden ser negativos)")
            
            # Guardar con el nombre de la solución
            nombre_archivo = f"captcha_{solucion}.png"
            contador = 1
            
            # Si ya existe, agregar contador
            while os.path.exists(os.path.join(self.carpeta_dataset, nombre_archivo)):
                nombre_archivo = f"captcha_{solucion}_{contador}.png"
                contador += 1
            
            ruta_final = os.path.join(self.carpeta_dataset, nombre_archivo)
            captcha_image.save(ruta_final)
            
            print(f"   ✅ Guardado como: {nombre_archivo}")
            
            return solucion, False
            
        except Exception as e:
            print(f"   ❌ Error al capturar: {e}")
            return None, False
    
    def actualizar_captcha(self):
        """Actualiza el CAPTCHA para obtener uno nuevo"""
        try:
            btn_actualizar = self.driver.find_element(By.XPATH, "//label[@for='imgCaptcha']")
            btn_actualizar.click()
            time.sleep(1.5)
            return True
        except Exception as e:
            print(f"   ⚠️  Error al actualizar CAPTCHA: {e}")
            return False
    
    def generar_dataset_manual(self, num_capturas=162):
        """
        Genera un dataset capturando CAPTCHAs manualmente
        
        Total de combinaciones posibles:
        - Dígitos: 1-9 (9 opciones)
        - Operaciones: + y - (2 operaciones)
        - Total: 9 x 9 x 2 = 162 combinaciones únicas
        
        Args:
            num_capturas: Número de CAPTCHAs a capturar
        """
        print("\n" + "="*60)
        print("📊 GENERACIÓN DE DATASET")
        print("="*60)
        print(f"\nObjetivo: Capturar {num_capturas} CAPTCHAs")
        print("\nCombinaciones posibles:")
        print("  • Sumas: 1+1 hasta 9+9 (81 combinaciones)")
        print("  • Restas: 1-1 hasta 9-9 (81 combinaciones)")
        print("  • TOTAL: 162 combinaciones únicas")
        print("\nInstrucciones:")
        print("  1. Observa el CAPTCHA en la ventana del navegador")
        print("  2. Calcula mentalmente el resultado")
        print("  3. Ingresa el número resultado")
        print("  4. Presiona 's' para saltar si no se ve bien")
        print("  5. Presiona 'q' para terminar antes")
        print("\n" + "="*60)
        
        input("\n⏸️  Presiona ENTER para comenzar...")
        
        capturas_exitosas = 0
        capturas_totales = 0
        
        try:
            while capturas_exitosas < num_capturas:
                capturas_totales += 1
                
                solucion, terminar = self.capturar_captcha(capturas_totales)
                
                if terminar:
                    print("\n🛑 Generación detenida por el usuario")
                    break
                
                if solucion:
                    capturas_exitosas += 1
                    print(f"   📊 Progreso: {capturas_exitosas}/{num_capturas} ({(capturas_exitosas/num_capturas)*100:.1f}%)")
                
                # Actualizar para obtener nuevo CAPTCHA
                if not self.actualizar_captcha():
                    print("   Reintentando actualización...")
                    time.sleep(2)
                    self.actualizar_captcha()
                
                time.sleep(0.5)
            
            print("\n" + "="*60)
            print("✅ GENERACIÓN COMPLETADA")
            print("="*60)
            print(f"\n📊 Estadísticas:")
            print(f"   • CAPTCHAs capturados: {capturas_exitosas}")
            print(f"   • Total de intentos: {capturas_totales}")
            print(f"   • Tasa de éxito: {(capturas_exitosas/capturas_totales)*100:.1f}%")
            print(f"   • Carpeta: {self.carpeta_dataset}/")
            
            # Mostrar distribución
            self.mostrar_estadisticas_dataset()
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Generación interrumpida por el usuario")
            print(f"📊 CAPTCHAs capturados hasta ahora: {capturas_exitosas}")
    
    def generar_dataset_automatico(self, capturas_por_combinacion=3):
        """
        Versión automática: Captura múltiples versiones de cada combinación
        Útil para tener variaciones de la misma operación
        """
        print("\n" + "="*60)
        print("🤖 GENERACIÓN AUTOMÁTICA DE DATASET")
        print("="*60)
        
        combinaciones = []
        
        # Generar todas las combinaciones
        for num1 in range(1, 10):
            for num2 in range(1, 10):
                # Sumas
                resultado_suma = num1 + num2
                combinaciones.append((num1, '+', num2, resultado_suma))
                
                # Restas
                resultado_resta = num1 - num2
                combinaciones.append((num1, '-', num2, resultado_resta))
        
        print(f"\nTotal de combinaciones: {len(combinaciones)}")
        print(f"Capturas por combinación: {capturas_por_combinacion}")
        print(f"Total de capturas objetivo: {len(combinaciones) * capturas_por_combinacion}")
        print("\n⚠️  NOTA: Deberás identificar manualmente cada CAPTCHA")
        
        input("\n⏸️  Presiona ENTER para comenzar...")
        
        capturas_exitosas = 0
        
        for idx, (num1, op, num2, resultado) in enumerate(combinaciones, 1):
            print(f"\n{'='*60}")
            print(f"Combinación {idx}/{len(combinaciones)}: {num1} {op} {num2} = {resultado}")
            print(f"{'='*60}")
            
            for intento in range(capturas_por_combinacion):
                solucion, terminar = self.capturar_captcha(capturas_exitosas + 1)
                
                if terminar:
                    print("\n🛑 Generación detenida")
                    return
                
                if solucion:
                    capturas_exitosas += 1
                
                if intento < capturas_por_combinacion - 1:
                    self.actualizar_captcha()
                    time.sleep(0.5)
            
            # Actualizar para la siguiente combinación
            self.actualizar_captcha()
            time.sleep(0.5)
        
        print("\n✅ GENERACIÓN COMPLETADA")
        print(f"📊 Total capturado: {capturas_exitosas}")
        self.mostrar_estadisticas_dataset()
    
    def mostrar_estadisticas_dataset(self):
        """Muestra estadísticas del dataset generado"""
        print("\n" + "="*60)
        print("📊 ESTADÍSTICAS DEL DATASET")
        print("="*60)
        
        archivos = os.listdir(self.carpeta_dataset)
        archivos_png = [f for f in archivos if f.endswith('.png')]
        
        print(f"\nTotal de imágenes: {len(archivos_png)}")
        
        # Contar por resultado
        resultados = {}
        for archivo in archivos_png:
            # Extraer el resultado del nombre
            partes = archivo.replace('captcha_', '').replace('.png', '').split('_')
            resultado = partes[0]
            
            if resultado.lstrip('-').isdigit():
                resultados[resultado] = resultados.get(resultado, 0) + 1
        
        # Mostrar top 10 más frecuentes
        print("\n📈 Top 10 resultados más frecuentes:")
        top_resultados = sorted(resultados.items(), key=lambda x: x[1], reverse=True)[:10]
        
        for i, (resultado, cantidad) in enumerate(top_resultados, 1):
            barra = "█" * (cantidad // 2)
            print(f"   {i:2}. Resultado {resultado:>3}: {cantidad:3} imágenes {barra}")
        
        print(f"\n💾 Dataset guardado en: {os.path.abspath(self.carpeta_dataset)}/")
    
    def cerrar_navegador(self):
        """Cierra el navegador"""
        try:
            if self.driver:
                self.driver.quit()
                print("\n🔒 Navegador cerrado")
        except Exception as e:
            print(f"Error al cerrar: {e}")


def main():
    """Función principal"""
    generador = GeneradorDatasetCaptcha()
    
    if not generador.iniciar_navegador():
        return
    
    if not generador.navegar_a_pagina():
        generador.cerrar_navegador()
        return
    
    print("\n" + "="*60)
    print("🎯 MODO DE GENERACIÓN")
    print("="*60)
    print("\n1. Manual - Capturar CAPTCHAs hasta completar dataset")
    print("2. Automático por combinación - Capturar N versiones de cada operación")
    print("3. Rápido - Capturar 50 CAPTCHAs aleatorios")
    
    modo = input("\nSelecciona el modo (1/2/3): ").strip()
    
    try:
        if modo == '1':
            num = input("\n¿Cuántos CAPTCHAs quieres capturar? (recomendado: 162): ").strip()
            num = int(num) if num.isdigit() else 162
            generador.generar_dataset_manual(num)
        
        elif modo == '2':
            num = input("\n¿Cuántas versiones por combinación? (recomendado: 3): ").strip()
            num = int(num) if num.isdigit() else 3
            generador.generar_dataset_automatico(num)
        
        elif modo == '3':
            generador.generar_dataset_manual(50)
        
        else:
            print("❌ Modo no válido")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Proceso interrumpido")
    
    finally:
        print("\n⏸️  Presiona ENTER para cerrar el navegador...")
        input()
        generador.cerrar_navegador()


if __name__ == "__main__":
    main()