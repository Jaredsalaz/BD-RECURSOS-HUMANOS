-- ===================================================
-- SCRIPT DE MANTENIMIENTO - BASE DE DATOS RECURSOS HUMANOS
-- Procedimientos, funciones y triggers para mantenimiento
-- ===================================================

-- ===================================================
-- PROCEDIMIENTOS ALMACENADOS
-- ===================================================

-- Procedimiento para contratar un nuevo empleado
CREATE OR REPLACE PROCEDURE contratar_empleado(
    p_id_empleado IN NUMBER,
    p_primer_nombre IN VARCHAR2,
    p_apellido IN VARCHAR2,
    p_email IN VARCHAR2,
    p_telefono IN VARCHAR2,
    p_id_trabajo IN VARCHAR2,
    p_salario IN NUMBER,
    p_id_departamento IN NUMBER,
    p_id_gerente IN NUMBER DEFAULT NULL,
    p_porcentaje_comision IN NUMBER DEFAULT NULL
) AS
BEGIN
    INSERT INTO empleados (
        id_empleado, primer_nombre, apellido, email, numero_telefono,
        fecha_contratacion, id_trabajo, salario, id_departamento,
        id_gerente, porcentaje_comision
    ) VALUES (
        p_id_empleado, p_primer_nombre, p_apellido, p_email, p_telefono,
        SYSDATE, p_id_trabajo, p_salario, p_id_departamento,
        p_id_gerente, p_porcentaje_comision
    );
    
    DBMS_OUTPUT.PUT_LINE('Empleado ' || p_primer_nombre || ' ' || p_apellido || ' contratado exitosamente.');
    COMMIT;
EXCEPTION
    WHEN DUP_VAL_ON_INDEX THEN
        DBMS_OUTPUT.PUT_LINE('Error: El empleado con ID ' || p_id_empleado || ' ya existe.');
        ROLLBACK;
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE('Error al contratar empleado: ' || SQLERRM);
        ROLLBACK;
END contratar_empleado;
/

-- Procedimiento para cambiar de departamento
CREATE OR REPLACE PROCEDURE cambiar_departamento(
    p_id_empleado IN NUMBER,
    p_nuevo_departamento IN NUMBER,
    p_nuevo_trabajo IN VARCHAR2 DEFAULT NULL
) AS
    v_trabajo_actual VARCHAR2(10);
    v_departamento_actual NUMBER;
BEGIN
    -- Obtener información actual
    SELECT id_trabajo, id_departamento 
    INTO v_trabajo_actual, v_departamento_actual
    FROM empleados 
    WHERE id_empleado = p_id_empleado;
    
    -- Insertar en historial
    INSERT INTO historial_trabajos (
        id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento
    ) 
    SELECT id_empleado, fecha_contratacion, SYSDATE, id_trabajo, id_departamento
    FROM empleados 
    WHERE id_empleado = p_id_empleado;
    
    -- Actualizar empleado
    UPDATE empleados 
    SET id_departamento = p_nuevo_departamento,
        id_trabajo = NVL(p_nuevo_trabajo, v_trabajo_actual)
    WHERE id_empleado = p_id_empleado;
    
    DBMS_OUTPUT.PUT_LINE('Empleado movido exitosamente al nuevo departamento.');
    COMMIT;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('Error: Empleado no encontrado.');
        ROLLBACK;
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE('Error en cambio de departamento: ' || SQLERRM);
        ROLLBACK;
END cambiar_departamento;
/

-- Procedimiento para actualizar salario
CREATE OR REPLACE PROCEDURE actualizar_salario(
    p_id_empleado IN NUMBER,
    p_nuevo_salario IN NUMBER,
    p_porcentaje_aumento IN NUMBER DEFAULT NULL
) AS
    v_salario_actual NUMBER;
    v_salario_final NUMBER;
BEGIN
    -- Obtener salario actual
    SELECT salario INTO v_salario_actual
    FROM empleados 
    WHERE id_empleado = p_id_empleado;
    
    -- Calcular nuevo salario
    IF p_porcentaje_aumento IS NOT NULL THEN
        v_salario_final := v_salario_actual * (1 + p_porcentaje_aumento / 100);
    ELSE
        v_salario_final := p_nuevo_salario;
    END IF;
    
    -- Actualizar salario
    UPDATE empleados 
    SET salario = v_salario_final
    WHERE id_empleado = p_id_empleado;
    
    DBMS_OUTPUT.PUT_LINE('Salario actualizado de ' || v_salario_actual || ' a ' || v_salario_final);
    COMMIT;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('Error: Empleado no encontrado.');
        ROLLBACK;
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE('Error al actualizar salario: ' || SQLERRM);
        ROLLBACK;
