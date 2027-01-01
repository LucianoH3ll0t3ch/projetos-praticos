import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import time
from datetime import datetime
import platform

# Lista de dispositivos
devices = [
    {"ip": "168.172.20.71", "nome": "1° PC Filmagem"},
    {"ip": "168.172.20.26", "nome": "2° PC Filmagem"},
    {"ip": "168.172.20.26", "nome": "3° PC Filmagem"},
    {"ip": "168.172.22.147", "nome": "PC Compras (Almoxarifado)"},
    {"ip": "168.172.23.20", "nome": "PC 1 Filmagem Loja BC"},
    {"ip": "168.172.21.137", "nome": "PC 2 Filmagem Loja BC"},
    {"ip": "168.172.20.148", "nome": "PC Caixa 302 BC"},
    {"ip": "168.172.20.229", "nome": "Caixa PDV 301 BC"},
    {"ip": "168.172.21.20", "nome": "Bilheteria BC"},
    {"ip": "168.172.21.75", "nome": "Biologia Anl. Amb"},
    {"ip": "168.172.20.211", "nome": "Caixa Bilheteria"},
    {"ip": "168.172.20.120", "nome": "Dispositivo Extra 1"},
    {"ip": "168.172.20.143", "nome": "Caixa Bilheteria"},
    {"ip": "168.172.23.245", "nome": "Fiscal Caixa Clevelaine"},
]

class MonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Monitor de Dispositivos - Rede")
        self.root.geometry("1000x700")
        self.root.configure(bg='#1E1E1E')
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_dark_style()
        
        self.create_widgets()
        self.status = {}
        self.running = True
        
        # Detecta se é Windows
        self.is_windows = platform.system() == "Windows"
        
        threading.Thread(target=self.monitor_loop, daemon=True).start()

    def configure_dark_style(self):
        self.style.configure("TFrame", background="#1E1E1E")
        self.style.configure("TLabel", background="#1E1E1E", foreground="#FFFFFF")
        self.style.configure("Treeview", background="#2D2D2D", foreground="#FFFFFF", fieldbackground="#2D2D2D")
        self.style.configure("Treeview.Heading", background="#333333", foreground="#FFFFFF")
        self.style.map("Treeview", background=[('selected', '#4A4A4A')])

    def create_widgets(self):
        title = tk.Label(self.root, text="MONITOR DE DISPOSITIVOS", 
                        font=("Arial", 18, "bold"), bg='#1E1E1E', fg='#00FF88')
        title.pack(pady=15)

        frame = ttk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("nome", "ip", "status", "ultimo_check")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=20)
        
        self.tree.heading("nome", text="Dispositivo")
        self.tree.heading("ip", text="IP")
        self.tree.heading("status", text="Status")
        self.tree.heading("ultimo_check", text="Última Verificação")
        
        self.tree.column("nome", width=280)
        self.tree.column("ip", width=140)
        self.tree.column("status", width=100)
        self.tree.column("ultimo_check", width=180)
        
        self.tree.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=15)

        ttk.Button(btn_frame, text="🔄 Atualizar Agora", command=self.manual_refresh).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Parar Monitoramento", command=self.stop_monitor).pack(side="left", padx=10)

        self.footer = tk.Label(self.root, text=f"Monitoramento automático (Windows) - a cada 30 segundos", 
                              bg='#1E1E1E', fg='#888888')
        self.footer.pack(pady=5)

    def ping(self, ip):
        try:
            if self.is_windows:
                # Versão para Windows
                result = subprocess.run(
                    ["ping", "-n", "1", "-w", "2000", ip],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=4
                )
            else:
                # Versão para Linux/Mac
                result = subprocess.run(
                    ["ping", "-c", "1", "-W", "2", ip],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=3
                )
            return result.returncode == 0
        except:
            return False

    def update_device(self, device):
        ip = device["ip"]
        nome = device["nome"]
        is_up = self.ping(ip)
        now = datetime.now().strftime("%H:%M:%S")

        status_text = "✅ Online" if is_up else "❌ Offline"
        status_color = "#00FF88" if is_up else "#FF4444"

        # Atualiza item existente
        for item in self.tree.get_children():
            if self.tree.item(item)['values'][1] == ip:
                self.tree.item(item, values=(nome, ip, status_text, now))
                if not is_up:
                    self.tree.item(item, tags=("offline",))
                return

        # Insere novo item
        item = self.tree.insert("", "end", values=(nome, ip, status_text, now))
        if not is_up:
            self.tree.item(item, tags=("offline",))

        # Alerta se o dispositivo caiu
        if ip in self.status and self.status[ip]["status"] and not is_up:
            self.root.after(0, lambda: self.show_alert(device))

        self.status[ip] = {"status": is_up, "last_check": now}

    def monitor_loop(self):
        while self.running:
            for device in devices:
                if not self.running:
                    break
                self.root.after(0, lambda d=device: self.update_device(d))
                time.sleep(0.4)
            time.sleep(25)

    def manual_refresh(self):
        threading.Thread(target=self.refresh_all, daemon=True).start()

    def refresh_all(self):
        for device in devices:
            self.root.after(0, lambda d=device: self.update_device(d))
            time.sleep(0.3)

    def show_alert(self, device):
        messagebox.showwarning(
            "⚠️ DISPOSITIVO CAIU!",
            f"ALERTA CRÍTICO\n\n"
            f"Dispositivo offline:\n\n"
            f"📍 {device['nome']}\n"
            f"🔗 IP: {device['ip']}\n\n"
            f"Verifique imediatamente!"
        )

    def stop_monitor(self):
        self.running = False
        self.footer.config(text="Monitoramento parado pelo usuário")
        messagebox.showinfo("Parado", "O monitoramento foi interrompido.")

if __name__ == "__main__":
    root = tk.Tk()
    app = MonitorApp(root)
    root.mainloop()