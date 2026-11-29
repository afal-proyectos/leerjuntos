pip freeze > requirements.txt     #librerias

deactivate                                  #desactivar entorno virtual
Remove-Item -Recurse -Force .venv           #borra el entorno virtual -> Solo hacer esto en caso de emergencia

-----------Pasos Obligatorios para hacer correr el programa----------------------------

python -m venv .venv                        #crear el entorno virtual. No se olviden de hacer esto
.venv\Scripts\activate                      #activa el entorno virtual
pip install -r requirements.txt             #instala los requerimientos