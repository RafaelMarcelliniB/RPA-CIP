
CREATE DATABASE IF NOT EXISTS cip_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE cip_db;

CREATE TABLE IF NOT EXISTS colegiados (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numero_cip VARCHAR(20) UNIQUE NOT NULL,
    primer_apellido VARCHAR(100),
    segundo_apellido VARCHAR(100),
    nombres VARCHAR(100),
    sede VARCHAR(100),
    condicion VARCHAR(50),
    fecha_incorporacion VARCHAR(20),
    especialidad VARCHAR(200),
    fecha_extraccion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ultima_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
                         ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_numero_cip (numero_cip),
    INDEX idx_apellidos (primer_apellido, segundo_apellido),
    INDEX idx_sede (sede)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

   SELECT * FROM colegiados ORDER BY id DESC LIMIT 10;