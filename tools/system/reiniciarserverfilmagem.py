import pyautogui as ptg
import time
import os

# Configurações via variáveis de ambiente (NÃO commitar credenciais!)
ANYDESK_ID = os.environ.get("ANYDESK_SERVER_ID", "412190473")
BAT_PATH = os.environ.get("FILMAGEM_BAT_PATH", r"C:\Limber\Servidor de fotos\Fechar Integrador.bat")
EXE_PATH = os.environ.get("FILMAGEM_EXE_PATH", r"C:\Limber\Servidor de fotos\ServerVendaFotos.exe")
CLICK_X = int(os.environ.get("ANYDESK_CLICK_X", "683"))
CLICK_Y = int(os.environ.get("ANYDESK_CLICK_Y", "487"))
CLICK2_X = int(os.environ.get("ANYDESK_CLICK2_X", "614"))
CLICK2_Y = int(os.environ.get("ANYDESK_CLICK2_Y", "470"))

ptg.PAUSE = 2
ptg.press("win")
ptg.write("anydesk")
time.sleep(1)
ptg.press("enter")
time.sleep(2)
ptg.press("/")
time.sleep(1)
ptg.press("backspace")
time.sleep(1)
ptg.write(ANYDESK_ID)
ptg.press("enter")
ptg.click(CLICK_X, CLICK_Y)
time.sleep(1)
# clica na tela do anydesk pra abrir o executar
ptg.click(CLICK2_X, CLICK2_Y)
# desliga o server da filmagem
ptg.hotkey("win", "r")
ptg.write(BAT_PATH)
ptg.press("enter")
time.sleep(1)
# inicia o server da filmagem
ptg.hotkey("win", "r")
ptg.write(EXE_PATH)
ptg.press("enter")
ptg.alert("Feito! Agora feche o AnyDesk do seu PC com a conexão do TI.")
