# WSGI Configuration for PythonAnywhere
# Este archivo debe ser copiado en la configuración WSGI de tu cuenta

import sys
import os

# Agregar la ruta de tu proyecto
path = '/home/tuusuario/agora_app'  # Cambiar 'tuusuario' por tu username
if path not in sys.path:
    sys.path.append(path)

# Importar la aplicación
from app import app as application

if __name__ == "__main__":
    application.run()
