# Base de Datos de Recursos Humanos

## Descripción
Esta base de datos está diseñada para gestionar la información de recursos humanos de una empresa, incluyendo empleados, departamentos, ubicaciones, trabajos y historial laboral.

## Estructura de la Base de Datos

### Tablas Principales

#### 1. **REGIONES**
- `id_region`: Identificador único de la región
- `nombre_region`: Nombre de la región (América del Norte, Europa, etc.)

#### 2. **PAISES**
- `id_pais`: Código de país (2 caracteres)
- `nombre_pais`: Nombre completo del país
- `id_region`: Referencia a la región

#### 3. **UBICACIONES**
- `id_ubicacion`: Identificador único de la ubicación
- `direccion_calle`: Dirección completa
- `codigo_postal`: Código postal
- `ciudad`: Ciudad
- `estado_provincia`: Estado o provincia
- `id_pais`: Referencia al país

#### 4. **DEPARTAMENTOS**
- `id_departamento`: Identificador único del departamento
- `nombre_departamento`: Nombre del departamento
- `id_gerente`: Referencia al empleado gerente
- `id_ubicacion`: Referencia a la ubicación

#### 5. **TRABAJOS**
- `id_trabajo`: Código único del trabajo
- `titulo_trabajo`: Título del puesto
- `salario_minimo`: Salario mínimo para el puesto
- `salario_maximo`: Salario máximo para el puesto

#### 6. **GRADOS_TRABAJO**
- `nivel_grado`: Nivel del grado (A, B, C, D, E)
- `salario_mas_bajo`: Salario más bajo del grado
- `salario_mas_alto`: Salario más alto del grado

#### 7. **EMPLEADOS**
- `id_empleado`: Identificador único del empleado
- `id_gerente`: Referencia al gerente directo
- `id_departamento`: Referencia al departamento
- `primer_nombre`: Primer nombre del empleado
- `apellido`: Apellido del empleado
- `email`: Correo electrónico (único)
- `numero_telefono`: Número de teléfono
- `fecha_contratacion`: Fecha de contratación
- `id_trabajo`: Referencia al trabajo/puesto
- `salario`: Salario actual
- `porcentaje_comision`: Porcentaje de comisión (para vendedores)

#### 8. **HISTORIAL_TRABAJOS**
- `id_empleado`: Referencia al empleado
- `fecha_inicio`: Fecha de inicio en el puesto
- `fecha_fin`: Fecha de fin en el puesto
- `id_trabajo`: Referencia al trabajo
- `id_departamento`: Referencia al departamento

## Relaciones

### Relaciones Principales:
1. **Regiones → Países**: Una región puede tener múltiples países
2. **Países → Ubicaciones**: Un país puede tener múltiples ubicaciones
3. **Ubicaciones → Departamentos**: Una ubicación puede tener múltiples departamentos
4. **Empleados → Departamentos**: Un empleado pertenece a un departamento
5. **Empleados → Trabajos**: Un empleado tiene un trabajo/puesto
6. **Empleados → Empleados**: Relación jerárquica (gerente-subordinado)
7. **Historial_Trabajos**: Registra los cambios de puesto de los empleados

## Datos de Ejemplo

El script incluye datos de ejemplo que contienen:
- 4 regiones (América del Norte, América del Sur, Europa, Asia)
- 8 países
- 4 ubicaciones en diferentes ciudades
- 5 departamentos (Administración, Contabilidad, Ventas, Tecnología, Recursos Humanos)
- 6 tipos de trabajos
- 5 grados de trabajo
- 6 empleados con diferentes puestos y relaciones jerárquicas

## Consultas de Ejemplo

El script incluye ejemplos de consultas comentadas para:
1. Mostrar empleados con información básica
2. Mostrar relaciones jerárquicas (empleado-gerente)
3. Mostrar departamentos con ubicación geográfica

## Instrucciones de Uso

1. Ejecutar el script completo en Oracle Database
2. El script eliminará las tablas existentes si las hay
3. Creará todas las tablas con sus restricciones
4. Insertará los datos de ejemplo
5. Confirmará los cambios con COMMIT

## Características Técnicas

- Compatible con Oracle Database
- Usa restricciones de integridad referencial
- Incluye restricciones de verificación (CHECK)
- Maneja claves primarias y foráneas
- Campos únicos donde corresponde (email)
- Validaciones de datos (salarios positivos, fechas coherentes)

## Autor
Creado para el curso de Base de Datos Oracle - Semestre 8
Fecha: 10 de Agosto, 2025
