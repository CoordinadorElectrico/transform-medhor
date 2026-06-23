TransformMedhor 1.4.0 (portable)

Herramienta portable para transformar archivos MEDHOR_ZONA_YYMM.csv al formato Medidas_Distribuidoras_ZONA_YYMM{clasificacion}.csv.

No requiere instalar Python, Visual Studio Code ni librerías adicionales en el equipo del usuario final.

IMPORTANTE SOBRE VERSIONES

En esta herramienta existen dos conceptos distintos:

1. Versión del programa:
   Corresponde a la versión de TransformMedhor.
   Este paquete corresponde a TransformMedhor 1.4.0.

2. Versión de cálculo:
   Corresponde al valor que se escribe en la columna final "version" del CSV generado.
   Por defecto es 1.
   Puede ser 2, 3, 4, etc., cuando el proceso lo requiera.

La versión de cálculo NO es la versión del programa.

Ejemplo:

* TransformMedhor 1.4.0 puede generar un CSV con columna version = 1.
* TransformMedhor 1.4.0 también puede generar un CSV con columna version = 2, si el usuario lo indica explícitamente.

1. Uso principal rápido

   Arrastre el archivo MEDHOR_*.csv sobre uno de estos archivos:

   * TransformMedhor_PRE_v1.cmd
     Genera archivo preliminar.
     Valor en columna clasificacion: 1
     Valor en columna version: 1

   * TransformMedhor_DEF_v1.cmd
     Genera archivo definitivo.
     Valor en columna clasificacion: 2
     Valor en columna version: 1

   * TransformMedhor_RELPRE_v1.cmd
     Genera archivo de reliquidación preliminar.
     Valor en columna clasificacion: 3
     Valor en columna version: 1

   * TransformMedhor_RELDEF_v1.cmd
     Genera archivo de reliquidación definitiva.
     Valor en columna clasificacion: 4
     Valor en columna version: 1

   Los archivos oficiales terminan en _v1 porque generan por defecto la columna:

   version = 1

   Ejemplos de archivos MEDHOR válidos:

   * MEDHOR_SUR_2601.csv
   * MEDHOR_NORTE_2601.csv
   * MEDHOR_SUR_2604.csv
   * MEDHOR_SUR_2609.csv

   El nombre del archivo MEDHOR debe cumplir el formato:

   MEDHOR_SUR_YYMM.csv
   MEDHOR_NORTE_YYMM.csv

2. Cómo generar una versión de cálculo distinta de 1

   La versión de cálculo corresponde al valor de la columna "version" del CSV generado.

   Valor normal:

   * version = 1

   Casos especiales:

   * version = 2
   * version = 3
   * version = 4
   * etc.

   Valores permitidos:

   * Entero entre 1 y 999.
   * No se aceptan valores 0, negativos, texto ni valores mayores a 999.

   Para generar version = 2 existen tres formas.

   Opción A: usar el modo avanzado

   Ejecute:

   TransformMedhor_AVANZADO.cmd

   Luego seleccione:

   * archivo MEDHOR;
   * tipo de salida: PRE, DEF, RELPRE o RELDEF;
   * versión de cálculo;
   * modo de filtro de claves;
   * revisión opcional de calendario horario.

   Esta es la opción recomendada para usuarios que necesitan una ejecución especial sin usar consola.

   Opción B: pasar la versión como segundo argumento

   Ejemplos:

   TransformMedhor_RELPRE_v1.cmd "C:\Datos\MEDHOR_SUR_2506.csv" 2

   Resultado:

   * clasificacion = 3
   * version = 2

   Otro ejemplo:

   TransformMedhor_DEF_v1.cmd "C:\Datos\MEDHOR_NORTE_2601.csv" 3

   Resultado:

   * clasificacion = 2
   * version = 3

   Opción C: copiar y renombrar un .cmd

   Esta opción permite mantener el uso por arrastrar y soltar.

   Ejemplo para RELPRE version = 2:

   1. Copie el archivo:

      TransformMedhor_RELPRE_v1.cmd

   2. Pegue la copia en la misma carpeta.

   3. Renombre la copia como:

      TransformMedhor_RELPRE_v2.cmd

   4. Arrastre el MEDHOR_*.csv sobre:

      TransformMedhor_RELPRE_v2.cmd

   Resultado:

   * clasificacion = 3
   * version = 2

   La regla general es:

   * *_v1.cmd genera version = 1
   * *_v2.cmd genera version = 2
   * *_v3.cmd genera version = 3

   Si además se entrega un segundo argumento, el segundo argumento tiene prioridad sobre el nombre del .cmd.

