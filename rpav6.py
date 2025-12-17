#!/usr/bin/env python3
"""
RPA Bot CIP - VERSIÓN BRUTE FORCE CAPTCHA CON AUTO-ACEPTAR
Prueba todas las respuestas posibles (0-18) hasta acertar
Hace clic automático en "Aceptar" cuando aparece el modal de error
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
        logging.info("Inicializando RPA Bot CIP con Brute Force CAPTCHA + Auto-Aceptar")
        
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
            time.sleep(5)
            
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
            time.sleep(1)
            
            self.driver.execute_script("""
                var select = arguments[0];
                select.value = '1';
                var event = new Event('change', { bubbles: true });
                select.dispatchEvent(event);
                var scope = angular.element(select).scope();
                if(scope) scope.$apply();
            """, buscar_por_select)
            
            time.sleep(2)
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
            time.sleep(1)
            
            self.driver.execute_script("""
                var select = arguments[0];
                select.value = '0';
                var event = new Event('change', { bubbles: true });
                select.dispatchEvent(event);
                var scope = angular.element(select).scope();
                if(scope) scope.$apply();
            """, tipo_colegiado_select)
            
            time.sleep(1)
            logging.info("✓ 'ORDINARIO' seleccionado")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error al seleccionar tipo: {str(e)}")
            return False
    
    def ingresar_datos_personales(self, primer_apellido, segundo_apellido="", nombre=""):
        """Ingresa los datos personales"""
        try:
            logging.info("Ingresando datos personales...")
            time.sleep(2)
            
            primer_apellido_input = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[ng-model='filter.vPrimerApellido']"))
            )
            primer_apellido_input.clear()
            primer_apellido_input.send_keys(primer_apellido.upper())
            time.sleep(0.5)
            
            if segundo_apellido:
                segundo_apellido_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vSegundoApellido']")
                segundo_apellido_input.clear()
                segundo_apellido_input.send_keys(segundo_apellido.upper())
                time.sleep(0.5)
            
            nombre_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.vNombres']")
            nombre_input.clear()
            nombre_input.send_keys(nombre.upper())
            time.sleep(0.5)
            
            logging.info(f"✓ Datos ingresados: {primer_apellido} {segundo_apellido} {nombre}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error al ingresar datos: {str(e)}")
            return False
    
    def cerrar_modal_error(self):
        """
        🎯 NUEVA FUNCIÓN: Busca y hace clic en el botón "Aceptar" del modal de error
        Retorna True si encontró y cerró el modal, False si no había modal
        """
        try:
            # Buscar el botón "Aceptar" en el modal
            # Probamos varios selectores posibles
            selectores_boton = [
                "//button[contains(text(), 'Aceptar')]",
                "//button[contains(text(), 'ACEPTAR')]",
                "//button[contains(@class, 'btn') and contains(text(), 'Aceptar')]",
                "//button[@type='button' and contains(text(), 'Aceptar')]",
                "//div[contains(@class, 'modal')]//button[contains(text(), 'Aceptar')]"
            ]
            
            for selector in selectores_boton:
                try:
                    boton_aceptar = WebDriverWait(self.driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    
                    if boton_aceptar.is_displayed():
                        logging.info("  🔘 Modal de error detectado, haciendo clic en 'Aceptar'...")
                        boton_aceptar.click()
                        time.sleep(0.5)
                        logging.info("  ✅ Modal cerrado exitosamente")
                        return True
                        
                except:
                    continue
            
            # Si llegamos aquí, no se encontró el modal
            return False
            
        except Exception as e:
            logging.debug(f"No se encontró modal de error: {str(e)}")
            return False
    
    def verificar_si_acerto_captcha(self):
        """
        Verifica si el CAPTCHA fue correcto
        Retorna True si acertó, False si falló
        """
        try:
            time.sleep(1.5)
            
            # Primero verificar si hay modal de error y cerrarlo
            if self.cerrar_modal_error():
                # Si había modal de error, significa que el CAPTCHA estaba incorrecto
                return False
            
            # Estrategia 1: Verificar si aparecieron resultados o tabla
            try:
                # Si aparece la tabla de resultados, el CAPTCHA fue correcto
                tabla = self.driver.find_elements(By.CSS_SELECTOR, ".ui-grid-canvas, [ui-grid-row]")
                if tabla:
                    logging.info("  ✅ CAPTCHA CORRECTO - Tabla de resultados visible")
                    return True
                
                # Si aparece mensaje de "No se encontraron registros", también es correcto
                no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
                if no_resultados:
                    logging.info("  ✅ CAPTCHA CORRECTO - Búsqueda completada (sin resultados)")
                    return True
            except:
                pass
            
            # Estrategia 2: Verificar si el input del CAPTCHA sigue visible
            try:
                captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.captcha']")
                if not captcha_input.is_displayed():
                    logging.info("  ✅ CAPTCHA CORRECTO - Input desapareció")
                    return True
            except:
                # Si el input desapareció, es señal de éxito
                logging.info("  ✅ CAPTCHA CORRECTO - Input no encontrado")
                return True
            
            # Si no hay señales claras de éxito, asumimos que falló
            return False
            
        except Exception as e:
            logging.warning(f"Error al verificar CAPTCHA: {str(e)}")
            return False
    
    def resolver_captcha_brute_force(self):
        """
        🔥 MÉTODO DE FUERZA BRUTA MEJORADO
        Prueba todas las respuestas de 0 a 18 hasta acertar
        Cierra automáticamente el modal de error en cada intento fallido
        """
        logging.info("="*60)
        logging.info("🎯 INICIANDO BRUTE FORCE CAPTCHA (0-18)")
        logging.info("🔘 Auto-Aceptar modal de error activado")
        logging.info("="*60)
        
        for respuesta in range(0, 19):  # 0 a 18
            try:
                logging.info(f"\n🔢 Probando respuesta: {respuesta}")
                
                # Ingresar respuesta
                captcha_input = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[ng-model='filter.captcha']"))
                )
                captcha_input.clear()
                time.sleep(0.3)
                captcha_input.send_keys(str(respuesta))
                time.sleep(0.3)
                
                # Hacer clic en buscar
                btn_consultar = self.wait.until(
                    EC.element_to_be_clickable((By.ID, "btnBuscar"))
                )
                self.driver.execute_script("arguments[0].click();", btn_consultar)
                
                # Esperar respuesta del servidor
                time.sleep(2)
                
                # Verificar si acertó (esta función ya incluye cerrar el modal)
                if self.verificar_si_acerto_captcha():
                    logging.info("="*60)
                    logging.info(f"🎉 ¡CAPTCHA RESUELTO! Respuesta correcta: {respuesta}")
                    logging.info("="*60)
                    self.capturar_screenshot("captcha_resuelto")
                    return True
                else:
                    logging.info(f"  ❌ Respuesta {respuesta} incorrecta, continuando...")
                    time.sleep(0.5)
            
            except Exception as e:
                logging.error(f"Error al probar respuesta {respuesta}: {str(e)}")
                # Intentar cerrar modal por si acaso
                self.cerrar_modal_error()
                time.sleep(1)
        
        logging.error("="*60)
        logging.error("❌ NO SE PUDO RESOLVER EL CAPTCHA")
        logging.error("Se probaron todas las respuestas de 0 a 18")
        logging.error("="*60)
        return False
    
    def verificar_resultados(self):
        """Verifica resultados de la búsqueda"""
        try:
            logging.info("\n📊 Verificando resultados...")
            time.sleep(3)
            
            # Verificar sin resultados
            no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
            if no_resultados:
                logging.info("ℹ️  No se encontraron resultados para la búsqueda")
                return 0
            
            # Buscar tabla de resultados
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
    
    def ver_detalles(self, index=0):
        """Abre detalles del resultado"""
        try:
            logging.info(f"\n🔍 Buscando botón 'Ver Detalle'...")
            time.sleep(2)
            
            # Probar diferentes selectores para el botón de detalles
            selectores = [
                "//button[contains(text(), 'Detalle')]",
                "//button[contains(text(), 'Ver')]",
                "//a[contains(text(), 'Detalle')]",
                "//button[contains(@ng-click, 'detalle')]",
                "//i[contains(@class, 'fa-search')]/parent::button"
            ]
            
            for selector in selectores:
                try:
                    botones = self.driver.find_elements(By.XPATH, selector)
                    if botones and index < len(botones):
                        logging.info(f"✓ Botón encontrado, abriendo detalles...")
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", botones[index])
                        time.sleep(0.5)
                        self.driver.execute_script("arguments[0].click();", botones[index])
                        time.sleep(3)
                        self.capturar_screenshot("detalles_abiertos")
                        return True
                except:
                    continue
            
            logging.warning("⚠️  No se encontraron botones de detalles")
            return False
                
        except Exception as e:
            logging.error(f"Error al abrir detalles: {str(e)}")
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
        """Ejecuta el proceso completo de búsqueda con BRUTE FORCE"""
        try:
            logging.info("\n" + "="*80)
            logging.info("🤖 INICIANDO RPA CON BRUTE FORCE CAPTCHA + AUTO-ACEPTAR")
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
            
            # 🔥 BRUTE FORCE CAPTCHA CON AUTO-ACEPTAR
            if not self.resolver_captcha_brute_force():
                logging.error("❌ No se pudo resolver el CAPTCHA con brute force")
                return None
            
            # Si llegamos aquí, el CAPTCHA ya fue resuelto y la búsqueda ejecutada
            num_resultados = self.verificar_resultados()
            
            if num_resultados > 0:
                self.ver_detalles(index=0)
            
            logging.info("\n" + "="*80)
            logging.info("✅ PROCESO COMPLETADO EXITOSAMENTE")
            logging.info("="*80 + "\n")
            
            return {
                "resultados": num_resultados,
                "estado": "exitoso"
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
    print("\n" + "="*60)
    print("🤖 RPA BOT CIP - VERSIÓN BRUTE FORCE + AUTO-ACEPTAR")
    print("   🔥 Resuelve CAPTCHA por fuerza bruta (0-18)")
    print("   🔘 Cierra automáticamente el modal de error")
    print("="*60 + "\n")
    
    print("Ingrese los datos para la búsqueda:\n")
    primer_apellido = input("Primer Apellido: ").strip()
    segundo_apellido = input("Segundo Apellido (opcional): ").strip()
    nombre = input("Nombre: ").strip()
    
    if not primer_apellido or not nombre:
        print("\n❌ Error: Primer Apellido y Nombre son obligatorios")
        return
    
    print(f"\n🔍 Buscando: {primer_apellido} {segundo_apellido} {nombre}")
    print("="*60)
    print("🎯 Estrategia: Probar respuestas 0-18 hasta acertar")
    print("🔘 Auto-cerrar modal de error en cada intento")
    print("⏱️  Tiempo estimado: 30-60 segundos")
    print("="*60 + "\n")
    
    input("Presiona ENTER para iniciar...")
    
    bot = RPABuscadorCIP(headless=False)
    
    resultado = bot.ejecutar_proceso_completo(
        primer_apellido=primer_apellido,
        segundo_apellido=segundo_apellido,
        nombre=nombre
    )
    
    if resultado:
        print("\n" + "="*60)
        print("✅ RESULTADO FINAL:")
        print("="*60)
        print(f"📊 Resultados encontrados: {resultado.get('resultados', 0)}")
        print(f"✅ Estado: {resultado.get('estado', 'desconocido')}")
        print("="*60 + "\n")
    else:
        print("\n" + "="*60)
        print("❌ No se pudo completar la búsqueda")
        print("="*60 + "\n")


if __name__ == "__main__":
    main()