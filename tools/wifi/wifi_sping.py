import os
import time
import subprocess
import requests
import threading
from datetime import datetime
from scapy.all import ARP, Ether, srp
import tkinter as tk

# Validacao de configuracao
if not os.environ.get("TELEGRAM_BOT_TOKEN"):
    print("AVISO: TELEGRAM_BOT_TOKEN nao configurado - notificacoes desabilitadas")
if not os.environ.get("TELEGRAM_CHAT_ID"):
    print("AVISO: TELEGRAM_CHAT_ID nao configurado - notificacoes desabilitadas")
from tkinter import ttk, messagebox, scrolledtext

# ================== CONFIGURAÇÕES ==================
INTERFACE = "wlan0"                    # Altere conforme sua interface (Linux) ou "Wi-Fi" no Windows
IP_RANGE = "192.168.1.1/24"            # Faixa da sua rede

DISPOSITIVOS_IMPORTANTES = {
    "192.168.1.100": "PC do Luciano",
    "192.168.1.101": "Notebook",
    "192.168.1.150": "Impressora",
    # Adicione mais dispositivos aqui
}

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

INTERVALO_SCAN = 15
ARQUIVO_CONHECIDOS = "dispositivos_conhecidos.txt"

# ===================================================

class MonitorRedeGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Monitor de Rede WiFi - Luciano")
        self.root.geometry("920x680")
        self.root.configure(bg="#1e1e1e")
        
        self.monitorando = False
        self.thread = None
        self.conhecidos = self.carregar_conhecidos()
        
        self.setup_styles()
        self.create_widgets()
        
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#1e1e1e")
        style.configure("TLabel", background="#1e1e1e", foreground="#ffffff")
        style.configure("Accent.TButton", background="#00aa00", foreground="white")
        
    def create_widgets(self):
        # Título
        title = tk.Label(self.root, text="🔍 Monitor de Rede WiFi", 
                        font=("Arial", 18, "bold"), bg="#1e1e1e", fg="#00ff88")
        title.pack(pady=10)
        
        # Status
        self.frame_status = tk.Frame(self.root, bg="#1e1e1e")
        self.frame_status.pack(fill="x", padx=20, pady=5)
        
        tk.Label(self.frame_status, text="Status:", bg="#1e1e1e", fg="#ffffff", font=("Arial", 11)).pack(side="left")
        self.label_status = tk.Label(self.frame_status, text="Parado", bg="#1e1e1e", 
                                   fg="#ff4444", font=("Arial", 12, "bold"))
        self.label_status.pack(side="left", padx=10)
        
        # Botões
        btn_frame = tk.Frame(self.root, bg="#1e1e1e")
        btn_frame.pack(pady=8)
        
        self.btn_start = ttk.Button(btn_frame, text="▶ Iniciar Monitoramento", 
                                  command=self.toggle_monitoramento, style="Accent.TButton")
        self.btn_start.pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="🔄 Scan Manual", command=self.scan_manual).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Limpar Log", command=self.limpar_log).pack(side="left", padx=5)
        
        # Dispositivos Importantes
        tk.Label(self.root, text="Dispositivos Importantes", bg="#1e1e1e", 
                fg="#00ddff", font=("Arial", 12, "bold")).pack(anchor="w", padx=20, pady=(15,0))
        
        self.tree = ttk.Treeview(self.root, columns=("IP", "Nome", "Status"), show="headings", height=7)
        self.tree.heading("IP", text="IP")
        self.tree.heading("Nome", text="Nome")
        self.tree.heading("Status", text="Status")
        self.tree.column("IP", width=130)
        self.tree.column("Nome", width=220)
        self.tree.column("Status", width=120)
        self.tree.pack(padx=20, pady=5, fill="x")
        
        # Log
        tk.Label(self.root, text="Log de Eventos", bg="#1e1e1e", fg="#00ddff", 
                font=("Arial", 12, "bold")).pack(anchor="w", padx=20, pady=(10,0))
        
        self.log_text = scrolledtext.ScrolledText(self.root, height=16, bg="#2d2d2d", 
                                                fg="#ffffff", font=("Consolas", 10))
        self.log_text.pack(padx=20, pady=5, fill="both", expand=True)
        
        self.log("Sistema iniciado. Clique em 'Iniciar Monitoramento'.", "info")
        
    def log(self, mensagem, tipo="info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        cor = "#ffffff"
        if tipo == "erro": cor = "#ff4444"
        elif tipo == "sucesso": cor = "#00ff88"
        elif tipo == "novo": cor = "#ffaa00"
        
        self.log_text.insert(tk.END, f"[{timestamp}] {mensagem}\n", tipo)
        self.log_text.see(tk.END)
        
    def atualizar_status(self, texto, cor):
        self.label_status.config(text=texto, fg=cor)
        
    def carregar_conhecidos(self):
        if os.path.exists(ARQUIVO_CONHECIDOS):
            with open(ARQUIVO_CONHECIDOS, "r") as f:
                return set(line.strip() for line in f if line.strip())
        return set()
    
    def salvar_conhecido(self, ip):
        if ip not in self.conhecidos:
            with open(ARQUIVO_CONHECIDOS, "a") as f:
                f.write(ip + "\n")
            self.conhecidos.add(ip)
    
    def enviar_telegram(self, mensagem):
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            payload = {"chat_id": TELEGRAM_CHAT_ID, "text": mensagem, "parse_mode": "Markdown"}
            requests.post(url, json=payload, timeout=8)
        except:
            pass
    
    def ping(self, ip):
        try:
            param = "-n" if os.name == 'nt' else "-c"
            timeout_flag = "-W" if os.name != 'nt' else "-w"
            comando = ["ping", param, "1", timeout_flag, "1", ip]
            result = subprocess.run(comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=2)
            return result.returncode == 0
        except:
            return False
    
    def scan_rede(self):
        try:
            arp = ARP(pdst=IP_RANGE)
            ether = Ether(dst="ff:ff:ff:ff:ff:ff")
            result = srp(ether/arp, timeout=3, verbose=0)[0]
            return {received.psrc: received.hwsrc for sent, received in result}
        except:
            return {}
    
    def atualizar_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for ip, nome in DISPOSITIVOS_IMPORTANTES.items():
            status = "✅ Online" if self.ping(ip) else "❌ Offline"
            self.tree.insert("", "end", values=(ip, nome, status))
    
    def monitor_loop(self):
        while self.monitorando:
            try:
                self.atualizar_status("Monitorando...", "#00ff88")
                
                # Scan da rede completa
                dispositivos = self.scan_rede()
                ips_atuais = set(dispositivos.keys())
                
                # Detectar novos dispositivos
                novos = ips_atuais - self.conhecidos
                for ip in novos:
                    if ip in DISPOSITIVOS_IMPORTANTES:  # Ignora se já é importante
                        continue
                    nome = DISPOSITIVOS_IMPORTANTES.get(ip, "Dispositivo Novo")
                    msg = f"🆕 *Novo dispositivo conectado!*\nIP: `{ip}`\nNome: {nome}"
                    self.log(f"🆕 Novo dispositivo: {ip}", "novo")
                    self.enviar_telegram(msg)
                    self.salvar_conhecido(ip)
                
                # Atualiza interface
                self.root.after(0, self.atualizar_treeview)
                
            except Exception as e:
                self.log(f"Erro durante scan: {e}", "erro")
            
            time.sleep(INTERVALO_SCAN)
    
    def toggle_monitoramento(self):
        if not self.monitorando:
            self.monitorando = True
            self.btn_start.config(text="⏹ Parar Monitoramento")
            self.log("🚀 Monitoramento iniciado...", "sucesso")
            
            self.thread = threading.Thread(target=self.monitor_loop, daemon=True)
            self.thread.start()
        else:
            self.monitorando = False
            self.btn_start.config(text="▶ Iniciar Monitoramento")
            self.log("⏹ Monitoramento parado pelo usuário.", "info")
            self.atualizar_status("Parado", "#ff4444")
    
    def scan_manual(self):
        if self.monitorando:
            self.log("🔄 Realizando scan manual...", "info")
            dispositivos = self.scan_rede()
            self.root.after(0, self.atualizar_treeview)
            self.log("✅ Scan manual concluído.", "sucesso")
        else:
            messagebox.showwarning("Aviso", "Inicie o monitoramento primeiro!")
    
    def limpar_log(self):
        self.log_text.delete(1.0, tk.END)
    
    def run(self):
        self.root.mainloop()


# ================== INICIAR ==================
if __name__ == "__main__":
    if os.name != 'nt' and os.geteuid() != 0:
        print("⚠️  Execute com privilégios:")
        print("   sudo python3 monitor_rede_gui.py")
        exit(1)
    
    app = MonitorRedeGUI()
    app.run()