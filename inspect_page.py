#!/usr/bin/env python3
"""
Script para inspeccionar los elementos de la página CIP
Ayuda a identificar los IDs y selectores correctos
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import time

def inspeccionar_pagina():
    """Inspecciona la página para encontrar los elementos correctos"""
    
    print("\n🔍 INSPECCIONANDO PÁGINA CIP...")
    print("="*60)
    
    # Configurar navegador
    options = webdriver.ChromeOptions()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--start-maximized')
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    wait = WebDriverWait(driver, 20)
    
    try:
        # Navegar a la página
        print("\n📄 Navegando a la página...")
        driver.get("https://cipvirtual.cip.org.pe/sicecolegiacionweb/externo/consultaCol/#")
        time.sleep(5)
        
        print("✓ Página cargada\n")
        
        # Buscar todos los SELECT (dropdowns)
        print("="*60)
        print("🔽 DROPDOWNS (SELECT) ENCONTRADOS:")
        print("="*60)
        
        selects = driver.find_elements(By.TAG_NAME, "select")
        for i, select in enumerate(selects, 1):
            select_id = select.get_attribute("id")
            select_name = select.get_attribute("name")
            select_class = select.get_attribute("class")
            
            print(f"\n[{i}] SELECT:")
            print(f"    ID: {select_id}")
            print(f"    Name: {select_name}")
            print(f"    Class: {select_class}")
            
            # Obtener las opciones
            options_elements = select.find_elements(By.TAG_NAME, "option")
            print(f"    Opciones ({len(options_elements)}):")
            for opt in options_elements:
                value = opt.get_attribute("value")
                text = opt.text
                print(f"      - value='{value}' | text='{text}'")
        
        # Buscar todos los INPUT
        print("\n" + "="*60)
        print("📝 INPUTS ENCONTRADOS:")
        print("="*60)
        
        inputs = driver.find_elements(By.TAG_NAME, "input")
        for i, input_elem in enumerate(inputs, 1):
            input_id = input_elem.get_attribute("id")
            input_name = input_elem.get_attribute("name")
            input_type = input_elem.get_attribute("type")
            input_placeholder = input_elem.get_attribute("placeholder")
            
            if input_id or input_name:  # Solo mostrar inputs con ID o name
                print(f"\n[{i}] INPUT:")
                print(f"    ID: {input_id}")
                print(f"    Name: {input_name}")
                print(f"    Type: {input_type}")
                print(f"    Placeholder: {input_placeholder}")
        
        # Buscar botones
        print("\n" + "="*60)
        print("🔘 BOTONES ENCONTRADOS:")
        print("="*60)
        
        buttons = driver.find_elements(By.TAG_NAME, "button")
        for i, button in enumerate(buttons, 1):
            button_id = button.get_attribute("id")
            button_text = button.text
            button_class = button.get_attribute("class")
            
            print(f"\n[{i}] BUTTON:")
            print(f"    ID: {button_id}")
            print(f"    Text: {button_text}")
            print(f"    Class: {button_class}")
        
        # Buscar imágenes (CAPTCHA)
        print("\n" + "="*60)
        print("🖼️  IMÁGENES ENCONTRADAS:")
        print("="*60)
        
        images = driver.find_elements(By.TAG_NAME, "img")
        for i, img in enumerate(images, 1):
            img_id = img.get_attribute("id")
            img_src = img.get_attribute("src")
            img_alt = img.get_attribute("alt")
            
            if img_id or "captcha" in img_src.lower():
                print(f"\n[{i}] IMG:")
                print(f"    ID: {img_id}")
                print(f"    Src: {img_src[:80]}...")
                print(f"    Alt: {img_alt}")
        
        print("\n" + "="*60)
        print("✅ INSPECCIÓN COMPLETADA")
        print("="*60)
        
        # Guardar HTML de la página
        print("\n💾 Guardando HTML de la página...")
        with open("pagina_cip.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("✓ HTML guardado en: pagina_cip.html")
        
        # Tomar screenshot
        driver.save_screenshot("pagina_cip.png")
        print("✓ Screenshot guardado en: pagina_cip.png")
        
        # Mantener navegador abierto para inspección manual
        print("\n⏸️  El navegador permanecerá abierto 30 segundos para inspección manual...")
        time.sleep(30)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        
    finally:
        driver.quit()
        print("\n🔒 Navegador cerrado")


if __name__ == "__main__":
    inspeccionar_pagina()