#!/usr/bin/env python3
"""
RPA Bot CIP - Versión optimizada para Linux
Uso: python rpa_cip_bot_linux.py
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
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

# Configuración de logging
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
        
        # Crear carpeta de screenshots si no existe
        if not os.path.exists("screenshots"):
            os.makedirs("screenshots")
    
    def iniciar_navegador(self):
        """Configura e inicia el navegador Chrome con opciones para Linux"""
        try:
            options = webdriver.ChromeOptions()
            
            # Opciones específicas para Linux
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-setuid-sandbox')
            options.add_argument('--remote-debugging-port=9222')
            
            if self.headless:
                options.add_argument('--headless=new')
            else:
                options.add_argument('--start-maximized')
            
            # Configuración adicional
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            # User agent
            options.add_argument('user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # Instalar y configurar ChromeDriver automáticamente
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
            
            # Espera más larga para asegurar carga completa
            logging.info("Esperando carga de la página...")
            time.sleep(5)
            
            # Intentar encontrar el título o cualquier elemento principal
            try:
                # Buscar el título
                titulo = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Búsqueda de Colegiados')]"))
                )
                logging.info("✓ Página cargada correctamente - Título encontrado")
            except:
                # Si no encuentra el título, verificar que al menos cargó algo
                logging.warning("No se encontró el título exacto, verificando carga de página...")
                page_source = self.driver.page_source
                if len(page_source) > 1000:
                    logging.info("✓ Página cargada (contenido detectado)")
                else:
                    raise Exception("La página no cargó correctamente")
            
            self.capturar_screenshot("01_pagina_inicial")
            return True
            
        except Exception as e:
            logging.error(f"Error al navegar a la página: {str(e)}")
            self.capturar_screenshot("error_navegacion")
            return False
    
    def seleccionar_buscar_por_apellidos(self):
        """Paso 2: Selecciona 'Apellidos y Nombres' en el dropdown 'Buscar Por'"""
        try:
            logging.info("PASO 2: Seleccionando 'Apellidos y Nombres' en Buscar Por")
            
            # Esperar a que el select esté presente y visible
            buscar_por_select = self.wait.until(
                EC.presence_of_element_located((By.ID, "cmbBuscarPor"))
            )
            
            # Scroll al elemento
            self.driver.execute_script("arguments[0].scrollIntoView(true);", buscar_por_select)
            time.sleep(1)
            
            select = Select(buscar_por_select)
            
            # Intentar diferentes métodos de selección
            try:
                select.select_by_value("2")
            except:
                try:
                    select.select_by_visible_text("Apellidos y Nombres")
                except:
                    select.select_by_index(2)
            
            time.sleep(2)
            
            logging.info("✓ 'Apellidos y Nombres' seleccionado correctamente")
            self.capturar_screenshot("02_apellidos_nombres_seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"Error al seleccionar 'Apellidos y Nombres': {str(e)}")
            self.capturar_screenshot("error_seleccion_apellidos")
            return False
    
    def seleccionar_tipo_colegiado_ordinario(self):
        """Paso 3: Selecciona 'Ordinario' en el dropdown 'Tipo Colegiado'"""
        try:
            logging.info("PASO 3: Seleccionando 'Ordinario' en Tipo Colegiado")
            
            tipo_colegiado_select = self.wait.until(
                EC.presence_of_element_located((By.ID, "cmbTipoColegiado"))
            )
            
            # Scroll al elemento
            self.driver.execute_script("arguments[0].scrollIntoView(true);", tipo_colegiado_select)
            time.sleep(1)
            
            select = Select(tipo_colegiado_select)
            
            try:
                select.select_by_value("1")
            except:
                try:
                    select.select_by_visible_text("Ordinario")
                except:
                    select.select_by_index(1)
            
            time.sleep(1)
            
            logging.info("✓ 'Ordinario' seleccionado correctamente")
            self.capturar_screenshot("03_tipo_ordinario_seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"Error al seleccionar tipo colegiado: {str(e)}")
            self.capturar_screenshot("error_tipo_colegiado")
            return False
    
    def ingresar_datos_personales(self, primer_apellido, segundo_apellido="", nombre=""):
        """Paso 4: Ingresa los datos personales"""
        try:
            logging.info("PASO 4: Ingresando datos personales")
            
            # Primer Apellido
            logging.info(f"  4.1 Ingresando primer apellido: {primer_apellido}")
            primer_apellido_input = self.wait.until(
                EC.presence_of_element_located((By.ID, "txtPrimerApellido"))
            )
            primer_apellido_input.clear()
            primer_apellido_input.send_keys(primer_apellido.upper())
            time.sleep(0.5)
            
            # Segundo Apellido
            if segundo_apellido:
                logging.info(f"  4.2 Ingresando segundo apellido: {segundo_apellido}")
                segundo_apellido_input = self.driver.find_element(By.ID, "txtSegundoApellido")
                segundo_apellido_input.clear()
                segundo_apellido_input.send_keys(segundo_apellido.upper())
                time.sleep(0.5)
            
            # Nombre
            logging.info(f"  4.3 Ingresando nombre: {nombre}")
            nombre_input = self.wait.until(
                EC.presence_of_element_located((By.ID, "txtNombre"))
            )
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
    
    def resolver_captcha(self, max_intentos=3):
        """Paso 5: Resuelve el CAPTCHA automáticamente usando OCR"""
        for intento in range(1, max_intentos + 1):
            try:
                logging.info(f"PASO 5: Resolviendo CAPTCHA (Intento {intento}/{max_intentos})")
                
                captcha_img = self.wait.until(
                    EC.presence_of_element_located((By.ID, "imgCaptcha"))
                )
                
                captcha_screenshot = captcha_img.screenshot_as_png
                captcha_image = Image.open(io.BytesIO(captcha_screenshot))
                
                captcha_image.save(f"captcha_intento_{intento}.png")
                
                # Preprocesar imagen
                captcha_image = captcha_image.convert('L')
                
                # OCR
                texto_captcha = pytesseract.image_to_string(
                    captcha_image,
                    config='--psm 7 -c tessedit_char_whitelist=0123456789+-='
                ).strip()
                
                logging.info(f"  Texto extraído del CAPTCHA: '{texto_captcha}'")
                
                resultado = self.calcular_resultado_captcha(texto_captcha)
                
                if resultado is not None:
                    logging.info(f"  Resultado calculado: {resultado}")
                    
                    captcha_input = self.driver.find_element(By.ID, "txtCaptcha")
                    captcha_input.clear()
                    captcha_input.send_keys(str(resultado))
                    time.sleep(0.5)
                    
                    logging.info("✓ CAPTCHA resuelto correctamente")
                    self.capturar_screenshot("05_captcha_resuelto")
                    return True
                else:
                    logging.warning(f"  No se pudo calcular el resultado del CAPTCHA")
                    if intento < max_intentos:
                        self.actualizar_captcha()
                        time.sleep(2)
                
            except Exception as e:
                logging.error(f"Error al resolver CAPTCHA (intento {intento}): {str(e)}")
                if intento < max_intentos:
                    self.actualizar_captcha()
                    time.sleep(2)
        
        logging.error("No se pudo resolver el CAPTCHA después de todos los intentos")
        self.capturar_screenshot("error_captcha")
        return False
    
    def calcular_resultado_captcha(self, texto):
        """Calcula el resultado de la operación matemática del CAPTCHA"""
        try:
            texto = texto.replace(" ", "").replace("=", "")
            
            patron_suma = r'(\d+)\+(\d+)'
            patron_resta = r'(\d+)-(\d+)'
            
            match_suma = re.search(patron_suma, texto)
            match_resta = re.search(patron_resta, texto)
            
            if match_suma:
                num1 = int(match_suma.group(1))
                num2 = int(match_suma.group(2))
                resultado = num1 + num2
                logging.info(f"  Operación detectada: {num1} + {num2} = {resultado}")
                return resultado
                
            elif match_resta:
                num1 = int(match_resta.group(1))
                num2 = int(match_resta.group(2))
                resultado = num1 - num2
                logging.info(f"  Operación detectada: {num1} - {num2} = {resultado}")
                return resultado
            
            return None
            
        except Exception as e:
            logging.error(f"Error al calcular resultado: {str(e)}")
            return None
    
    def actualizar_captcha(self):
        """Actualiza el CAPTCHA"""
        try:
            btn_actualizar = self.driver.find_element(By.ID, "btnActualizarCaptcha")
            btn_actualizar.click()
            logging.info("  CAPTCHA actualizado")
            time.sleep(1)
        except Exception as e:
            logging.warning(f"No se pudo actualizar el CAPTCHA: {str(e)}")
    
    def ejecutar_busqueda(self):
        """Paso 6: Ejecuta la búsqueda"""
        try:
            logging.info("PASO 6: Ejecutando búsqueda")
            
            btn_consultar = self.wait.until(
                EC.element_to_be_clickable((By.ID, "btnConsultar"))
            )
            btn_consultar.click()
            
            time.sleep(4)
            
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
            
            tabla_resultados = self.wait.until(
                EC.presence_of_element_located((By.ID, "tblResultados"))
            )
            
            filas = tabla_resultados.find_elements(By.TAG_NAME, "tr")
            num_resultados = len(filas) - 1
            
            if num_resultados > 0:
                logging.info(f"✓ Se encontraron {num_resultados} resultado(s)")
                self.capturar_screenshot("07_resultados_encontrados")
                return num_resultados
            else:
                logging.info("No se encontraron resultados")
                self.capturar_screenshot("07_sin_resultados")
                return 0
                
        except TimeoutException:
            logging.warning("No se encontraron resultados o la tabla no cargó")
            return 0
        except Exception as e:
            logging.error(f"Error al verificar resultados: {str(e)}")
            return 0
    
    def ver_detalles(self, index=0):
        """Paso 8: Abre detalles del resultado"""
        try:
            logging.info(f"PASO 8: Abriendo detalles del resultado {index + 1}")
            
            botones_detalles = self.driver.find_elements(
                By.XPATH, 
                "//button[contains(text(), 'Ver Detalles') or contains(@onclick, 'verDetalle')]"
            )
            
            if index < len(botones_detalles):
                botones_detalles[index].click()
                time.sleep(3)
                
                modal_detalles = self.wait.until(
                    EC.presence_of_element_located((By.CLASS_NAME, "modal-content"))
                )
                
                logging.info("✓ Detalles abiertos correctamente")
                self.capturar_screenshot("08_detalles_abiertos")
                
                return self.extraer_detalles()
            else:
                logging.error(f"No existe el resultado con índice {index}")
                return None
                
        except Exception as e:
            logging.error(f"Error al abrir detalles: {str(e)}")
            self.capturar_screenshot("error_detalles")
            return None
    
    def extraer_detalles(self):
        """Paso 9: Extrae información detallada"""
        try:
            logging.info("PASO 9: Extrayendo información detallada")
            
            detalles = {}
            
            campos = {
                "numero_cip": "lblNumeroCIP",
                "apellidos_nombres": "lblApellidosNombres",
                "tipo_documento": "lblTipoDocumento",
                "numero_documento": "lblNumeroDocumento",
                "fecha_colegiatura": "lblFechaColegiatura",
                "especialidad": "lblEspecialidad",
                "estado": "lblEstado",
                "capitulo": "lblCapitulo",
                "consejo": "lblConsejo"
            }
            
            for clave, id_elemento in campos.items():
                try:
                    elemento = self.driver.find_element(By.ID, id_elemento)
                    detalles[clave] = elemento.text.strip()
                except NoSuchElementException:
                    detalles[clave] = "No disponible"
            
            logging.info("✓ Detalles extraídos correctamente")
            logging.info(f"  Datos: {detalles}")
            
            self.capturar_screenshot("09_detalles_extraidos")
            return detalles
            
        except Exception as e:
            logging.error(f"Error al extraer detalles: {str(e)}")
            return None
    
    def cerrar_detalles(self):
        """Paso 10: Cierra ventana de detalles"""
        try:
            logging.info("PASO 10: Cerrando ventana de detalles")
            
            btn_cerrar = self.driver.find_element(
                By.XPATH,
                "//button[contains(text(), 'Cerrar') or contains(@class, 'close')]"
            )
            btn_cerrar.click()
            time.sleep(1)
            
            logging.info("✓ Ventana de detalles cerrada")
            self.capturar_screenshot("10_detalles_cerrados")
            return True
            
        except Exception as e:
            logging.error(f"Error al cerrar detalles: {str(e)}")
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
                logging.error("No se pudo resolver el CAPTCHA. Proceso detenido.")
                return None
            
            if not self.ejecutar_busqueda():
                return None
            
            num_resultados = self.verificar_resultados()
            
            if num_resultados == 0:
                logging.warning("No se encontraron resultados para la búsqueda")
                return {"resultados": 0, "datos": None}
            
            detalles = self.ver_detalles(index=0)
            
            self.cerrar_detalles()
            
            logging.info("="*80)
            logging.info("PROCESO COMPLETADO EXITOSAMENTE")
            logging.info("="*80)
            
            return {
                "resultados": num_resultados,
                "datos": detalles,
                "estado": "exitoso"
            }
            
        except Exception as e:
            logging.error(f"Error en el proceso completo: {str(e)}")
            self.capturar_screenshot("error_proceso_completo")
            return None
            
        finally:
            time.sleep(5)
            self.cerrar_navegador()


def main():
    """Función principal"""
    print("\n" + "="*60)
    print("🤖 RPA BOT - BÚSQUEDA DE COLEGIADOS CIP")
    print("="*60 + "\n")
    
    # Solicitar datos por consola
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
        print("✅ RESULTADO DE LA BÚSQUEDA:")
        print("="*60)
        print(f"Número de resultados: {resultado.get('resultados', 0)}")
        
        if resultado.get('datos'):
            print("\nDetalles del colegiado:")
            for campo, valor in resultado['datos'].items():
                print(f"  • {campo}: {valor}")
        
        print("="*60)
    else:
        print("\n❌ No se pudo completar la búsqueda")


if __name__ == "__main__":
    main()