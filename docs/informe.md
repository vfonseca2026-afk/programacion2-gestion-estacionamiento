# Informe técnico: gestión y cobro de estacionamiento

**Asignatura:** Programación II. **Integrantes:** Vicente Fonseca (`vfonseca2026-afk`) y Danna Ramirez (`dramirez08`).

## 1. Objetivo y organización

La solución registra vehículos, ingresos, salidas, suscripciones y pagos de un estacionamiento mediante una aplicación de escritorio. Permite consultar presentes, historiales y recaudación. Se implementó con Python, Tkinter, SQLAlchemy y SQLite.

Se separaron dominio, servicios, persistencia, procesamiento e interfaz. Los eventos de los botones recogen entradas y llaman a servicios; no implementan las fórmulas de cobro. Los servicios coordinan validaciones, repositorios y transacciones. Los modelos ORM representan el almacenamiento, mientras las clases de dominio expresan comportamiento y validaciones.

Vicente implementó principalmente vehículos, estadías, modalidades por minuto y diaria, ingresos/salidas y sus pantallas. Danna implementó principalmente el contrato de modalidades, suscripciones, persistencia, reportes, sus pantallas y la ventana principal. Ambos revisan PR, ejecutan pruebas y participan en la integración. La distribución completa y los comandos de ejecución están en el README.

## 2. Programación orientada a objetos

`Vehiculo`, `Suscripcion`, `Estadia` y `ModalidadCobro` usan atributos privados con doble guion bajo. Las propiedades de vehículo, inicio de suscripción y tarifa validan antes de asignar. `Estadia` ofrece propiedades de lectura y modifica su cierre exclusivamente mediante `finalizar`, para evitar estados parciales. El término de una suscripción es una propiedad calculada como inicio más 30 días.

`ModalidadCobro` hereda de `ABC` y declara `calcular_importe` como método abstracto. Sus subclases calculan minuto, día y mensual. `Estadia.finalizar` invoca el mismo método sobre cualquiera de ellas. El diccionario `MODALIDADES` selecciona la clase al reconstruir una estadía persistida; no reemplaza las fórmulas mediante una cadena de condiciones.

La mensualidad distingue dos importes: el precio de contratación ($50.000) y el cobro adicional de una estadía cubierta ($0). La cobertura se decide al ingresar y se conserva mediante `suscripcion_id`, incluso si vence antes de salir.

### UML de dominio

Los atributos precedidos por `-` son privados; los miembros con `+` son públicos. Se muestran miembros relevantes, no todos los auxiliares. Las propiedades permiten acceso controlado a los atributos privados.

```mermaid
classDiagram
class ModalidadCobro {
  <<abstract>>
  -int __tarifa
  +tarifa int
  +validar_periodo(ingreso, salida)
  +calcular_importe(ingreso, salida) int*
}
class ModalidadPorMinuto {
  +calcular_importe(ingreso, salida) int
}
class ModalidadDiaria {
  +calcular_importe(ingreso, salida) int
}
class ModalidadMensual {
  +calcular_importe(ingreso, salida) int
}
class Vehiculo {
  -str __patente
  -str __responsable
  -str __contacto
  +patente str
  +responsable str
  +contacto str
  +validar_texto(valor, campo) str
}
class Estadia {
  -int __vehiculo_id
  -datetime __ingreso
  -ModalidadCobro __modalidad
  -datetime __salida
  -int __monto
  +activa bool
  +finalizar(salida) int
}
class Suscripcion {
  -int __vehiculo_id
  -datetime __inicio
  +inicio datetime
  +fin datetime
  +esta_vigente(fecha) bool
  +se_superpone_con(otra) bool
}
ModalidadCobro <|-- ModalidadPorMinuto
ModalidadCobro <|-- ModalidadDiaria
ModalidadCobro <|-- ModalidadMensual
Estadia --> "1" ModalidadCobro : delega el calculo
```

