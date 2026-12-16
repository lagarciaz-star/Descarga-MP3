# Descargador multimedia portable para Windows

Este proyecto construye un paquete Windows que incluye:
- `DescargadorMultimedia.exe` (interfaz gráfica; no requiere Python instalado)
- `tools/yt-dlp.exe`
- `tools/ffmpeg.exe`
- carpeta `Descargas`

## Cómo obtener el ZIP portable
1. Crea un repositorio nuevo en GitHub.
2. Sube el contenido de esta carpeta, incluida `.github/workflows/build-windows.yml`.
3. Abre la pestaña **Actions** del repositorio.
4. Entra en **Construir descargador portable para Windows** y pulsa **Run workflow** (si no se ejecutó automáticamente).
5. Cuando termine correctamente, abre la ejecución y descarga el artefacto **DescargadorMultimedia-Windows-Portable**.

El ZIP descargado desde Actions es el paquete que se copia a Windows y se ejecuta con doble clic en `DescargadorMultimedia.exe`.

## Importante
- La compilación se realiza en un ejecutor Windows de GitHub Actions; no se intenta generar un EXE Windows desde Google Colab/Linux.
- La aplicación no configura VPN, proxy ni Tor y no evita restricciones de red.
- Usa solo con contenido propio o cuya descarga tengas autorizada. Respeta los términos del sitio y las políticas de tu organización.
