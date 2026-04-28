Vale, he visto lo que envió Oscar. Tengo algunos comentarios/dudas. Un par los incluí como comentario en el archivo pero igual mejor aqui.


Esto en resumen mejor explicado:
- En general la API hay que pensarla con funcionalidades del backend, por lo que va desacoplada de los figma. Los endpoints que se definen en Global View creo que no son necesarios porque ya har otros del detailed view que hacen lo mismo. 
- Exportar un pipeline, (/pipelines/{pipeline_id}/export), lo puede manejar el frontend con el endpoint de GET /pipelines/{pipeline_id}, no se si hace falta un endpoint dedicado.
- Para los endpoints de nodes y conections. Los soft changes (cambios no guardados) se manejarían en front; cambiando una copia local del json que define un pipeline. Y cuando se guarda, se envia todo el pipeline (incluyendo nodos y conexiones) mediante el endpoint de PUT /pipelines/{pipeline_id}. Yo los quitaría pero tampoco estoy seguro. Igual si queremos hacer el check de si una conexión es valida en back si necesitamos un endpoint para esto.
- Los dos endpoints de models devuelven ahora lo mismo. En el de listado (/models) devolvería solo id, nombre y descripción.
- No se si hace falta inlcuir un endpoint dedicado para copia de un pipeline; o si mejor que lo haga el front con una llamada a post /pipelines seguida de otra a put /pipelines/{pipeline_id}
- No se si tenemos que plantearnos incluir consideraciones de confidencialidad al listar pipelines o modelos. En general cosas de gestionar acceso.

En los schemas:
- Para Pipeline Instance, creo que no es necesario definir un schema propio con el pipeline vacio, se crea una instancia en general con ciertos campos aun sin inicializar.
- Si en campos como input_data_type los definimos con una enumeración (risk_matrix, cia_weights, cvss_metrics...) luego tenemos que definir el data model da cada uno de estos (o asumir que la gente sabe que forma tiene). La otra opción es que un modelo nos de un schema propio para entrada/salida y comprobar nosotros (con una función dedicada) que una salida coincide con los schemas de entrada de otros modelos. No se que opción es mejor la verdad.
- El listado de modelos compatibles de entrada y salida lo dejaría ajeno a cada modelo. Que ellos nos den información de entrada y salida; y ya sea front o back calcule la lista de modelos compatibles.
- En el data model de PipelineInstance se definen node_parameters, node_execution_settings y node_output_configuration. Pero en el de Model no estan separados estos tres tipos de configuración.
- Si los pipelines tienen valores de confidencialidad no se si los modelos tienen que tenerlos también. 
- Al definir node es necesario un model_id (O incluirlo en model version). No es igual model_id a node_id porque puede haber varios modelos del mismo id en un mismo pipeline.


Aquí como los escribí según fuí leyendo:
# Model JSON Schema
- No se si haría el input y output más generico. 
    - Marcar en un json serializable object el schema del objeto en general.  
- Compatible input/output models tiene que ser por tipo si eso.

Yo haría:
- Para inputs
- Nombre del input, descripción del input y schema de datos
- Lo mismo para outputs

- Configurable atributes
- Listado de objetos de tipo:
-- Name
–- Descripción
-- Either: Text, numerical or range.


# PipelineInstances
- De primeras, no tiene que haber tres objetos creo yo. 

- pipeline_models mejor si no es enum fija, tendría que ser ids de modelos que existen (con versión)
- No se como va los initial conditions.
- En initial_metadata, environment_context esta como required pero no defined (no se si dara error)
- En node: 
-- Necesario model_id (O meterlo en model version). No es igual a node_id porque puede haber varios modelos del mismo id.
-- node_parameters, node_execution_settings y node_output_configuration son distintos? Entonces tienen que definirse como distintos en model schema tambien
- En connections: source_output y target_input es el id del objeto de entrada de un modelo?


# Pipeline Empty Instance
- Creo que no deberia existir. El frontend toma el listado de modelos de un sitio, y el empty pipeline de otro. Creo que se debería trabajar siempre con pipeline instances.


# API
La API es el backend, por lo que va desacoplado de todo lo del frontend. Aunque tanto en detailed como en global haya un boton para crear pipeline, se usa el mismo endpoint para crear un objeto pipeline en back.

Todos los definidos en global. 
-- Frontend. Esta funcionalidad no se hace en back.

- /pipelines
-- Igual mencionar si se sobreescribe si ya existe pipeline con ese id o si no se permite. 
-- Debe devolver el id. O ser una llamada post a /pipelines/{pipeline_id} (Esto creo que es mal diseño porque los ids los debería manejar el back)

- /pipelines/{pipeline_id}: (PUT)
-- Mencionar que no deba permitir update de ciertos campos fundamentales. 

- /pipelines/{pipeline_id} (GET)
-- Perfe

- /pipelines/{pipeline_id}/export
-- Export se manejaría en frontend. Sería una llamada al anterior metodo GET y manejando en cliente que info imprimir en un archivo. 

- Nodes y connections
-- Los soft changes (cambios no guardados) los manejas en front. Y cuando se guarde, se envian tanto nodos como conexiones mediante el endpoint de /pipelines/{pipeline_id}: (PUT)

- /models
- /models/{model_id}
-- Bien, igual diferenciar la info que se envía en versión corta (solo nombre y descripción) y versión larga

Endpoints que igual falten:
- Los de mission (no se si es responsabilidad nuestra)
- Eliminar pipeline del backend (si lo permitimos)
- Copiar pipeline (igual se hace en front con una llamada a post /pipelines seguida de otra a put /pipelines/{pipeline_id})