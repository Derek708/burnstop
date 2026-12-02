# Colaborar con Burnstop

Gracias por querer ayudar. No necesitas ser una persona experta para participar.

## Antes de empezar

1. Revisa los issues abiertos para comprobar si alguien ya está trabajando en lo mismo.
2. Si el cambio es grande, crea primero un issue y explica tu idea.
3. No añadas captura de pantalla, registro de teclas, lectura de contenido ni servicios externos de seguimiento.

## Preparar el proyecto

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-dev.ps1
.\.venv\Scripts\python.exe main.py
```

## Enviar un cambio

1. Crea una rama desde `main`.
2. Haz un cambio pequeño y fácil de revisar.
3. Añade o actualiza pruebas cuando sea necesario.
4. Ejecuta `python -m pytest -q`.
5. Abre un pull request y explica qué cambiaste y cómo lo probaste.

Usa nombres claros y comentarios solo cuando ayuden a entender una decisión que no sea evidente.
