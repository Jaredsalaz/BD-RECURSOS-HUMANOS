-- ===================================================
-- SCRIPT DE BASE DE DATOS: RECURSOS HUMANOS (PostgreSQL)
-- Fecha de creación: 10 de Agosto, 2025
-- Descripción: Base de datos para gestión de recursos humanos
-- ===================================================

-- Eliminar tablas si existen (para recrear la base de datos)
DROP TABLE IF EXISTS historial_trabajos CASCADE;
DROP TABLE IF EXISTS empleados CASCADE;
DROP TABLE IF EXISTS trabajos CASCADE;
DROP TABLE IF EXISTS departamentos CASCADE;
DROP TABLE IF EXISTS ubicaciones CASCADE;
DROP TABLE IF EXISTS paises CASCADE;
DROP TABLE IF EXISTS regiones CASCADE;
DROP TABLE IF EXISTS grados_trabajo CASCADE;
DROP TABLE IF EXISTS usuarios CASCADE;

-- ===================================================
-- TABLA: USUARIOS (Para sistema de autenticación)
-- ===================================================
CREATE TABLE usuarios (
    id_usuario SERIAL PRIMARY KEY,
    nombre_usuario VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    id_empleado INTEGER UNIQUE,
    rol VARCHAR(20) DEFAULT 'user' CHECK (rol IN ('admin', 'user', 'manager')),
    activo BOOLEAN DEFAULT true,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ultimo_acceso TIMESTAMP,
    intentos_fallidos INTEGER DEFAULT 0,
    bloqueado_hasta TIMESTAMP,
    CONSTRAINT fk_usuarios_empleado FOREIGN KEY (id_empleado) 
        REFERENCES empleados(id_empleado)
);

-- ===================================================
-- TABLA: REGIONES
-- ===================================================
CREATE TABLE regiones (
    id_region INTEGER PRIMARY KEY,
    nombre_region VARCHAR(50) NOT NULL
);

-- ===================================================
-- TABLA: PAISES
-- ===================================================
CREATE TABLE paises (
    id_pais CHAR(2) PRIMARY KEY,
    nombre_pais VARCHAR(60) NOT NULL,
    id_region INTEGER,
    CONSTRAINT fk_paises_region FOREIGN KEY (id_region) 
        REFERENCES regiones(id_region)
);

-- ===================================================
-- TABLA: UBICACIONES
-- ===================================================
CREATE TABLE ubicaciones (
    id_ubicacion INTEGER PRIMARY KEY,
    direccion_calle VARCHAR(100),
    codigo_postal VARCHAR(20),
    ciudad VARCHAR(50) NOT NULL,
    estado_provincia VARCHAR(50),
    id_pais CHAR(2),
    CONSTRAINT fk_ubicaciones_pais FOREIGN KEY (id_pais) 
        REFERENCES paises(id_pais)
);

-- ===================================================
-- TABLA: DEPARTAMENTOS
-- ===================================================
CREATE TABLE departamentos (
    id_departamento INTEGER PRIMARY KEY,
    nombre_departamento VARCHAR(50) NOT NULL,
    id_gerente INTEGER,
    id_ubicacion INTEGER,
    CONSTRAINT fk_departamentos_ubicacion FOREIGN KEY (id_ubicacion) 
        REFERENCES ubicaciones(id_ubicacion)
);

-- ===================================================
-- TABLA: TRABAJOS
-- ===================================================
CREATE TABLE trabajos (
    id_trabajo VARCHAR(10) PRIMARY KEY,
    titulo_trabajo VARCHAR(50) NOT NULL,
    salario_minimo DECIMAL(10,2),
    salario_maximo DECIMAL(10,2)
);

-- ===================================================
-- TABLA: GRADOS_TRABAJO
-- ===================================================
CREATE TABLE grados_trabajo (
    nivel_grado VARCHAR(3) PRIMARY KEY,
    salario_mas_bajo DECIMAL(10,2),
    salario_mas_alto DECIMAL(10,2)
);

