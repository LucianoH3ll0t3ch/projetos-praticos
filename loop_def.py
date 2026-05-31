import time
import pyautogui as ptg
ptg.PAUSE=1
ptg.hotkey('win', 'r')

ptg.write("cmd")
ptg.press("enter")
ptg.PAUSE=2

ptg.write("ipconfig /flushdns")
ptg.press("enter")
ptg.write("exit")
ptg.press("enter")
ptg.alert("AUTOMAÇÃO FINALIZADA")

