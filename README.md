# Burnstop

<p align="center">
  <img src="assets/burnstop.png" alt="Icono de Burnstop" width="120">
</p>

Burnstop es una aplicación gratuita para Windows que te recuerda cuándo descansar y te ayuda a entender cuánto tiempo pasas trabajando.

Funciona en segundo plano, no necesita cuenta y guarda toda la información en tu ordenador.

> Burnstop no hace diagnósticos médicos. El indicador **Estable / Atención / Sobrecarga** solo compara tu actividad con los límites que tú has configurado.

## Descargar e instalar

La forma más sencilla es descargar `Burnstop-Setup.exe` desde la sección **Releases** de GitHub.

1. Descarga `Burnstop-Setup.exe`.
2. Haz doble clic en el archivo.
3. Sigue los pasos del instalador.
4. Abre Burnstop desde el menú Inicio.

También puedes usar el ejecutable portátil `Burnstop.exe`. No necesita instalación.

Windows puede mostrar un aviso de SmartScreen porque el proyecto todavía no tiene un certificado de firma. Puedes revisar todo el código fuente en este repositorio antes de ejecutarlo.

## ¿Qué hace Burnstop?

- Cuenta el tiempo que utilizas cada aplicación.
- Detecta descansos cuando no usas el teclado ni el ratón.
- Te avisa cuando llevas demasiado tiempo trabajando seguido.
- Te avisa al alcanzar tu límite diario.
- Muestra un historial de los últimos 7 o 30 días.
- Permite exportar el historial a CSV.
- Se puede pausar desde la aplicación o desde la bandeja de Windows.
- Incluye un tutorial y un apartado de preguntas frecuentes.

## Privacidad

Burnstop está diseñado para funcionar sin invadir tu privacidad.

No hace ninguna de estas cosas:

- No graba la pantalla.
- No registra las teclas que pulsas.
- No lee documentos, mensajes ni páginas web.
- No guarda títulos de ventanas.
- No envía información a internet.

Solo guarda el nombre del proceso, por ejemplo `code.exe`, y los tiempos de actividad. Los datos se encuentran en:

```text
%LOCALAPPDATA%\Burnstop
```

Desde **Ayuda → Abrir carpeta** puedes llegar a esa ubicación sin buscarla manualmente.

## Primeros pasos

La primera vez que abras Burnstop aparecerá un tutorial corto. Después verás cinco apartados:

- **Inicio:** resumen del día y tiempo restante hasta el próximo descanso.
- **Historial:** estadísticas de 7 o 30 días y exportación CSV.
- **Configuración:** límites, horario, alertas, exclusiones y categorías.
- **Ayuda:** tutorial y preguntas frecuentes.
- **Privacidad:** explicación de los datos que utiliza la aplicación.

La configuración recomendada es:

- Aviso después de 60 minutos de trabajo seguido.
- Descanso mínimo de 5 minutos.
- Límite diario de 8 horas.
- Espera de 30 minutos antes de repetir el mismo aviso.

## Ejecutar desde el código

Necesitas Windows 10 u 11 y Python 3.12.

Puedes ejecutar el instalador de desarrollo:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-dev.ps1
```

Después inicia la aplicación con:

```powershell
.\.venv\Scripts\python.exe main.py
```

Instalación manual:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Crear el ejecutable y el instalador

Para generar `dist\Burnstop.exe`:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build-release.ps1
```

Para crear también `Burnstop-Setup.exe`, instala [Inno Setup](https://jrsoftware.org/isinfo.php) y ejecuta:

```powershell
iscc .\installer\Burnstop.iss
```

## Publicar en GitHub

1. Crea un repositorio nuevo en tu perfil.
2. Sube el contenido de esta carpeta.
3. Revisa que la acción **Tests and build** termine correctamente.
4. Crea una etiqueta, por ejemplo `v1.0.0`.
5. Publica una Release usando esa etiqueta.

El workflow incluido compila el proyecto en Windows y adjunta los archivos de instalación a las versiones etiquetadas.

## Estructura del proyecto

```text
core/        Reglas y seguimiento
database/    Base de datos SQLite
models/      Datos que usa la aplicación
services/    Windows, configuración y logs
ui/          Ventanas y componentes visuales
tests/       Pruebas automáticas
installer/   Configuración del instalador
scripts/     Instalación y compilación
```

## Colaborar

Las ideas y correcciones son bienvenidas. Lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de enviar cambios.

## Licencia

Este proyecto usa la licencia MIT. Consulta [LICENSE](LICENSE).