-- ===================================================
-- TABLA: EMPLEADOS
-- ===================================================
CREATE TABLE empleados (
    id_empleado INTEGER PRIMARY KEY,
    id_gerente INTEGER,
    id_departamento INTEGER,
    primer_nombre VARCHAR(30) NOT NULL,
    apellido VARCHAR(30) NOT NULL,
    email VARCHAR(50) UNIQUE NOT NULL,
    numero_telefono VARCHAR(20),
    fecha_contratacion DATE NOT NULL,
    id_trabajo VARCHAR(10) NOT NULL,
    salario DECIMAL(10,2),
    porcentaje_comision DECIMAL(5,2),
    CONSTRAINT fk_empleados_gerente FOREIGN KEY (id_gerente) 
        REFERENCES empleados(id_empleado),
    CONSTRAINT fk_empleados_departamento FOREIGN KEY (id_departamento) 
        REFERENCES departamentos(id_departamento),
    CONSTRAINT fk_empleados_trabajo FOREIGN KEY (id_trabajo) 
        REFERENCES trabajos(id_trabajo),
    CONSTRAINT chk_empleados_salario CHECK (salario > 0)
);

-- ===================================================
-- TABLA: HISTORIAL_TRABAJOS
-- ===================================================
CREATE TABLE historial_trabajos (
    id_empleado INTEGER,
    fecha_inicio DATE,
    fecha_fin DATE NOT NULL,
    id_trabajo VARCHAR(10) NOT NULL,
    id_departamento INTEGER,
    PRIMARY KEY (id_empleado, fecha_inicio),
    CONSTRAINT fk_historial_empleado FOREIGN KEY (id_empleado) 
        REFERENCES empleados(id_empleado),
    CONSTRAINT fk_historial_trabajo FOREIGN KEY (id_trabajo) 
        REFERENCES trabajos(id_trabajo),
    CONSTRAINT fk_historial_departamento FOREIGN KEY (id_departamento) 
        REFERENCES departamentos(id_departamento),
    CONSTRAINT chk_historial_fechas CHECK (fecha_fin > fecha_inicio)
);

-- ===================================================
-- AGREGAR RESTRICCIÓN DE CLAVE FORÁNEA PARA GERENTE EN DEPARTAMENTOS
-- ===================================================
ALTER TABLE departamentos 
ADD CONSTRAINT fk_departamentos_gerente FOREIGN KEY (id_gerente) 
    REFERENCES empleados(id_empleado);

-- ===================================================
-- INSERCIÓN DE DATOS DE EJEMPLO
-- ===================================================

-- Insertar regiones
INSERT INTO regiones (id_region, nombre_region) VALUES (1, 'Europa');
INSERT INTO regiones (id_region, nombre_region) VALUES (2, 'América del Norte');
INSERT INTO regiones (id_region, nombre_region) VALUES (3, 'América del Sur');
INSERT INTO regiones (id_region, nombre_region) VALUES (4, 'Asia');
INSERT INTO regiones (id_region, nombre_region) VALUES (5, 'Oceanía');

-- Insertar países (datos expandidos)
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('CA', 'Canada', 2);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('DE', 'Germany', 1);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('UK', 'United Kingdom', 1);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('US', 'United States of America', 2);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('MX', 'Mexico', 2);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('FR', 'France', 1);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('ES', 'Spain', 1);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('IT', 'Italy', 1);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('BR', 'Brazil', 3);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('AR', 'Argentina', 3);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('JP', 'Japan', 4);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('CN', 'China', 4);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('IN', 'India', 4);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('AU', 'Australia', 5);
INSERT INTO paises (id_pais, nombre_pais, id_region) VALUES ('NZ', 'New Zealand', 5);

-- Insertar ubicaciones (datos reales del esquema Oracle HR)
INSERT INTO ubicaciones (id_ubicacion, direccion_calle, codigo_postal, ciudad, estado_provincia, id_pais) 
VALUES (1400, '2014 Jabberwocky Rd', '26192', 'Southlake', 'Texas', 'US');
INSERT INTO ubicaciones (id_ubicacion, direccion_calle, codigo_postal, ciudad, estado_provincia, id_pais) 
VALUES (1500, '2011 Interiors Blvd', '99236', 'South San Francisco', 'California', 'US');
INSERT INTO ubicaciones (id_ubicacion, direccion_calle, codigo_postal, ciudad, estado_provincia, id_pais) 
VALUES (1700, '2004 Charade Rd', '98199', 'Seattle', 'Washington', 'US');
INSERT INTO ubicaciones (id_ubicacion, direccion_calle, codigo_postal, ciudad, estado_provincia, id_pais) 
VALUES (1800, '460 Bloor St. W.', 'ON M5S 1X8', 'Toronto', 'Ontario', 'CA');
INSERT INTO ubicaciones (id_ubicacion, direccion_calle, codigo_postal, ciudad, estado_provincia, id_pais) 
VALUES (2500, 'Magdalen Centre, The Oxford Science Park', 'OX9 9ZB', 'Oxford', 'Oxford', 'UK');

