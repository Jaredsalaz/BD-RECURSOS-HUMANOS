-- ===================================================
-- CONSULTAS ÚTILES PARA LA BASE DE DATOS DE RECURSOS HUMANOS
-- ===================================================

-- ===================================================
-- 1. CONSULTAS BÁSICAS DE EMPLEADOS
-- ===================================================

-- Listar todos los empleados con información básica
SELECT 
    e.id_empleado,
    e.primer_nombre || ' ' || e.apellido AS nombre_completo,
    e.email,
    t.titulo_trabajo,
    d.nombre_departamento,
    e.salario
FROM empleados e
JOIN trabajos t ON e.id_trabajo = t.id_trabajo
JOIN departamentos d ON e.id_departamento = d.id_departamento
ORDER BY e.apellido, e.primer_nombre;

-- Empleados con sus gerentes
SELECT 
    e.primer_nombre || ' ' || e.apellido AS empleado,
    NVL(g.primer_nombre || ' ' || g.apellido, 'Sin gerente') AS gerente,
    d.nombre_departamento
FROM empleados e
LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
JOIN departamentos d ON e.id_departamento = d.id_departamento
ORDER BY d.nombre_departamento, e.apellido;

-- ===================================================
-- 2. CONSULTAS DE DEPARTAMENTOS Y UBICACIONES
-- ===================================================

-- Departamentos con ubicación completa
SELECT 
    d.nombre_departamento,
    u.ciudad,
    u.estado_provincia,
    p.nombre_pais,
    r.nombre_region,
    COUNT(e.id_empleado) AS total_empleados
FROM departamentos d
JOIN ubicaciones u ON d.id_ubicacion = u.id_ubicacion
JOIN paises p ON u.id_pais = p.id_pais
JOIN regiones r ON p.id_region = r.id_region
LEFT JOIN empleados e ON d.id_departamento = e.id_departamento
GROUP BY d.nombre_departamento, u.ciudad, u.estado_provincia, p.nombre_pais, r.nombre_region
ORDER BY d.nombre_departamento;

-- Gerentes de cada departamento
SELECT 
    d.nombre_departamento,
    g.primer_nombre || ' ' || g.apellido AS gerente,
    g.email AS email_gerente,
    COUNT(e.id_empleado) AS empleados_a_cargo
FROM departamentos d
LEFT JOIN empleados g ON d.id_gerente = g.id_empleado
LEFT JOIN empleados e ON g.id_empleado = e.id_gerente
GROUP BY d.nombre_departamento, g.primer_nombre, g.apellido, g.email
ORDER BY d.nombre_departamento;

-- ===================================================
-- 3. ANÁLISIS DE SALARIOS
-- ===================================================

-- Estadísticas de salarios por departamento
SELECT 
    d.nombre_departamento,
    COUNT(e.id_empleado) AS total_empleados,
    ROUND(AVG(e.salario), 2) AS salario_promedio,
    MIN(e.salario) AS salario_minimo,
    MAX(e.salario) AS salario_maximo,
    ROUND(SUM(e.salario), 2) AS masa_salarial
FROM departamentos d
LEFT JOIN empleados e ON d.id_departamento = e.id_departamento
GROUP BY d.nombre_departamento
ORDER BY salario_promedio DESC;

-- Empleados con salarios fuera del rango del puesto
SELECT 
    e.primer_nombre || ' ' || e.apellido AS empleado,
    e.salario AS salario_actual,
    t.titulo_trabajo,
    t.salario_minimo,
    t.salario_maximo,
    CASE 
        WHEN e.salario < t.salario_minimo THEN 'Bajo el mínimo'
        WHEN e.salario > t.salario_maximo THEN 'Sobre el máximo'
        ELSE 'En rango'
    END AS estado_salario
FROM empleados e
JOIN trabajos t ON e.id_trabajo = t.id_trabajo
WHERE e.salario < t.salario_minimo OR e.salario > t.salario_maximo
ORDER BY e.salario;

-- ===================================================
-- 4. HISTORIAL LABORAL
-- ===================================================

-- Historial completo de trabajos por empleado
SELECT 
    e.primer_nombre || ' ' || e.apellido AS empleado,
    ht.fecha_inicio,
    ht.fecha_fin,
    t.titulo_trabajo,
    d.nombre_departamento,
    ROUND((ht.fecha_fin - ht.fecha_inicio) / 365.25, 1) AS años_en_puesto
FROM historial_trabajos ht
JOIN empleados e ON ht.id_empleado = e.id_empleado
JOIN trabajos t ON ht.id_trabajo = t.id_trabajo
JOIN departamentos d ON ht.id_departamento = d.id_departamento
ORDER BY e.apellido, ht.fecha_inicio;

-- Empleados con experiencia en múltiples departamentos
SELECT 
    e.primer_nombre || ' ' || e.apellido AS empleado,
    COUNT(DISTINCT ht.id_departamento) + 1 AS departamentos_trabajados,
    ROUND(MONTHS_BETWEEN(SYSDATE, e.fecha_contratacion) / 12, 1) AS años_empresa
