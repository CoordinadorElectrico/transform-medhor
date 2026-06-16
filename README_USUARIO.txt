TransformMedhor 1.3.0 (portable)

Herramienta portable para transformar archivos MEDHOR_ZONA_YYMM.csv al formato Medidas_Distribuidoras_ZONA_YYMM{clasificacion}.csv.

No requiere instalar Python, Visual Studio Code ni librerías adicionales en el equipo del usuario final.

1) Uso principal

   Arrastre el archivo MEDHOR_*.csv sobre uno de estos archivos:

   - TransformMedhor_PRE.cmd
     Genera archivo preliminar.
     Valor en columna clasificacion: 1
     Valor en columna version: 1

   - TransformMedhor_DEF.cmd
     Genera archivo definitivo.
     Valor en columna clasificacion: 2
     Valor en columna version: 1

   - TransformMedhor_RELPRE.cmd
     Genera archivo de reliquidación preliminar.
     Valor en columna clasificacion: 3
     Valor en columna version: 1

   - TransformMedhor_RELDEF.cmd
     Genera archivo de reliquidación definitiva.
     Valor en columna clasificacion: 4
     Valor en columna version: 1

   Ejemplos de archivos MEDHOR válidos:

   - MEDHOR_SUR_2601.csv
   - MEDHOR_NORTE_2601.csv
   - MEDHOR_SUR_2604.csv
   - MEDHOR_SUR_2609.csv

2) Salida generada

   El archivo de salida se genera en la misma carpeta donde se encuentra el MEDHOR_*.csv procesado.

   Nombres de salida:

   - Medidas_Distribuidoras_{ZONA}_{YYMM}pre.csv
   - Medidas_Distribuidoras_{ZONA}_{YYMM}def.csv
   - Medidas_Distribuidoras_{ZONA}_{YYMM}relpre.csv
   - Medidas_Distribuidoras_{ZONA}_{YYMM}reldef.csv

   Ejemplos:

   - Medidas_Distribuidoras_SUR_2601pre.csv
   - Medidas_Distribuidoras_SUR_2601def.csv
   - Medidas_Distribuidoras_SUR_2601relpre.csv
   - Medidas_Distribuidoras_SUR_2601reldef.csv

   Si ya existe un archivo con el mismo nombre, la herramienta no lo sobrescribe.
   En ese caso genera automáticamente un nuevo archivo con timestamp.

3) Formato del CSV generado

   - Separador: punto y coma (;)
   - Saltos de línea: CRLF, formato Windows
   - Encoding: UTF-8
   - Incluye encabezado
   - Medidas numéricas: 6 decimales
   - La salida conserva todos los registros del MEDHOR, salvo que se active el filtro de claves.

4) Configuración horaria

   La herramienta usa el archivo:

   config\calendario_horario.toml

   Este archivo permite definir días operativos especiales por cambios de hora, sin modificar código ni recompilar el ejecutable.

   Reglas de hora dia:

   - Día normal:
     hora dia 1 a 24

   - Día con atraso horario:
     hora dia 1 a 25

   - Día con adelanto horario:
     hora dia 2 a 24

   Reglas incluidas actualmente:

   - 04-04-2026:
     día operativo con hora dia 1 a 25

   - 06-09-2026:
     día operativo con hora dia 2 a 24

   Para revisar o editar la configuración horaria, ejecute:

   Abrir_configuracion_horaria.cmd

5) Filtro opcional de claves

   La herramienta usa el archivo:

   config\filtro_claves.toml

   Por defecto, el filtro de claves viene desactivado, por lo que se transforma todo el archivo MEDHOR.

   Para transformar solo algunas claves, se debe editar config\filtro_claves.toml y cambiar:

   habilitado = true

   Luego se deben agregar las claves requeridas en la lista claves.

   Ejemplo:

   habilitado = true
   modo = "include"
   estricto = true

   claves = [
     "ESSBIOBLA",
     "CGEDCURICGERB",
   ]

   Significado de los parámetros:

   - habilitado = false
     Transforma todo el MEDHOR.

   - habilitado = true
     Transforma solo las claves listadas.

   - modo = "include"
     Conserva únicamente las claves indicadas.

   - estricto = true
     La herramienta falla si alguna clave solicitada no existe en el MEDHOR.

   - estricto = false
     La herramienta genera la salida con las claves encontradas y deja advertencia en el log si falta alguna.

   Para revisar o editar el filtro de claves, ejecute:

   Abrir_filtro_claves.cmd

6) Logs

   La herramienta genera logs para auditoría y diagnóstico:

   - TransformMedhor\TransformMedhor.log
   - Un log adicional junto al archivo de salida generado

   En los logs se informa:

   - archivo de entrada
   - archivo de salida
   - clasificación utilizada
   - configuración horaria utilizada
   - reglas horarias aplicadas
   - configuración de filtro de claves utilizada
   - claves solicitadas, si el filtro está activo
   - cantidad de filas detectadas
   - cantidad esperada de registros según calendario operativo
   - errores o advertencias de ejecución

7) Si falla

   Enviar para revisión:

   - Mensaje de error mostrado en pantalla
   - TransformMedhor\TransformMedhor.log
   - Log generado junto al archivo de salida, si existe
   - Nombre exacto del archivo MEDHOR utilizado
   - Nombre del .cmd utilizado: PRE, DEF, RELPRE o RELDEF
   - Contenido de config\calendario_horario.toml
   - Contenido de config\filtro_claves.toml, si el filtro estaba activado

8) Recomendación operativa

   Si el MEDHOR está en una ruta de red, la herramienta puede funcionar, pero será más lenta.

   Para archivos grandes se recomienda:

   1. Copiar el MEDHOR a disco local.
   2. Ejecutar el .cmd correspondiente:
      - TransformMedhor_PRE.cmd
      - TransformMedhor_DEF.cmd
      - TransformMedhor_RELPRE.cmd
      - TransformMedhor_RELDEF.cmd
   3. Revisar la salida generada.
   4. Copiar el resultado final a la ruta correspondiente.

9) Resumen de clasificaciones

   PRE:
   - Archivo preliminar.
   - Valor en columna clasificacion: 1

   DEF:
   - Archivo definitivo.
   - Valor en columna clasificacion: 2

   RELPRE:
   - Archivo de reliquidación preliminar.
   - Valor en columna clasificacion: 3

   RELDEF:
   - Archivo de reliquidación definitiva.
   - Valor en columna clasificacion: 4

10) Archivos incluidos en el paquete portable

   El paquete debe contener:

   - TransformMedhor_PRE.cmd
   - TransformMedhor_DEF.cmd
   - TransformMedhor_RELPRE.cmd
   - TransformMedhor_RELDEF.cmd
   - Abrir_configuracion_horaria.cmd
   - Abrir_filtro_claves.cmd
   - README_USUARIO.txt

   Carpeta config:

   - config\calendario_horario.toml
   - config\filtro_claves.toml

   Carpeta TransformMedhor:

   - TransformMedhor\TransformMedhor.exe
   - Dependencias internas del ejecutable