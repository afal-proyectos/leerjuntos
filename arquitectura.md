LeerJuntos/
├── arquitectura.md   #este archivo
├── requirements.txt		#para el cliente
├── requirements-dev.txt  #para el desarrollo
├── README.md
├── .gitignore
├── .env 				#credenciales de supabase, ignorado por git
├── .env.example 		#se sube a github
├── .venv/
│
├── contrato/
│   ├── LEEME.md
│   └── vectores/
│       └── posicion_de_lectura.json
│
├── data_esquema/     #los esquemas sql también son documentación.
│   ├── esquema_sqlite.sql
│   └── esquema_supabase.sql
│
├── documentacion
│   ├── 00_docuementos_complemenrarios/
│   │   └── 01_prueba_humo_linux.md
│   │
│   ├── 01_primer_entregable/      #verisión inicial "Time Turner", proyecto académico
│   │   ├── 01_backlog.md
│   │   ├── 02_caso_de_uso.puml
│   │   ├── 03_diagrama_componentes.pmul
│   │   ├── 04_diagrama_clases.puml
│   │   ├── 05_diagrama_estados_sesion.puml
│   │   ├── 06_diagrama_secuencia_guardado_sesion.puml
│   │   └── 07_diagrama_secuencia_sincronizacion_off_line.puml
│   │
│   └── 02_segundo_entregable/   #"LeerJuntos", proyecto personal que surge de "Time Turner"
│       ├── 01_brief_proyecto.md
│       ├── 02_diagrama_clases.puml
│       ├── 03_registro_decisiones.md
│       ├── 04_backlog_sprint0.1.md
│       ├── 05_resultados_sprint0.1.md
│       ├── 06_backlog_sprint1.1.md
│       ├── 07_resultados_sprint_1.1.md
│       ├── 08_backlog_sprint_1.2.md
│       └── 09_resultados_sprint_1.2.md
│
└── app/
    ├── data/  
    │   ├── portadas/    
    │   ├── sqlite/
    │   │   └── leerjuntos.db    #Base de datos local -> [usuarios, libros, sesiones]
    │   │
    │   ├── cola_sync.json  
    │   ├── grupos.json  
    │   ├── mensajes.json 
    │   └── miembros.json
    │    
    ├── src/
    │   ├── externos/
    │   │   ├── __init__.py
    │   │   ├── portadas_locales.py      
    │   │   ├── catalogo_memoria.py           
    │   │   └── open_library.py
    │   │             
    │   ├── dominio/         # Capa de Dominio (Modelos y Lógica)
    │   │   ├── puertos/
    │   │   │    ├── __init__.py 
    │   │   │	 ├── almacen_portadas.py     
    │   │   │	 ├── catalogo_libros.py   
    │   │   │	 ├── repositorio_notas.py     
    │   │   │	 ├── repositorio_grupos.py
    │   │   │    ├── repositorio_libros.py
    │   │   │    ├── repositorio_mensajes.py
    │   │   │    ├── repositorio_sesiones.py           
    │   │   │    └── repositorio_usuarios.py                
    │   │   │    
    │   │   ├── __init__.py
    │   │   ├── models_nota.py    
    │   │   ├── models_datos_libro.py
    │   │   ├── models_miembro.py
    │   │   ├── models_grupo.py
    │   │   ├── models_mensaje.py
    │   │   ├── models_libro.py
    │   │   ├── models_usuario.py
    │   │   ├── models_sesion.py   
    │   │   ├── models_posicion.py                
    │   │   ├── controlador_lectura.py      
    │   │   ├── seguridad.py
    │   │   ├── servicio_notas_sesion.py    
    │   │   ├── servicio_metricas_genero.py
    │   │   ├── servicio_sesion_manual.py
    │   │   ├── calcular_proyecciones.py
    │   │   ├── servicio_gestor_grupo.py
    │   │   ├── servicio_autenticacion.py
    │   │   ├── servicio_metricaslibro.py           
    │   │   └── servicio_metricaspersonal.py
    │   │    
    │   ├── persistencia/   
    │   │   ├── memoria/  
    │   │   │   ├── __init__.py
    │   │   │   ├── notas.py    
    │   │   │   ├── sesiones.py
    │   │   │   ├── usuarios.py
    │   │   │   └── libros.py    
    │   │   │
    │   │   ├── sqlite/  
    │   │   │   ├── migraciones/
    │   │   │   │   ├── 001_esquema_inicial.sql   #Esquema Sqlite3
    │   │   │   │   └── 002_notas_sesion.sql
    │   │   │   │
    │   │   │   ├── __init__.py  #adaptadores
    │   │   │   ├── notas.py    
    │   │   │   ├── usuarios.py
    │   │   │   ├── sesiones.py
    │   │   │   ├── libros.py
    │   │   │   └── conexion.py 
    │   │   │
    │   │   ├── __init__.py         # Será reemplazada
    │   │   ├── repo_hibrido.py
    │   │   ├── repo_supabase.py
    │   │   ├── repositorio.py         # [obsoleto]Interfaz IRepositorioDatos (ABC)
    │   │   └── repo_json.py          # Implementación RepositorioJSON
    │   │ 
    │   └── presentacion/             # Capa de Presentación (Flet)
    │       ├── __init__.py
    │       ├── cargador_portadas.py 
    │       ├── ui_comun.py  
    │       ├── estadisticas.py             
    │       ├── app_flet.py
    │       ├── v01_inicio.py
    │       ├── v02_biblioteca_completa.py
    │       ├── v03_estadistica_libro.py
    │       ├── v04_estadistica_usuario.py
    │       ├── v05_ver_grupos.py
    │       ├── v06_ver_estadisticas_grupo.py
    │       ├── v07_ver_estadistica_amigo.py
    │       ├── v08_ver_estadistica_libro_amigo.py
    │       ├── v09_chat_grupo.py
    │       ├── v10_cuenta.py
    │       ├── v11_nueva_cuenta.py
    │       ├── v12_lista_biblioteca.py
    │       ├── v13_nuevo_libro.py
    │       ├── v14_crear_grupos.py
    │       ├── v15_unirse_grupos.py
    │       ├── v16_sesion_manual.py
    │       ├── v17_editar_libro.py
    │       ├── v18_eliminar_libro.py
    │       ├── v19_descartar_sesion.py
    │       ├── v20_editar_nota.py
    │       └── v21_eliminar_nota.py
    │       
    ├── tests/
    │   ├── fixtures/
    │   │   ├── open_library_cien_anos_de_soledad_garcia_marquez.json
    │   │   ├── open_library_the_hobbit_tolkien.json
    │   │   └── open_library_tratado_de_lectura_veloz.json           
    │   │    
    │   ├── externos/
    │   │   ├── test_portadas_locales.py     
    │   │   ├── test_catalogo_memoria.py    
    │   │   └── test_open_library.py
    │   │
    │   ├── presentacion/
    │   │   └── test_cargador_portadas.py
    │   │
    │   ├── persistencia/
    │   │   ├── conftest.py                  # fixtures compartidas (memoria y SQLite)
    │   │   ├── test_contrato_notas.py
    │   │   ├── test_flujo_completo_sqlite.py
    │   │   ├── test_contrato_libros.py      # corre en memoria Y SQLite
    │   │   ├── test_contrato_sesiones.py    # corre en memoria Y SQLite
    │   │   ├── test_contrato_usuarios.py    # corre en memoria Y SQLite
    │   │   ├── test_sqlite_propio.py        # solo lo que ocurre en SQLite
    │   │   ├── test_esquema.py
    │   │   └── test_conexion.py
    │   │
    │   └── dominio/
    │       ├── test_notas_sesion.py
    │       ├── test_nota.py    
    │       ├── test_posicion_de_lectura.py      
    │       ├── test_datos_libro.py    
    │       ├── test_arquitectura.py    
    │       ├── test_usuario.py
    │       ├── test_controlador_lectura.py
    │       ├── test_autenticacion.py
    │       ├── test_sesion.py
    │       ├── test_manual.py
    │       ├── test_metricas_personal.py
    │       ├── test_proyecciones.py
    │       └── test_libro.py    
    │
    ├── scripts/
    │       └── spike_open_library.py     
    │
    ├── pytest.ini    			# Tests
    └── main.py                 # Punto de entrada de la aplicación 