-- Insertar trabajos (datos reales del esquema Oracle HR)
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('AD_PRES', 'Presidente', 20000, 40000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('AD_VP', 'Vicepresidente de Administración', 15000, 30000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('AD_ASST', 'Asistente de Administración', 3000, 6000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('AC_MGR', 'Gerente de Contabilidad', 8200, 16000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('AC_ACCOUNT', 'Contador Público', 4200, 9000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('SA_MAN', 'Gerente de Ventas', 10000, 20000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('SA_REP', 'Representante de Ventas', 6000, 12000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('ST_MAN', 'Gerente de Almacén', 5500, 8500);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('ST_CLERK', 'Empleado de Almacén', 2000, 5000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('IT_PROG', 'Programador', 4000, 10000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('MK_MAN', 'Gerente de Marketing', 9000, 15000);
INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('MK_REP', 'Representante de Marketing', 4000, 9000);

INSERT INTO trabajos (id_trabajo, titulo_trabajo, salario_minimo, salario_maximo) 
VALUES ('PU_MAN', 'Gerente de Compras', 8000, 15000);

-- Insertar grados de trabajo (datos reales del esquema Oracle HR)
INSERT INTO grados_trabajo (nivel_grado, salario_mas_bajo, salario_mas_alto) VALUES ('A', 1000, 2999);
INSERT INTO grados_trabajo (nivel_grado, salario_mas_bajo, salario_mas_alto) VALUES ('B', 3000, 5999);
INSERT INTO grados_trabajo (nivel_grado, salario_mas_bajo, salario_mas_alto) VALUES ('C', 6000, 9999);
INSERT INTO grados_trabajo (nivel_grado, salario_mas_bajo, salario_mas_alto) VALUES ('D', 10000, 14999);
INSERT INTO grados_trabajo (nivel_grado, salario_mas_bajo, salario_mas_alto) VALUES ('E', 15000, 24999);
INSERT INTO grados_trabajo (nivel_grado, salario_mas_bajo, salario_mas_alto) VALUES ('F', 25000, 40000);

-- Insertar departamentos (primero sin gerentes para evitar conflictos de llaves foráneas)
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (10, 'Administración', NULL, 1700);
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (20, 'Marketing', NULL, 1800);
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (30, 'Compras', NULL, 1700);
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (50, 'Envíos', NULL, 1500);
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (60, 'Tecnologías de la Información', NULL, 1400);
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (80, 'Ventas', NULL, 2500);
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (90, 'Ejecutivo', NULL, 1700);
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (110, 'Contabilidad', NULL, 1700);
INSERT INTO departamentos (id_departamento, nombre_departamento, id_gerente, id_ubicacion) 
VALUES (190, 'Contratación', NULL, 1700);
-- aqui me quede //////////////////////////////////////////////////
-- Insertar empleados (ajustados a los nuevos códigos de trabajo)
INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento)
VALUES (100, 'Steven', 'King', 'steven.king@empresa.com', '515.123.4567', '2003-06-17', 'AD_PRES', 24000, 90);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (101, 'Neena', 'Kochhar', 'neena.kochhar@empresa.com', '515.123.4568', '1989-09-21', 'AD_VP', 17000, 90, 100);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (102, 'Lex', 'De Haan', 'lex.dehaan@empresa.com', '515.123.4569', '1993-01-13', 'AD_VP', 17000, 90, 100);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (103, 'Alexander', 'Hunold', 'alexander.hunold@empresa.com', '590.423.4567', '1990-01-03', 'IT_PROG', 9000, 60, 102);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (104, 'Bruce', 'Ernst', 'bruce.ernst@empresa.com', '590.423.4568', '1991-05-21', 'IT_PROG', 6000, 60, 103);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (107, 'Diana', 'Lorentz', 'diana.lorentz@empresa.com', '590.423.5567', '1999-02-07', 'IT_PROG', 4200, 60, 103);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (114, 'Den', 'Raphaely', 'den.raphaely@empresa.com', '515.127.4561', '1994-12-07', 'PU_MAN', 11000, 30, 100);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (122, 'Payam', 'Kaufling', 'payam.kaufling@empresa.com', '650.123.3234', '1995-05-01', 'ST_MAN', 7900, 50, 100);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (124, 'Kevin', 'Mourgos', 'kevin.mourgos@empresa.com', '650.123.5234', '1999-11-16', 'ST_MAN', 5800, 50, 100);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (141, 'Trenna', 'Raja', 'trenna.raja@empresa.com', '650.121.8009', '1995-10-17', 'ST_CLERK', 3500, 50, 124);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (142, 'Curtis', 'Davies', 'curtis.davies@empresa.com', '650.121.2994', '1997-01-29', 'ST_CLERK', 3100, 50, 124);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (143, 'Randall', 'Matos', 'randall.matos@empresa.com', '650.121.2874', '1998-03-15', 'ST_CLERK', 2600, 50, 124);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (144, 'Peter', 'Vargas', 'peter.vargas@empresa.com', '650.121.2004', '1998-07-09', 'ST_CLERK', 2500, 50, 124);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, porcentaje_comision, id_departamento, id_gerente)
VALUES (149, 'Eleni', 'Zlotkey', 'eleni.zlotkey@empresa.com', '011.44.1344.429018', '2000-01-29', 'SA_MAN', 10500, 0.2, 80, 100);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, porcentaje_comision, id_departamento, id_gerente)
VALUES (174, 'Ellen', 'Abel', 'ellen.abel@empresa.com', '011.44.1644.429267', '1996-05-11', 'SA_REP', 11000, 0.3, 80, 149);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, porcentaje_comision, id_departamento, id_gerente)
VALUES (176, 'Jonathon', 'Taylor', 'jonathon.taylor@empresa.com', '011.44.1644.429265', '1998-03-24', 'SA_REP', 8600, 0.2, 80, 149);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, porcentaje_comision, id_departamento, id_gerente)
VALUES (178, 'Kimberely', 'Grant', 'kimberely.grant@empresa.com', '011.44.1644.429263', '1999-05-24', 'SA_REP', 7000, 0.15, 80, 149);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (200, 'Jennifer', 'Whalen', 'jennifer.whalen@empresa.com', '515.123.4444', '1987-09-17', 'AD_ASST', 4400, 10, 101);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (201, 'Michael', 'Hartstein', 'michael.hartstein@empresa.com', '515.123.5555', '1996-02-17', 'MK_MAN', 13000, 20, 100);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (202, 'Pat', 'Fay', 'pat.fay@empresa.com', '603.123.6666', '1997-08-17', 'MK_REP', 6000, 20, 201);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (205, 'Shelley', 'Higgins', 'shelley.higgins@empresa.com', '515.123.8080', '1994-06-07', 'AC_MGR', 12000, 110, 101);

INSERT INTO empleados (id_empleado, primer_nombre, apellido, email, numero_telefono, fecha_contratacion, id_trabajo, salario, id_departamento, id_gerente)
VALUES (206, 'William', 'Gietz', 'william.gietz@empresa.com', '515.123.8181', '1994-06-07', 'AC_ACCOUNT', 8300, 110, 205);

-- Actualizar departamentos con sus gerentes (ahora que los empleados ya existen)
UPDATE departamentos SET id_gerente = 200 WHERE id_departamento = 10;  -- Administración - Jennifer Whalen
UPDATE departamentos SET id_gerente = 201 WHERE id_departamento = 20;  -- Marketing - Michael Hartstein
UPDATE departamentos SET id_gerente = 114 WHERE id_departamento = 30;  -- Compras - Den Raphaely
UPDATE departamentos SET id_gerente = 124 WHERE id_departamento = 50;  -- Envíos - Kevin Mourgos
UPDATE departamentos SET id_gerente = 103 WHERE id_departamento = 60;  -- Tecnologías de la Información - Alexander Hunold
UPDATE departamentos SET id_gerente = 149 WHERE id_departamento = 80;  -- Ventas - Eleni Zlotkey
UPDATE departamentos SET id_gerente = 100 WHERE id_departamento = 90;  -- Ejecutivo - Steven King
UPDATE departamentos SET id_gerente = 205 WHERE id_departamento = 110; -- Contabilidad - Shelley Higgins
-- Departamento 190 (Contratación) mantiene gerente NULL

-- Insertar usuarios del sistema (contraseñas hasheadas con bcrypt)
-- Contraseña por defecto para todos: "123456"
INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('steven.king', 'steven.king@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 100, 'admin', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('neena.kochhar', 'neena.kochhar@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 101, 'manager', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('lex.dehaan', 'lex.dehaan@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 102, 'manager', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('alexander.hunold', 'alexander.hunold@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 103, 'user', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('bruce.ernst', 'bruce.ernst@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 104, 'user', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('diana.lorentz', 'diana.lorentz@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 107, 'user', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('den.raphaely', 'den.raphaely@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 114, 'manager', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('payam.kaufling', 'payam.kaufling@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 122, 'manager', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('kevin.mourgos', 'kevin.mourgos@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 124, 'manager', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, id_empleado, rol, activo)
VALUES ('jennifer.whalen', 'jennifer.whalen@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 200, 'user', true);

-- Usuario de prueba adicional
INSERT INTO usuarios (nombre_usuario, email, password_hash, rol, activo)
VALUES ('admin', 'admin@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 'admin', true);

INSERT INTO usuarios (nombre_usuario, email, password_hash, rol, activo)
VALUES ('demo', 'demo@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewQ/gWJTGwn4Oj8C', 'user', true);

-- Insertar historial de trabajos (datos reales de Oracle HR)
INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (102, '1993-01-13', '1998-07-24', 'IT_PROG', 60);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (101, '1989-09-21', '1993-10-27', 'AC_ACCOUNT', 110);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (101, '1993-10-28', '1997-03-15', 'AC_MGR', 110);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (201, '1996-02-17', '1999-12-19', 'MK_REP', 20);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (114, '1998-03-24', '1999-12-31', 'ST_CLERK', 50);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (122, '1999-01-01', '1999-12-31', 'ST_CLERK', 50);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (200, '1987-09-17', '1993-06-17', 'AD_ASST', 90);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (176, '1998-03-24', '1998-12-31', 'SA_REP', 80);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (176, '1999-01-01', '1999-12-31', 'SA_MAN', 80);

INSERT INTO historial_trabajos (id_empleado, fecha_inicio, fecha_fin, id_trabajo, id_departamento)
VALUES (200, '1994-07-01', '1998-12-31', 'AC_ACCOUNT', 90);

-- ===================================================
-- CONSULTAS DE EJEMPLO
-- ===================================================

-- Mostrar todos los usuarios con información del empleado asociado
-- SELECT u.nombre_usuario, u.email, u.rol, u.activo, 
--        e.primer_nombre, e.apellido, d.nombre_departamento
-- FROM usuarios u
-- LEFT JOIN empleados e ON u.id_empleado = e.id_empleado
-- LEFT JOIN departamentos d ON e.id_departamento = d.id_departamento
-- ORDER BY u.nombre_usuario;

-- Mostrar todos los empleados con su información básica
-- SELECT e.primer_nombre, e.apellido, e.email, d.nombre_departamento, t.titulo_trabajo, e.salario
-- FROM empleados e
-- JOIN departamentos d ON e.id_departamento = d.id_departamento
-- JOIN trabajos t ON e.id_trabajo = t.id_trabajo
-- ORDER BY e.apellido;

-- Mostrar empleados con sus gerentes
-- SELECT e.primer_nombre || ' ' || e.apellido AS empleado,
--        g.primer_nombre || ' ' || g.apellido AS gerente
-- FROM empleados e
-- LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
-- ORDER BY e.apellido;

-- Mostrar departamentos con ubicación y país
-- SELECT d.nombre_departamento, u.ciudad, p.nombre_pais
-- FROM departamentos d
-- JOIN ubicaciones u ON d.id_ubicacion = u.id_ubicacion
-- JOIN paises p ON u.id_pais = p.id_pais
-- ORDER BY d.nombre_departamento;

COMMIT;

-- ===================================================
-- FIN DEL SCRIPT
-- ===================================================
