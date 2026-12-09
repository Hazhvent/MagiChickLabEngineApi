# 🖌️ MagiChickLabEngine™ API 🎨💫

Motor de generación y experimentación desarrollado en **Python + FastAPI**, diseñado para actuar como el núcleo de inferencia y pruebas del ecosistema **MagiChickLab™** (optimizado para GPUs de **8 GB de VRAM**, como la **NVIDIA RTX 4060**). Esta solución nace como un proyecto nuevo para centralizar, estandarizar y acelerar la generación y prueba de personajes —con soporte para estilos **anime**, **cómic** y **reales**— utilizando **Stable Diffusion 1.5** y adaptadores **LoRA**, manteniendo un flujo limpio y controlado en memoria:

1. **Generación individual (`txt2img`)**: Crea imágenes individuales a partir de prompts, parámetros del modelo y banderas de configuración.
2. **Edición / re-renderizado (`img2img`)**: Recibe una imagen base (`UploadFile`) y un payload JSON, valida el formato (`RGB`) y re-renderiza/actualiza la imagen según el prompt y la configuración.
3. **Pruebas de estrés por complexión (`overweight_stress_test`)**: Genera un lote de imágenes de prueba para observar la evolución de los distintos tipos de sobrepeso en un mismo modelo.
4. **Pruebas de estrés por estilo (`style_stress_test`)**: Genera un lote de imágenes de prueba para comparar el comportamiento de un mismo prompt a través de los modelos disponibles.

```text
[1. Entrada HTTP]        [2. Validación & Router]     [3. Caso de Uso]
  📥 JSON / Multipart ──►  🧭 TaskHandler + Pydantic ──► ⚙️ UseCase + Pipeline
                                                                  │
                                                                  ▼
[6. Respuesta API]       [5. Persistencia / Disco]    [4. Inferencia GPU]
  📤 JSON / Resultado ◄──  💾 FileManager / Cuotas   ◄── 🎨 SD 1.5 + LoRAs (CUDA)

```

---

# 🏗️ 1. Arquitectura

El proyecto está organizado por capas (`core`, `application`, `infrastructure`) con el punto de entrada en `main.py`, además de carpetas locales de trabajo (`assets/`, `outputs/`, `venv/`) excluidas del control de versiones mediante `.gitignore`.

```text
MagiChickLabEngineAPI/
├── 📂 application/
│   ├── 📂 configuration/
│   │   └── 📄 api_configuration.py
│   ├── 📂 endpoints/
│   │   ├── 📄 base_api_handler.py
│   │   └── 📄 task_handler.py
│   ├── 📂 pipeline/
│   │   ├── 📂 behaviors/
│   │   │   ├── 📄 protocol_handler.py
│   │   │   └── 📄 validation_handler.py
│   │   └── 📂 middlewares/
│   │       └── 📄 global_exception_handler.py
│   └── 📂 usecases/
│       ├── 📄 generate_image.py
│       ├── 📄 overweight_stress_test.py
│       ├── 📄 style_stress_test.py
│       └── 📄 update_image.py
├── 📂 assets/
├── 📂 core/
│   ├── 📂 constants/
│   │   ├── 📂 api/
│   │   ├── 📂 messages/
│   │   └── 📂 task/
│   ├── 📂 dto/
│   ├── 📂 exceptions/
│   ├── 📂 interfaces/
│   └── 📂 utils/
├── 📂 infrastructure/
│   ├── 📄 engine_builder.py
│   ├── 📄 error_handling.py
│   ├── 📄 file_manager.py
│   ├── 📄 image_generator.py
│   ├── 📄 model_registry.py
│   ├── 📄 prompt_processor.py
│   └── 📄 recipe_manager.py
├── 📂 outputs/
├── 📂 venv/
├── 📄 .gitignore
├── 📄 main.py
├── 📄 README.md
└── 📄 requirements.txt

```

---

# 📊 2. Tecnologías

| Categoría | Tecnología / Librería | Versión | Propósito |
| --- | --- | --- | --- |
| ⚡ **Core API** | **FastAPI** | `0.139.0` | Framework web asíncrono para exponer endpoints, validación y documentación interactiva. |
| 🚀 **ASGI Server** | **Uvicorn** | `0.51.0` | Servidor ASGI de alto rendimiento para ejecutar la aplicación en desarrollo y producción. |
| 🧠 **Motor Deep Learning** | **PyTorch** | `2.5.1+cu121` | Motor de cómputo tensorial con aceleración nativa para GPU mediante **CUDA 12.1**. |
| 🖼️ **Visión / Tensores** | **Torchvision** | `0.20.1+cu121` | Utilidades y transformaciones de visión compatibles con PyTorch y CUDA 12.1. |
| 🎨 **Difusión Estable** | **Diffusers** | `0.36.0` | Pipelines de generación (`txt2img`, `img2img`) y schedulers como `dpmsolver++`. |
| 🤗 **Modelos y Hub** | **Transformers** | `4.46.0` | Encoders de texto y componentes del pipeline de difusión estable. |
| ⚡ **Adaptadores LoRA** | **PEFT** | `0.17.0` | Carga, aplicación y descarga de adaptadores LoRA con bajo consumo de memoria. |
| 🔧 **Aceleración / VRAM** | **Accelerate** | `1.14.0` | Configuración y optimización de ejecución en hardware/GPU (RTX 4060 8 GB VRAM). |
| 🗄️ **Pesos Seguros** | **Safetensors** | `0.8.0` | Formato seguro y rápido para cargar pesos de modelos base y adaptadores. |
| 🌐 **Repositorio HF** | **HuggingFace Hub** | `0.36.2` | Descarga y gestión de recursos y modelos desde Hugging Face. |
| ✅ **Validación** | **Pydantic** | `2.13.4` | Validación estricta de esquemas de entrada/salida y serialización de datos. |
| 🧩 **Imágenes** | **Pillow** | `12.2.0` | Apertura, conversión (`RGB`) y guardado (`PNG`) de imágenes. |
| 🔢 **Cálculo Numérico** | **NumPy** | `2.2.6` | Operaciones numéricas y manejo de arreglos sobre imágenes y tensores. |

