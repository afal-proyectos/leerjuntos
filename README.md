LeerJuntos

Desarrollo de una app windown para el fomento lector.
LeerJuntos busca crear grupos de lecturas en comunidad.

pip freeze > requirements.txt               #Crear librerias ----> Esto solo lo hace quien programa

deactivate                                  #desactivar entorno virtual
Remove-Item -Recurse -Force .venv           #borra el entorno virtual -> Solo hacer esto en caso de emergencia

\-----------Pasos Obligatorios para hacer correr el programa----------------------------

python -m venv .venv                        #crear el entorno virtual. No se olviden de hacer esto
.venv\Scripts\activate                      #activa el entorno virtual. No se olviden de activarlo
pip install -r requirements.txt             #instala los requerimientos

flet run main.py --web                      #comando para abrir en la web

