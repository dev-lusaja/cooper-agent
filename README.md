<p align="center">
  <img src="docs/cooper.webp" width="200" alt="Cooper Agent Mascot"><br>
  <b>¡Bazinga!</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/Architecture-Hexagonal-blue" alt="Architecture">
  <img src="https://img.shields.io/badge/AI-RAG%20%2B%20ReAct-orange" alt="AI Pattern">
  <img src="https://img.shields.io/badge/Storage-SQLite%20%2B%20ChromaDB-lightgrey" alt="Storage">
  <img src="https://img.shields.io/badge/Discord-discord.py-5865F2?logo=discord&logoColor=white" alt="Discord.py">
</p>

# 🤖 Agente RAG: Cooper

Es una implementación básica de un agente de IA modular. No es solo un bot funcional, sino una guía para construir una solución de IA usando **Arquitectura Hexagonal**, **RAG Semántico** y el patron **ReAct**.

---

## 🌟 ¿Qué hace especial al agente?

Este agente esta diseñado para ser **proactivo y tener memoria**, a diferencia de un chatbot básico:
1. **Razona antes de hablar**: Usa el patrón ReAct para que el agente decida por sí mismo si necesita usar herramientas como una busqueda web.
2. **Aprende de la información**: Usa un sistema RAG que inyecta contexto dinámico desde archivos Markdown.
3. **Persistencia**: Usa **SQLite** para que no olvide las conversaciones y **ChromaDB** para la búsqueda vectorial.
4. **Libertad de modelos**: Esta configurado para que pueda cambiar entre OpenAI, Gemini, Anthropic o modelos locales con Ollama solo cambiando el archivo `.env`.

---

## 📸 Ejemplo de funcionamiento

Aquí puedes ver cómo interactúa el agente y cómo utiliza sus herramientas para resolver consultas:

<p align="center">
  <table border="0">
    <tr>
      <td rowspan="3" align="center" valign="middle">
        <img src="docs/discord_chat.png" width="250" alt="Ejemplo de mensaje al agente"><br>
        <em>Ejemplo de mensaje al agente.</em>
      </td>
      <td height="50"></td> <!-- Espaciado superior -->
    </tr>
    <tr>
      <td align="center" valign="middle">
        <img src="docs/discord_chat_backend.png" width="550" alt="Ejemplo de razonamiento del agente"><br>
        <em>Ejemplo de razonamiento del agente (Backend).</em>
      </td>
    </tr>
    <tr>
      <td height="50"></td> <!-- Espaciado inferior -->
    </tr>
  </table>
</p>

---

## 📚 Documentación técnica

### 1. 🚀 [Guía de Instalación](docs/INSTALLATION.md)
Configuración paso a paso del entorno, variables de sistema y despliegue del agente (Local o Docker).

### 2. 🏛️ [Arquitectura Hexagonal](docs/ARCHITECTURE.md)
Detalles sobre la estructura de capas, uso de Puertos y Adaptadores, y por qué separar la lógica de la tecnología.

### 3. 🔄 [Análisis de Procesos (RAG + ReAct)](docs/PROCESS.md)
Visualización detallada de cómo el agente procesa consultas, recupera contexto y ejecuta herramientas.

### 4. 📝 Sistema de prompting
Una de las piezas clave de este agente es el archivo `prompt.txt`. Su propósito es **desacoplar el comportamiento y la lógica de razonamiento del código fuente**.

### ¿Por qué existe este archivo?
- **Personalidad y tono**: Permite cambiar cómo se presenta el agente (nombre, idioma, actitud) sin tocar una sola línea de código Python.
- **Protocolo ReAct**: Define las reglas de oro del bucle "Pensamiento-Acción-Observación". Aquí es donde se le instruye al modelo cómo debe usar el formato `[#! nombre_de_herramienta(args)]`.
- **Reglas**: Establece directrices críticas como la precisión literal, el uso obligatorio de búsqueda web ante la duda, y la verificación de resultados.
- **Inyección dinámica**: El sistema utiliza este archivo como una plantilla, inyectando dinámicamente:
  - `{agent_name}` y `{agent_language}` (desde el `.env`).
  - `{tools}`: Descripciones automáticas de las herramientas disponibles.
  - El contexto del **RAG Semántico** cuando encuentra documentos relevantes.

Esto facilita la experimentación y el ajuste fino del comportamiento del agente de forma rápida y segura.

### 5. 🛠️ Sistema de herramientas (Tooling)
Para que el agente no sea solo un modelo de lenguaje estático, se le dota de **capacidades interactivas** mediante funciones de Python que el modelo puede invocar.

#### El patrón de comunicación (Protocolo de puente)
A diferencia de las llamadas a funciones nativas de algunos proveedores, este agente utiliza un protocolo de "puente" personalizado definido en el `prompt.txt`. Cuando el LLM decide que necesita información externa, utiliza un formato de etiqueta especial que el sistema intercepta:

> `[#! nombre_de_herramienta({"parametro": "valor"})]`

#### Ciclo de Ejecución:
1. **Pensamiento**: El LLM analiza la consulta y emite la etiqueta de la herramienta.
2. **Acción**: El sistema detecta la etiqueta mediante Regex, detiene la generación del modelo y extrae los argumentos en formato JSON.
3. **Observación**: El código Python ejecuta la función correspondiente y le devuelve el resultado al LLM bajo el rol de `user` con el prefijo `OBSERVATIONS:`.
4. **Respuesta Final**: El modelo procesa la observación y genera la respuesta definitiva para el usuario.

Este patrón de **bucle de razonamiento** (ReAct) asegura que el agente tenga un control total sobre la ejecución y sea compatible con cualquier LLM, incluso aquellos que no soportan Tool Calling nativo.

### 6. 🛠️ [Guía de Desarrollo](docs/DEVELOPMENT.md)
Instrucciones para extender las capacidades del agente, crear nuevas herramientas o integrar proveedores.

---

## 📝 Pendientes (TODO)
- [ ] Realizar pruebas exhaustivas de compatibilidad con **OpenAI**.
- [ ] Realizar pruebas exhaustivas de compatibilidad con **Anthropic**.
- [ ] Implementar sistema de logs persistente en archivo.
- [ ] Adicionar nuevas herramientas.
- [ ] Crear una interfaz web para interactuar con el agente.

---

## 🤝 Contribuir
Este proyecto busca ser una guía para la comunidad. Si tienes ideas para mejorar la arquitectura o añadir nuevas herramientas educativas, ¡los Pull Requests son bienvenidos!
