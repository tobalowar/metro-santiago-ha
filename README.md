# Metro de Santiago para Home Assistant

Integración comunitaria. Consulta el estado de todas las líneas y estaciones con una única petición cada 60 segundos. Se configura desde la interfaz de Home Assistant.

## Instalación con HACS

1. Descomprime el proyecto y crea un repositorio en GitHub con una descripción y la sección Issues habilitada.
2. Desde la carpeta descomprimida, ejecuta `python preparar_hacs.py TU_USUARIO/TU_REPOSITORIO` con los datos reales. En Windows también puedes usar `py`. Para un repositorio de una organización, añade `--mantenedor TU_USUARIO`.
3. Sube el contenido descomprimido al repositorio. En la raíz deben quedar `hacs.json`, `README.md` y `custom_components/`. HACS puede instalar desde la rama predeterminada.
4. En HACS abre el menú de tres puntos, selecciona **Repositorios personalizados**, pega la URL del repositorio y elige **Integración**. Agrega el repositorio, busca **Metro de Santiago** en HACS y pulsa **Descargar**.
5. Reinicia Home Assistant y ve a **Ajustes → Dispositivos y servicios → Añadir integración → Metro de Santiago**. Confirma el alta. Cada dispositivo representa una línea y agrupa sus sensores.

## Instalación directa

Copia únicamente la carpeta `custom_components/metro_santiago` en `/config/custom_components/` para que exista `/config/custom_components/metro_santiago/manifest.json`. Luego sigue el paso 5. Esta vía funciona sin preparar el repositorio.

## Estados y automatizaciones

Todos los sensores usan el campo `estado` como valor nativo de tipo entero. En plantillas, Home Assistant devuelve texto con `states()`. Para comparar el código usa, por ejemplo, `{{ states('sensor.metro_los_heroes_l1') | int(none) == 2 }}`. Los demás campos del objeto se conservan como atributos con sus nombres originales, incluidos los campos vacíos y la lista completa `estaciones` de cada línea. El atributo `linea` identifica la línea de la entidad.

| Ejemplo de entidad | Estado en la muestra | Atributos de interés |
| --- | --- | --- |
| `sensor.metro_linea_1` | `1` | `mensaje_app: Línea disponible`, `estaciones` |
| `sensor.metro_los_heroes_l1` | `2` | `descripcion_app: Cierre temporal`, `codigo: LH`, `combinacion: L2` |
| `sensor.metro_neptuno_l1` | `1` | `descripcion_app: Habilitada`, `codigo: NP` |

Al actualizar desde 0.1.0, ajusta las automatizaciones que leían el atributo `estado` o comparaban el estado con una descripción. Para el cierre temporal de la muestra, selecciona la entidad de estación en un disparador de estado, deja vacío el selector de atributo y escribe `2` como valor de destino.

## Disponibilidad

Home Assistant necesita acceso HTTPS a la [API de Metro](https://www.metro.cl/api/estadoRedDetalle.php). Una respuesta HTML, una respuesta inválida o un error de conexión deja los sensores sin disponibilidad hasta la siguiente consulta correcta. Si falla la primera consulta, Home Assistant reintenta la configuración. Una estación que deja de aparecer pasa a no disponible. Las líneas y estaciones nuevas se incorporan automáticamente.

[Documentación de repositorios personalizados en HACS](https://www.hacs.xyz/docs/faq/custom_repositories/)
