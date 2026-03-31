import os
import sys
import threading
import webview
import time # <-- Idagdag ito
from waitress import serve
from django.core.wsgi import get_wsgi_application

PROJECT_NAME = 'HR_FileManagement' # Palitan ng pangalan ng project mo

def start_server():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', f'{PROJECT_NAME}.settings')
    application = get_wsgi_application()
    serve(application, host='127.0.0.1', port=8000)

if __name__ == '__main__':
    # Fix para laging mahanap ng exe ang tamang folder
    if getattr(sys, 'frozen', False):
        os.chdir(os.path.dirname(sys.executable))

    server_thread = threading.Thread(target=start_server)
    server_thread.daemon = True
    server_thread.start()

    # MAGHINTAY NG 3 SECONDS BAGO BUKSAN ANG WINDOW
    time.sleep(3) 

    webview.create_window('201Files', 'http://127.0.0.1:8000', width=1024, height=768)
    webview.start()