"""
RPA Bot para Búsqueda de Colegiados CIP
Automatiza el proceso de búsqueda en el sistema del Colegio de Ingenieros del Perú
Incluye resolución automática de CAPTCHA mediante OCR
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import re
from PIL import Image
import pytesseract
import io
import logging
from datetime import datetime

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
    """
    Clase principal para automatizar la búsqueda de colegiados en el sistema CIP
    """
    
    def __init__(self, headless=False):
        """
        Inicializa el bot con configuración de Selenium
        
        Args:
            headless (bool): Si True, ejecuta el navegador sin interfaz gráfica
        """
        self.url = "https://cipvirtual.cip.org.pe/sicecolegiacionweb/externo/consultaCol/#"
        self.driver = None
        self.wait = None
        self.headless = headless
        
        logging.info("Inicializando RPA Bot para búsqueda CIP")
        
    def iniciar_navegador(self):
        """Configura e inicia el navegador Chrome"""
        try:
            options = webdriver.ChromeOptions()
            
            if self.headless:
                options.add_argument('--headless')
            
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--start-maximized')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            self.driver = webdriver.Chrome(options=options)
            self.wait = WebDriverWait(self.driver, 15)
            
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
            time.sleep(3)  # Espera inicial para carga completa
            
            # Verificar que la página cargó correctamente
            titulo = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//h1[contains(text(), 'Búsqueda de Colegiados')]"))
            )
            
            logging.info("Página cargada correctamente")
            self.capturar_screenshot("01_pagina_inicial")
            return True
            
        except Exception as e:
            logging.error(f"Error al navegar a la página: {str(e)}")
            self.capturar_screenshot("error_navegacion")
            return False
    
    def seleccionar_buscar_por_apellidos(self):
        """
        Paso 2: Selecciona 'Apellidos y Nombres' en el dropdown 'Buscar Por'
        """
        try:
            logging.info("PASO 2: Seleccionando 'Apellidos y Nombres' en Buscar Por")
            
            # Localizar el dropdown 'Buscar Por'
            buscar_por_select = self.wait.until(
                EC.presence_of_element_located((By.ID, "cmbBuscarPor"))
            )
            
            # Crear objeto Select
            select = Select(buscar_por_select)
            
            # Seleccionar por valor o por texto visible
            # Intentar primero por valor, luego por texto
            try:
                select.select_by_value("2")  # Valor típico para Apellidos y Nombres
            except:
                select.select_by_visible_text("Apellidos y Nombres")
            
            time.sleep(2)  # Esperar a que se actualice la interfaz
            
            logging.info("✓ 'Apellidos y Nombres' seleccionado correctamente")
            self.capturar_screenshot("02_apellidos_nombres_seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"Error al seleccionar 'Apellidos y Nombres': {str(e)}")
            self.capturar_screenshot("error_seleccion_apellidos")
            return False
    
    def seleccionar_tipo_colegiado_ordinario(self):
        """
        Paso 3: Selecciona 'Ordinario' en el dropdown 'Tipo Colegiado'
        """
        try:
            logging.info("PASO 3: Seleccionando 'Ordinario' en Tipo Colegiado")
            
            # Localizar el dropdown 'Tipo Colegiado'
            tipo_colegiado_select = self.wait.until(
                EC.presence_of_element_located((By.ID, "cmbTipoColegiado"))
            )
            
            # Crear objeto Select
            select = Select(tipo_colegiado_select)
            
            # Seleccionar 'Ordinario'
            try:
                select.select_by_value("1")  # Valor típico para Ordinario
            except:
                select.select_by_visible_text("Ordinario")
            
            time.sleep(1)
            
            logging.info("✓ 'Ordinario' seleccionado correctamente")
            self.capturar_screenshot("03_tipo_ordinario_seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"Error al seleccionar tipo colegiado: {str(e)}")
            self.capturar_screenshot("error_tipo_colegiado")
            return False
    
    def ingresar_datos_personales(self, primer_apellido, segundo_apellido="", nombre=""):
        """
        Paso 4: Ingresa los datos personales (apellidos y nombre)
        
        Args:
            primer_apellido (str): Primer apellido (obligatorio)
            segundo_apellido (str): Segundo apellido (opcional)
            nombre (str): Nombre (obligatorio)
        """
        try:
            logging.info("PASO 4: Ingresando datos personales")
            
            # 4.1 Ingresar Primer Apellido
            logging.info(f"  4.1 Ingresando primer apellido: {primer_apellido}")
            primer_apellido_input = self.wait.until(
                EC.presence_of_element_located((By.ID, "txtPrimerApellido"))
            )
            primer_apellido_input.clear()
            primer_apellido_input.send_keys(primer_apellido.upper())
            time.sleep(0.5)
            
            # 4.2 Ingresar Segundo Apellido (si se proporciona)
            if segundo_apellido:
                logging.info(f"  4.2 Ingresando segundo apellido: {segundo_apellido}")
                segundo_apellido_input = self.driver.find_element(By.ID, "txtSegundoApellido")
                segundo_apellido_input.clear()
                segundo_apellido_input.send_keys(segundo_apellido.upper())
                time.sleep(0.5)
            
            # 4.3 Ingresar Nombre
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
        """
        Paso 5: Resuelve el CAPTCHA automáticamente usando OCR
        
        Args:
            max_intentos (int): Número máximo de intentos para resolver el CAPTCHA
            
        Returns:
            bool: True si se resolvió correctamente, False en caso contrario
        """
        for intento in range(1, max_intentos + 1):
            try:
                logging.info(f"PASO 5: Resolviendo CAPTCHA (Intento {intento}/{max_intentos})")
                
                # Localizar la imagen del CAPTCHA
                captcha_img = self.wait.until(
                    EC.presence_of_element_located((By.ID, "imgCaptcha"))
                )
                
                # Capturar screenshot del CAPTCHA
                captcha_screenshot = captcha_img.screenshot_as_png
                captcha_image = Image.open(io.BytesIO(captcha_screenshot))
                
                # Guardar imagen del CAPTCHA para debugging
                captcha_image.save(f"captcha_intento_{intento}.png")
                
                # Preprocesar imagen para mejor OCR
                captcha_image = captcha_image.convert('L')  # Convertir a escala de grises
                
                # Extraer texto del CAPTCHA usando Tesseract
                texto_captcha = pytesseract.image_to_string(
                    captcha_image,
                    config='--psm 7 -c tessedit_char_whitelist=0123456789+-='
                ).strip()
                
                logging.info(f"  Texto extraído del CAPTCHA: '{texto_captcha}'")
                
                # Analizar y resolver la operación matemática
                resultado = self.calcular_resultado_captcha(texto_captcha)
                
                if resultado is not None:
                    logging.info(f"  Resultado calculado: {resultado}")
                    
                    # Ingresar el resultado en el campo
                    captcha_input = self.driver.find_element(By.ID, "txtCaptcha")
                    captcha_input.clear()
                    captcha_input.send_keys(str(resultado))
                    time.sleep(0.5)
                    
                    logging.info("✓ CAPTCHA resuelto correctamente")
                    self.capturar_screenshot("05_captcha_resuelto")
                    return True
                else:
                    logging.warning(f"  No se pudo calcular el resultado del CAPTCHA")
                    
                    # Actualizar CAPTCHA para nuevo intento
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
        """
        Calcula el resultado de la operación matemática del CAPTCHA
        
        Args:
            texto (str): Texto extraído del CAPTCHA
            
        Returns:
            int: Resultado de la operación o None si no se pudo calcular
        """
        try:
            # Limpiar el texto
            texto = texto.replace(" ", "").replace("=", "")
            
            # Buscar patrones de suma o resta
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
        """Hace clic en el botón de actualización del CAPTCHA"""
        try:
            btn_actualizar = self.driver.find_element(By.ID, "btnActualizarCaptcha")
            btn_actualizar.click()
            logging.info("  CAPTCHA actualizado")
            time.sleep(1)
        except Exception as e:
            logging.warning(f"No se pudo actualizar el CAPTCHA: {str(e)}")
    
    def ejecutar_busqueda(self):
        """
        Paso 6: Hace clic en el botón 'Consultar' para ejecutar la búsqueda
        """
        try:
            logging.info("PASO 6: Ejecutando búsqueda")
            
            # Localizar y hacer clic en el botón Consultar
            btn_consultar = self.wait.until(
                EC.element_to_be_clickable((By.ID, "btnConsultar"))
            )
            btn_consultar.click()
            
            # Esperar a que aparezcan los resultados
            time.sleep(3)
            
            logging.info("✓ Búsqueda ejecutada correctamente")
            self.capturar_screenshot("06_busqueda_ejecutada")
            return True
            
        except Exception as e:
            logging.error(f"Error al ejecutar búsqueda: {str(e)}")
            self.capturar_screenshot("error_busqueda")
            return False
    
    def verificar_resultados(self):
        """
        Paso 7: Verifica si hay resultados de la búsqueda
        
        Returns:
            int: Número de resultados encontrados o 0 si no hay resultados
        """
        try:
            logging.info("PASO 7: Verificando resultados")
            
            # Esperar a que cargue la tabla de resultados
            tabla_resultados = self.wait.until(
                EC.presence_of_element_located((By.ID, "tblResultados"))
            )
            
            # Contar filas de resultados (excluyendo el encabezado)
            filas = tabla_resultados.find_elements(By.TAG_NAME, "tr")
            num_resultados = len(filas) - 1  # Restar encabezado
            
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
        """
        Paso 8: Hace clic en 'Ver Detalles' del resultado especificado
        
        Args:
            index (int): Índice del resultado (0 para el primero)
            
        Returns:
            dict: Diccionario con los detalles del colegiado o None
        """
        try:
            logging.info(f"PASO 8: Abriendo detalles del resultado {index + 1}")
            
            # Localizar todos los botones 'Ver Detalles'
            botones_detalles = self.driver.find_elements(
                By.XPATH, 
                "//button[contains(text(), 'Ver Detalles') or contains(@onclick, 'verDetalle')]"
            )
            
            if index < len(botones_detalles):
                # Hacer clic en el botón correspondiente
                botones_detalles[index].click()
                time.sleep(2)
                
                # Esperar a que se abra el modal o ventana de detalles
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
        """
        Paso 9: Extrae toda la información de la ventana de detalles
        
        Returns:
            dict: Diccionario con los detalles del colegiado
        """
        try:
            logging.info("PASO 9: Extrayendo información detallada")
            
            detalles = {}
            
            # Extraer campos comunes (ajustar según estructura real del modal)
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
        """
        Paso 10: Cierra la ventana de detalles
        """
        try:
            logging.info("PASO 10: Cerrando ventana de detalles")
            
            # Buscar y hacer clic en el botón de cerrar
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
        """
        Captura una screenshot con el nombre especificado
        
        Args:
            nombre (str): Nombre del archivo (sin extensión)
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshots/{nombre}_{timestamp}.png"
            self.driver.save_screenshot(filename)
            logging.info(f"Screenshot guardado: {filename}")
        except Exception as e:
            logging.warning(f"No se pudo guardar screenshot: {str(e)}")
    
    def cerrar_navegador(self):
        """Cierra el navegador y limpia recursos"""
        try:
            if self.driver:
                self.driver.quit()
                logging.info("Navegador cerrado correctamente")
        except Exception as e:
            logging.error(f"Error al cerrar navegador: {str(e)}")
    
    def ejecutar_proceso_completo(self, primer_apellido, segundo_apellido="", nombre=""):
        """
        Ejecuta el proceso completo de búsqueda
        
        Args:
            primer_apellido (str): Primer apellido del colegiado
            segundo_apellido (str): Segundo apellido del colegiado (opcional)
            nombre (str): Nombre del colegiado
            
        Returns:
            dict: Resultados de la búsqueda o None si falla
        """
        try:
            logging.info("="*80)
            logging.info("INICIANDO PROCESO COMPLETO DE BÚSQUEDA RPA")
            logging.info("="*80)
            
            # Paso 1: Iniciar navegador y navegar
            if not self.iniciar_navegador():
                return None
            
            if not self.navegar_a_pagina():
                return None
            
            # Paso 2: Seleccionar Apellidos y Nombres
            if not self.seleccionar_buscar_por_apellidos():
                return None
            
            # Paso 3: Seleccionar Tipo Ordinario
            if not self.seleccionar_tipo_colegiado_ordinario():
                return None
            
            # Paso 4: Ingresar datos personales
            if not self.ingresar_datos_personales(primer_apellido, segundo_apellido, nombre):
                return None
            
            # Paso 5: Resolver CAPTCHA
            if not self.resolver_captcha():
                logging.error("No se pudo resolver el CAPTCHA. Proceso detenido.")
                return None
            
            # Paso 6: Ejecutar búsqueda
            if not self.ejecutar_busqueda():
                return None
            
            # Paso 7: Verificar resultados
            num_resultados = self.verificar_resultados()
            
            if num_resultados == 0:
                logging.warning("No se encontraron resultados para la búsqueda")
                return {"resultados": 0, "datos": None}
            
            # Paso 8 y 9: Ver y extraer detalles del primer resultado
            detalles = self.ver_detalles(index=0)
            
            # Paso 10: Cerrar detalles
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
            # Mantener navegador abierto por 5 segundos para revisión
            time.sleep(5)
            self.cerrar_navegador()