END actualizar_salario;
/

-- ===================================================
-- FUNCIONES
-- ===================================================

-- Función para calcular años de servicio
CREATE OR REPLACE FUNCTION calcular_años_servicio(
    p_id_empleado IN NUMBER
) RETURN NUMBER AS
    v_fecha_contratacion DATE;
    v_años NUMBER;
BEGIN
    SELECT fecha_contratacion 
    INTO v_fecha_contratacion
    FROM empleados 
    WHERE id_empleado = p_id_empleado;
    
    v_años := ROUND(MONTHS_BETWEEN(SYSDATE, v_fecha_contratacion) / 12, 2);
    
    RETURN v_años;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN NULL;
    WHEN OTHERS THEN
        RETURN NULL;
END calcular_años_servicio;
/

-- Función para obtener jerarquía de un empleado
CREATE OR REPLACE FUNCTION obtener_jerarquia(
    p_id_empleado IN NUMBER
) RETURN VARCHAR2 AS
    v_jerarquia VARCHAR2(4000);
BEGIN
    SELECT LISTAGG(primer_nombre || ' ' || apellido, ' -> ') 
           WITHIN GROUP (ORDER BY LEVEL DESC)
    INTO v_jerarquia
    FROM empleados
    START WITH id_empleado = p_id_empleado
    CONNECT BY id_empleado = PRIOR id_gerente;
    
    RETURN v_jerarquia;
EXCEPTION
    WHEN OTHERS THEN
        RETURN 'Error al obtener jerarquía';
END obtener_jerarquia;
/

-- Función para calcular salario total (incluyendo comisión)
CREATE OR REPLACE FUNCTION calcular_salario_total(
    p_id_empleado IN NUMBER,
    p_ventas_mes IN NUMBER DEFAULT 0
) RETURN NUMBER AS
    v_salario NUMBER;
    v_comision NUMBER;
    v_total NUMBER;
BEGIN
    SELECT salario, NVL(porcentaje_comision, 0)
    INTO v_salario, v_comision
    FROM empleados 
    WHERE id_empleado = p_id_empleado;
    
    v_total := v_salario + (p_ventas_mes * v_comision);
    
    RETURN v_total;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN NULL;
    WHEN OTHERS THEN
        RETURN NULL;
END calcular_salario_total;
/

-- ===================================================
-- TRIGGERS
-- ===================================================

-- Trigger para auditoría de cambios de salario
CREATE TABLE auditoria_salarios (
    id_auditoria NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_empleado NUMBER,
    salario_anterior NUMBER,
    salario_nuevo NUMBER,
    fecha_cambio DATE DEFAULT SYSDATE,
    usuario VARCHAR2(100) DEFAULT USER
);

CREATE OR REPLACE TRIGGER trg_auditoria_salario
    BEFORE UPDATE OF salario ON empleados
    FOR EACH ROW
BEGIN
    IF :OLD.salario != :NEW.salario THEN
        INSERT INTO auditoria_salarios (
            id_empleado, salario_anterior, salario_nuevo
        ) VALUES (
            :NEW.id_empleado, :OLD.salario, :NEW.salario
        );
    END IF;
END;
/

-- Trigger para validar rangos salariales
CREATE OR REPLACE TRIGGER trg_validar_salario
    BEFORE INSERT OR UPDATE OF salario, id_trabajo ON empleados
    FOR EACH ROW
DECLARE
    v_salario_min NUMBER;
    v_salario_max NUMBER;
BEGIN
    -- Obtener rangos del trabajo
    SELECT salario_minimo, salario_maximo
    INTO v_salario_min, v_salario_max
    FROM trabajos 
    WHERE id_trabajo = :NEW.id_trabajo;
    
    -- Validar rango (permitir hasta 10% fuera del rango para casos especiales)
    IF :NEW.salario < (v_salario_min * 0.9) OR :NEW.salario > (v_salario_max * 1.1) THEN
        RAISE_APPLICATION_ERROR(-20001, 
            'Salario fuera del rango permitido para el puesto ' || :NEW.id_trabajo ||
            ' (Rango: ' || v_salario_min || ' - ' || v_salario_max || ')');
    END IF;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20002, 'Trabajo no válido: ' || :NEW.id_trabajo);