---

# 🔌 3. Endpoints Disponibles (`TaskHandler`)

Los endpoints de tareas se exponen desde `application/endpoints/task_handler.py` bajo el grupo configurado en `EndpointsRoutes.TASKS_GROUP_PREFIX` (`EndpointsRoutes.TASKS_TAG`). Cada handler recupera `request.app.state.image_generator`, instancia `FileManager()`, inyecta las dependencias en el caso de uso correspondiente y delega la ejecución a `TaskHandler.send_request`:

| Endpoint (`EndpointsRoutes`) | Entrada | Caso de Uso (`application/usecases`) | Función |
| --- | --- | --- | --- |
| `GENERATE_SINGLE` | `POST` (`SingleImageRequest`) | `generate_image.py` (`GenerateImageUseCase`) | Genera una imagen individual a partir del prompt, parámetros del modelo y banderas de configuración. |
| `UPDATE_IMAGE` | `POST` (`multipart/form-data`: `image` + `payload`) | `update_image.py` (`UpdateImageUseCase`) | Valida que exista el archivo de imagen, lo convierte a `RGB`, parsea `UpdateImageRequest` y actualiza/re-renderiza la imagen base. |
| `OVERWEIGHT_STRESS_TEST` | `POST` (`OverweightStressTestRequest`) | `overweight_stress_test.py` (`OverweightStressTestUseCase`) | Genera un conjunto de imágenes de prueba para observar la evolución de los distintos tipos de sobrepeso en un mismo modelo. |
| `STYLE_STRESS_TEST` | `POST` (`StyleStressTestRequest`) | `style_stress_test.py` (`StyleStressTestUseCase`) | Genera un conjunto de imágenes de prueba para ver el comportamiento de un mismo prompt en todos los modelos disponibles. |

```text
Cliente HTTP
  │
  ▼
TaskHandler (application/endpoints/task_handler.py)
  ├── Recupera request.app.state.image_generator + FileManager()
  ├── Instancia UseCase (application/usecases)
  └── Delega a BaseApiHandler.send_request(use_case, input_data)
        ├── Pipeline Behaviors (protocol_handler.py / validation_handler.py)
        ├── Lógica del Caso de Uso + Motor SD 1.5 / LoRAs (infrastructure / GPU CUDA)
        └── GlobalExceptionHandler (application/pipeline/middlewares/global_exception_handler.py)

```

---

# ⚙️ 4. Configuración Clave (`SettingsConstants`)

El motor centraliza parámetros de identidad, red, difusión, archivos y adaptadores en `SettingsConstants`:

* **Identidad y Servidor**: `MagiChickLabEngine API` (`1.0.0`), entrypoint `main:app`, host `127.0.0.1`, puerto `8000` y documentación en `/docs`.
* **Motor de Difusión (SD 1.5)**: Scheduler `dpmsolver++`, `beta_schedule` en `scaled_linear`, `prediction_type` en `epsilon`, `steps_offset` en `1` y fuerza de *denoising* por defecto en `0.45` (rango `0.0` a `1.0`).
* **Modos y Formatos**: Modos `txt2img`, `img2img` y `i2v`; búsqueda de modelos `*.safetensors`; guardado por defecto en `.png` (`PNG`, modo `RGB`) y codificación `utf-8`.
* **Disco y LoRAs**: Cuota máxima de carpeta de salida de `10.0` GB, espacio mínimo requerido de `0.001` GB y limpieza de adaptadores mediante `unfuse_lora` y `unload_lora_weights`.

---

# 🚀 5. Guía de Instalación y Ejecución Local (RTX 4060)

Sigue estos pasos en orden dentro de **PowerShell** para preparar tu entorno sin conflictos de herramientas o dependencias.

### 1️⃣ Limpieza de Caché Residual (Opcional)

Elimina carpetas `__pycache__` antiguas antes de recrear o limpiar el entorno:

```powershell
Get-ChildItem -Path . -Filter "__pycache__" -Recurse | Remove-Item -Recurse -Force

```

### 2️⃣ Creación y Activación del Entorno Virtual

Crea y activa el entorno virtual `venv` en la raíz del proyecto:

```powershell
python -m venv venv

```

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

```

```powershell
.\venv\Scripts\Activate.ps1

```

*(Verifica que aparezca `(venv)` al inicio del prompt antes de continuar).*

### 3️⃣ Actualización de Herramientas del Sistema

Actualiza `pip` dentro del entorno virtual **antes** de instalar PyTorch y las demás librerías:

```powershell
python -m pip install --upgrade pip

```

### 4️⃣ Instalación de PyTorch y TorchVision (CUDA 12.1)

Instala el motor de GPU apuntando al índice oficial para **CUDA 12.1**:

```powershell
pip install torch==2.5.1+cu121 torchvision==0.20.1+cu121 --index-url https://download.pytorch.org/whl/cu121

```

### 5️⃣ Instalación de Dependencias del Proyecto

Instala todas las dependencias declaradas en `requirements.txt`:

```powershell
pip install -r requirements.txt

```

### 6️⃣ Configuración de Hardware y Arranque de la API

Configura `accelerate` por defecto y levanta el servidor de desarrollo con recarga automática:

```powershell
accelerate config default

```

```powershell
uvicorn main:app --reload

```
