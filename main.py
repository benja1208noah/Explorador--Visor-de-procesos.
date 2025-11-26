import tkinter as tk
from tkinter import ttk, messagebox
import psutil
import win32gui
import win32process
import configparser
import os
import sys

# --- Configuración ---
config = configparser.ConfigParser()
config_path = 'config.ini'

if not os.path.exists(config_path):
    messagebox.showerror("Error", "No se encontró el archivo config.ini en la carpeta del programa.")
    sys.exit()

config.read(config_path)

if 'General' not in config:
    messagebox.showerror("Error", "El archivo config.ini no contiene la sección [General].")
    sys.exit()

update_interval = int(config.get('General', 'update_interval', fallback=3))
show_system = config.get('General', 'show_system_processes', fallback='yes') == 'yes'

# --- Funciones ---
def guardar_config():
    """Guarda el valor actualizado en config.ini"""
    config.set('General', 'show_system_processes', 'yes' if show_system else 'no')
    with open(config_path, 'w') as f:
        config.write(f)

def obtener_aplicaciones_visibles():
    ventanas = []
    def enum_ventanas(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
            pid = win32process.GetWindowThreadProcessId(hwnd)[1]
            try:
                proc = psutil.Process(pid)
                ventanas.append({
                    "pid": pid,
                    "nombre_proceso": proc.name(),
                    "titulo_ventana": win32gui.GetWindowText(hwnd)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    win32gui.EnumWindows(enum_ventanas, None)
    return ventanas

def listar_procesos():
    # Limpiar Treeviews
    for i in tree_apps.get_children():
        tree_apps.delete(i)
    for i in tree_sistema.get_children():
        tree_sistema.delete(i)
    
    # --- Aplicaciones visibles ---
    for app in obtener_aplicaciones_visibles():
        tree_apps.insert('', 'end', values=(app['pid'], app['nombre_proceso'], app['titulo_ventana']))
    
    # --- Procesos del sistema y otros ---
    system_users = [
        None, '',
        'SYSTEM',
        'NT AUTHORITY\\SYSTEM',
        'NT AUTHORITY\\LOCAL SERVICE',
        'NT AUTHORITY\\NETWORK SERVICE',
        'TrustedInstaller'
    ]

    system_executables = [
        'csrss.exe', 'wininit.exe', 'winlogon.exe',
        'services.exe', 'lsass.exe', 'smss.exe',
        'svchost.exe', 'explorer.exe'
    ]

    for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_info']):
        username = proc.info['username']

        if not show_system:
            if username in system_users:
                continue
            if proc.info['name'] in system_executables:
                continue

        tree_sistema.insert('', 'end', values=(
            proc.info['pid'],
            proc.info['name'],
            f"{proc.info['cpu_percent']}%",
            f"{proc.info['memory_info'].rss / (1024*1024):.2f} MB"
        ))

    root.after(update_interval * 1000, listar_procesos)

def terminar_proceso(treeview):
    selected = treeview.selection()
    if not selected:
        messagebox.showwarning("Atención", "Selecciona un proceso para terminar.")
        return
    for sel in selected:
        pid = int(treeview.item(sel)['values'][0])
        try:
            psutil.Process(pid).terminate()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo terminar el proceso {pid}: {e}")

def toggle_system_processes():
    global show_system
    show_system = not show_system
    guardar_config()
    listar_procesos()
    btn_toggle_system.config(text="Ocultar Procesos del Sistema" if show_system else "Mostrar Procesos del Sistema")


# --- Interfaz ---
root = tk.Tk()
root.title("Explorador de Procesos - Secciones")
root.geometry("900x600")

# --- Sección Aplicaciones Visibles ---
lbl_apps = tk.Label(root, text="Aplicaciones Visibles", font=("Arial", 12, "bold"))
lbl_apps.pack(pady=5)

tree_apps = ttk.Treeview(root, columns=("PID", "Proceso", "Ventana"), show="headings")
tree_apps.heading("PID", text="PID")
tree_apps.heading("Proceso", text="Nombre del Proceso")
tree_apps.heading("Ventana", text="Título de la Ventana")
tree_apps.pack(fill='both', expand=True, padx=10, pady=5)

btn_terminar_apps = tk.Button(root, text="Terminar Aplicación", command=lambda: terminar_proceso(tree_apps))
btn_terminar_apps.pack(pady=5)

# --- Toggle para procesos del sistema ---
btn_toggle_system = tk.Button(root,
                              text="Ocultar Procesos del Sistema" if show_system else "Mostrar Procesos del Sistema",
                              command=toggle_system_processes)
btn_toggle_system.pack(pady=10)

# --- Sección Procesos del Sistema ---
lbl_sistema = tk.Label(root, text="Procesos del Sistema y Otros", font=("Arial", 12, "bold"))
lbl_sistema.pack(pady=5)

tree_sistema = ttk.Treeview(root, columns=("PID", "Proceso", "CPU", "Memoria"), show="headings")
tree_sistema.heading("PID", text="PID")
tree_sistema.heading("Proceso", text="Nombre del Proceso")
tree_sistema.heading("CPU", text="CPU %")
tree_sistema.heading("Memoria", text="Memoria (MB)")
tree_sistema.pack(fill='both', expand=True, padx=10, pady=5)

btn_terminar_sistema = tk.Button(root, text="Terminar Proceso", command=lambda: terminar_proceso(tree_sistema))
btn_terminar_sistema.pack(pady=5)

listar_procesos()
root.mainloop()
