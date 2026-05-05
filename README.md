# Pest Flyer - Generador de Nombres para Mascotas con IA

**Pest Flyer** es una aplicación innovadora diseñada para ayudar a los dueños de mascotas a encontrar el nombre perfecto mediante el poder de la Inteligencia Artificial. El sistema combina una interfaz moderna, un backend robusto y flujos de automatización inteligentes para ofrecer sugerencias personalizadas basadas en las características de cada animal.

---

## 🚀 Tecnologías Utilizadas

El proyecto emplea un stack tecnológico moderno para garantizar escalabilidad y una experiencia de usuario fluida:

*   **Frontend:** React con TypeScript y Tailwind CSS para una interfaz reactiva y estilizada.
*   **Backend:** Django (Python) encargado de la lógica de negocio y la gestión de datos.
*   **Automatización/IA:** n8n para la orquestación de flujos de trabajo y la integración con modelos de lenguaje (LLMs) para la generación de nombres.
*   **Blockchain (Opcional/Seguridad):** Integración con Solana para la verificación de autenticidad de documentos y certificados de mascotas.

---

## 🛠️ Características Principales

*   **Generación Inteligente:** Algoritmos de IA que analizan especie, raza, color y personalidad para sugerir nombres únicos.
*   **Filtros Personalizados:** Permite ajustar los resultados según el género, longitud del nombre o temática (mitología, cine, naturaleza, etc.).
*   **Historial de Búsquedas:** Almacenamiento local o en base de datos de los nombres generados favoritos.
*   **Certificados de Autenticidad:** Uso de tecnología Solana para emitir comprobantes digitales sobre el origen del nombre o registros de la mascota.

---

## 📦 Instalación y Configuración

### Requisitos Previos
*   Node.js (v18+)
*   Python (v3.10+)
*   Docker (recomendado para n8n)

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/pest-flyer.git
cd pest-flyer
```

### 2. Configuración del Backend (Django)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### 3. Configuración del Frontend (React)
```bash
cd frontend
npm install
npm run dev
```

### 4. Configuración de n8n
1.  Importar el archivo de flujo `.json` ubicado en la carpeta `/workflows`.
2.  Configurar las credenciales de la API de OpenAI o el modelo de IA preferido.
3.  Activar el webhook para recibir peticiones desde el backend de Django.

---

## 🛡️ Estructura del Proyecto

*   `/frontend`: Código fuente de la aplicación React.
*   `/backend`: API REST construida con Django.
*   `/workflows`: Definiciones de los flujos de automatización en n8n.
*   `/blockchain`: Scripts y smart contracts relacionados con la red Solana.

---

## 📧 Contacto

Desarrollado por **Breiner Stiven Parra Cortés**. Si tienes dudas o sugerencias, no dudes en contactarme a través de mis redes profesionales.
