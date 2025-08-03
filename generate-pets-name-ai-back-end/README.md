### 📁 Backend – `README.md` (Django)

```markdown
# 🐾 Pet Name Generator - Backend

Este es el backend del proyecto **Generador de Nombres para Mascotas**, desarrollado con **Django + Django REST Framework**. Recibe datos de entrada, se comunica con Gemini (IA de Google) y devuelve una lista de nombres sugeridos.

## 🚀 Tecnologías usadas

- Python 3.11+
- Django 4.x
- Django REST Framework
- Gemini AI (API externa de Google)
- n8n (para automatización y conexión con Gemini)
- CORS Headers

## 📦 Instalación

1. Clona el repositorio:
   ```bash
   git clone https://github.com/Brin29/generate-pets-name-ai-back-end.git
   cd petname-generator-backend
   ```

2. Crea un entonor virtual:
  ```
    python -m venv .venv
    .venv/Scripts/Activate
  ```

3. Instala las dependencias:
  pip install -r requirements.txt

4. Configurar variables de entorno

  ```
    SECRET_KEY=''your secret key'
    DEBUG=True
    EMAIL_HOST_USER='your email host'
    EMAIL_HOST_PASSWORD='your email host password'
    GOOGLE_CLIENT_ID='your google client id'
    GOOGLE_CLIENT_SECRET='your google client secret'
    SOCIAL_PASSWORD='your google social password'
    SQL_USER='your sql user'
    SQL_PASSWORD='your sql password'
  ```

5. Ejecuta migraciones y corre el servidor:

  ```
    python manage.py migrate
    python manage.py runserver
  ```

