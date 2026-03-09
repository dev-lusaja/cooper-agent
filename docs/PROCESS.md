[⬅️ Volver al inicio](../README.md#3--análisis-de-procesos-rag--react)

# 🔄 Flujo de trabajo (RAG + ReAct)

## 🗺️ Mapa del proceso

```mermaid
graph TD
    Start((Inicio)) --> Msg[Mensaje del Usuario]
    Msg --> RAG[RAG: Búsqueda Semántica en ChromaDB]
    RAG --> Context[Inyección de Contexto Local en el Prompt]
    Context --> Prompt[Construcción del Prompt Final]
    
    subgraph Loop [Bucle ReAct]
        Prompt --> LLM[LLM: Razonamiento / Pensamiento]
        LLM --> Decision{¿Usar Herramienta?}
        Decision -- Sí --> Tool[Acción: Ejecutar Herramienta]
        Tool --> Observation[Observación: Resultado de la Herramienta]
        Observation --> LLM
    end
    
    Decision -- No --> Final[Respuesta Final]
    Final --> End((Fin))
```

---

## Descripción del proceso

### 1. Búsqueda Semántica (RAG)
Antes de generar una respuesta, el agente realiza una búsqueda en su base de conocimientos.
- **Embeddings**: El mensaje del usuario se convierte en un vector numérico que representa su significado.
- **Similitud**: Se identifican los documentos locales cuya representación vectorial es más cercana a la consulta.
> **Concepto Clave (Embedding)**: Representación matemática del significado de un texto, permitiendo identificar conceptos relacionados más allá de las palabras literales.

### 2. Inyección de contexto
Si se obtienen resultados relevantes, estos se inyectan en el prompt del sistema, permitiendo que el modelo responda basándose en información privada o específica.

### 3. Bucle ReAct (Reason + Act)
Inspirado en el proceso cognitivo humano de Pensar -> Actuar -> Observar.
1. **Pensamiento**: El modelo analiza la consulta y el contexto disponible para decidir si requiere una herramienta.
2. **Acción**: En caso afirmativo, emite un comando estructurado para ejecutar una acción específica.
3. **Observación**: El sistema ejecuta la acción y devuelve el resultado al modelo para que continúe su razonamiento.

### 4. Respuesta final
El proceso finaliza cuando el modelo determina que posee la información necesaria para responder directamente al usuario.
