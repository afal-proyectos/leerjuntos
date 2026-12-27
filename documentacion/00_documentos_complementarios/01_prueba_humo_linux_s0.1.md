# Prueba de humo en Linux Mint

Se repite antes de cerrar cada fase (brief, sección 7). Objetivo: comprobar que la app arranca y las pruebas pasan, no probar todo.

## Preparación (solo la primera vez)

```bash
sudo apt update
sudo apt install -y git python3-venv python3-pip
python3 --version            # el proyecto pide 3.11 o superior; se desarrolla con 3.13
```

Clona el repositorio **dentro del disco de Linux** (por ejemplo `~/proyectos/`), no desde la partición de Windows.

```bash
git clone <url-del-repositorio> LeerJuntos
cd LeerJuntos
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

Si `pip` dice que algún paquete "requiere otra versión de Python", la versión de Python de Linux es menor que la que se usa en Windows; instala una más reciente (por ejemplo con `uv`) y repite.

## Checklist

- [ok ] `cd app && pytest -v` → todas las pruebas pasan (140 al cierre del Sprint 0.1).
- [ok ] `flet run main.py` abre la ventana (o `flet run main.py --web` abre el navegador).
- [ok ] Crear cuenta, ingresar, agregar un libro.
- [ok ] Sesión con cronómetro y sesión manual.
- [ok ] Estadísticas del libro y personales muestran lo guardado.
- [ok ] Cerrar y volver a abrir: cuenta, libro y sesiones siguen ahí.
- [ok ] Existe `app/data/sqlite/leerjuntos.db` y `git status` no lo muestra.
- [ok ] `git status` limpio tras todo el recorrido (sin archivos nuevos sin querer).

## Si algo falla

- **Error con `libmpv`** al abrir la ventana: `sudo apt install libmpv2` (el cliente de escritorio de Flet puede necesitarla).
- **`ModuleNotFoundError`** de un paquete de la app: falta activar el entorno (`source .venv/bin/activate`) o instalar `requirements-dev.txt`.
- **Un archivo "no se encuentra" solo en Linux:** suele ser un nombre con mayúsculas distintas entre el `import` y el archivo; Linux distingue mayúsculas y minúsculas.
- **Diferencias de saltos de línea en `git status`:** revisa que `.gitattributes` esté en el repositorio.