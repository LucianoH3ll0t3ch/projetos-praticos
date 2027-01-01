# monitor_wifi_avancado.py - DUPLICATA LEGADA
# ⚠️ ESTE ARQUIVO É UMA DUPLICATA DE tools/monitor/monitor.py
# Mantido apenas para referência histórica.
# Use: tools/monitor/monitor.py (versão mais completa com Telegram)

import time
import datetime
import socket
import os
import threading
from scapy.all import ARP, Ether, srp
import tkinter as tk
from tkinter import ttk, scrolledtext

class MonitorWiFi:
    def __init__(self):
        self.dispositivos_conhecidos = set()
        self.log_file = "log_dispositivos_wifi.txt"
        self.running = True
        
        # Interface Gráfica
        self.root = tk.Tk()
        self.root.title("🚀 Monitor WiFi Avançado")
        self.root.geometry("1000x700")
        
        # Título
        title = tk.Label(self.root, text="Monitor de Dispositivos na Rede WiFi", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # Informações
        self.info_label = tk.Label(self.root, text="Carregando...", font=("Arial", 10))
        self.info_label.pack(pady=5)
        
        # Treeview (Tabela)
        columns = ("IP", "MAC", "Hostname", "Fabricante", "Status")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=180)
        
        self.tree.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Área de Log
        self.log_text = scrolledtext.ScrolledText(self.root, height=10)
        self.log_text.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Botões
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=8)
        
        tk.Button(btn_frame, text="🔄 Atualizar Agora", command=self.atualizar_scan).pack(side="left", padx=5)
        tk.Button(btn_frame, text="🛑 Parar Monitor", command=self.parar).pack(side="left", padx=5)
        
        self.status_bar = tk.Label(self.root, text="Iniciando...", relief="sunken", anchor="w")
        self.status_bar.pack(side="bottom", fill="x")

    def log(self, mensagem):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        texto = f"[{timestamp}] {mensagem}\n"
        self.log_text.insert(tk.END, texto)
        self.log_text.see(tk.END)
        
        # Salvar no arquivo
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(texto)

    def get_hostname(self, ip):
        """Tenta descobrir o nome do dispositivo"""
        try:
            return socket.gethostbyaddr(ip)[0]
        except:
            return "Desconhecido"

    def get_manufacturer(self, mac):
        mac_prefix = mac.upper().replace(":", "")[:6]
        fabricantes = {
            "00:1A:2B": "Apple", "3C:06:30": "Apple", "F0:18:98": "Apple",
            "DC:A6:32": "Samsung", "B8:27:EB": "Raspberry Pi",
            "00:50:56": "VMware", "00:15:5D": "Microsoft", "74:83:C2": "Intel"
        }
        return fabricantes.get(mac_prefix, "Desconhecido")

    def scan_network(self):
        try:
            # Detecta IP local
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            ip_range = f"{local_ip.rsplit('.', 1)[0]}.1/24"
            self.info_label.config(text=f"Escaneando rede: {ip_range}")
            
            arp = ARP(pdst=ip_range)
            ether = Ether(dst="ff:ff:ff:ff:ff:ff")
            packet = ether/arp
            
            result = srp(packet, timeout=4, verbose=False)[0]
            
            dispositivos_atuais = []
            
            for _, received in result:
                ip = received.psrc
                mac = received.hwsrc
                hostname = self.get_hostname(ip)
                fabricante = self.get_manufacturer(mac)
                
                dispositivos_atuais.append({
                    'IP': ip,
                    'MAC': mac,
                    'Hostname': hostname,
                    'Fabricante': fabricante
                })
                
                # Detecta novo dispositivo
                if mac not in self.dispositivos_conhecidos:
                    self.dispositivos_conhecidos.add(mac)
                    self.log(f"🆕 NOVO DISPOSITIVO DETECTADO: {ip} - {hostname} ({fabricante})")
                    # Notificação na interface
                    self.root.after(0, lambda: self.status_bar.config(
                        text=f"🔔 Novo dispositivo: {ip} - {hostname}"))
            
            return dispositivos_atuais
            
        except Exception as e:
            self.log(f"Erro no scan: {e}")
            return []

    def atualizar_tabela(self, dispositivos):
        # Limpa tabela
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for dev in dispositivos:
            self.tree.insert("", "end", values=(
                dev['IP'],
                dev['MAC'],
                dev['Hostname'],
                dev['Fabricante'],
                "✅ Online"
            ))

    def scan_loop(self):
        while self.running:
            dispositivos = self.scan_network()
            self.root.after(0, lambda: self.atualizar_tabela(dispositivos))
            self.root.after(0, lambda: self.status_bar.config(
                text=f"Último scan: {datetime.datetime.now().strftime('%H:%M:%S')} | Dispositivos: {len(dispositivos)}"))
            time.sleep(20)  # Atualiza a cada 20 segundos

    def atualizar_scan(self):
        threading.Thread(target=self.scan_network_thread, daemon=True).start()

    def scan_network_thread(self):
        dispositivos = self.scan_network()
        self.root.after(0, lambda: self.atualizar_tabela(dispositivos))

    def parar(self):
        self.running = False
        self.log("Monitor encerrado pelo usuário.")
        self.root.quit()

    def run(self):
        self.log("🚀 Monitor WiFi iniciado")
        threading.Thread(target=self.scan_loop, daemon=True).start()
        self.root.mainloop()


# ===================== EXECUÇÃO =====================
if __name__ == "__main__":
    print("Iniciando Monitor WiFi Avançado...")
    print("É necessário executar como Administrador (Windows)")
    monitor = MonitorWiFi()
    monitor.run()