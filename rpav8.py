#!/usr/bin/env python3
"""
RPA Bot CIP - VERSIÓN OPTIMIZADA CON ESTADÍSTICAS
Prueba respuestas en orden de mayor probabilidad según análisis de 500 imágenes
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
    
    # 🎯 ORDEN OPTIMIZADO basado en análisis de 500 imágenes
    # Las respuestas están ordenadas de mayor a menor frecuencia
    ORDEN_RESPUESTAS = [
        3,   # 11.80% - La más frecuente
        1,   #  9.60%
        5,   #  8.40%
        2,   #  8.40%
        8,   #  7.00%
        7,   #  7.00%
        11,  #  6.60%
        4,   #  6.60%
        0,   #  5.80%
        6,   #  5.20%
        9,   #  5.00%
        10,  #  4.20%
        12,  #  4.20%
        15,  #  3.20%
        13,  #  2.60%
        14,  #  1.60%
        16,  #  1.20%
        17,  #  1.00%
        18   #  0.60%
    ]
    
    def __init__(self, headless=False):
        self.url = "https://cipvirtual.cip.org.pe/sicecolegiacionweb/externo/consultaCol/#"
        self.driver = None
        self.wait = None
        self.headless = headless
        logging.info("="*70)
        logging.info("🎯 RPA Bot CIP - VERSIÓN OPTIMIZADA CON ESTADÍSTICAS")
        logging.info("📊 Basado en análisis de 500 imágenes CAPTCHA")
        logging.info("="*70)
        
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
        🎯 Busca y hace clic en el botón "Aceptar" del modal de error
        Retorna True si encontró y cerró el modal, False si no había modal
        """
        try:
            # Buscar el botón "Aceptar" en el modal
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
                        logging.info("  🔘 Modal de error detectado, cerrando...")
                        boton_aceptar.click()
                        time.sleep(0.5)
                        return True
                        
                except:
                    continue
            
            return False
            
        except Exception as e:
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
                return False
            
            # Verificar si aparecieron resultados o tabla
            try:
                tabla = self.driver.find_elements(By.CSS_SELECTOR, ".ui-grid-canvas, [ui-grid-row]")
                if tabla:
                    logging.info("  ✅ CAPTCHA CORRECTO - Tabla de resultados visible")
                    return True
                
                no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
                if no_resultados:
                    logging.info("  ✅ CAPTCHA CORRECTO - Búsqueda completada (sin resultados)")
                    return True
            except:
                pass
            
            # Verificar si el input del CAPTCHA desapareció
            try:
                captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[ng-model='filter.captcha']")
                if not captcha_input.is_displayed():
                    logging.info("  ✅ CAPTCHA CORRECTO - Input desapareció")
                    return True
            except:
                logging.info("  ✅ CAPTCHA CORRECTO - Input no encontrado")
                return True
            
            return False
            
        except Exception as e:
            logging.warning(f"Error al verificar CAPTCHA: {str(e)}")
            return False
    
    def resolver_captcha_optimizado(self):
        """
        🚀 MÉTODO OPTIMIZADO CON ESTADÍSTICAS
        Prueba respuestas en orden de mayor probabilidad
        Basado en análisis de 500 imágenes CAPTCHA
        """
        logging.info("="*70)
        logging.info("🎯 INICIANDO CAPTCHA SOLVER OPTIMIZADO")
        logging.info("📊 Orden basado en frecuencias estadísticas:")
        logging.info("   Top 3: [3]=11.8%, [1]=9.6%, [5]=8.4%")
        logging.info("="*70)
        
        intentos = 0
        
        for respuesta in self.ORDEN_RESPUESTAS:
            intentos += 1
            try:
                # Mostrar probabilidad acumulada
                probabilidad_acumulada = {
                    1: "11.8%", 2: "21.4%", 3: "29.8%", 4: "38.2%",
                    5: "45.2%", 6: "52.2%", 7: "58.8%", 8: "65.4%",
                    9: "71.2%", 10: "76.4%", 11: "81.4%", 12: "85.6%",
                    13: "89.8%", 14: "93.0%", 15: "95.6%", 16: "97.2%",
                    17: "98.4%", 18: "99.4%", 19: "100.0%"
                }
                
                logging.info(f"\n🔢 Intento {intentos}/19 → Probando: {respuesta} (Prob. acum: {probabilidad_acumulada[intentos]})")
                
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
                
                # Verificar si acertó
                if self.verificar_si_acerto_captcha():
                    logging.info("="*70)
                    logging.info(f"🎉 ¡CAPTCHA RESUELTO EN {intentos} INTENTOS!")
                    logging.info(f"✅ Respuesta correcta: {respuesta}")
                    logging.info(f"📊 Eficiencia: {probabilidad_acumulada[intentos]} de probabilidad cubierta")
                    logging.info("="*70)
                    self.capturar_screenshot("captcha_resuelto")
                    return True
                else:
                    logging.info(f"  ❌ Incorrecto, continuando...")
                    time.sleep(0.5)
            
            except Exception as e:
                logging.error(f"Error al probar respuesta {respuesta}: {str(e)}")
                self.cerrar_modal_error()
                time.sleep(1)
        
        logging.error("="*70)
        logging.error("❌ NO SE PUDO RESOLVER EL CAPTCHA")
        logging.error(f"Se probaron todas las 19 respuestas en orden optimizado")
        logging.error("="*70)
        return False
    
    def verificar_resultados(self):
        """Verifica resultados de la búsqueda"""
        try:
            logging.info("\n📊 Verificando resultados...")
            time.sleep(3)
            
            no_resultados = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No se encontraron registros')]")
            if no_resultados:
                logging.info("ℹ️  No se encontraron resultados para la búsqueda")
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
    
    def ver_detalles(self, index=0):
        """Hace clic en el número CIP para abrir detalles completos"""
        try:
            logging.info(f"\n🔍 Buscando número CIP para hacer clic...")
            time.sleep(2)
            
            # Estrategia 1: Buscar por el número CIP en la columna CIP
            selectores_cip = [
                "//td[contains(@class, 'ui-grid-cell')]//a[contains(@href, '#')]",  # Links en celdas
                "//div[contains(@class, 'ui-grid-cell-contents')]//a",  # Links en contenido de celdas
                "//a[contains(text(), '100') or contains(text(), '10')]",  # Números CIP (empiezan con 1)
                "//td[@class='ng-scope']//a",  # Links en celdas ng-scope
                "//div[@class='ui-grid-cell-contents ng-scope']//a"  # Contenido específico de grid
            ]
            
            for selector in selectores_cip:
                try:
                    enlaces = self.driver.find_elements(By.XPATH, selector)
                    if enlaces and index < len(enlaces):
                        enlace = enlaces[index]
                        numero_cip = enlace.text.strip()
                        
                        if numero_cip:  # Si tiene texto visible
                            logging.info(f"✓ Número CIP encontrado: {numero_cip}")
                            logging.info(f"  📌 Haciendo clic en el CIP...")
                            
                            # Scroll al elemento
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", enlace)
                            time.sleep(0.5)
                            
                            # Click con JavaScript (más confiable)
                            self.driver.execute_script("arguments[0].click();", enlace)
                            time.sleep(3)
                            
                            logging.info("  ✅ Detalles abiertos exitosamente")
                            self.capturar_screenshot("detalles_completos")
                            return True
                except Exception as e:
                    logging.debug(f"Selector {selector} falló: {e}")
                    continue
            
            # Estrategia 2: Buscar el ícono de lupa (Ver Detalle) como fallback
            logging.info("⚠️  Número CIP no encontrado, probando botón Ver Detalle...")
            selectores_boton = [
                "//button[contains(@ng-click, 'detalle')]",
                "//i[contains(@class, 'fa-search')]/parent::button",
                "//button[contains(text(), 'Detalle')]"
            ]
            
            for selector in selectores_boton:
                try:
                    botones = self.driver.find_elements(By.XPATH, selector)
                    if botones and index < len(botones):
                        logging.info(f"✓ Botón Ver Detalle encontrado")
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", botones[index])
                        time.sleep(0.5)
                        self.driver.execute_script("arguments[0].click();", botones[index])
                        time.sleep(3)
                        self.capturar_screenshot("detalles_abiertos")
                        return True
                except:
                    continue
            
            logging.warning("⚠️  No se pudo abrir los detalles")
            self.capturar_screenshot("error_ver_detalles")
            return False
                
        except Exception as e:
            logging.error(f"Error al abrir detalles: {str(e)}")
            self.capturar_screenshot("error_ver_detalles")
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
    print("\n" + "="*70)
    print("🤖 RPA BOT CIP - VERSIÓN OPTIMIZADA CON IA")
    print("="*70)
    print("📊 ESTRATEGIA INTELIGENTE:")
    print("   • Basada en análisis de 500 imágenes CAPTCHA")
    print("   • Orden optimizado por frecuencia de aparición")
    print("   • Top 3 respuestas cubren el 29.8% de casos")
    print("   • Top 10 respuestas cubren el 76.4% de casos")
    print("="*70)
    print("\n🎯 ORDEN DE PRUEBA:")
    print("   1º → 3  (11.8%)  |  2º → 1  (9.6%)   |  3º → 5  (8.4%)")
    print("   4º → 2  (8.4%)   |  5º → 8  (7.0%)   |  6º → 7  (7.0%)")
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
    print("⚡ Tiempo estimado: 15-30 segundos (optimizado)")
    print("🎯 Probabilidad de resolver en 5 intentos: ~45%")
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
        print(f"✅ Estado: {resultado.get('estado', 'desconocido')}")
        print("="*70 + "\n")
    else:
        print("\n" + "="*70)
        print("❌ No se pudo completar la búsqueda")
        print("="*70 + "\n")


if __name__ == "__main__":
    main()