#!/usr/bin/env python3
"""
RPA Bot CIP - VERSIÓN CORREGIDA
Usa los selectores reales de la página
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import time
import re
from PIL import Image
import pytesseract
import io
import logging
from datetime import datetime
import os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'rpa_cip_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)

class RPABuscadorCIP:
    """Clase principal para automatizar la búsqueda de colegiados en el sistema CIP"""
    
    def __init__(self, headless=False):
        self.url = "https://cipvirtual.cip.org.pe/sicecolegiacionweb/externo/consultaCol/#"
        self.driver = None
        self.wait = None
        self.headless = headless
        logging.info("Inicializando RPA Bot para búsqueda CIP")
        
        if not os.path.exists("screenshots"):
            os.makedirs("screenshots")
    
    def iniciar_navegador(self):
        """Configura e inicia el navegador Chrome"""
        try:
            options = webdriver.ChromeOptions()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            
            if self.headless:
                options.add_argument('--headless=new')
            else:
                options.add_argument('--start-maximized')
            
            options.add_argument('user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, 20)
            
            logging.info("Navegador iniciado correctamente")
            return True
            
        except Exception as e:
            logging.error(f"Error al iniciar navegador: {str(e)}")
            return False
    
    def navegar_a_pagina(self):
        """Navega a la página del sistema CIP"""
        try:
            logging.info(f"Navegando a: {self.url}")
            self.driver.get(self.url)
            time.sleep(5)
            
            # Verificar que cargó
            titulo = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Búsqueda de Colegiados')]"))
            )
            
            logging.info("✓ Página cargada correctamente")
            self.capturar_screenshot("01_pagina_inicial")
            return True
            
        except Exception as e:
            logging.error(f"Error al navegar a la página: {str(e)}")
            self.capturar_screenshot("error_navegacion")
            return False
    
    def seleccionar_buscar_por_apellidos(self):
        """Paso 2: Selecciona 'Apellidos y Nombres' - ID CORRECTO: nIdeTipoBusqueda"""
        try:
            logging.info("PASO 2: Seleccionando 'Apellidos y Nombres' en Buscar Por")
            
            # ID CORRECTO según la inspección: nIdeTipoBusqueda
            buscar_por_select = self.wait.until(
                EC.presence_of_element_located((By.ID, "nIdeTipoBusqueda"))
            )
            
            # Scroll al elemento
            self.driver.execute_script("arguments[0].scrollIntoView(true);", buscar_por_select)
            time.sleep(1)
            
            # Usar JavaScript para seleccionar (más confiable con AngularJS)
            self.driver.execute_script("""
                var select = arguments[0];
                select.value = '1';  // value='1' es 'Apellidos y Nombres'
                var event = new Event('change', { bubbles: true });
                select.dispatchEvent(event);
                
                // Trigger Angular
                var scope = angular.element(select).scope();
                if(scope) {
                    scope.$apply();
                }
            """, buscar_por_select)
            
            time.sleep(2)
            
            logging.info("✓ 'Apellidos y Nombres' seleccionado correctamente")
            self.capturar_screenshot("02_apellidos_nombres_seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"Error al seleccionar 'Apellidos y Nombres': {str(e)}")
            self.capturar_screenshot("error_seleccion_apellidos")
            return False
    
    def seleccionar_tipo_colegiado_ordinario(self):
        """Paso 3: Selecciona 'ORDINARIO' en Tipo Colegiado"""
        try:
            logging.info("PASO 3: Seleccionando 'ORDINARIO O VITALICIO' en Tipo Colegiado")
            
            # Usar ng-model para encontrar el select correcto
            tipo_colegiado_select = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "select[ng-model='filter.nIdeTipoColegiado']"))
            )
            
            self.driver.execute_script("arguments[0].scrollIntoView(true);", tipo_colegiado_select)
            time.sleep(1)
            
            logging.info("  Select de Tipo Colegiado encontrado")
            
            # value='0' es 'ORDINARIO O VITALICIO'
            self.driver.execute_script("""
                var select = arguments[0];
                select.value = '0';
                var event = new Event('change', { bubbles: true });
                select.dispatchEvent(event);
                
                // Trigger Angular
                var scope = angular.element(select).scope();
                if(scope) {
                    scope.$apply();
                }
            """, tipo_colegiado_select)
            
            time.sleep(1)
            
            # Verificar que se seleccionó correctamente
            valor_seleccionado = tipo_colegiado_select.get_attribute('value')
            logging.info(f"  Valor seleccionado: {valor_seleccionado}")
            
            logging.info("✓ 'ORDINARIO O VITALICIO' seleccionado correctamente")
            self.capturar_screenshot("03_tipo_ordinario_seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"Error al seleccionar tipo colegiado: {str(e)}")
            self.capturar_screenshot("error_tipo_colegiado")
            return False
    
    def ingresar_datos_personales(self, primer_apellido, segundo_apellido="", nombre=""):
        """Paso 4: Ingresa los datos personales - Los campos aparecen después de seleccionar"""
        try:
            logging.info("PASO 4: Ingresando datos personales")
            
            # Esperar a que aparezcan los campos (están ocultos hasta seleccionar "Apellidos y Nombres")
            time.sleep(2)
            
            # Buscar los inputs por ng-model (atributo de AngularJS)
            logging.info(f"  4.1 Ingresando primer apellido: {primer_apellido}")
            primer_apellido_input = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[ng-model='filter.vPrimerApellido']"))
            )
            primer_apellido_input.clear()
            primer_apellido_input.send_keys(primer_apellido.upper())
            time.sleep(0.5)
            
            if segundo_apellido:
                logging.info(f"  4.2 Ingresando segundo apellido: {segundo_apellido}")
                segundo_apellido_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vSegundoApellido']")
                segundo_apellido_input.clear()
                segundo_apellido_input.send_keys(segundo_apellido.upper())
                time.sleep(0.5)
            
            logging.info(f"  4.3 Ingresando nombre: {nombre}")
            nombre_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vNombres']")
            nombre_input.clear()
            nombre_input.send_keys(nombre.upper())
            time.sleep(0.5)
            
            logging.info("✓ Datos personales ingresados correctamente")
            self.capturar_screenshot("04_datos_personales_ingresados")
            return True
            
        except Exception as e:
            logging.error(f"Error al ingresar datos personales: {str(e)}")
            self.capturar_screenshot("error_datos_personales")
            return False
    
    def resolver_captcha(self, max_intentos=5):
        """Paso 5: Resuelve el CAPTCHA automáticamente usando OCR mejorado"""
        for intento in range(1, max_intentos + 1):
            try:
                logging.info(f"PASO 5: Resolviendo CAPTCHA (Intento {intento}/{max_intentos})")
                
                # ID correcto: imgCaptcha
                captcha_img = self.wait.until(
                    EC.presence_of_element_located((By.ID, "imgCaptcha"))
                )
                
                captcha_screenshot = captcha_img.screenshot_as_png
                captcha_image = Image.open(io.BytesIO(captcha_screenshot))
                
                # Guardar imagen original
                captcha_image.save(f"captcha_original_{intento}.png")
                
                # PREPROCESAMIENTO MEJORADO
                # 1. Aumentar tamaño (mejora OCR)
                width, height = captcha_image.size
                captcha_image = captcha_image.resize((width * 3, height * 3), Image.LANCZOS)
                
                # 2. Convertir a escala de grises
                captcha_image = captcha_image.convert('L')
                
                # 3. Aplicar umbral para binarizar (blanco/negro puro)
                from PIL import ImageEnhance
                enhancer = ImageEnhance.Contrast(captcha_image)
                captcha_image = enhancer.enhance(2.0)
                
                # Guardar imagen procesada
                captcha_image.save(f"captcha_procesada_{intento}.png")
                
                # OCR con múltiples configuraciones
                configuraciones = [
                    '--psm 7 -c tessedit_char_whitelist=0123456789+-=',
                    '--psm 8 -c tessedit_char_whitelist=0123456789+-=',
                    '--psm 13 -c tessedit_char_whitelist=0123456789+-=',
                ]
                
                texto_captcha = None
                for config in configuraciones:
                    try:
                        texto = pytesseract.image_to_string(captcha_image, config=config).strip()
                        if texto and any(c in texto for c in '+-'):
                            texto_captcha = texto
                            break
                    except:
                        continue
                
                if not texto_captcha:
                    texto_captcha = pytesseract.image_to_string(
                        captcha_image,
                        config='--psm 7 -c tessedit_char_whitelist=0123456789+-='
                    ).strip()
                
                logging.info(f"  Texto extraído del CAPTCHA: '{texto_captcha}'")
                
                resultado = self.calcular_resultado_captcha(texto_captcha)
                
                if resultado is not None:
                    logging.info(f"  Resultado calculado: {resultado}")
                    
                    # Input del CAPTCHA: ng-model='filter.captcha'
                    captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.captcha']")
                    captcha_input.clear()
                    captcha_input.send_keys(str(resultado))
                    time.sleep(0.5)
                    
                    logging.info("✓ CAPTCHA resuelto correctamente")
                    self.capturar_screenshot("05_captcha_resuelto")
                    return True
                else:
                    logging.warning(f"  No se pudo calcular el resultado del CAPTCHA")
                    if intento < max_intentos:
                        logging.info("  Actualizando CAPTCHA para nuevo intento...")
                        self.actualizar_captcha()
                        time.sleep(2)
                
            except Exception as e:
                logging.error(f"Error al resolver CAPTCHA (intento {intento}): {str(e)}")
                if intento < max_intentos:
                    self.actualizar_captcha()
                    time.sleep(2)
        
        logging.error("❌ No se pudo resolver el CAPTCHA automáticamente después de todos los intentos")
        logging.info("💡 SOLUCIÓN MANUAL: Por favor, resuelve el CAPTCHA manualmente en la ventana del navegador")
        logging.info("⏳ Tienes 45 segundos para resolverlo...")
        self.capturar_screenshot("error_captcha")
        
        # Dar tiempo para resolución manual
        time.sleep(45)
        
        # Verificar si se resolvió manualmente
        try:
            captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.captcha']")
            valor = captcha_input.get_attribute('value')
            if valor and valor.strip():
                logging.info(f"✓ CAPTCHA resuelto manualmente con valor: {valor}")
                return True
        except:
            pass
        
        return False
    
    def calcular_resultado_captcha(self, texto):
        """Calcula el resultado de la operación matemática del CAPTCHA con mejor detección"""
        try:
            # Limpiar el texto
            texto = texto.replace(" ", "").replace("=", "").replace("?", "").replace("|", "1").replace("l", "1").replace("O", "0").replace("o", "0")
            
            logging.info(f"  Texto limpio: '{texto}'")
            
            # Patrones más flexibles
            patron_suma = r'(\d+)\+(\d+)'
            patron_resta = r'(\d+)-(\d+)'
            patron_multiplicacion = r'(\d+)\*(\d+)'
            patron_multiplicacion_x = r'(\d+)x(\d+)'
            
            # Intentar diferentes patrones
            match_suma = re.search(patron_suma, texto)
            match_resta = re.search(patron_resta, texto)
            match_mult = re.search(patron_multiplicacion, texto)
            match_mult_x = re.search(patron_multiplicacion_x, texto, re.IGNORECASE)
            
            if match_suma:
                num1 = int(match_suma.group(1))
                num2 = int(match_suma.group(2))
                resultado = num1 + num2
                logging.info(f"  ✓ Operación detectada: {num1} + {num2} = {resultado}")
                return resultado
                
            elif match_resta:
                num1 = int(match_resta.group(1))
                num2 = int(match_resta.group(2))
                resultado = num1 - num2
                logging.info(f"  ✓ Operación detectada: {num1} - {num2} = {resultado}")
                return resultado
            
            elif match_mult:
                num1 = int(match_mult.group(1))
                num2 = int(match_mult.group(2))
                resultado = num1 * num2
                logging.info(f"  ✓ Operación detectada: {num1} * {num2} = {resultado}")
                return resultado
            
            elif match_mult_x:
                num1 = int(match_mult_x.group(1))
                num2 = int(match_mult_x.group(2))
                resultado = num1 * num2
                logging.info(f"  ✓ Operación detectada: {num1} x {num2} = {resultado}")
                return resultado
            
            # Intentar detectar solo números y operador
            numeros = re.findall(r'\d+', texto)
            if len(numeros) >= 2:
                num1 = int(numeros[0])
                num2 = int(numeros[1])
                
                # Detectar el operador
                if '+' in texto:
                    resultado = num1 + num2
                    logging.info(f"  ✓ Operación inferida: {num1} + {num2} = {resultado}")
                    return resultado
                elif '-' in texto:
                    resultado = num1 - num2
                    logging.info(f"  ✓ Operación inferida: {num1} - {num2} = {resultado}")
                    return resultado
                elif '*' in texto or 'x' in texto.lower():
                    resultado = num1 * num2
                    logging.info(f"  ✓ Operación inferida: {num1} * {num2} = {resultado}")
                    return resultado
            
            logging.warning(f"  ✗ No se pudo detectar operación válida en: '{texto}'")
            return None
            
        except Exception as e:
            logging.error(f"Error al calcular resultado: {str(e)}")
            return None
    
    def actualizar_captcha(self):
        """Actualiza el CAPTCHA haciendo clic en el botón de refresh"""
        try:
            # El botón está al lado de la imagen
            btn_actualizar = self.driver.find_element(By.XPATH, "//label[@for='imgCaptcha']")
            btn_actualizar.click()
            logging.info("  CAPTCHA actualizado")
            time.sleep(1)
        except Exception as e:
            logging.warning(f"No se pudo actualizar el CAPTCHA: {str(e)}")
    
    def ejecutar_busqueda(self):
        """Paso 6: Ejecuta la búsqueda - ID correcto: btnBuscar"""
        try:
            logging.info("PASO 6: Ejecutando búsqueda")
            
            # ID correcto: btnBuscar
            btn_consultar = self.wait.until(
                EC.element_to_be_clickable((By.ID, "btnBuscar"))
            )
            
            self.driver.execute_script("arguments[0].click();", btn_consultar)
            time.sleep(5)
            
            logging.info("✓ Búsqueda ejecutada correctamente")
            self.capturar_screenshot("06_busqueda_ejecutada")
            return True
            
        except Exception as e:
            logging.error(f"Error al ejecutar búsqueda: {str(e)}")
            self.capturar_screenshot("error_busqueda")
            return False
    
    def verificar_resultados(self):
        """Paso 7: Verifica resultados"""
        try:
            logging.info("PASO 7: Verificando resultados")
            
            # Esperar a que aparezca la tabla o el mensaje de "no se encontraron registros"
            time.sleep(3)
            
            # Buscar la tabla de resultados en el HTML
            try:
                # Verificar si hay mensaje de "no se encontraron registros"
                no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
                
                if no_resultados:
                    logging.info("No se encontraron resultados")
                    self.capturar_screenshot("07_sin_resultados")
                    return 0
                
                # Buscar tabla de resultados con ui-grid
                tabla = self.driver.find_elements(By.CSS_SELECTOR, ".ui-grid-canvas, [ui-grid-row]")
                
                if tabla:
                    num_resultados = len(tabla)
                    logging.info(f"✓ Se encontraron {num_resultados} resultado(s)")
                    self.capturar_screenshot("07_resultados_encontrados")
                    return num_resultados
                else:
                    logging.info("No se encontró tabla de resultados")
                    return 0
                    
            except Exception as e:
                logging.warning(f"No se pudo verificar resultados: {e}")
                return 0
                
        except Exception as e:
            logging.error(f"Error al verificar resultados: {str(e)}")
            return 0
    
    def ver_detalles(self, index=0):
        """Paso 8: Abre detalles del resultado"""
        try:
            logging.info(f"PASO 8: Buscando botón 'Ver Detalles'")
            
            time.sleep(2)
            
            # Buscar botones con diferentes estrategias
            botones = self.driver.find_elements(By.XPATH, 
                "//button[contains(text(), 'Detalle')] | //button[contains(text(), 'Ver')] | //a[contains(text(), 'Detalle')]"
            )
            
            if botones and index < len(botones):
                logging.info(f"✓ Botón encontrado, haciendo clic...")
                self.driver.execute_script("arguments[0].click();", botones[index])
                time.sleep(3)
                
                self.capturar_screenshot("08_detalles_abiertos")
                return True
            else:
                logging.warning("No se encontraron botones de detalles")
                return False
                
        except Exception as e:
            logging.error(f"Error al abrir detalles: {str(e)}")
            self.capturar_screenshot("error_detalles")
            return False
    
    def capturar_screenshot(self, nombre):
        """Captura screenshot"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshots/{nombre}_{timestamp}.png"
            self.driver.save_screenshot(filename)
            logging.info(f"Screenshot guardado: {filename}")
        except Exception as e:
            logging.warning(f"No se pudo guardar screenshot: {str(e)}")
    
    def cerrar_navegador(self):
        """Cierra el navegador"""
        try:
            if self.driver:
                self.driver.quit()
                logging.info("Navegador cerrado correctamente")
        except Exception as e:
            logging.error(f"Error al cerrar navegador: {str(e)}")
    
    def ejecutar_proceso_completo(self, primer_apellido, segundo_apellido="", nombre=""):
        """Ejecuta el proceso completo de búsqueda"""
        try:
            logging.info("="*80)
            logging.info("INICIANDO PROCESO COMPLETO DE BÚSQUEDA RPA")
            logging.info("="*80)
            
            if not self.iniciar_navegador():
                return None
            
            if not self.navegar_a_pagina():
                return None
            
            if not self.seleccionar_buscar_por_apellidos():
                return None
            
            if not self.seleccionar_tipo_colegiado_ordinario():
                return None
            
            if not self.ingresar_datos_personales(primer_apellido, segundo_apellido, nombre):
                return None
            
            if not self.resolver_captcha():
                logging.error("❌ No se pudo resolver el CAPTCHA automáticamente.")
                logging.info("💡 El CAPTCHA debe estar resuelto manualmente para continuar.")
                # Ya se dio tiempo en resolver_captcha()
            
            if not self.ejecutar_busqueda():
                return None
            
            num_resultados = self.verificar_resultados()
            
            if num_resultados == 0:
                logging.warning("No se encontraron resultados para la búsqueda")
                return {"resultados": 0, "datos": None}
            
            self.ver_detalles(index=0)
            
            logging.info("="*80)
            logging.info("PROCESO COMPLETADO")
            logging.info("="*80)
            
            return {
                "resultados": num_resultados,
                "estado": "exitoso"
            }
            
        except Exception as e:
            logging.error(f"Error en el proceso completo: {str(e)}")
            self.capturar_screenshot("error_proceso_completo")
            return None
            
        finally:
            logging.info("\n⏸️  Navegador permanecerá abierto 60 segundos para revisión...")
            time.sleep(60)
            self.cerrar_navegador()


def main():
    """Función principal"""
    print("\n" + "="*60)
    print("🤖 RPA BOT CIP - VERSIÓN CORREGIDA")
    print("="*60 + "\n")
    
    print("Ingrese los datos para la búsqueda:\n")
    primer_apellido = input("Primer Apellido: ").strip()
    segundo_apellido = input("Segundo Apellido (opcional): ").strip()
    nombre = input("Nombre: ").strip()
    
    if not primer_apellido or not nombre:
        print("\n❌ Error: Primer Apellido y Nombre son obligatorios")
        return
    
    print(f"\n🔍 Buscando: {primer_apellido} {segundo_apellido} {nombre}")
    print("Iniciando navegador...\n")
    
    bot = RPABuscadorCIP(headless=False)
    
    resultado = bot.ejecutar_proceso_completo(
        primer_apellido=primer_apellido,
        segundo_apellido=segundo_apellido,
        nombre=nombre
    )
    
    if resultado:
        print("\n" + "="*60)
        print("✅ RESULTADO:")
        print("="*60)
        print(f"Resultados encontrados: {resultado.get('resultados', 0)}")
        print("="*60)
    else:
        print("\n❌ No se pudo completar la búsqueda")


if __name__ == "__main__":
    main()