3. Modo avanzado

   El paquete incluye:

   TransformMedhor_AVANZADO.cmd

   Este modo permite una ejecución guiada y segura.

   El modo avanzado pregunta:

   1. Ruta del archivo MEDHOR.
      Se puede pegar la ruta o arrastrar el archivo sobre la ventana.

   2. Tipo de salida.
      Opciones:

      1 = PRE
      2 = DEF
      3 = RELPRE
      4 = RELDEF

   3. Versión de cálculo.
      Presione Enter para usar 1.
      También puede ingresar 2, 3, 4, etc., hasta 999.

   4. Filtro de claves.
      Opciones:

      1 = Procesar todo el MEDHOR.
      2 = Usar filtro actual de config\filtro_claves.toml.
      3 = Abrir config\filtro_claves.toml para editar y luego usarlo.

   5. Configuración horaria.
      El modo avanzado permite abrir config\calendario_horario.toml para revisar o editar antes de ejecutar.

   6. Resumen final.
      Antes de ejecutar, muestra archivo, clasificación, versión de cálculo, modo de filtro y calendario utilizado.

   El modo avanzado NO reemplaza los .cmd rápidos.
   El modo avanzado NO genera reglas de calendario automáticamente.
   El modo avanzado NO pregunta manualmente si hay cambio de hora, adelanto, atraso ni día del cambio.

   Las reglas de cambio horario siempre deben estar en:

   config\calendario_horario.toml

4. Salida generada

   El archivo de salida se genera en la misma carpeta donde se encuentra el MEDHOR_*.csv procesado.

   Nombres de salida:

   * Medidas_Distribuidoras_{ZONA}_{YYMM}pre.csv
   * Medidas_Distribuidoras_{ZONA}_{YYMM}def.csv
   * Medidas_Distribuidoras_{ZONA}_{YYMM}relpre.csv
   * Medidas_Distribuidoras_{ZONA}_{YYMM}reldef.csv

   Ejemplos:

   * Medidas_Distribuidoras_SUR_2601pre.csv
   * Medidas_Distribuidoras_SUR_2601def.csv
   * Medidas_Distribuidoras_SUR_2601relpre.csv
   * Medidas_Distribuidoras_SUR_2601reldef.csv

   La versión de cálculo NO cambia el nombre del archivo de salida.

   Ejemplo:

   Si se genera RELPRE con version = 2, el nombre de salida sigue siendo:

   Medidas_Distribuidoras_SUR_2506relpre.csv

   La diferencia queda dentro del CSV, en la columna:

   version

   Si ya existe un archivo con el mismo nombre, la herramienta no lo sobrescribe.
   En ese caso genera automáticamente un nuevo archivo con timestamp.

5. Formato del CSV generado

   * Separador: punto y coma (;)
   * Saltos de línea: CRLF, formato Windows
   * Encoding: UTF-8
   * Incluye encabezado
   * Medidas numéricas: 6 decimales
   * La salida conserva todos los registros del MEDHOR, salvo que se active el filtro de claves.

   Columnas generadas:

   * hora mensual
   * hora dia
   * cuarto de hora
   * clave
   * medida 1
   * medida 2
   * medida 3
   * Tipo Cálculo
   * Periodicidad
   * año
   * fecha inicio
   * fecha fin
   * clasificacion
   * version

6. Configuración horaria

   La herramienta usa el archivo:

   config\calendario_horario.toml

   Este archivo permite definir días operativos especiales por cambios de hora, sin modificar código ni recompilar el ejecutable.

   Reglas de hora dia:

   * Día normal:
     hora dia 1 a 24

   * Día con atraso horario:
     hora dia 1 a 25

   * Día con adelanto horario:
     hora dia 2 a 24

   Reglas incluidas actualmente:

   * 04-04-2026:
     día operativo con hora dia 1 a 25

   * 06-09-2026:
     día operativo con hora dia 2 a 24

   Para revisar o editar la configuración horaria, ejecute:

   Abrir_configuracion_horaria.cmd

   También puede revisarla desde:

   TransformMedhor_AVANZADO.cmd

   Advertencia operativa:

   El cambio horario no debe ingresarse manualmente en cada ejecución.
   Si existe un día con cambio horario, la regla debe quedar registrada en config\calendario_horario.toml.

7. Filtro opcional de claves

   La herramienta usa el archivo:

   config\filtro_claves.toml

   Por defecto, el filtro de claves debe venir desactivado en el paquete oficial:

   habilitado = false

   Con esta configuración, se transforma todo el archivo MEDHOR.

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

   * habilitado = false
     Transforma todo el MEDHOR.

   * habilitado = true
     Transforma solo las claves listadas.

   * modo = "include"
     Conserva únicamente las claves indicadas.

   * estricto = true
     La herramienta falla si alguna clave solicitada no existe en el MEDHOR.

   * estricto = false
     La herramienta genera la salida con las claves encontradas y deja advertencia en el log si falta alguna.

   Para revisar o editar el filtro de claves, ejecute:

   Abrir_filtro_claves.cmd

   También puede revisarlo o editarlo desde:

   TransformMedhor_AVANZADO.cmd

   En el modo avanzado se puede elegir:

   * Procesar todo el MEDHOR, ignorando el filtro de claves solo en esa ejecución.
   * Usar el filtro actual.
   * Abrir el filtro, editarlo y usarlo.

   Advertencia operativa:

   Antes de distribuir el paquete oficial, config\filtro_claves.toml debe quedar con:

   habilitado = false

