# monitor_wifi_completo.py
import time
import datetime
import socket
import threading
import requests
import json
import os
import platform
from scapy.all import ARP, Ether, srp
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

# ===================== CONFIGURAÇÕES =====================
TELEGRAM_TOKEN = "SEU_TOKEN_AQUI"
TELEGRAM_CHAT_ID = "SEU_CHAT_ID_AQUI"

JSON_FILE = "ips_monitorados.json"

class MonitorWiFiCompleto:
    def __init__(self):
        self.dispositivos_conhecidos = set()
        self.status_ips = {}
        self.status_macs = {}
        self.log_file = "log_dispositivos_wifi.txt"
        self.running = True
        self.ultimo_relatorio = datetime.date.today()
        
        # Carrega dados do JSON
        self.dados = self.carregar_json()
        self.ips_monitorados = self.dados.get("ips", [])
        self.macs_monitorados = self.dados.get("macs", [])
        
        # Interface
        self.root = tk.Tk()
        self.root.title("🚀 Monitor WiFi Completo (IP + MAC) + Telegram")
        self.root.geometry("1220x850")
        
        tk.Label(self.root, text="Monitor WiFi Avançado (IP + MAC)", 
                font=("Arial", 18, "bold")).pack(pady=10)

        self.info_label = tk.Label(self.root, text="", font=("Arial", 10))
        self.info_label.pack()

        # Tabela
        columns = ("IP", "MAC", "Hostname", "Fabricante", "Status")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=12)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=200)
        self.tree.pack(pady=8, padx=10, fill="both", expand=True)

        # === Painel de Controle ===
        control_frame = tk.LabelFrame(self.root, text="Gerenciar Monitoramento", padx=10, pady=10)
        control_frame.pack(fill="x", padx=10, pady=8)

        # IP
        tk.Label(control_frame, text="IP:").grid(row=0, column=0, sticky="w")
        self.ip_entry = tk.Entry(control_frame, width=22)
        self.ip_entry.grid(row=0, column=1, padx=5)
        tk.Button(control_frame, text="➕ Add IP", command=self.adicionar_ip).grid(row=0, column=2, padx=5)

        # MAC
        tk.Label(control_frame, text="MAC:").grid(row=1, column=0, sticky="w", pady=5)
        self.mac_entry = tk.Entry(control_frame, width=22)
        self.mac_entry.grid(row=1, column=1, padx=5)
        tk.Button(control_frame, text="➕ Add MAC", command=self.adicionar_mac).grid(row=1, column=2, padx=5)

        tk.Button(control_frame, text="💾 Salvar Tudo", command=self.salvar_json).grid(row=2, column=1, pady=8)

        # Log
        self.log_text = scrolledtext.ScrolledText(self.root, height=12)
        self.log_text.pack(pady=10, padx=10, fill="both", expand=True)

        # Botões
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=8)
        tk.Button(btn_frame, text="🔄 Atualizar Agora", command=self.atualizar_scan).pack(side="left", padx=5)
        tk.Button(btn_frame, text="📊 Relatório", command=self.gerar_relatorio).pack(side="left", padx=5)
        tk.Button(btn_frame, text="🛑 Parar", command=self.parar, bg="#d9534f", fg="white").pack(side="left", padx=5)

        self.status_bar = tk.Label(self.root, text="Iniciando...", relief="sunken", anchor="w")
        self.status_bar.pack(side="bottom", fill="x")

    def tocar_som(self, tipo="connect"):
        try:
            if platform.system() == "Windows":
                import winsound
                winsound.Beep(900 if tipo == "connect" else 600, 300)
            else:
                freq = 900 if tipo == "connect" else 500
                os.system(f'play -q -n synth 0.3 sine {freq} 2>/dev/null || echo -e "\a"')
        except:
            print('\a', end='', flush=True)

    def log(self, mensagem):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        texto = f"[{timestamp}] {mensagem}\n"
        self.log_text.insert(tk.END, texto)
        self.log_text.see(tk.END)
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(texto)

    def carregar_json(self):
        if os.path.exists(JSON_FILE):
            try:
                with open(JSON_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return {"ips": [], "macs": []}
        return {"ips": [], "macs": []}

    def salvar_json(self):
        try:
            dados = {
                "ips": self.ips_monitorados,
                "macs": self.macs_monitorados
            }
            with open(JSON_FILE, "w", encoding="utf-8") as f:
                json.dump(dados, f, indent=4)
            self.log("💾 IPs e MACs salvos com sucesso!")
            return True
        except Exception as e:
            self.log(f"❌ Erro ao salvar JSON: {e}")
            return False

    def adicionar_ip(self):
        ip = self.ip_entry.get().strip()
        if ip and ip not in self.ips_monitorados:
            self.ips_monitorados.append(ip)
            self.log(f"✅ IP adicionado: {ip}")
            messagebox.showinfo("Sucesso", f"IP {ip} adicionado!")
            self.ip_entry.delete(0, tk.END)
        else:
            messagebox.showwarning("Aviso", "IP inválido ou já existe.")

    def adicionar_mac(self):
        mac = self.mac_entry.get().strip().upper()
        if mac and mac not in self.macs_monitorados:
            self.macs_monitorados.append(mac)
            self.log(f"✅ MAC adicionado: {mac}")
            messagebox.showinfo("Sucesso", f"MAC {mac} adicionado!")
            self.mac_entry.delete(0, tk.END)
        else:
            messagebox.showwarning("Aviso", "MAC inválido ou já existe.")

    def get_hostname(self, ip):
        try:
            return socket.gethostbyaddr(ip)[0]
        except:
            return "Desconhecido"

    def get_manufacturer(self, mac):
        prefix = mac.upper().replace(":", "")[:6]
        fabricantes = {
            "00:1A:2B": "Apple", "3C:06:30": "Apple", "F0:18:98": "Apple",
            "DC:A6:32": "Samsung", "B8:27:EB": "Raspberry Pi",
            "00:50:56": "VMware", "00:15:5D": "Microsoft"
        }
        return fabricantes.get(prefix, "Desconhecido")

    def enviar_telegram(self, mensagem):
        if TELEGRAM_TOKEN == "SEU_TOKEN_AQUI":
            return False
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            requests.post(url, json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": mensagem,
                "parse_mode": "HTML"
            }, timeout=10)
            return True
        except:
            return False

    def scan_network(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()

            ip_range = f"{local_ip.rsplit('.', 1)[0]}.1/24"
            self.info_label.config(text=f"Escaneando: {ip_range}")

            arp = ARP(pdst=ip_range)
            ether = Ether(dst="ff:ff:ff:ff:ff:ff")
            result = srp(ether/arp, timeout=4, verbose=False)[0]

            ips_online = {received.psrc for _, received in result}
            macs_online = {received.hwsrc.upper() for _, received in result}

            dispositivos_atuais = []
            for _, received in result:
                ip = received.psrc
                mac = received.hwsrc.upper()
                dispositivos_atuais.append({
                    'IP': ip,
                    'MAC': mac,
                    'Hostname': self.get_hostname(ip),
                    'Fabricante': self.get_manufacturer(mac)
                })

            # === Monitoramento por IP ===
            for ip in self.ips_monitorados:
                status_atual = ip in ips_online
                if ip not in self.status_ips:
                    self.status_ips[ip] = status_atual
                    continue
                if status_atual != self.status_ips[ip]:
                    msg = f"✅ <b>CONECTOU</b>" if status_atual else f"❌ <b>DESCONECTOU</b>"
                    msg += f"\nIP: {ip}\nHora: {datetime.datetime.now().strftime('%H:%M:%S')}"
                    self.log(f"{'✅' if status_atual else '❌'} {ip} {'CONECTOU' if status_atual else 'DESCONECTOU'}")
                    self.tocar_som("connect" if status_atual else "disconnect")
                    self.enviar_telegram(msg)
                    self.status_ips[ip] = status_atual

            # === Monitoramento por MAC ===
            for mac in self.macs_monitorados:
                status_atual = mac in macs_online
                if mac not in self.status_macs:
                    self.status_macs[mac] = status_atual
                    continue
                if status_atual != self.status_macs[mac]:
                    msg = f"✅ <b>CONECTOU (MAC)</b>" if status_atual else f"❌ <b>DESCONECTOU (MAC)</b>"
                    msg += f"\nMAC: {mac}\nHora: {datetime.datetime.now().strftime('%H:%M:%S')}"
                    self.log(f"{'✅' if status_atual else '❌'} MAC {mac} {'CONECTOU' if status_atual else 'DESCONECTOU'}")
                    self.tocar_som("connect" if status_atual else "disconnect")
                    self.enviar_telegram(msg)
                    self.status_macs[mac] = status_atual

            return dispositivos_atuais

        except Exception as e:
            self.log(f"Erro no scan: {e}")
            return []

    def atualizar_tabela(self, dispositivos):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for dev in dispositivos:
            self.tree.insert("", "end", values=(
                dev['IP'], dev['MAC'], dev['Hostname'], dev['Fabricante'], "✅ Online"
            ))

    def gerar_relatorio(self):
        hoje = datetime.date.today()
        filename = f"relatorio_wifi_{hoje}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"RELATÓRIO WIFI - {hoje}\n")
            f.write(f"IPs Monitorados : {self.ips_monitorados}\n")
            f.write(f"MACs Monitorados: {self.macs_monitorados}\n")
        self.log(f"📊 Relatório gerado: {filename}")
        messagebox.showinfo("Relatório", f"Salvo como: {filename}")

    def scan_loop(self):
        while self.running:
            dispositivos = self.scan_network()
            self.root.after(0, lambda d=dispositivos: self.atualizar_tabela(d))
            self.root.after(0, lambda: self.status_bar.config(
                text=f"Último scan: {datetime.datetime.now().strftime('%H:%M:%S')} | Dispositivos: {len(dispositivos)}"))
            
            if datetime.date.today() != self.ultimo_relatorio:
                self.gerar_relatorio()
                self.ultimo_relatorio = datetime.date.today()
            
            time.sleep(20)

    def atualizar_scan(self):
        threading.Thread(target=lambda: self.atualizar_tabela(self.scan_network()), daemon=True).start()

    def parar(self):
        self.salvar_json()
        self.running = False
        self.log("🛑 Monitor encerrado.")
        self.root.quit()

    def run(self):
        self.log("🚀 Monitor WiFi Completo (IP + MAC) iniciado")
        self.log(f"Carregados {len(self.ips_monitorados)} IPs e {len(self.macs_monitorados)} MACs")
        
        if TELEGRAM_TOKEN == "SEU_TOKEN_AQUI":
            self.log("⚠️ Telegram não configurado!")
        
        threading.Thread(target=self.scan_loop, daemon=True).start()
        self.root.mainloop()


# ===================== EXECUÇÃO =====================
if __name__ == "__main__":
    print("🚀 Iniciando Monitor WiFi Completo (IP + MAC)...")
    print(f"Sistema: {platform.system()}")
    print("Execute com privilégios elevados (sudo / Administrador)")
    
    app = MonitorWiFiCompleto()
    app.run()