FROM empleados e
LEFT JOIN historial_trabajos ht ON e.id_empleado = ht.id_empleado
GROUP BY e.id_empleado, e.primer_nombre, e.apellido, e.fecha_contratacion
HAVING COUNT(DISTINCT ht.id_departamento) > 0
ORDER BY departamentos_trabajados DESC;

-- ===================================================
-- 5. CONSULTAS DE NEGOCIO
-- ===================================================

-- Empleados contratados por año
SELECT 
    EXTRACT(YEAR FROM fecha_contratacion) AS año_contratacion,
    COUNT(*) AS empleados_contratados,
    ROUND(AVG(salario), 2) AS salario_promedio_inicial
FROM empleados
GROUP BY EXTRACT(YEAR FROM fecha_contratacion)
ORDER BY año_contratacion;

-- Distribución de empleados por puesto de trabajo
SELECT 
    t.titulo_trabajo,
    COUNT(e.id_empleado) AS cantidad_empleados,
    ROUND(AVG(e.salario), 2) AS salario_promedio,
    ROUND(COUNT(e.id_empleado) * 100.0 / (SELECT COUNT(*) FROM empleados), 1) AS porcentaje_total
FROM trabajos t
LEFT JOIN empleados e ON t.id_trabajo = e.id_trabajo
GROUP BY t.titulo_trabajo, t.salario_minimo
ORDER BY cantidad_empleados DESC;

-- Empleados con comisiones (vendedores)
SELECT 
    e.primer_nombre || ' ' || e.apellido AS vendedor,
    e.salario AS salario_base,
    e.porcentaje_comision,
    ROUND(e.salario * (1 + NVL(e.porcentaje_comision, 0)), 2) AS ingreso_potencial,
    d.nombre_departamento
FROM empleados e
JOIN departamentos d ON e.id_departamento = d.id_departamento
WHERE e.porcentaje_comision IS NOT NULL
ORDER BY e.porcentaje_comision DESC;

-- ===================================================
-- 6. CONSULTAS JERÁRQUICAS
-- ===================================================

-- Estructura organizacional (usando CONNECT BY)
SELECT 
    LEVEL as nivel_jerarquico,
    LPAD(' ', (LEVEL-1)*4) || primer_nombre || ' ' || apellido AS estructura,
    titulo_trabajo,
    nombre_departamento,
    salario
FROM empleados e
JOIN trabajos t ON e.id_trabajo = t.id_trabajo
JOIN departamentos d ON e.id_departamento = d.id_departamento
START WITH id_gerente IS NULL
CONNECT BY PRIOR id_empleado = id_gerente
ORDER SIBLINGS BY apellido;

-- Contar subordinados directos por gerente
SELECT 
    g.primer_nombre || ' ' || g.apellido AS gerente,
    COUNT(e.id_empleado) AS subordinados_directos,
    ROUND(AVG(e.salario), 2) AS salario_promedio_equipo
FROM empleados g
LEFT JOIN empleados e ON g.id_empleado = e.id_gerente
WHERE EXISTS (SELECT 1 FROM empleados WHERE id_gerente = g.id_empleado)
GROUP BY g.id_empleado, g.primer_nombre, g.apellido
ORDER BY subordinados_directos DESC;

-- ===================================================
-- 7. REPORTES EJECUTIVOS
-- ===================================================

-- Resumen ejecutivo por región
SELECT 
    r.nombre_region,
    COUNT(DISTINCT p.id_pais) AS paises,
    COUNT(DISTINCT u.id_ubicacion) AS ubicaciones,
    COUNT(DISTINCT d.id_departamento) AS departamentos,
    COUNT(e.id_empleado) AS total_empleados,
    ROUND(AVG(e.salario), 2) AS salario_promedio,
    ROUND(SUM(e.salario), 2) AS masa_salarial_total
FROM regiones r
LEFT JOIN paises p ON r.id_region = p.id_region
LEFT JOIN ubicaciones u ON p.id_pais = u.id_pais
LEFT JOIN departamentos d ON u.id_ubicacion = d.id_ubicacion
LEFT JOIN empleados e ON d.id_departamento = e.id_departamento
GROUP BY r.id_region, r.nombre_region
ORDER BY total_empleados DESC;

-- Indicadores clave de recursos humanos
SELECT 
    'Total de Empleados' AS indicador,
    TO_CHAR(COUNT(*)) AS valor
FROM empleados
UNION ALL
SELECT 
    'Salario Promedio' AS indicador,
    TO_CHAR(ROUND(AVG(salario), 2), '999,999.99') AS valor
FROM empleados
UNION ALL
SELECT 
    'Departamentos Activos' AS indicador,
    TO_CHAR(COUNT(DISTINCT id_departamento)) AS valor
FROM empleados
UNION ALL
SELECT 
    'Empleados con Comisión' AS indicador,
    TO_CHAR(COUNT(*)) AS valor
FROM empleados
WHERE porcentaje_comision IS NOT NULL;

-- ===================================================
-- FIN DE CONSULTAS
-- ===================================================
