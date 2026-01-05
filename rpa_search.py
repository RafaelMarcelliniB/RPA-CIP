#!/usr/bin/env python3
"""
RPA Bot CIP - VERSIÓN UNIFICADA CON MÚLTIPLES CHROMES
Permite buscar por:
1. Apellidos y Nombres
2. Número CIP
Procesa múltiples registros simultáneamente con varios navegadores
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
import mysql.connector
import csv
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Configuración de logging con thread-safe
log_lock = threading.Lock()

def configurar_logging():
    """Configura el sistema de logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - [Thread-%(thread)d] - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'rpa_cip_unificado_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
            logging.StreamHandler()
        ]
    )

configurar_logging()


class RPABuscadorCIPUnificado:
    """Clase unificada para búsqueda por apellidos/nombres o por número CIP"""
    
    # 🎯 ORDEN OPTIMIZADO basado en análisis de 500 imágenes
    ORDEN_RESPUESTAS = [
        3, 1, 5, 2, 8, 7, 11, 4, 0, 6, 9, 10, 12, 15, 13, 14, 16, 17, 18
    ]
    
    def __init__(self, worker_id, modo_busqueda='apellidos', headless=True, db_config=None):
        """
        Args:
            worker_id: ID del worker
            modo_busqueda: 'apellidos' o 'cip'
            headless: Modo headless
            db_config: Configuración de base de datos
        """
        self.worker_id = worker_id
        self.modo_busqueda = modo_busqueda
        self.url = "https://cipvirtual.cip.org.pe/sicecolegiacionweb/externo/consultaCol/#"
        self.driver = None
        self.wait = None
        self.headless = headless
        self.db_config = db_config or {}
        
        with log_lock:
            logging.info(f"🔧 Worker {worker_id} inicializado - Modo: {modo_busqueda.upper()}")
    
    def log(self, mensaje, nivel='info'):
        """Log thread-safe"""
        with log_lock:
            if nivel == 'info':
                logging.info(f"[Worker-{self.worker_id}] {mensaje}")
            elif nivel == 'error':
                logging.error(f"[Worker-{self.worker_id}] {mensaje}")
            elif nivel == 'warning':
                logging.warning(f"[Worker-{self.worker_id}] {mensaje}")
    
    def conectar_db(self):
        """Establece conexión a la base de datos MySQL"""
        try:
            conn = mysql.connector.connect(**self.db_config)
            return conn
        except mysql.connector.Error as e:
            self.log(f"❌ Error DB: {str(e)}", 'error')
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
            
            # Posicionar ventanas para verlas mejor (solo si no es headless)
            if not self.headless:
                x_offset = (self.worker_id - 1) * 50
                y_offset = (self.worker_id - 1) * 50
                options.add_argument(f'--window-position={x_offset},{y_offset}')
            
            options.add_argument('user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36')
            options.add_experimental_option('excludeSwitches', ['enable-logging'])
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, 20)
            
            self.log("✓ Navegador iniciado")
            return True
            
        except Exception as e:
            self.log(f"❌ Error al iniciar navegador: {str(e)}", 'error')
            return False
    
    def navegar_a_pagina(self):
        """Navega a la página del sistema CIP"""
        try:
            self.driver.get(self.url)
            time.sleep(3)
            
            self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Búsqueda de Colegiados')]"))
            )
            
            self.log("✓ Página cargada")
            return True
            
        except Exception as e:
            self.log(f"❌ Error al navegar: {str(e)}", 'error')
            return False
    
    def seleccionar_tipo_busqueda(self):
        """Selecciona el tipo de búsqueda según el modo"""
        try:
            buscar_por_select = self.wait.until(
                EC.presence_of_element_located((By.ID, "nIdeTipoBusqueda"))
            )
            
            self.driver.execute_script("arguments[0].scrollIntoView(true);", buscar_por_select)
            time.sleep(0.3)
            
            # '0' = Número de Documento, '1' = Apellidos y Nombres
            valor = '0' if self.modo_busqueda == 'cip' else '1'
            
            self.driver.execute_script("""
                var select = arguments[0];
                select.value = arguments[1];
                var event = new Event('change', { bubbles: true });
                select.dispatchEvent(event);
                var scope = angular.element(select).scope();
                if(scope) scope.$apply();
            """, buscar_por_select, valor)
            
            time.sleep(0.8)
            self.log(f"✓ Tipo búsqueda: {'Número CIP' if self.modo_busqueda == 'cip' else 'Apellidos'}")
            return True
            
        except Exception as e:
            self.log(f"❌ Error al seleccionar tipo búsqueda: {str(e)}", 'error')
            return False
    
    def seleccionar_tipo_colegiado_ordinario(self):
        """Selecciona 'ORDINARIO'"""
        try:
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
            return True
            
        except Exception as e:
            self.log(f"❌ Error al seleccionar tipo: {str(e)}", 'error')
            return False
    
    def seleccionar_tipo_documento_reg_cip(self):
        """Selecciona 'Reg. CIP' en tipo de documento (solo para modo CIP)"""
        try:
            tipo_documento_select = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "select[ng-model='filter.nIdeTipoDoc']"))
            )
            
            self.driver.execute_script("arguments[0].scrollIntoView(true);", tipo_documento_select)
            time.sleep(0.3)
            
            # Seleccionar "Reg. CIP" (value="3")
            self.driver.execute_script("""
                var select = arguments[0];
                select.value = '3';
                var event = new Event('change', { bubbles: true });
                select.dispatchEvent(event);
                var scope = angular.element(select).scope();
                if(scope) scope.$apply();
            """, tipo_documento_select)
            
            time.sleep(0.5)
            return True
            
        except Exception as e:
            self.log(f"❌ Error al seleccionar tipo documento: {str(e)}", 'error')
            return False
    
    def limpiar_formulario(self):
        """Limpia el formulario según el modo de búsqueda"""
        try:
            if self.modo_busqueda == 'cip':
                # Limpiar campo de número CIP
                numero_doc_input = self.driver.find_element(By.ID, "vNumDoc")
                self.driver.execute_script("arguments[0].value = '';", numero_doc_input)
            else:
                # Limpiar campos de apellidos y nombres
                primer_apellido_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vPrimerApellido']")
                self.driver.execute_script("arguments[0].value = '';", primer_apellido_input)
                
                segundo_apellido_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vSegundoApellido']")
                self.driver.execute_script("arguments[0].value = '';", segundo_apellido_input)
                
                nombre_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vNombres']")
                self.driver.execute_script("arguments[0].value = '';", nombre_input)
            
            # Limpiar CAPTCHA
            try:
                captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.captcha']")
                self.driver.execute_script("arguments[0].value = '';", captcha_input)
            except:
                pass
            
            time.sleep(0.3)
            return True
            
        except Exception as e:
            self.log(f"⚠️ Error al limpiar formulario: {str(e)}", 'warning')
            return False
    
    def ingresar_datos_personales(self, primer_apellido, segundo_apellido="", nombre=""):
        """Ingresa los datos personales (modo apellidos)"""
        try:
            time.sleep(0.5)
            
            primer_apellido_input = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[ng-model='filter.vPrimerApellido']"))
            )
            self.driver.execute_script("arguments[0].value = arguments[1];", primer_apellido_input, primer_apellido.upper())
            primer_apellido_input.send_keys(" ")
            primer_apellido_input.send_keys("\b")
            time.sleep(0.2)
            
            if segundo_apellido:
                segundo_apellido_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vSegundoApellido']")
                self.driver.execute_script("arguments[0].value = arguments[1];", segundo_apellido_input, segundo_apellido.upper())
                segundo_apellido_input.send_keys(" ")
                segundo_apellido_input.send_keys("\b")
                time.sleep(0.2)
            
            nombre_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vNombres']")
            self.driver.execute_script("arguments[0].value = arguments[1];", nombre_input, nombre.upper())
            nombre_input.send_keys(" ")
            nombre_input.send_keys("\b")
            time.sleep(0.2)
            
            self.log(f"✓ Datos: {primer_apellido} {segundo_apellido} {nombre}")
            return True
            
        except Exception as e:
            self.log(f"❌ Error al ingresar datos: {str(e)}", 'error')
            return False
    
    def ingresar_numero_cip(self, numero_cip):
        """Ingresa el número CIP (modo CIP)"""
        try:
            time.sleep(0.5)
            
            numero_doc_input = self.wait.until(
                EC.presence_of_element_located((By.ID, "vNumDoc"))
            )
            self.driver.execute_script("arguments[0].value = arguments[1];", numero_doc_input, str(numero_cip))
            numero_doc_input.send_keys(" ")
            numero_doc_input.send_keys("\b")
            time.sleep(0.2)
            
            self.log(f"✓ CIP ingresado: {numero_cip}")
            return True
            
        except Exception as e:
            self.log(f"❌ Error al ingresar CIP: {str(e)}", 'error')
            return False
    
    def cerrar_modal_error(self):
        """Busca y cierra el modal de error"""
        try:
            selectores_boton = [
                "//button[contains(text(), 'Aceptar')]",
                "//button[contains(text(), 'ACEPTAR')]",
                "//button[contains(@class, 'btn') and contains(text(), 'Aceptar')]",
            ]
            
            for selector in selectores_boton:
                try:
                    boton_aceptar = WebDriverWait(self.driver, 1.5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    
                    if boton_aceptar.is_displayed():
                        self.driver.execute_script("arguments[0].click();", boton_aceptar)
                        time.sleep(0.3)
                        return True
                        
                except:
                    continue
            
            return False
            
        except:
            return False
    
    def cerrar_modal_detalles(self):
        """Cierra el modal de detalles después de extraer datos"""
        try:
            selectores_cerrar = [
                "//button[contains(text(), 'Cerrar')]",
                "//button[contains(@class, 'close')]",
                "//button[@data-dismiss='modal']",
            ]
            
            for selector in selectores_cerrar:
                try:
                    boton_cerrar = WebDriverWait(self.driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    
                    if boton_cerrar.is_displayed():
                        self.driver.execute_script("arguments[0].click();", boton_cerrar)
                        time.sleep(0.5)
                        return True
                        
                except:
                    continue
            
            from selenium.webdriver.common.keys import Keys
            self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
            time.sleep(0.5)
            return True
            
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
                    return True
                
                no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
                if no_resultados:
                    return True
            except:
                pass
            
            try:
                captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.captcha']")
                if not captcha_input.is_displayed():
                    return True
            except:
                return True
            
            return False
            
        except:
            return False
    
    def resolver_captcha_optimizado(self):
        """Resuelve el CAPTCHA con orden optimizado"""
        for respuesta in self.ORDEN_RESPUESTAS:
            try:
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
                    return True
                else:
                    time.sleep(0.3)
            
            except:
                self.cerrar_modal_error()
                time.sleep(0.5)
        
        self.log("❌ CAPTCHA no resuelto", 'error')
        return False
    
    def verificar_resultados(self):
        """Verifica resultados de la búsqueda"""
        try:
            time.sleep(2)
            
            no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
            if no_resultados:
                self.log("ℹ️  Sin resultados")
                return 0
            
            tabla = self.driver.find_elements(By.CSS_SELECTOR, ".ui-grid-canvas, [ui-grid-row]")
            
            if tabla:
                num_resultados = len(tabla)
                self.log(f"✅ {num_resultados} resultado(s)")
                return num_resultados
            else:
                return 0
                
        except Exception as e:
            self.log(f"Error al verificar resultados: {str(e)}", 'error')
            return 0
    
    def extraer_datos_modal(self):
        """Extrae los datos del modal"""
        try:
            time.sleep(2.5)
            
            datos = {}
            
            # NÚMERO CIP
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Numero CIP')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['numero_cip'] = texto if texto else "No encontrado"
            except:
                datos['numero_cip'] = "No encontrado"
            
            # PRIMER APELLIDO
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Primer Apellido')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['primer_apellido'] = texto if texto else "No encontrado"
            except:
                datos['primer_apellido'] = "No encontrado"
            
            # SEGUNDO APELLIDO
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Segundo Apellido')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['segundo_apellido'] = texto if texto else "No encontrado"
            except:
                datos['segundo_apellido'] = "No encontrado"
            
            # NOMBRES
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Nombres')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['nombres'] = texto if texto else "No encontrado"
            except:
                datos['nombres'] = "No encontrado"
            
            # SEDE
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Sede')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['sede'] = texto if texto else "No encontrado"
            except:
                datos['sede'] = "No encontrado"
            
            # CONDICIÓN
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Condición')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['condicion'] = texto if texto else "No encontrado"
            except:
                datos['condicion'] = "No encontrado"
            
            # FECHA INCORPORACIÓN
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[contains(text(), 'Fecha Incorporación')]/following-sibling::td[@class='ng-binding']"
                )
                texto = elemento.text.strip().replace(':', '').strip()
                datos['fecha_incorporacion'] = texto if texto else "No encontrado"
            except:
                datos['fecha_incorporacion'] = "No encontrado"
            
            # ESPECIALIDAD
            try:
                elemento = self.driver.find_element(
                    By.XPATH, 
                    "//th[text()='Especialidad']/ancestor::thead/following-sibling::tbody//td[2]"
                )
                texto = elemento.text.strip()
                datos['especialidad'] = texto if texto else "No encontrado"
            except:
                datos['especialidad'] = "No encontrado"
            
            self.log(f"💾 CIP: {datos['numero_cip']}")
            
            return datos
            
        except Exception as e:
            self.log(f"❌ Error al extraer: {str(e)}", 'error')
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

            self.log("✅ Guardado en MySQL")
            return True

        except mysql.connector.Error as e:
            self.log(f"❌ Error MySQL: {str(e)}", 'error')
            if conn:
                conn.rollback()
            return False
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def ver_detalles(self):
        """Hace clic en el ícono de lupa para ver detalles"""
        try:
            time.sleep(2)
            
            selectores_icono = [
                "//span[@class='glyphicon glyphicon-search dark-red']",
                "//span[contains(@class, 'glyphicon-search')]",
                "//a[contains(@ng-click, 'verDetalle')]//span[contains(@class, 'glyphicon-search')]",
            ]
            
            for selector in selectores_icono:
                try:
                    elementos = self.driver.find_elements(By.XPATH, selector)
                    
                    if elementos:
                        elemento = elementos[0]
                        
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
                        time.sleep(0.5)
                        
                        try:
                            elemento.click()
                        except:
                            self.driver.execute_script("arguments[0].click();", elemento)
                        
                        time.sleep(3)
                        
                        datos = self.extraer_datos_modal()
                        
                        if datos:
                            self.guardar_datos_db(datos)
                        
                        self.cerrar_modal_detalles()
                        
                        return True
                        
                except:
                    continue
            
            self.log("❌ No se pudo abrir detalles", 'error')
            return False
                
        except Exception as e:
            self.log(f"❌ Error al ver detalles: {str(e)}", 'error')
            return False
    
    def buscar(self, **kwargs):
        """Busca según el modo configurado"""
        try:
            if self.modo_busqueda == 'apellidos':
                return self._buscar_por_apellidos(**kwargs)
            else:
                return self._buscar_por_cip(**kwargs)
                
        except Exception as e:
            self.log(f"❌ Error: {str(e)}", 'error')
            return {'exito': False, 'motivo': 'excepcion'}
    
    def _buscar_por_apellidos(self, primer_apellido, segundo_apellido, nombre):
        """Busca por apellidos y nombres"""
        try:
            self.log(f"🔍 Buscando: {primer_apellido} {segundo_apellido} {nombre}")
            
            if not self.limpiar_formulario():
                return {'exito': False, 'motivo': 'error_limpieza'}
            
            if not self.ingresar_datos_personales(primer_apellido, segundo_apellido, nombre):
                return {'exito': False, 'motivo': 'error_datos'}
            
            if not self.resolver_captcha_optimizado():
                return {'exito': False, 'motivo': 'error_captcha'}
            
            num_resultados = self.verificar_resultados()
            
            if num_resultados > 0:
                self.ver_detalles()
                return {'exito': True, 'motivo': 'encontrado'}
            else:
                return {'exito': False, 'motivo': 'sin_resultados'}
            
        except Exception as e:
            self.log(f"❌ Error: {str(e)}", 'error')
            return {'exito': False, 'motivo': 'excepcion'}
    
    def _buscar_por_cip(self, numero_cip):
        """Busca por número CIP"""
        try:
            self.log(f"🔍 Buscando CIP: {numero_cip}")
            
            if not self.limpiar_formulario():
                return {'exito': False, 'motivo': 'error_limpieza'}
            
            if not self.ingresar_numero_cip(numero_cip):
                return {'exito': False, 'motivo': 'error_datos'}
            
            if not self.resolver_captcha_optimizado():
                return {'exito': False, 'motivo': 'error_captcha'}
            
            num_resultados = self.verificar_resultados()
            
            if num_resultados > 0:
                self.ver_detalles()
                return {'exito': True, 'motivo': 'encontrado'}
            else:
                return {'exito': False, 'motivo': 'sin_resultados'}
            
        except Exception as e:
            self.log(f"❌ Error: {str(e)}", 'error')
            return {'exito': False, 'motivo': 'excepcion'}
    
    def cerrar_navegador(self):
        """Cierra el navegador"""
        try:
            if self.driver:
                self.driver.quit()
                self.log("🔒 Navegador cerrado")
        except Exception as e:
            self.log(f"Error al cerrar: {str(e)}", 'error')


class CoordinadorParalelo:
    """Coordinador que gestiona múltiples workers en paralelo"""
    
    def __init__(self, modo_busqueda='apellidos', num_workers=2, headless=True, db_config=None):
        self.modo_busqueda = modo_busqueda
        self.num_workers = num_workers
        self.headless = headless
        self.db_config = db_config or {
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': '',
            'database': 'cip_db',
            'charset': 'utf8mb4',
            'collation': 'utf8mb4_unicode_ci'
        }
        
        self.stats = {
            'total': 0,
            'procesados': 0,
            'exitosos': 0,
            'fallidos': 0,
            'sin_resultados': 0,
            'errores_captcha': 0,
            'registros_vacios': 0
        }
        
        self.stats_lock = threading.Lock()
        
        logging.info("="*70)
        logging.info(f"🚀 RPA Bot CIP - Modo: {modo_busqueda.upper()} ({num_workers} Workers)")
        logging.info("="*70)
    
    def actualizar_stats(self, resultado):
        """Actualiza las estadísticas de forma thread-safe"""
        with self.stats_lock:
            self.stats['procesados'] += 1
            
            if resultado['exito']:
                self.stats['exitosos'] += 1
            else:
                if resultado['motivo'] == 'sin_resultados':
                    self.stats['sin_resultados'] += 1
                elif resultado['motivo'] == 'error_captcha':
                    self.stats['errores_captcha'] += 1
                else:
                    self.stats['fallidos'] += 1
    
    def procesar_registro(self, datos_worker):
        """Procesa un registro individual en un worker"""
        worker_id, datos = datos_worker
        
        bot = RPABuscadorCIPUnificado(
            worker_id=worker_id,
            modo_busqueda=self.modo_busqueda,
            headless=self.headless,
            db_config=self.db_config
        )
        
        try:
            # Inicializar navegador
            if not bot.iniciar_navegador():
                return {'exito': False, 'motivo': 'error_navegador'}
            
            if not bot.navegar_a_pagina():
                return {'exito': False, 'motivo': 'error_navegacion'}
            
            if not bot.seleccionar_tipo_busqueda():
                return {'exito': False, 'motivo': 'error_configuracion'}
            
            if not bot.seleccionar_tipo_colegiado_ordinario():
                return {'exito': False, 'motivo': 'error_configuracion'}
            
            # Si es modo CIP, seleccionar tipo de documento
            if self.modo_busqueda == 'cip':
                if not bot.seleccionar_tipo_documento_reg_cip():
                    return {'exito': False, 'motivo': 'error_configuracion'}
            
            # Buscar según el modo
            resultado = bot.buscar(**datos)
            
            return resultado
            
        except Exception as e:
            logging.error(f"[Worker-{worker_id}] Error: {str(e)}")
            return {'exito': False, 'motivo': 'excepcion'}
        finally:
            bot.cerrar_navegador()
    
    def leer_csv_apellidos(self, archivo_csv):
        """Lee el CSV con apellidos y nombres"""
        try:
            registros_validos = []
            
            with open(archivo_csv, 'r', encoding='utf-8') as f:
                lineas = f.readlines()
                
                header_index = -1
                for i, linea in enumerate(lineas):
                    if 'Apellido1' in linea and 'Nombre' in linea:
                        header_index = i
                        break
                
                if header_index == -1:
                    logging.error("❌ No se encontró el encabezado del CSV (Apellido1, Nombre)")
                    return []
                
                logging.info(f"✓ Encabezado encontrado en línea {header_index + 1}")
                
                from io import StringIO
                csv_content = ''.join(lineas[header_index:])
                reader = csv.DictReader(StringIO(csv_content))
                
                for registro in reader:
                    primer_apellido = registro.get('Apellido1', '').strip()
                    nombre = registro.get('Nombre', '').strip()
                    segundo_apellido = registro.get('Apellido2', '').strip()
                    
                    if primer_apellido and nombre:
                        registros_validos.append({
                            'primer_apellido': primer_apellido,
                            'segundo_apellido': segundo_apellido,
                            'nombre': nombre
                        })
                    else:
                        self.stats['registros_vacios'] += 1
                
                logging.info(f"✓ Registros válidos: {len(registros_validos)}")
                logging.info(f"⚠️ Registros vacíos ignorados: {self.stats['registros_vacios']}")
                
                return registros_validos
                
        except Exception as e:
            logging.error(f"❌ Error al leer CSV: {str(e)}")
            return []
    
    def leer_csv_cip(self, archivo_csv):
        """Lee el CSV con números CIP"""
        try:
            numeros_cip = []
            
            with open(archivo_csv, 'r', encoding='utf-8') as f:
                lineas = f.readlines()
                
                header_index = -1
                for i, linea in enumerate(lineas):
                    if 'CIP' in linea:
                        header_index = i
                        break
                
                if header_index == -1:
                    logging.error("❌ No se encontró el encabezado 'CIP'")
                    return []
                
                logging.info(f"✓ Encabezado encontrado en línea {header_index + 1}")
                
                from io import StringIO
                csv_content = ''.join(lineas[header_index:])
                reader = csv.DictReader(StringIO(csv_content))
                
                for registro in reader:
                    numero_cip = registro.get('CIP', '').strip()
                    
                    if numero_cip and numero_cip.isdigit():
                        numeros_cip.append({'numero_cip': numero_cip})
                    else:
                        self.stats['registros_vacios'] += 1
                
                logging.info(f"✓ CIPs válidos: {len(numeros_cip)}")
                logging.info(f"⚠️ Registros vacíos ignorados: {self.stats['registros_vacios']}")
                
                return numeros_cip
                
        except Exception as e:
            logging.error(f"❌ Error al leer CSV: {str(e)}")
            return []
    
    def procesar_csv(self, archivo_csv, limite=None):
        """Procesa el archivo CSV con múltiples workers"""
        try:
            if not os.path.exists(archivo_csv):
                logging.error(f"❌ Archivo no encontrado: {archivo_csv}")
                return False
            
            # Leer registros según el modo
            if self.modo_busqueda == 'apellidos':
                registros = self.leer_csv_apellidos(archivo_csv)
            else:
                registros = self.leer_csv_cip(archivo_csv)
            
            if not registros:
                logging.error("❌ No se encontraron registros válidos")
                return False
            
            if limite:
                registros = registros[:limite]
            
            self.stats['total'] = len(registros)
            
            logging.info("\n" + "="*70)
            logging.info(f"📊 PROCESANDO {self.stats['total']} REGISTROS")
            logging.info(f"👥 USANDO {self.num_workers} WORKERS EN PARALELO")
            logging.info(f"🔍 MODO: {self.modo_busqueda.upper()}")
            logging.info("="*70 + "\n")
            
            # Preparar datos para workers
            datos_workers = [(i % self.num_workers + 1, reg) for i, reg in enumerate(registros)]
            
            # Procesar en paralelo
            with ThreadPoolExecutor(max_workers=self.num_workers) as executor:
                futures = {executor.submit(self.procesar_registro, datos): datos 
                          for datos in datos_workers}
                
                for future in as_completed(futures):
                    try:
                        resultado = future.result()
                        self.actualizar_stats(resultado)
                        
                        # Mostrar progreso cada 5 registros
                        if self.stats['procesados'] % 5 == 0:
                            self.mostrar_progreso()
                            
                    except Exception as e:
                        logging.error(f"Error en worker: {str(e)}")
                        self.stats['fallidos'] += 1
            
            self.mostrar_estadisticas_finales()
            return True
            
        except Exception as e:
            logging.error(f"❌ Error al procesar CSV: {str(e)}")
            return False
    
    def mostrar_progreso(self):
        """Muestra progreso del proceso"""
        with self.stats_lock:
            porcentaje = (self.stats['procesados'] / self.stats['total'] * 100) if self.stats['total'] > 0 else 0
            
            logging.info("\n" + "="*70)
            logging.info(f"📊 PROGRESO: {self.stats['procesados']}/{self.stats['total']} ({porcentaje:.1f}%)")
            logging.info(f"   ✅ Exitosos: {self.stats['exitosos']} | ❌ Fallidos: {self.stats['fallidos']}")
            logging.info("="*70)
    
    def mostrar_estadisticas_finales(self):
        """Muestra estadísticas finales"""
        porcentaje = (self.stats['exitosos'] / self.stats['total'] * 100) if self.stats['total'] > 0 else 0
        
        logging.info("\n" + "="*80)
        logging.info("🎉 PROCESO COMPLETADO")
        logging.info("="*80)
        logging.info(f"  📊 Total válidos:    {self.stats['total']}")
        logging.info(f"  🗑️  Vacíos filtrados: {self.stats['registros_vacios']}")
        logging.info(f"  ✅ En MySQL:         {self.stats['exitosos']}")
        logging.info(f"  ❌ Fallidos:         {self.stats['fallidos']}")
        logging.info(f"  ℹ️  Sin resultados:   {self.stats['sin_resultados']}")
        logging.info(f"  🚫 Err. CAPTCHA:     {self.stats['errores_captcha']}")
        logging.info(f"  📈 Tasa éxito:       {porcentaje:.1f}%")
        logging.info("="*80 + "\n")


def main():
    """Función principal"""
    print("\n" + "="*70)
    print("🤖 RPA BOT CIP - VERSIÓN UNIFICADA")
    print("="*70)
    print("✨ Características:")
    print("   • Búsqueda por Apellidos/Nombres o Número CIP")
    print("   • Múltiples navegadores Chrome simultáneos")
    print("   • Procesamiento paralelo de búsquedas")
    print("   • Reducción significativa del tiempo total")
    print("   • Filtrado automático de registros vacíos")
    print("="*70 + "\n")
    
    # Seleccionar modo de búsqueda
    print("MODO DE BÚSQUEDA:")
    print("1. Buscar por Apellidos y Nombres")
    print("2. Buscar por Número CIP")
    
    while True:
        opcion = input("\nSelecciona una opción (1 o 2): ").strip()
        if opcion == '1':
            modo_busqueda = 'apellidos'
            break
        elif opcion == '2':
            modo_busqueda = 'cip'
            break
        else:
            print("❌ Opción inválida. Por favor, ingresa 1 o 2.")
    
    print(f"\n✓ Modo seleccionado: {'Apellidos/Nombres' if modo_busqueda == 'apellidos' else 'Número CIP'}")
    
    # Archivo CSV
    if modo_busqueda == 'apellidos':
        archivo_csv = input("\nRuta del archivo CSV (debe tener: Apellido1, Apellido2, Nombre): ").strip()
    else:
        archivo_csv = input("\nRuta del archivo CSV (debe tener columna: CIP): ").strip()
    
    if not os.path.exists(archivo_csv):
        print(f"\n❌ Error: Archivo no encontrado: {archivo_csv}")
        return
    
    # Número de pestañas
    try:
        num_workers = int(input("\n¿Cuántas pestañas de Chrome simultáneas? (recomendado 2-4): ").strip() or "2")
        if num_workers < 1:
            num_workers = 2
        if num_workers > 10:
            print("⚠️  Máximo 10 pestañas a la vez, ajustando...")
            num_workers = 10
    except ValueError:
        print("⚠️  Valor inválido, usando 2 pestañas")
        num_workers = 2
    
    # Modo headless
    modo_headless = input("\n¿Modo headless (sin ver navegadores)? (S/N): ").strip().upper()
    headless = modo_headless == 'S'
    
    # Límite de registros
    procesar_todos = input("\n¿Procesar todos los registros? (S/N): ").strip().upper()
    
    limite = None
    if procesar_todos != 'S':
        try:
            limite = int(input("¿Cuántos registros?: ").strip())
        except ValueError:
            print("❌ Número inválido, se procesarán todos")
            limite = None
    
    print("\n" + "="*70)
    print("⚙️  CONFIGURACIÓN:")
    print(f"   Modo:     {'Apellidos/Nombres' if modo_busqueda == 'apellidos' else 'Número CIP'}")
    print(f"   Archivo:  {archivo_csv}")
    print(f"   Pestañas:  {num_workers}")
    print(f"   Headless: {'Sí' if headless else 'No'}")
    print(f"   Límite:   {'Todos' if limite is None else limite}")
    print("="*70 + "\n")
    
    input("Presiona ENTER para iniciar...")
    
    coordinador = CoordinadorParalelo(
        modo_busqueda=modo_busqueda,
        num_workers=num_workers,
        headless=headless
    )
    
    inicio = time.time()
    resultado = coordinador.procesar_csv(archivo_csv, limite=limite)
    tiempo_total = time.time() - inicio
    
    if resultado:
        print("\n" + "="*70)
        print("✅ COMPLETADO")
        print(f"⏱️  Tiempo total: {tiempo_total/60:.2f} minutos")
        if coordinador.stats['total'] > 0:
            print(f"⚡ Tiempo por registro: {tiempo_total/coordinador.stats['total']:.2f} segundos")
        print("="*70 + "\n")
    else:
        print("\n" + "="*70)
        print("❌ Terminó con errores")
        print("="*70 + "\n")


if __name__ == "__main__":
    main()