En el dominio, estadía y suscripción guardan el identificador del vehículo, no una referencia a un objeto `Vehiculo`. Las relaciones navegables se encuentran en los modelos ORM siguientes. No existe una clase de dominio `Pago` implementada: el pago se representa con `PagoModel` y se coordina desde servicios.

## 3. Persistencia y transacciones

SQLite almacena cuatro tablas mediante SQLAlchemy. Se habilitan claves foráneas en cada conexión del motor principal. La patente es única; un índice único parcial impide dos estadías activas del mismo vehículo. Las restricciones de comprobación validan modalidades, tarifas, origen de pago y coherencia de salida/monto.

Cada pago pertenece a una estadía o a una suscripción, nunca a ambas. Las claves de origen únicas impiden registrar dos pagos para el mismo origen. Los servicios de salida y contratación usan un solo `commit`; cualquier fallo provoca `rollback`. Los repositorios usan `flush` para obtener IDs y comprobar restricciones sin confirmar anticipadamente.

`BEGIN IMMEDIATE` reserva la escritura en SQLite antes de comprobar condiciones de operaciones compuestas. En contratación evita que dos escritores validen simultáneamente un período como disponible. El control de superposición y la correspondencia de vehículo/cobertura se implementan en los servicios; no todas las reglas del negocio están expresadas como restricciones SQL.

### UML de persistencia

```mermaid
classDiagram
class VehiculoModel {
  +int id
  +str patente
  +str responsable
  +str contacto
}
class EstadiaModel {
  +int id
  +int vehiculo_id
  +datetime ingreso
  +datetime salida
  +str modalidad
  +int tarifa
  +int monto
  +int suscripcion_id
}
class SuscripcionModel {
  +int id
  +int vehiculo_id
  +datetime inicio
  +datetime fin
  +int tarifa
}
class PagoModel {
  +int id
  +datetime fecha
  +int monto
  +str modalidad
  +int estadia_id
  +int suscripcion_id
}
VehiculoModel "1" -- "0..*" EstadiaModel
VehiculoModel "1" -- "0..*" SuscripcionModel
SuscripcionModel "0..1" -- "0..*" EstadiaModel : cobertura
EstadiaModel "0..1" -- "0..1" PagoModel : origen
SuscripcionModel "0..1" -- "0..1" PagoModel : origen
```

Restricción adicional: cada pago debe tener exactamente uno de los dos orígenes. En una estadía activa, salida y monto son nulos. En una mensual finalizada, monto es cero y no existe pago de estadía. Los atributos ORM son públicos siguiendo las convenciones de SQLAlchemy.

## 4. Programación funcional e interfaz

`filtrar_pagos` usa `filter` y `lambda` para seleccionar por patente, modalidad y fecha; `map` devuelve copias de los diccionarios. `resumir_recaudacion` combina `filter`, `reduce` y `lambda` para acumular pagos y distribuirlos por modalidad. Ambas funciones son puras: reciben registros y fechas explícitamente, no leen el reloj, no consultan SQLite y no actualizan la interfaz ni las entradas. `ServicioConsultas` obtiene los datos y utiliza estas funciones en la pantalla de reportes.

La interfaz se organiza en cuatro pestañas: vehículos, ingresos/salidas, suscripciones e historiales/recaudación. Permite fechas manuales para demostraciones. Las consultas usan intervalos con inicio incluido y fin excluido. El historial de estadías usa fecha de ingreso; pagos y recaudación usan fecha de registro del pago. El resumen general solo aplica el período, mientras las tablas también permiten patente y modalidad.

Los errores de validación muestran mensajes y los errores SQLAlchemy muestran un aviso de almacenamiento. Las tablas operativas se actualizan al modificar datos; las consultas se refrescan al abrir la pestaña o aplicar filtros.

## 5. Verificación y evidencias

La revisión de los archivos integrados y de la propuesta de carga se ejecutó en un entorno aislado: **42 pruebas automatizadas aprobaron** (38 existentes y cuatro de datos de ejemplo). Este resultado no certifica por sí solo la interacción visual ni el estado de una futura versión del repositorio.

