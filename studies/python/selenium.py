from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time

# Configurações
options = Options()
options.add_argument("--start-maximized")
# options.add_argument("--headless")  # Sem interface gráfica

driver = webdriver.Chrome(options=options)

try:
    driver.get("https://www.google.com")
    print(driver.title)
finally:
    driver.quit()  # Sempre feche o driver!