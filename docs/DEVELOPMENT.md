[⬅️ Volver al inicio](../README.md#6--guía-de-desarrollo)

# Guía de Desarrollo y Extensión

## Gestión de Herramientas (Tools)

El sistema de herramientas se basa en clases que heredan de la clase base `Tool`.

### Procedimiento para crear una herramienta:
1. **Archivo**: Crear un archivo en `application/tools/`.
2. **Clase**: Heredar de `Tool` y definir los metadatos requeridos.
3. **JSON Schema**: Definir los parámetros de entrada.
4. **Implementación**: Programar el método `run`.

...

### Ejemplo Práctico:
```python
from domain.model import Tool

class MiHerramienta(Tool):
    @property
    def name(self) -> str:
        return "mi_herramienta"

    @property
    def description(self) -> str:
        return "Descripción clara para que el LLM sepa cuándo usarla."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "dato": {"type": "string", "description": "El dato a procesar"}
            },
            "required": ["dato"]
        }

    async def run(self, dato: str) -> str:
        # Lógica de la herramienta
        return f"Procesado: {dato}"
```

> **Importante**: El método `run` debe devolver **siempre un string**. Esto es crítico para que el bucle ReAct pueda leer la "Observación" correctamente.

---

## 🤖 Añadir nuevos Proveedores de LLM

Gracias a la Arquitectura Hexagonal y al patrón **Adapter**, añadir un nuevo proveedor (ej. Groq, local Llama.cpp) es sencillo:

1. **Definir el Adaptador**: Crea una clase en `adapters/` que herede de `ModelLLMProvider`.
2. **Implementar `generate_response`**: Maneja la conexión con la API específica.
3. **Registrar en el Agente**: Añádelo al diccionario `llm_providers` en `application/agent.py`.

---

## 🧪 Pruebas Locales
Puedes usar los scripts en la carpeta `/scripts` para probar componentes aislados:
- `inspect_db.py`: Visualiza los documentos en la base vectorial.
- `inspect_memory.py`: Revisa el historial de mensajes en SQLite.
