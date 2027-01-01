import pyautogui as ptg
import time

ptg.PAUSE=2
ptg.press("win")
ptg.write("anydesk")
time.sleep(1)
ptg.press("enter")
time.sleep(2)
ptg.press( "/")
time.sleep(1)
ptg.press("backspace")
time.sleep(1)
ptg.write("412190473")
ptg.press("enter")
ptg.click(683,487)
time.sleep(1)
#clica na tela do anydesk pra abrir o executar
ptg.click(614,470)
#desliga o server da filmagem
ptg.hotkey("win", "r")
ptg.write("C:\Limber\Servidor de fotos\Fechar Integrador.bat")
ptg.press("enter")
time.sleep(1)
#inicia o server da filmagem
ptg.hotkey("win", "r")
ptg.write("C:\Limber\Servidor de fotos\ServerVendaFotos.exe")
ptg.press("enter")
ptg.alert("Feito Agora feche o anydesk do seu pc com a conexão do ti.")