# Función principal de ejemplo
def main():
    """
    Función principal para ejecutar el RPA Bot
    """
    
    # Crear instancia del bot
    bot = RPABuscadorCIP(headless=False)  # headless=True para ejecución sin interfaz
    
    # Datos de búsqueda (MODIFICAR SEGÚN NECESIDAD)
    datos_busqueda = {
        "primer_apellido": "GARCIA",
        "segundo_apellido": "LOPEZ",
        "nombre": "JUAN"
    }
    
    # Ejecutar proceso completo
    resultado = bot.ejecutar_proceso_completo(
        primer_apellido=datos_busqueda["primer_apellido"],
        segundo_apellido=datos_busqueda["segundo_apellido"],
        nombre=datos_busqueda["nombre"]
    )
    
    # Mostrar resultados
    if resultado:
        print("\n" + "="*80)
        print("RESULTADO DE LA BÚSQUEDA:")
        print("="*80)
        print(f"Número de resultados: {resultado.get('resultados', 0)}")
        
        if resultado.get('datos'):
            print("\nDetalles del colegiado:")
            for campo, valor in resultado['datos'].items():
                print(f"  {campo}: {valor}")
        
        print("="*80)
    else:
        print("\nNo se pudo completar la búsqueda")


if __name__ == "__main__":
    main()