Después de integrar estos archivos, el equipo debe adjuntar su ejecución final:

```powershell
& "./.venv/Scripts/python.exe" -m unittest discover -s pruebas -v 2>&1 | Tee-Object -FilePath docs/resultado_pruebas.txt
git rev-parse HEAD
```

Registrar aquí el commit evaluado: **pendiente de completar después de integrar**.

| Caso de la pauta | Resultado esperado | Resultado automático comprobado / evidencia |
|---|---|---|
| Ingreso y salida | Cierre y un pago | Aprobado: `test_ingreso_salida_y_pago`. |
| 1 minuto y 10 segundos | Dos minutos, $60 | Aprobado: `test_redondeo_por_minuto`. |
| 24 h y 24 h + 1 min | Un día y dos días | Aprobado: `test_redondeo_diario`. |
| Suscripción vigente | Salida cero, sin segundo pago | Aprobado: `test_cobertura_se_conserva_aunque_venza`. |
| Suscripción vencida | Nuevo ingreso sin cobertura mensual | Aprobado: `test_vencimiento_exacto_no_cubre_nuevo_ingreso`. |
| Doble ingreso | Rechazo y una estadía activa | Aprobado: `test_rechaza_doble_ingreso`. |
| Persistencia | Datos conservados al reabrir almacenamiento | Aprobado: `test_persistencia_al_reabrir_archivo`; reinicio manual de GUI pendiente de evidencia. |
| Recaudación mensual | Un pago por contratación | Aprobado: pruebas de cobertura y `test_carga_y_recaudacion`. |
| Datos incorrectos | Rechazo y mensaje sin cerrar GUI | Rechazos de dominio/servicios aprobados; mensaje visual pendiente de evidencia. |

También se comprobaron: límites inclusivo/exclusivo, períodos consecutivos, superposición, patentes duplicadas, rollback de contratación/pago y salida/pago, repetición del generador y reversión completa de su carga.

### Registro manual que debe completar el equipo

El usuario confirmó que la aplicación abre correctamente. No se adjuntaron aún capturas de los flujos siguientes. No deben marcarse como realizados antes de ejecutarlos.

| Comprobación | Obtenido | Evidencia |
|---|---|---|
| Registrar vehículo y verlo en las otras pestañas | Pendiente | Captura o descripción precisa pendiente. |
| Registrar ingreso y salida, comprobar pago y total | Pendiente | Captura o descripción precisa pendiente. |
| Contratar mensual y salir sin otro pago | Pendiente | Captura o descripción precisa pendiente. |
| Introducir fecha inválida y continuar utilizando la app | Pendiente | Captura del mensaje pendiente. |
| Cerrar y abrir, comprobar mismos IDs/datos | Pendiente | IDs y capturas antes/después pendientes. |
| Filtrar historial y revisar recaudación del período | Pendiente | Filtros y resultado obtenido pendientes. |

Las capturas pueden guardarse en `docs/capturas/` y enlazarse desde esta tabla. Los resultados reales se agregan a este informe; no es necesario otro archivo `evidencias.md`.

## 6. Limitaciones y decisiones

- Un solo estacionamiento, sin autenticación, cobro bancario, dispositivos ni control de cupos.
- Fechas locales sin zona horaria; no se modelan cambios de horario de verano ni husos distintos.
- Fechas editables para pruebas; no hay restricción que impida introducir fechas futuras.
- SQLite crea tablas faltantes, pero no migra automáticamente tablas existentes.
- Reportes en memoria adecuados para pocos registros; un volumen grande requeriría consultas agregadas y paginación.
- La aplicación valida las operaciones normales. Escrituras externas directas podrían evadir reglas que pertenecen a los servicios.
- La carga de ejemplo construye registros ficticios con las clases de dominio y modelos dentro de una transacción única. No sustituye las pruebas de los servicios de uso cotidiano.
- Las pruebas automáticas no cubren todos los eventos gráficos; las evidencias manuales finales deben completarse antes de entregar.