END;
/

-- Trigger para actualizar fecha de contratación en historial
CREATE OR REPLACE TRIGGER trg_historial_contratacion
    AFTER INSERT ON empleados
    FOR EACH ROW
BEGIN
    -- No insertar en historial si es la contratación inicial
    NULL;
END;
/

-- ===================================================
-- VISTAS ÚTILES
-- ===================================================

-- Vista de empleados con información completa
CREATE OR REPLACE VIEW vista_empleados_completa AS
SELECT 
    e.id_empleado,
    e.primer_nombre || ' ' || e.apellido AS nombre_completo,
    e.email,
    e.numero_telefono,
    e.fecha_contratacion,
    calcular_años_servicio(e.id_empleado) AS años_servicio,
    t.titulo_trabajo,
    e.salario,
    e.porcentaje_comision,
    d.nombre_departamento,
    u.ciudad || ', ' || p.nombre_pais AS ubicacion,
    g.primer_nombre || ' ' || g.apellido AS gerente
FROM empleados e
JOIN trabajos t ON e.id_trabajo = t.id_trabajo
JOIN departamentos d ON e.id_departamento = d.id_departamento
JOIN ubicaciones u ON d.id_ubicacion = u.id_ubicacion
JOIN paises p ON u.id_pais = p.id_pais
LEFT JOIN empleados g ON e.id_gerente = g.id_empleado;

-- Vista de estadísticas por departamento
CREATE OR REPLACE VIEW vista_estadisticas_departamento AS
SELECT 
    d.id_departamento,
    d.nombre_departamento,
    COUNT(e.id_empleado) AS total_empleados,
    ROUND(AVG(e.salario), 2) AS salario_promedio,
    MIN(e.salario) AS salario_minimo,
    MAX(e.salario) AS salario_maximo,
    ROUND(SUM(e.salario), 2) AS masa_salarial,
    g.primer_nombre || ' ' || g.apellido AS gerente
FROM departamentos d
LEFT JOIN empleados e ON d.id_departamento = e.id_departamento
LEFT JOIN empleados g ON d.id_gerente = g.id_empleado
GROUP BY d.id_departamento, d.nombre_departamento, g.primer_nombre, g.apellido;

-- ===================================================
-- ÍNDICES PARA OPTIMIZACIÓN
-- ===================================================

-- Índices en campos frecuentemente consultados
CREATE INDEX idx_empleados_departamento ON empleados(id_departamento);
CREATE INDEX idx_empleados_gerente ON empleados(id_gerente);
CREATE INDEX idx_empleados_trabajo ON empleados(id_trabajo);
CREATE INDEX idx_empleados_email ON empleados(email);
CREATE INDEX idx_historial_empleado ON historial_trabajos(id_empleado);
CREATE INDEX idx_historial_fechas ON historial_trabajos(fecha_inicio, fecha_fin);

-- ===================================================
-- SCRIPTS DE EJEMPLO DE USO
-- ===================================================

/*
-- Ejemplo de uso de procedimientos:

-- Contratar nuevo empleado
EXEC contratar_empleado(106, 'Pedro', 'Jiménez', 'pedro.jimenez@empresa.com', '555-0007', 'ANALISTA', 50000, 40, 103);

-- Cambiar departamento
EXEC cambiar_departamento(106, 20);

-- Actualizar salario con porcentaje
EXEC actualizar_salario(106, NULL, 10);

-- Ejemplo de uso de funciones:
SELECT 
    primer_nombre || ' ' || apellido AS empleado,
    calcular_años_servicio(id_empleado) AS años_servicio,
    calcular_salario_total(id_empleado, 10000) AS salario_con_comision
FROM empleados 
WHERE id_empleado = 102;

-- Consultar vistas:
SELECT * FROM vista_empleados_completa;
SELECT * FROM vista_estadisticas_departamento;

-- Ver auditoría de salarios:
SELECT * FROM auditoria_salarios ORDER BY fecha_cambio DESC;
*/

-- ===================================================
-- FIN DEL SCRIPT DE MANTENIMIENTO
-- ===================================================
