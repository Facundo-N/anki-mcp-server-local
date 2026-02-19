# Anki MCP Server Local (V2)

Este es un servidor **Model Context Protocol (MCP)** diseñado para dar superpoderes a tu Anki local. Permite a agentes de IA (como Claude, Cascade, Gemini) interactuar directamente con tu base de datos de Anki para crear contenido, gestionar mazos y estudiar.

## Características

*   **Generación de Contenido**: Crea tarjetas de vocabulario automáticamente buscando definiciones, fonética y audio en APIs.
*   **Multimedia Total**: Importa audio de YouTube, extrae subtítulos y convierte a MP3 automáticamente.
*   **Gestión de Archivos**: Lee PDFs y extrae texto para crear mazos.
*   **Web Scraping**: Extrae vocabulario de páginas web.
*   **Administración**: Sincroniza con AnkiWeb, exporta e importa paquetes `.apkg`.
*   **Seguridad**: Incluye un "Sandbox Mode" que impide borrar datos sin permiso explícito.

## Requisitos

*   **Anki** con el complemento **AnkiConnect** instalado.
*   **Python 3.10+**
*   **FFmpeg** (para audio de YouTube).

## Instalación

1.  Instala las dependencias:
    ```bash
    pip install -r requirements.txt
    ```
2.  Asegúrate de que Anki esté abierto y AnkiConnect escuchando en el puerto 8765.

## Uso con MCP

Configura tu cliente MCP para usar este servidor:

```json
"anki-custom": {
  "command": "python",
  "args": ["RUA/AL/custom_anki_mcp.py"],
  "env": {
    "PYTHONIOENCODING": "utf-8"
  }
}
```

## Estructura del Proyecto

*   `custom_anki_mcp.py`: Punto de entrada del servidor.
*   `anki_connect_client.py`: Cliente para hablar con Anki.
*   `security.py`: Módulo de seguridad y validación de rutas.
*   `content_generator.py`: Lógica para crear flashcards enriquecidas.
*   `youtube_client.py`: Descarga y procesamiento de audio/video.
