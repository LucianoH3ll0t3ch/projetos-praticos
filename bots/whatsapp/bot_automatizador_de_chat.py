import customtkinter as ctk
import pyautogui as ptg
from tkinter import messagebox
import time
import random
from deep_translator import GoogleTranslator
import os

# Bot de automatizacao de chat sem bd
# Revisar e atualizar

tela = ctk.CTk()
tela.geometry('300x300')
pedir = ctk.CTkLabel(tela, text=" Voce esta logado no chrome ja?")
pedir.pack(pady=2)
confirma = ctk.CTkEntry(tela, placeholder_text="confirme com sim ou nao", width=200)
confirma.pack(pady=2)
def executar():
    if (confirma.get() == 'sim'):
        messagebox.showinfo('waiting', 'Aguarde um momento')
        time.sleep(10)
        """   pedir1 = ctk.CTkLabel(tela, text=" ja esta no login do diretor do crm? ja coloco nas nao lidas??")
        pedir1.pack(pady=2)
        confirma1 = ctk.CTkEntry(tela, placeholder_text="Veirique e confirme", width= 200)
        confirma1.pack(pady=2)"""
       
            #messagebox.showinfo("info", "more ok")
        espanish = ["Para hacer un deposito, haga clic en 'Deposito con 1 Clic', seleccione el metodo, ingrese el monto y haga clic en 'Pagar'. Si el deposito no se acredita en 24 horas, envie el recibo y el historial de depositos. Los retiros tardan entre 15 minutos y 7 dias. Envie el historial si supera 7 dias. Para confirmar el correo, vaya a 'Cuenta' > 'Mi Perfil' y haga clic en 'Enviar correo nuevamente'. Para otros problemas, envie una captura del error y su correo de registro.","Hola, ¿como puedo ayudarle? Para depositos, haga clic en 'Deposito con 1 Clic' en la esquina superior derecha, elija el metodo, ingrese el monto y haga clic en 'Pagar'. Los depositos pueden tardar hasta 24 horas en ser acreditados. Si tiene problemas, envie el recibo de pago y el historial de depositos. Los retiros pueden tardar de 15 minutos a 7 dias. Envie el historial de retiros si pasa de 7 dias. Confirme su correo en 'Cuenta' > 'Mi Perfil' haciendo clic en 'Enviar correo nuevamente'. Para bonos, necesita pasar por e
...