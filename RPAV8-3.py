#!/usr/bin/env python3
"""
RPA Bot CIP - VERSIÓN OPTIMIZADA Y CORREGIDA V2
Corrección completa con nuevo método ver_detalles()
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
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': '',
            'database': 'cip_db',
            'charset': 'utf8mb4',
            'collation': 'utf8mb4_unicode_ci'
        }

        logging.info("="*70)
        logging.info("🚀 RPA Bot CIP - VERSIÓN OPTIMIZADA Y CORREGIDA V2")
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
            time.sleep(3)
            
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
        """Ingresa los datos personales"""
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
        """Busca y cierra el modal de error"""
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
        """Verifica si el CAPTCHA fue correcto"""
        try:
            time.sleep(1.2)
            
            if self.cerrar_modal_error():
                return False
            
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
        """Resuelve el CAPTCHA con orden optimizado"""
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
                
                captcha_input = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[ng-model='filter.captcha']"))
                )
                
                self.driver.execute_script("arguments[0].value = '';", captcha_input)
                time.sleep(0.1)
                self.driver.execute_script("arguments[0].value = arguments[1];", captcha_input, str(respuesta))
                
                captcha_input.send_keys(" ")
                captcha_input.send_keys("\b")
                time.sleep(0.2)
                
                btn_consultar = self.wait.until(
                    EC.element_to_be_clickable((By.ID, "btnBuscar"))
                )
                self.driver.execute_script("arguments[0].click();", btn_consultar)
                
                time.sleep(1.5)
                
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
        """Extrae los datos del modal usando el HTML exacto"""
        try:
            logging.info("\n📋 Extrayendo datos del modal...")
            time.sleep(2.5)
            
            datos = {}
            
            # ===== NÚMERO CIP =====
            try:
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
            
            # ===== ESPECIALIDAD =====
            try:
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
        """
        Hace clic en el ícono de lupa (glyphicon-search) para ver detalles del colegiado
        Basado en: ng-click="grid.appScope.verDetalle(row.entity.nIdePadronCol)"
        """
        try:
            logging.info(f"\n🔍 Buscando ícono de detalles (resultado #{index + 1})...")
            time.sleep(2)
            
            # ===== ESTRATEGIA 1: Buscar directamente el ícono glyphicon-search =====
            selectores_icono = [
                "//span[@class='glyphicon glyphicon-search dark-red']",
                "//span[contains(@class, 'glyphicon-search')]",
                "//a[contains(@ng-click, 'verDetalle')]//span[contains(@class, 'glyphicon-search')]",
                "//div[contains(@class, 'ui-grid-cell')]//a[contains(@ng-click, 'verDetalle')]"
            ]
            
            for selector in selectores_icono:
                try:
                    elementos = self.driver.find_elements(By.XPATH, selector)
                    
                    if elementos and len(elementos) > index:
                        elemento = elementos[index]
                        
                        logging.info(f"✓ Ícono de detalles encontrado (#{index + 1})")
                        logging.info(f"  📌 Haciendo clic en el ícono de búsqueda...")
                        
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
                        time.sleep(0.5)
                        
                        try:
                            elemento.click()
                            logging.info("  ✅ Click normal exitoso")
                        except:
                            logging.info("  ⚡ Usando JavaScript click...")
                            self.driver.execute_script("arguments[0].click();", elemento)
                        
                        time.sleep(3)
                        
                        try:
                            modal = self.wait.until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, ".modal-content, .modal-dialog, [role='dialog']"))
                            )
                            logging.info("  ✅ Modal de detalles abierto exitosamente")
                            self.capturar_screenshot("modal_detalles_abierto")
                        except:
                            logging.warning("  ⚠️ No se detectó el modal, pero continuando...")
                        
                        datos = self.extraer_datos_modal()
                        return True
                        
                except Exception as e:
                    logging.debug(f"  Selector '{selector}' no funcionó: {str(e)}")
                    continue
            
            # ===== ESTRATEGIA 2: Buscar el enlace padre que contiene ng-click =====
            logging.info("⚠️  Probando estrategia alternativa: buscar enlace con ng-click...")
            try:
                enlaces = self.driver.find_elements(By.XPATH, "//a[contains(@ng-click, 'verDetalle')]")
                
                if enlaces and len(enlaces) > index:
                    enlace = enlaces[index]
                    
                    logging.info(f"✓ Enlace 'verDetalle' encontrado (#{index + 1})")
                    
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", enlace)
                    time.sleep(0.5)
                    
                    self.driver.execute_script("arguments[0].click();", enlace)
                    
                    time.sleep(3)
                    logging.info("  ✅ Detalles abiertos")
                    self.capturar_screenshot("detalles_abiertos_alternativo")
                    
                    datos = self.extraer_datos_modal()
                    return True
                    
            except Exception as e:
                logging.warning(f"  Estrategia alternativa falló: {str(e)}")
            
            # ===== ESTRATEGIA 3: Ejecutar directamente la función Angular =====
            logging.info("⚠️  Intentando ejecutar función Angular directamente...")
            try:
                script = f"""
                var grid = angular.element(document.querySelector('[ui-grid]')).scope();
                if (grid && grid.grid && grid.grid.appScope) {{
                    var row = grid.grid.rows[{index}];
                    if (row && row.entity && row.entity.nIdePadronCol) {{
                        grid.grid.appScope.verDetalle(row.entity.nIdePadronCol);
                        return true;
                    }}
                }}
                return false;
                """
                
                resultado = self.driver.execute_script(script)
                
                if resultado:
                    logging.info("  ✅ Función Angular ejecutada exitosamente")
                    time.sleep(3)
                    self.capturar_screenshot("detalles_angular_directo")
                    
                    datos = self.extraer_datos_modal()
                    return True
                else:
                    logging.warning("  ⚠️ No se pudo ejecutar la función Angular")
                    
            except Exception as e:
                logging.warning(f"  Ejecución Angular falló: {str(e)}")
            
            logging.error("❌ No se pudo abrir los detalles con ninguna estrategia")
            self.capturar_screenshot("error_ver_detalles")
            return False
                
        except Exception as e:
            logging.error(f"❌ Error crítico al intentar ver detalles: {str(e)}")
            self.capturar_screenshot("error_critico_detalles")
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
    print("🤖 RPA BOT CIP - VERSIÓN OPTIMIZADA Y CORREGIDA V2")
    print("="*70)
    print("📊 ESTRATEGIA INTELIGENTE:")
    print("   • Orden optimizado por frecuencia estadística")
    print("   • Escritura y clicks ultra rápidos con JavaScript")
    print("   • Auto-cierre de modales de error")
    print("   • Top 3 respuestas cubren el 29.8% de casos")
    print("   • ✅ Extracción de datos mejorada")
    print("   • 🔍 Click en ícono glyphicon-search optimizado")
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