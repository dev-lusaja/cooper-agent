[⬅️ Volver al inicio](../README.md#1--guía-de-instalación)

# Guía de Instalación del Agente

## Requisitos Previos

### 1. Software Base
- **Python**: Versión 3.9 o superior.
- **Ollama**: Necesario para el sistema de Embeddings y modelos locales.
- **Docker**: Opción recomendada para una ejecución aislada.

### 2. Accesos y API Keys
- **Discord**: Token del bot con "Message Content Intent" habilitado.
- **Proveedores de IA**: API Keys para Google Gemini, OpenAI o Anthropic según se requiera.

---

## Opción A: Instalación Local

### 1. Preparación de Modelos
Es necesario descargar los modelos mediante Ollama:
- `ollama pull nomic-embed-text` (Obligatorio para RAG).
- `ollama pull llama3` (Opcional).

### 2. Configuración del Entorno
1. Clona el repositorio.
2. Crea e instala las dependencias: `pip install -r requirements.txt`.

### 3. Variables de Entorno
Para configurar el agente, he creado una plantilla con todas las variables necesarias. Simplemente copia el archivo de ejemplo y edítalo con tus credenciales:

```bash
cp .env.example .env
```

El archivo [`.env.example`](../.env.example) contiene comentarios detallados sobre cada parámetro, incluyendo la configuración de Discord, proveedores de LLM (Ollama, OpenAI, Gemini, Anthropic) y las rutas de persistencia de datos.

### 4. Ejecutar
```bash
python run.py
```

---

## 🐳 Opción B: Ejecución con Docker (Recomendado)

Docker simplifica la gestión de dependencias y asegura que el agente corra en un entorno idéntico al de desarrollo.

1. **Configurar `.env`**: Asegúrate de que `OLLAMA_BASE_URL` apunte correctamente. Si Ollama corre en tu host (Windows/Mac), usa `http://host.docker.internal:11434`.
2. **Lanzar Contenedores**:
   ```bash
   docker-compose up -d --build
   ```
2. **Descargar modelo de embeding**:
   ```bash
   docker-compose exec ollama ollama pull nomic-embed-text
   ```
3. **Reiniciar contenedor del agente**:
   ```bash
   docker-compose restart agent
   ```
4. **Ejecutar scripts de revision**:
   ```bash
   # Ver base de datos vectorial
   docker-compose exec agent python scripts/inspect_db.py

   # Ver modelos disponibles en gemini
   docker-compose exec agent python scripts/list_gemini_models.py

   # Ver chats en memoria
   docker-compose exec agent python scripts/inspect_memory.py
   ```
5. **Ver Logs del agente**:
   ```bash
   docker-compose logs -f agent
   ```

---

## 🛠️ Solución de Problemas Comunes
- **Error de Conexión con Ollama**: Verifica que Ollama esté corriendo y aceptando conexiones externas (variable `OLLAMA_HOST=0.0.0.0` si es necesario).
- **Discord no responde**: Revisa que el bot tenga el permiso "Message Content Intent" activado en el panel de desarrolladores.
