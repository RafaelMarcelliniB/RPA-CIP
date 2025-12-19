#!/usr/bin/env python3
"""
RPA Bot CIP - VERSIÓN OPTIMIZADA Y CORREGIDA
Corrección de extracción de datos del modal
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import time
import logging
from datetime import datetime
import os
import mysql.connector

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
    
    # 🎯 ORDEN OPTIMIZADO basado en análisis de 500 imágenes
    ORDEN_RESPUESTAS = [
        3, 1, 5, 2, 8, 7, 11, 4, 0, 6, 9, 10, 12, 15, 13, 14, 16, 17, 18
    ]
    
    def __init__(self, headless=False, db_host="localhost", db_user="root", db_password="", db_name="cip_db"):
        self.url = "https://cipvirtual.cip.org.pe/sicecolegiacionweb/externo/consultaCol/#"
        self.driver = None
        self.wait = None
        self.headless = headless

        # Configuración de base de datos
        self.db_config = {
            'host': 'localhost',           # MySQL está en tu computadora local
            'port': 3306,                  # Puerto por defecto de MySQL
            'user': 'root',                # Usuario por defecto de XAMPP
            'password': '',                # XAMPP no tiene contraseña por defecto (vacío)
            'database': 'cip_db',          # Tu base de datos creada
            'charset': 'utf8mb4',
            'collation': 'utf8mb4_unicode_ci'
        }

        logging.info("="*70)
        logging.info("🚀 RPA Bot CIP - VERSIÓN OPTIMIZADA Y CORREGIDA")
        logging.info("📊 Basado en análisis de 500 imágenes CAPTCHA")
        logging.info("="*70)

        if not os.path.exists("screenshots"):
            os.makedirs("screenshots")

    def conectar_db(self):
        """Establece conexión a la base de datos MySQL"""
        try:
            conn = mysql.connector.connect(**self.db_config)
            logging.info("✅ Conexión a base de datos establecida")
            return conn
        except mysql.connector.Error as e:
            logging.error(f"❌ Error al conectar a la base de datos: {str(e)}")
            return None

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
            
            logging.info("✓ Navegador iniciado correctamente")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error al iniciar navegador: {str(e)}")
            return False
    
    def navegar_a_pagina(self):
        """Navega a la página del sistema CIP"""
        try:
            logging.info(f"Navegando a: {self.url}")
            self.driver.get(self.url)
            time.sleep(3)  # Tiempo necesario para que cargue el CAPTCHA
            
            titulo = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Búsqueda de Colegiados')]"))
            )
            
            logging.info("✓ Página cargada correctamente")
            self.capturar_screenshot("01_pagina_inicial")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error al navegar: {str(e)}")
            self.capturar_screenshot("error_navegacion")
            return False
    
    def seleccionar_buscar_por_apellidos(self):
        """Selecciona 'Apellidos y Nombres'"""
        try:
            logging.info("Seleccionando 'Apellidos y Nombres'...")
            
            buscar_por_select = self.wait.until(
                EC.presence_of_element_located((By.ID, "nIdeTipoBusqueda"))
            )
            
            self.driver.execute_script("arguments[0].scrollIntoView(true);", buscar_por_select)
            time.sleep(0.3)
            
            self.driver.execute_script("""
                var select = arguments[0];
                select.value = '1';
                var event = new Event('change', { bubbles: true });
                select.dispatchEvent(event);
                var scope = angular.element(select).scope();
                if(scope) scope.$apply();
            """, buscar_por_select)
            
            time.sleep(0.8)
            logging.info("✓ 'Apellidos y Nombres' seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error al seleccionar apellidos: {str(e)}")
            return False
    
    def seleccionar_tipo_colegiado_ordinario(self):
        """Selecciona 'ORDINARIO'"""
        try:
            logging.info("Seleccionando 'ORDINARIO'...")
            
            tipo_colegiado_select = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "select[ng-model='filter.nIdeTipoColegiado']"))
            )
            
            self.driver.execute_script("arguments[0].scrollIntoView(true);", tipo_colegiado_select)
            time.sleep(0.3)
            
            self.driver.execute_script("""
                var select = arguments[0];
                select.value = '0';
                var event = new Event('change', { bubbles: true });
                select.dispatchEvent(event);
                var scope = angular.element(select).scope();
                if(scope) scope.$apply();
            """, tipo_colegiado_select)
            
            time.sleep(0.5)
            logging.info("✓ 'ORDINARIO' seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error al seleccionar tipo: {str(e)}")
            return False
    
    def ingresar_datos_personales(self, primer_apellido, segundo_apellido="", nombre=""):
        """Ingresa los datos personales - OPTIMIZADO"""
        try:
            logging.info("Ingresando datos personales...")
            time.sleep(0.5)
            
            # Primer apellido
            primer_apellido_input = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[ng-model='filter.vPrimerApellido']"))
            )
            self.driver.execute_script("arguments[0].value = arguments[1];", primer_apellido_input, primer_apellido.upper())
            primer_apellido_input.send_keys(" ")
            primer_apellido_input.send_keys("\b")
            time.sleep(0.2)
            
            # Segundo apellido
            if segundo_apellido:
                segundo_apellido_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vSegundoApellido']")
                self.driver.execute_script("arguments[0].value = arguments[1];", segundo_apellido_input, segundo_apellido.upper())
                segundo_apellido_input.send_keys(" ")
                segundo_apellido_input.send_keys("\b")
                time.sleep(0.2)
            
            # Nombre
            nombre_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vNombres']")
            self.driver.execute_script("arguments[0].value = arguments[1];", nombre_input, nombre.upper())
            nombre_input.send_keys(" ")
            nombre_input.send_keys("\b")
            time.sleep(0.2)
            
            logging.info(f"✓ Datos ingresados: {primer_apellido} {segundo_apellido} {nombre}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error al ingresar datos: {str(e)}")
            return False
    
    def cerrar_modal_error(self):
        """
        🎯 Busca y hace clic en el botón "Aceptar" del modal de error
        Retorna True si encontró y cerró el modal, False si no había modal
        """
        try:
            selectores_boton = [
                "//button[contains(text(), 'Aceptar')]",
                "//button[contains(text(), 'ACEPTAR')]",
                "//button[contains(@class, 'btn') and contains(text(), 'Aceptar')]",
                "//button[@type='button' and contains(text(), 'Aceptar')]",
                "//div[contains(@class, 'modal')]//button[contains(text(), 'Aceptar')]"
            ]
            
            for selector in selectores_boton:
                try:
                    boton_aceptar = WebDriverWait(self.driver, 1.5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    
                    if boton_aceptar.is_displayed():
                        logging.info("  🔘 Modal detectado, cerrando...")
                        self.driver.execute_script("arguments[0].click();", boton_aceptar)
                        time.sleep(0.3)
                        return True
                        
                except:
                    continue
            
            return False
            
        except:
            return False
    
    def verificar_si_acerto_captcha(self):
        """
        Verifica si el CAPTCHA fue correcto
        Retorna True si acertó, False si falló
        """
        try:
            time.sleep(1.2)
            
            # Primero verificar si hay modal de error y cerrarlo
            if self.cerrar_modal_error():
                return False
            
            # Verificar si aparecieron resultados o tabla
            try:
                tabla = self.driver.find_elements(By.CSS_SELECTOR, ".ui-grid-canvas, [ui-grid-row]")
                if tabla:
                    logging.info("  ✅ CAPTCHA CORRECTO - Tabla visible")
                    return True
                
                no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
                if no_resultados:
                    logging.info("  ✅ CAPTCHA CORRECTO - Sin resultados")
                    return True
            except:
                pass
            
            # Verificar si el input del CAPTCHA desapareció
            try:
                captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.captcha']")
                if not captcha_input.is_displayed():
                    logging.info("  ✅ CAPTCHA CORRECTO")
                    return True
            except:
                logging.info("  ✅ CAPTCHA CORRECTO")
                return True
            
            return False
            
        except Exception as e:
            return False
    
    def resolver_captcha_optimizado(self):
        """
        🚀 MÉTODO OPTIMIZADO - Clicks y escritura rápida
        Prueba respuestas en orden de mayor probabilidad
        """
        logging.info("="*70)
        logging.info("🎯 INICIANDO CAPTCHA SOLVER OPTIMIZADO")
        logging.info("="*70)
        
        intentos = 0
        
        for respuesta in self.ORDEN_RESPUESTAS:
            intentos += 1
            try:
                probabilidad_acumulada = {
                    1: "11.8%", 2: "21.4%", 3: "29.8%", 4: "38.2%",
                    5: "45.2%", 6: "52.2%", 7: "58.8%", 8: "65.4%",
                    9: "71.2%", 10: "76.4%", 11: "81.4%", 12: "85.6%",
                    13: "89.8%", 14: "93.0%", 15: "95.6%", 16: "97.2%",
                    17: "98.4%", 18: "99.4%", 19: "100.0%"
                }
                
                logging.info(f"\n🔢 Intento {intentos}/19 → {respuesta} (Prob: {probabilidad_acumulada[intentos]})")
                
                # Ingresar respuesta usando JavaScript (más rápido)
                captcha_input = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[ng-model='filter.captcha']"))
                )
                
                # Limpiar y escribir con JavaScript
                self.driver.execute_script("arguments[0].value = '';", captcha_input)
                time.sleep(0.1)
                self.driver.execute_script("arguments[0].value = arguments[1];", captcha_input, str(respuesta))
                
                # Trigger para que Angular detecte el cambio
                captcha_input.send_keys(" ")
                captcha_input.send_keys("\b")
                time.sleep(0.2)
                
                # Click en buscar con JavaScript (más rápido y confiable)
                btn_consultar = self.wait.until(
                    EC.element_to_be_clickable((By.ID, "btnBuscar"))
                )
                self.driver.execute_script("arguments[0].click();", btn_consultar)
                
                # Esperar respuesta del servidor
                time.sleep(1.5)
                
                # Verificar si acertó
                if self.verificar_si_acerto_captcha():
                    logging.info("="*70)
                    logging.info(f"🎉 ¡CAPTCHA RESUELTO EN {intentos} INTENTOS!")
                    logging.info(f"✅ Respuesta correcta: {respuesta}")
                    logging.info(f"📊 Probabilidad cubierta: {probabilidad_acumulada[intentos]}")
                    logging.info("="*70)
                    self.capturar_screenshot("captcha_resuelto")
                    return True
                else:
                    logging.info(f"  ❌ Incorrecto, continuando...")
                    time.sleep(0.3)
            
            except Exception as e:
                logging.error(f"Error al probar respuesta {respuesta}: {str(e)}")
                self.cerrar_modal_error()
                time.sleep(0.5)
        
        logging.error("="*70)
        logging.error("❌ NO SE PUDO RESOLVER EL CAPTCHA")
        logging.error("="*70)
        return False
    
    def verificar_resultados(self):
        """Verifica resultados de la búsqueda"""
        try:
            logging.info("\n📊 Verificando resultados...")
            time.sleep(2)
            
            no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
            if no_resultados:
                logging.info("ℹ️  No se encontraron resultados")
                return 0
            
            tabla = self.driver.find_elements(By.CSS_SELECTOR, ".ui-grid-canvas, [ui-grid-row]")
            
            if tabla:
                num_resultados = len(tabla)
                logging.info(f"✅ Se encontraron {num_resultados} resultado(s)")
                self.capturar_screenshot("resultados_encontrados")
                return num_resultados
            else:
                logging.info("ℹ️  No se encontró tabla de resultados")
                return 0
                
        except Exception as e:
            logging.error(f"Error al verificar resultados: {str(e)}")
            return 0
    
    def extraer_datos_modal(self):
        """
        🔧 MÉTODO CORREGIDO V2 - Extrae los datos del modal usando el HTML exacto
        Basado en el HTML real inspeccionado del modal
        """
        try:
            logging.info("\n📋 Extrayendo datos del modal...")
            time.sleep(2.5)  # Dar tiempo para que el modal cargue completamente
            
            datos = {}
            
            # 🎯 ESTRATEGIA BASADA EN HTML REAL
            # Los datos están en <td class="ng-binding"> que siguen a <th>
            
            # ===== NÚMERO CIP =====
            try:
                # Buscar el <th> que dice "Numero CIP" y luego su siguiente <td>
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Numero CIP')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['numero_cip'] = texto if texto else "No encontrado"
            except Exception as e:
                logging.warning(f"  ⚠️ CIP no encontrado: {str(e)}")
                datos['numero_cip'] = "No encontrado"
            
            # ===== PRIMER APELLIDO =====
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Primer Apellido')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['primer_apellido'] = texto if texto else "No encontrado"
            except Exception as e:
                logging.warning(f"  ⚠️ Primer Apellido no encontrado: {str(e)}")
                datos['primer_apellido'] = "No encontrado"
            
            # ===== SEGUNDO APELLIDO =====
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Segundo Apellido')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['segundo_apellido'] = texto if texto else "No encontrado"
            except Exception as e:
                logging.warning(f"  ⚠️ Segundo Apellido no encontrado: {str(e)}")
                datos['segundo_apellido'] = "No encontrado"
            
            # ===== NOMBRES =====
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Nombres')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['nombres'] = texto if texto else "No encontrado"
            except Exception as e:
                logging.warning(f"  ⚠️ Nombres no encontrado: {str(e)}")
                datos['nombres'] = "No encontrado"
            
            # ===== SEDE =====
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Sede')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['sede'] = texto if texto else "No encontrado"
            except Exception as e:
                logging.warning(f"  ⚠️ Sede no encontrada: {str(e)}")
                datos['sede'] = "No encontrado"
            
            # ===== CONDICIÓN =====
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Condición')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['condicion'] = texto if texto else "No encontrado"
            except Exception as e:
                logging.warning(f"  ⚠️ Condición no encontrada: {str(e)}")
                datos['condicion'] = "No encontrado"
            
            # ===== FECHA INCORPORACIÓN =====
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Fecha Incorporación')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['fecha_incorporacion'] = texto if texto else "No encontrado"
            except Exception as e:
                logging.warning(f"  ⚠️ Fecha Incorporación no encontrada: {str(e)}")
                datos['fecha_incorporacion'] = "No encontrado"
            
            # ===== ESPECIALIDAD (BONUS) =====
            try:
                # Buscar en la tabla de formación académica
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[text()='Especialidad']/ancestor::thead/following-sibling::tbody//td[2]"
                )
                texto = elemento.text.strip()
                datos['especialidad'] = texto if texto else "No encontrado"
            except:
                datos['especialidad'] = "No encontrado"
            
            # 📊 Mostrar datos extraídos
            logging.info("="*70)
            logging.info("✅ DATOS EXTRAÍDOS EXITOSAMENTE:")
            logging.info("="*70)
            logging.info(f"  📌 CIP:                 {datos['numero_cip']}")
            logging.info(f"  📌 Primer Apellido:     {datos['primer_apellido']}")
            logging.info(f"  📌 Segundo Apellido:    {datos['segundo_apellido']}")
            logging.info(f"  📌 Nombres:             {datos['nombres']}")
            logging.info(f"  📌 Sede:                {datos['sede']}")
            logging.info(f"  📌 Condición:           {datos['condicion']}")
            logging.info(f"  📌 Fecha Incorporación: {datos['fecha_incorporacion']}")
            logging.info(f"  📌 Especialidad:        {datos['especialidad']}")
            logging.info("="*70)

            # Guardar en base de datos
            self.guardar_datos_db(datos)

            return datos
            
        except Exception as e:
            logging.error(f"❌ Error al extraer datos: {str(e)}")
            logging.error(f"   Detalles: {repr(e)}")
            self.capturar_screenshot("error_extraccion")
            return None
    
    def guardar_datos_txt(self, datos):
        """Guarda los datos extraídos en un archivo TXT"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"datos_colegiado_{timestamp}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("="*70 + "\n")
                f.write("           DATOS DEL COLEGIADO - CIP\n")
                f.write("="*70 + "\n\n")
                f.write(f"Número CIP:            {datos.get('numero_cip', 'N/A')}\n")
                f.write(f"Primer Apellido:       {datos.get('primer_apellido', 'N/A')}\n")
                f.write(f"Segundo Apellido:      {datos.get('segundo_apellido', 'N/A')}\n")
                f.write(f"Nombres:               {datos.get('nombres', 'N/A')}\n")
                f.write(f"Sede:                  {datos.get('sede', 'N/A')}\n")
                f.write(f"Condición:             {datos.get('condicion', 'N/A')}\n")
                f.write(f"Fecha Incorporación:   {datos.get('fecha_incorporacion', 'N/A')}\n")
                f.write(f"Especialidad:          {datos.get('especialidad', 'N/A')}\n")
                f.write("\n" + "="*70 + "\n")
                f.write(f"Fecha de extracción: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write("="*70 + "\n")
            
            logging.info(f"💾 Datos guardados en: {filename}")
            return filename
            
        except Exception as e:
            logging.error(f"❌ Error al guardar archivo TXT: {str(e)}")
            return None

    def guardar_datos_db(self, datos):
        """Guarda los datos extraídos en la base de datos MySQL"""
        conn = None
        cursor = None
        try:
            conn = self.conectar_db()
            if not conn:
                return False

            cursor = conn.cursor()

            # Query de inserción con ON DUPLICATE KEY UPDATE
            query = """
            INSERT INTO colegiados (
                numero_cip, primer_apellido, segundo_apellido, nombres,
                sede, condicion, fecha_incorporacion, especialidad
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                primer_apellido = VALUES(primer_apellido),
                segundo_apellido = VALUES(segundo_apellido),
                nombres = VALUES(nombres),
                sede = VALUES(sede),
                condicion = VALUES(condicion),
                fecha_incorporacion = VALUES(fecha_incorporacion),
                especialidad = VALUES(especialidad),
                ultima_actualizacion = CURRENT_TIMESTAMP
            """

            valores = (
                datos.get('numero_cip', ''),
                datos.get('primer_apellido', ''),
                datos.get('segundo_apellido', ''),
                datos.get('nombres', ''),
                datos.get('sede', ''),
                datos.get('condicion', ''),
                datos.get('fecha_incorporacion', ''),
                datos.get('especialidad', '')
            )

            cursor.execute(query, valores)
            conn.commit()

            logging.info("💾 Datos guardados en base de datos exitosamente")
            return True

        except mysql.connector.Error as e:
            logging.error(f"❌ Error al guardar en base de datos: {str(e)}")
            if conn:
                conn.rollback()
            return False
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def ver_detalles(self, index=0):
        """Hace clic en el número CIP para abrir detalles completos"""
        try:
            logging.info(f"\n🔍 Buscando número CIP...")
            time.sleep(1.5)
            
            # Estrategia 1: Buscar por el número CIP clickeable
            selectores_cip = [
                "//td[contains(@class, 'ui-grid-cell')]//a[contains(@href, '#')]",
                "//div[contains(@class, 'ui-grid-cell-contents')]//a",
                "//a[contains(text(), '100') or contains(text(), '10')]",
                "//td[@class='ng-scope']//a"
            ]
            
            for selector in selectores_cip:
                try:
                    enlaces = self.driver.find_elements(By.XPATH, selector)
                    if enlaces and index < len(enlaces):
                        enlace = enlaces[index]
                        numero_cip = enlace.text.strip()
                        
                        if numero_cip:
                            logging.info(f"✓ Número CIP encontrado: {numero_cip}")
                            logging.info(f"  📌 Haciendo clic...")
                            
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", enlace)
                            time.sleep(0.3)
                            self.driver.execute_script("arguments[0].click();", enlace)
                            time.sleep(3)  # Dar más tiempo para que cargue el modal
                            
                            logging.info("  ✅ Detalles abiertos exitosamente")
                            self.capturar_screenshot("detalles_completos")
                            
                            # 📋 Extraer y guardar datos
                            self.extraer_datos_modal()
                            
                            return True
                except:
                    continue
            
            # Estrategia 2: Botón Ver Detalle como fallback
            logging.info("⚠️  Probando botón Ver Detalle...")
            selectores_boton = [
                "//button[contains(@ng-click, 'detalle')]",
                "//i[contains(@class, 'fa-search')]/parent::button",
                "//button[contains(text(), 'Detalle')]"
            ]
            
            for selector in selectores_boton:
                try:
                    botones = self.driver.find_elements(By.XPATH, selector)
                    if botones and index < len(botones):
                        self.driver.execute_script("arguments[0].click();", botones[index])
                        time.sleep(3)
                        self.capturar_screenshot("detalles_abiertos")
                        
                        # 📋 Extraer y guardar datos
                        self.extraer_datos_modal()
                        
                        return True
                except:
                    continue
            
            logging.warning("⚠️  No se pudo abrir los detalles")
            return False
                
        except Exception as e:
            logging.error(f"❌ Error al abrir detalles: {str(e)}")
            return False
    
    def capturar_screenshot(self, nombre):
        """Captura screenshot"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshots/{nombre}_{timestamp}.png"
            self.driver.save_screenshot(filename)
            logging.info(f"📸 Screenshot: {filename}")
        except Exception as e:
            logging.warning(f"No se pudo guardar screenshot: {str(e)}")
    
    def cerrar_navegador(self):
        """Cierra el navegador"""
        try:
            if self.driver:
                self.driver.quit()
                logging.info("🔒 Navegador cerrado")
        except Exception as e:
            logging.error(f"Error al cerrar: {str(e)}")
    
    def ejecutar_proceso_completo(self, primer_apellido, segundo_apellido="", nombre=""):
        """Ejecuta el proceso completo de búsqueda con estrategia optimizada"""
        try:
            inicio = time.time()
            
            logging.info("\n" + "="*80)
            logging.info("🤖 INICIANDO RPA CON CAPTCHA SOLVER OPTIMIZADO")
            logging.info("📊 Estrategia basada en análisis estadístico de 500 imágenes")
            logging.info("="*80 + "\n")
            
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
            
            # 🚀 CAPTCHA SOLVER OPTIMIZADO
            if not self.resolver_captcha_optimizado():
                logging.error("❌ No se pudo resolver el CAPTCHA")
                return None
            
            num_resultados = self.verificar_resultados()
            
            if num_resultados > 0:
                self.ver_detalles(index=0)
            
            tiempo_total = time.time() - inicio
            
            logging.info("\n" + "="*80)
            logging.info(f"✅ PROCESO COMPLETADO EN {tiempo_total:.2f} SEGUNDOS")
            logging.info("="*80 + "\n")
            
            return {
                "resultados": num_resultados,
                "estado": "exitoso",
                "tiempo": tiempo_total
            }
            
        except Exception as e:
            logging.error(f"❌ Error en el proceso: {str(e)}")
            self.capturar_screenshot("error_proceso")
            return None
            
        finally:
            logging.info("\n⏸️  Navegador permanecerá abierto 60 segundos para revisión...")
            time.sleep(60)
            self.cerrar_navegador()


def main():
    """Función principal"""
    print("\n" + "="*70)
    print("🤖 RPA BOT CIP - VERSIÓN OPTIMIZADA Y CORREGIDA")
    print("="*70)
    print("📊 ESTRATEGIA INTELIGENTE:")
    print("   • Orden optimizado por frecuencia estadística")
    print("   • Escritura y clicks ultra rápidos con JavaScript")
    print("   • Auto-cierre de modales de error")
    print("   • Top 3 respuestas cubren el 29.8% de casos")
    print("   • ✅ Extracción de datos mejorada")
    print("="*70)
    print("\n🎯 ORDEN DE PRUEBA:")
    print("   1º → 3  (11.8%)  |  2º → 1  (9.6%)   |  3º → 5  (8.4%)")
    print("="*70 + "\n")
    
    print("Ingrese los datos para la búsqueda:\n")
    primer_apellido = input("Primer Apellido: ").strip()
    segundo_apellido = input("Segundo Apellido (opcional): ").strip()
    nombre = input("Nombre: ").strip()
    
    if not primer_apellido or not nombre:
        print("\n❌ Error: Primer Apellido y Nombre son obligatorios")
        return
    
    print(f"\n🔍 Buscando: {primer_apellido} {segundo_apellido} {nombre}")
    print("="*70)
    print("⚡ Escritura y clicks optimizados")
    print("⏱️  Tiempo estimado: 15-25 segundos")
    print("="*70 + "\n")
    
    input("Presiona ENTER para iniciar...")
    
    bot = RPABuscadorCIP(headless=False)
    
    resultado = bot.ejecutar_proceso_completo(
        primer_apellido=primer_apellido,
        segundo_apellido=segundo_apellido,
        nombre=nombre
    )
    
    if resultado:
        print("\n" + "="*70)
        print("✅ RESULTADO FINAL:")
        print("="*70)
        print(f"📊 Resultados encontrados: {resultado.get('resultados', 0)}")
        print(f"⏱️  Tiempo total: {resultado.get('tiempo', 0):.2f} segundos")
        print(f"✅ Estado: {resultado.get('estado', 'desconocido')}")
        print("="*70 + "\n")
    else:
        print("\n" + "="*70)
        print("❌ No se pudo completar la búsqueda")
        print("="*70 + "\n")


if __name__ == "__main__":
    main()