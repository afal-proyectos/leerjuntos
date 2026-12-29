LeerJuntos

Desarrollo de una app windown para el fomento lector.
LeerJuntos busca crear grupos de lecturas que puedan compartir progresos en sus lecturas de forma privada y directa.

Desarrollador: Afal

\-----------Pasos Obligatorios para iniciar el programa----------------------------

python -m venv .venv                        #crear Entorno Virtual. (Solo se hace una vez).
.venv\Scripts\activate                      #activa el entorno virtual. (Siempre se trabaja con el entorno activado).
pip install -r requirements.txt             #instala los requerimientos.

flet run main.py --web                      #comando para abrir en el buscador web.

python main.py                              #Iniciar en Windows y Linux
flet run main.py                            #Iniciar en Windows y Linux

\---------------------------------------------------------------------------------

En Linux, evitar iniciar el programa con la siguiente sentencia, ya que genera problemas: 

flet run -r main.py


