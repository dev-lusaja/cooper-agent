[⬅️ Volver al inicio](../README.md#2--arquitectura-hexagonal)

# Arquitectura del agente - Cooper

## Estructura de capas

He diseñado el sistema de manera que las dependencias apunten hacia el núcleo del dominio.

```mermaid
graph TD
    %% Capas representadas por subgrafos
    subgraph ui [Interface]
        discord(Discord)
    end

    subgraph app [Application]
        agent(Agent)
        tools(Tools)
    end

    subgraph core [Domain]
        model_manager(Model Manager)
        memory(Memory)
        rag(Knowledge)
        tool(Tool)
    end

    subgraph infra [Adapters]
        llm(LLM)
        embeding(Embeding)
        sqlite(SQLite)
        chroma(Chroma)
    end

    %% Conexiones para forzar alineación vertical por columnas
    discord --- agent
    
    %% Columna 1
    agent --- model_manager
    model_manager --- llm
    model_manager --- embeding

    %% Columna 2
    agent --- memory
    memory --- sqlite

    %% Columna 3
    agent --- rag
    rag --- chroma

    %% Columna 4
    tools --- tool

    %% Conexión horizontal en App
    agent --- tools
```

---

## 🏛️ Desglose de responsabilidades

### 1. Dominio (`domain/`)
Es el corazón del sistema. Aquí se define **cómo** se deben comportar los componentes, sin importar la tecnología o el modelo de IA que use.
> **💡 Concepto Clave (Puerto)**: Un puerto es una interfaz técnica (ej. `MemoryRepository`). El dominio dice: "necesito guardar datos", pero no sabe si es en un archivo, en RAM o en una base de datos.

### 2. Aplicación (`application/`)
Aquí reside el cerebro: el **Agente**. Orquesta el flujo de trabajo:
- Consulta la memoria.
- Recupera contexto semántico (RAG).
- Ejecuta el bucle de razonamiento (ReAct).
- Llama a las herramientas.

### 3. Interfaz (`interface/`)
Tambien conocidos cómo adaptadores primarios. Es el punto de entrada del agente. Aquí se define cómo el agente interactúa con el mundo exterior.
Por ahora solo es discord, pero puede ser una linea de comando, una API REST, etc.

### 4. Adaptadores (`adapters/`)
Adaptadores secundarios. Son las implementaciones técnicas.
- **LLM Adapters**: Traducen el lenguaje del agente al lenguaje de la API de Google, OpenAI, etc.
- **Storage Adapters**: Manejan la conexión real con SQLite o ChromaDB.
> **💡 Concepto Clave (Adapter)**: Permite cambiar de tecnología sin tocar la lógica. ¿Quieres usar MongoDB en lugar de SQLite? Solo creas un nuevo adaptador.
>

**NOTA**
Los adaptadores primarios y secundarios los inyecta el agente a través de la inyección de dependencias.

---

## 💾 Gestión de memoria y estado
Para que el agente no sufra "amnesia", se implementan dos tipos de persistencia:
- **Historial (SQLite)**: Almacena los últimos mensajes de cada usuario. Se gestiona mediante el adaptador `SQLiteMemoryRepository`.
- **Conocimiento (ChromaDB)**: Base de datos vectorial para el sistema RAG. Se gestiona mediante el adaptador `ChromaRepository`.
