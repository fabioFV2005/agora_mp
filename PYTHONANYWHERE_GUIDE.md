# 🚀 Guía de Despliegue en PythonAnywhere - NutriKinesis

## 📋 Pasos para Subir tu Proyecto a PythonAnywhere

### 1. 📁 Preparar Archivos Locales
Asegúrate de tener estos archivos en tu proyecto:
- `app.py` (servidor principal)
- `requirements.txt` (dependencias)
- `wsgi.py` (configuración WSGI)
- `templates/index.html` (interfaz)

### 2. 🌐 Crear Cuenta en PythonAnywhere
1. Ve a https://www.pythonanywhere.com/
2. Crea una cuenta gratuita
3. Anota tu username (será importante)

### 3. 📤 Subir Archivos
**Opción A: Upload por Web Interface**
1. Ve a "Files" en tu dashboard
2. Crea carpeta: `/home/tuusuario/agora_app/`
3. Sube todos los archivos del proyecto

**Opción B: Git (Recomendado)**
```bash
# En la consola de PythonAnywhere
cd /home/tuusuario/
git clone [tu-repositorio]
# o crear carpeta y subir archivos manualmente
```

### 4. 🐍 Configurar Entorno Virtual
En la consola de PythonAnywhere:
```bash
# Crear entorno virtual
python3.9 -m venv /home/tuusuario/.virtualenvs/nutrikinesis

# Activar entorno
source /home/tuusuario/.virtualenvs/nutrikinesis/bin/activate

# Instalar dependencias
cd /home/tuusuario/agora_app
pip install -r requirements.txt
```

### 5. ⚙️ Configurar Web App
1. Ve a "Web" en tu dashboard
2. Click "Add a new web app"
3. Selecciona "Manual Configuration"
4. Elige Python 3.9
5. Configura:

**Source Code:**
```
/home/tuusuario/agora_app
```

**Working Directory:**
```
/home/tuusuario/agora_app
```

**WSGI Configuration File:**
Edita `/var/www/tuusuario_pythonanywhere_com_wsgi.py`:
```python
import sys
import os

# Agregar ruta del proyecto
path = '/home/tuusuario/agora_app'
if path not in sys.path:
    sys.path.append(path)

# Activar entorno virtual
activate_this = '/home/tuusuario/.virtualenvs/nutrikinesis/bin/activate_this.py'
with open(activate_this) as file_:
    exec(file_.read(), dict(__file__=activate_this))

# Importar aplicación
from app import app as application

if __name__ == "__main__":
    application.run()
```

### 6. 🔧 Configurar Variables de Entorno
En la pestaña "Files", edita `/home/tuusuario/.bashrc`:
```bash
export FLASK_ENV=production
export PORT=5000
```

### 7. 📊 Configurar Archivos Estáticos (Opcional)
Si tienes archivos CSS/JS adicionales:
- URL: `/static/`
- Directory: `/home/tuusuario/agora_app/static/`

### 8. 🔄 Recargar Web App
1. Ve a la pestaña "Web"
2. Click "Reload tuusuario.pythonanywhere.com"

### 9. ✅ Probar la Aplicación
Tu aplicación estará disponible en:
```
https://tuusuario.pythonanywhere.com
```

## 🐛 Solución de Problemas Comunes

### Error de MediaPipe
```bash
# Si MediaPipe falla, prueba:
pip install --upgrade pip
pip install mediapipe --no-deps
pip install opencv-python-headless
```

### Error de Socket.IO
```bash
# Asegúrate de tener la versión correcta:
pip install flask-socketio==5.3.6
pip install python-socketio==5.9.0
```

### Logs de Error
Para ver errores:
1. Ve a "Web" → "Log files"
2. Revisa "Error log"
3. Revisa "Server log"

## 📝 Notas Importantes

### Limitaciones Cuenta Gratuita:
- 1 web app
- 512MB espacio
- Tiempo CPU limitado
- Sin WebSockets (requiere cuenta paga)

### Para WebSockets (Cuenta Paga):
Si necesitas funcionalidad completa de WebSockets, considera:
1. Actualizar a cuenta pagada ($5/mes)
2. Usar alternativas como Heroku o DigitalOcean

### Optimizaciones:
- MediaPipe puede ser pesado para cuenta gratuita
- Considera reducir resolución de video
- Usa `opencv-python-headless` en lugar de `opencv-python`

## 🔧 Configuración Alternativa (Sin WebSockets)

Si quieres una versión que funcione en cuenta gratuita sin WebSockets, modifica `app.py`:

```python
# Comenta estas líneas:
# from flask_socketio import SocketIO, emit
# socketio = SocketIO(app, cors_allowed_origins="*")

# Y cambia el final por:
if __name__ == '__main__':
    app.run(debug=False)  # Sin SocketIO
```

## 📱 Testing Local vs Producción

**Local:**
```bash
python app.py
# http://localhost:5000
```

**Producción:**
```
https://tuusuario.pythonanywhere.com
```

## 🎯 Checklist Final

- [ ] Archivos subidos correctamente
- [ ] Entorno virtual creado e instalado
- [ ] WSGI configurado
- [ ] Variables de entorno establecidas
- [ ] Web app recargada
- [ ] Probado en navegador
- [ ] MediaPipe funcionando
- [ ] Agora WebRTC conectando

¡Tu proyecto NutriKinesis estará listo para tu defensa de grado! 🎓

---
**Contacto de Soporte:**
- Dashboard PythonAnywhere: https://www.pythonanywhere.com/user/tuusuario/
- Documentación: https://help.pythonanywhere.com/

¡Éxito con tu proyecto de grado! 🚀
