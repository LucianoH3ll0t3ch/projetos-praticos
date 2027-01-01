import pyautogui
import time

# Configuração do FailSafe
pyautogui.FAILSAFE = True        # ← Ativado por padrão
# pyautogui.FAILSAFE = False     # ← Desativado (não recomendado)

print("Script iniciado. Mova o mouse para o canto superior esquerdo para parar.")

try:
    for i in range(100):
        print(f"Iteração {i+1} - Movendo mouse...")
        
        # Movimento lento para você conseguir testar
        pyautogui.moveTo(500, 500, duration=2)
        pyautogui.click()
        pyautogui.moveTo(800, 600, duration=2)
        
        time.sleep(1)

except pyautogui.FailSafeException:
    print("\n❌ FailSafe ativado! Script parado pelo usuário.")
except KeyboardInterrupt:
    print("\nScript interrompido com Ctrl+C")