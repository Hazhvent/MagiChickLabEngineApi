# 🌸 Anime Gen & LoRA Training API 🎨✨

API de alto rendimiento desarrollada en Python, diseñada para actuar como el motor central de un ecosistema de Inteligencia Artificial enfocado en:
1. **Generación de imágenes** de personajes femeninos estilo anime.
2. **Entrenamiento optimizado** de modelos LoRA (Low-Rank Adaptation).

---

## 🏗️ Arquitectura y Tecnologías

El proyecto aprovecha las librerías más avanzadas del ecosistema open-source de IA y sigue estándares modernos de desarrollo de APIs para garantizar velocidad, escalabilidad y una alta eficiencia en el uso de memoria (especialmente optimizada para GPUs de 8GB de VRAM como la RTX 4060):

*   💎 **Core:** **FastAPI (0.139.0)** y **Uvicorn (0.51.0)** para servir una API asíncrona robusta y de respuesta ultrarrápida.
*   🧠 **Motor Deep Learning:** **PyTorch (2.5.1+cu121)** con aceleración nativa para CUDA 12.1.
*   🎨 **Generación de Imágenes:** **Diffusers (0.36.0)** y **Transformers (4.46.0)** para la ejecución de pipelines de difusión estable.
*   ⚡ **Entrenamiento LoRA:** **PEFT (0.17.0)** y **Accelerate (1.14.0)** para realizar fine-tuning permitiendo la inyección de parámetros eficientes con bajo consumo de VRAM.
*   🗄️ **Gestión de Modelos:** **Safetensors (0.8.0)** para la carga ultrarrápida de pesos sin vulnerabilidades, y la integración directa con **HuggingFace Hub (0.36.2)**.
*   ✅ **Validación y Serialización:** **Pydantic (2.13.4)** para asegurar la integridad de las peticiones HTTP y respuestas.
*   🖼️ **Procesamiento Base:** **Pillow (12.2.0)**, **NumPy (2.2.6)** y **Torchvision** para operaciones directas sobre tensores de imagen.

---

## ⚙️ Guía de Instalación y Configuración del Entorno (RTX 4060)

Sigue estas instrucciones estrictamente para inicializar tu entorno y asegurar la comunicación correcta con los tensores de tu GPU.

### 0️⃣ Limpieza de Residuos (Opcional pero Esencial)
*Esencial si estás rehaciendo el entorno o solucionando problemas.* Elimina todas las carpetas de caché compilada para evitar conflictos con un `venv` anterior.
Ejecuta esto en PowerShell para borrarlas de golpe en todo el directorio del proyecto:

```powershell
Get-ChildItem -Path . -Filter "__pycache__" -Recurse | Remove-Item -Recurse -Force
```

### 1️⃣ Inicialización del Entorno
*Solo necesario la primera vez o tras borrar la carpeta virtual.*

```powershell
# Crear el entorno virtual con Python
python -m venv venv

# Otorgar permisos de ejecución en Windows (Solo si PowerShell da error al activar)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

# Activar el entorno virtual en la terminal
.\venv\Scripts\Activate.ps1
# Nota: Verifica que aparezca el indicador "(venv)" al inicio de la línea de la terminal.
```

### 2️⃣ Instalar el Motor de la Gráfica (Conexión con CUDA)
Instalar PyTorch y TorchVision apuntando a los servidores oficiales con soporte para **CUDA 12.1**:

```powershell
pip install torch==2.5.1+cu121 torchvision==0.20.1+cu121 --index-url https://download.pytorch.org/whl/cu121
```

### 3️⃣ Actualización de Herramientas de Sistema
Asegurar que el gestor de paquetes de Python esté en su última versión para evitar errores de dependencias:

```powershell
python -m pip install --upgrade pip
```

### 4️⃣ Instalar las Dependencias del Proyecto
Instalar en bloque todo el ecosistema y librerías declaradas en el `requirements.txt`:

```powershell
pip install -r requirements.txt
```

### 5️⃣ Configurar el Hardware
Establecer el uso por defecto de la GPU mediante la interfaz de HuggingFace Accelerate para optimizar los 8GB de VRAM:

```powershell
accelerate config default
```

### 6️⃣ Levantar la API (Modo Desarrollo)
Iniciar el servidor de FastAPI con auto-recarga activa, ideal para la fase de desarrollo o debug:

```powershell
uvicorn main:app --reload
```
