# Sistema de gestión y cobro de estacionamiento

Proyecto integrador de Programación II. Aplicación de escritorio para un estacionamiento, desarrollada con Python, Tkinter, SQLAlchemy y SQLite.

## Integrantes y distribución

| Integrante | GitHub | Correo | Aportes principales |
|---|---|---|---|
| Vicente Fonseca | vfonseca2026-afk | vfonseca2026@alu.uct.cl | Vehículos, estadías, cobro por minuto y diario, ingresos y salidas, pantallas correspondientes, entorno y datos de ejemplo. |
| Danna Ramirez | dramirez08 | dramirez2026@alu.uct.cl | Contrato abstracto de cobro, modalidad mensual, suscripciones, modelos persistentes, consultas, reportes, ventana principal y documentación técnica. |

Ambos participan en pruebas, revisión de PR e integración. Ramas individuales: `feature/vicente` y `feature/danna`. Los cambios se incorporan a `main` mediante PR con revisión del otro integrante.

## Funcionalidades

- Registro y consulta de vehículos y contacto de su responsable.
- Ingresos por minuto o día; cobertura mensual automática cuando corresponde.
- Salidas con cálculo de cobro y registro de pago en una única transacción.
- Contratación mensual con pago atómico y control de períodos superpuestos.
- Consulta de vehículos presentes.
- Historiales de estadías y pagos con filtros por patente, fechas y modalidad.
- Recaudación total y distribución por modalidad para un período.

## Instalación en Windows

Requiere Git y Python 3.10 o superior con Tkinter. Se recomienda utilizar la misma versión de Python en ambos computadores.

```powershell
git clone https://github.com/vfonseca2026-afk/programacion2-gestion-estacionamiento.git
cd programacion2-gestion-estacionamiento
py -m venv .venv
& "./.venv/Scripts/python.exe" -m pip install -r requirements.txt
```

Tkinter, SQLite y unittest pertenecen a la biblioteca estándar; SQLAlchemy se instala desde `requirements.txt`. Para comprobar Tkinter:

```powershell
& "./.venv/Scripts/python.exe" -m tkinter
```

## Ejecución

```powershell
& "./.venv/Scripts/python.exe" main.py
```

Al iniciar se crean las tablas que no existan. La información se almacena en `estacionamiento.db`, en la raíz del proyecto, y se conserva al cerrar y volver a abrir. No es necesario activar el entorno virtual ni iniciar un servidor de base de datos.

El archivo de base de datos y el entorno virtual no se suben a Git. El arranque no modifica automáticamente el esquema de tablas existentes si se cambia el código de los modelos.

## Tarifas y reglas

| Modalidad | Tarifa | Regla |
|---|---:|---|
| Minuto | $30 CLP | Cada minuto iniciado; mínimo un minuto. |
| Diaria | $10.000 CLP | Cada bloque iniciado de 24 horas desde el ingreso; mínimo un bloque. |
| Mensual | $50.000 CLP | Cobertura durante 30 días consecutivos. Se paga al contratar. |

Una permanencia de 70 segundos cuesta $60. Exactamente 24 horas cuestan $10.000; 24 horas y un minuto, $20.000.

La vigencia mensual incluye el inicio y excluye el término. Una estadía iniciada con cobertura permanece cubierta hasta su salida aunque la suscripción venza. Esa salida registra monto cero y no genera otro pago. La tarifa aplicada se conserva en la estadía o suscripción.

No se permiten patentes duplicadas, dos estadías activas del mismo vehículo ni suscripciones superpuestas del mismo vehículo. La patente se normaliza eliminando espacios y guiones y convirtiendo a mayúsculas; no se impone un formato nacional específico.

## Ejemplo de uso

1. En **Vehículos**, registrar patente, responsable y contacto.
2. En **Ingresos y salidas**, seleccionar vehículo y modalidad. Una fecha vacía utiliza la hora actual.
3. Seleccionar su estadía en la tabla de presentes y registrar la salida. Se informa el importe y se registra el pago cuando corresponde.
4. En **Suscripciones**, seleccionar otro vehículo y contratar 30 días. Al ingresar durante ese período, su modalidad se asigna automáticamente como mensual.
5. Revisar **Historiales y recaudación**. Limpiar los filtros para ver todos los registros.

