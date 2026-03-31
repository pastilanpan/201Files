import os
import sys
import threading
import webbrowser
import time
import tkinter as tk
from waitress import serve

# --- PYINSTALLER PATH FIX ---
# This ensures Django finds files when compiled into an exe
if getattr(sys, 'frozen', False):
    base_dir = os.path.dirname(sys.executable)
    os.chdir(base_dir)
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

# Add the project directory to sys.path
sys.path.insert(0, base_dir)

def start_django_server():
    # Replace 'myproject' with the actual name of your Django project folder containing wsgi.py
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HR_FileManagement.settings') 
    from HR_FileManagement.wsgi import application
    
    # Start waitress server
    serve(application, host='127.0.0.1', port=8000)

if __name__ == '__main__':
    # 1. Start Django in a background thread
    server_thread = threading.Thread(target=start_django_server)
    server_thread.daemon = True  # Daemon threads die when the main thread dies
    server_thread.start()

    # 2. Give the server a second to start, then open the browser
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:8000')

    # 3. Create a tiny control window
    root = tk.Tk()
    root.title("201File Launcher")
    root.geometry("250x100")
    
    label = tk.Label(root, text="201File is running in your browser.\nClose this window to stop the app.")
    label.pack(pady=10)
    
    btn = tk.Button(root, text="Stop App", command=root.destroy)
    btn.pack()

    # This keeps the script running until the user closes the Tkinter window
    root.mainloop()
    
    # Exit completely
    sys.exit(0)