8. Logs

   La herramienta genera logs para auditoría y diagnóstico:

   * TransformMedhor\TransformMedhor.log
   * Un log adicional junto al archivo de salida generado

   En los logs se informa:

   * versión del software TransformMedhor;
   * archivo de entrada;
   * archivo de salida;
   * zona, año y mes detectados;
   * clasificación utilizada;
   * versión de cálculo utilizada;
   * valor escrito en la columna CSV "version";
   * configuración horaria utilizada;
   * reglas horarias aplicadas;
   * configuración de filtro de claves utilizada;
   * si el filtro de claves fue aplicado o ignorado por ejecución;
   * claves solicitadas, si el filtro está activo;
   * cantidad de filas detectadas;
   * cantidad esperada de registros según calendario operativo;
   * errores o advertencias de ejecución.

9. Si falla

   Enviar para revisión:

   * Mensaje de error mostrado en pantalla.
   * TransformMedhor\TransformMedhor.log.
   * Log generado junto al archivo de salida, si existe.
   * Nombre exacto del archivo MEDHOR utilizado.
   * Nombre del .cmd utilizado.
   * Clasificación seleccionada: PRE, DEF, RELPRE o RELDEF.
   * Versión de cálculo utilizada.
   * Si se usó modo avanzado o modo rápido.
   * Si el filtro de claves estaba activo, inactivo o ignorado.
   * Contenido de config\calendario_horario.toml.
   * Contenido de config\filtro_claves.toml, si el filtro estaba activado.

10. Recomendación operativa

Si el MEDHOR está en una ruta de red, la herramienta puede funcionar, pero será más lenta.

Para archivos grandes se recomienda:

1. Copiar el MEDHOR a disco local.
2. Ejecutar el .cmd correspondiente:

   * TransformMedhor_PRE_v1.cmd
   * TransformMedhor_DEF_v1.cmd
   * TransformMedhor_RELPRE_v1.cmd
   * TransformMedhor_RELDEF_v1.cmd
   * TransformMedhor_AVANZADO.cmd, solo para casos especiales.
3. Revisar la salida generada.
4. Revisar el log si corresponde.
5. Copiar el resultado final a la ruta correspondiente.

Para uso normal, usar siempre los .cmd rápidos _v1.

Para version = 2 o superior, usar uno de estos métodos:

* TransformMedhor_AVANZADO.cmd.
* Segundo argumento del .cmd.
* Copia renombrada del .cmd con sufijo _v2, _v3, etc.

11. Resumen de clasificaciones

PRE:

* Archivo preliminar.
* Valor en columna clasificacion: 1

DEF:

* Archivo definitivo.
* Valor en columna clasificacion: 2

RELPRE:

* Archivo de reliquidación preliminar.
* Valor en columna clasificacion: 3

RELDEF:

* Archivo de reliquidación definitiva.
* Valor en columna clasificacion: 4

12. Resumen de versión de cálculo

version = 1:

* Caso normal.
* Se obtiene con los .cmd oficiales _v1.

version = 2:

* Caso especial.
* Se puede obtener con modo avanzado, segundo argumento o copiando y renombrando un .cmd a _v2.

version = 3 o superior:

* Caso poco frecuente.
* Se debe indicar explícitamente.
* Valores válidos: 1 a 999.

La versión de cálculo queda escrita en la columna final:

version

13. Archivos incluidos en el paquete portable

El paquete debe contener:

* TransformMedhor_PRE_v1.cmd
* TransformMedhor_DEF_v1.cmd
* TransformMedhor_RELPRE_v1.cmd
* TransformMedhor_RELDEF_v1.cmd
* TransformMedhor_AVANZADO.cmd
* Abrir_configuracion_horaria.cmd
* Abrir_filtro_claves.cmd
* README_USUARIO.txt

Carpeta config:

* config\calendario_horario.toml
* config\filtro_claves.toml

Carpeta TransformMedhor:

* TransformMedhor\TransformMedhor.exe
* Dependencias internas del ejecutable

El paquete oficial no debe incluir:

* archivos MEDHOR reales;
* archivos Medidas_Distribuidoras generados;
* archivos temporales;
* logs de pruebas;
* ZIPs antiguos;
* scripts de desarrollo;
* entorno Python .venv.

14. Validación antes de distribuir

Antes de distribuir el ZIP oficial, verificar:

1. Que existen los archivos:

   * TransformMedhor_PRE_v1.cmd
   * TransformMedhor_DEF_v1.cmd
   * TransformMedhor_RELPRE_v1.cmd
   * TransformMedhor_RELDEF_v1.cmd
   * TransformMedhor_AVANZADO.cmd

2. Que existe el ejecutable:

   * TransformMedhor\TransformMedhor.exe

3. Que existe:

   * config\calendario_horario.toml

4. Que existe:

   * config\filtro_claves.toml

5. Que config\filtro_claves.toml queda con:

   * habilitado = false

6. Que una ejecución normal con _v1 genera:

   * version = 1

7. Que una ejecución especial con version = 2 genera:

   * version = 2

8. Que los logs quedan disponibles para revisión.