Se admiten fechas `AAAA-MM-DD HH:MM:SS`, `AAAA-MM-DD HH:MM` o `AAAA-MM-DD` (medianoche). Se usan fechas locales sin zona horaria. Las fechas editables permiten demostrar casos con tiempos predefinidos sin esperar horas o días.

Los intervalos de consulta incluyen **Desde** y excluyen **Hasta**. Para consultar un día completo, colocar como Hasta la fecha del día siguiente. Las estadías se filtran por su ingreso; los pagos, por el momento de registro del pago. Una salida con fecha manual registra el pago en el momento de ejecutar la operación en la interfaz.

La tabla de pagos admite filtro por patente y modalidad. El resumen de recaudación considera únicamente el período elegido e incluye todas las patentes y modalidades, como indica su encabezado.

## Datos de ejemplo

Cerrar la aplicación y ejecutar una vez:

```powershell
& "./.venv/Scripts/python.exe" datos_ejemplo.py
& "./.venv/Scripts/python.exe" main.py
```

El script agrega registros ficticios sin borrar datos anteriores. Toda la carga se confirma en una transacción; un fallo revierte el conjunto. Si existe alguna patente `DEMO01` a `DEMO04`, se detiene sin cambios para evitar duplicaciones. No rellena ni repara una carga previamente modificada.

| Patente | Escenario al cargar |
|---|---|
| DEMO01 | Estadía de 70 segundos finalizada: $60. |
| DEMO02 | Estadía de 24 horas y un minuto finalizada: $20.000. |
| DEMO03 | Suscripción iniciada hace un día y estadía mensual activa. |
| DEMO04 | Suscripción vencida; una estadía histórica comenzó cubierta y terminó después del vencimiento sin otro pago. |

Se agregan cuatro vehículos, dos suscripciones, cuatro estadías y cuatro pagos. Su recaudación total inicial es **$120.060**: $60 por minuto, $20.000 diarios y $100.000 mensuales. Si ya había pagos, la recaudación general será mayor. Las fechas se calculan respecto del momento de carga; los pagos mensuales de ejemplo se registran en sus respectivas fechas de contratación.

## Pruebas

```powershell
& "./.venv/Scripts/python.exe" -m unittest discover -s pruebas -v
```

Con todos los archivos de esta entrega integrados se esperan 42 pruebas. Usan bases en memoria o archivos temporales; no modifican `estacionamiento.db`. Cubren dominio, redondeos, vigencia, superposición, duplicados, atomicidad, reportes y datos de ejemplo. La prueba de persistencia cierra el motor y vuelve a abrir el archivo SQLite.

Las pruebas automatizadas no sustituyen la comprobación manual de formularios, mensajes y actualización de tablas. El informe distingue los resultados automáticos de las verificaciones visuales pendientes o realizadas.

## Organización

```text
dominio/          Entidades y modalidades de cobro
persistencia/     Conexión, modelos ORM y repositorios
servicios/        Casos de uso y límites de transacción
procesamiento/    Filtrado y recaudación mediante funciones puras
interfaz/         Ventanas y formularios Tkinter
pruebas/          Pruebas automatizadas
docs/             Informe y diagramas UML
main.py           Inicialización y apertura de la interfaz
datos_ejemplo.py  Carga explícita de datos ficticios
```

Flujo habitual: interfaz → servicio → dominio/repositorio → SQLAlchemy → SQLite. El servicio confirma o revierte la operación y devuelve datos para actualizar la interfaz.

## Documentación y alcance

- [Informe técnico y verificaciones](docs/informe.md).
- [Diagramas UML en PlantUML](docs/diagrama_clases.puml). El informe también incluye diagramas Mermaid visibles en GitHub.

Se gestiona un único estacionamiento. No hay autenticación, dispositivos físicos, pasarela bancaria ni gestión de cupos. Registrar un pago representa que fue realizado; no procesa una transferencia. Los reportes cargan datos en memoria, apropiado para el tamaño académico del proyecto. Ambos integrantes deben poder explicar los módulos y las decisiones de diseño.
