import sqlite3

DB_NAME = "zunii_inventory.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jeans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo VARCHAR(15) UNIQUE NOT NULL,
        tipo_corte VARCHAR(30) NOT NULL,
        marca_origen VARCHAR(50) NOT NULL,
        cintura_plano_cm REAL NOT NULL,
        tiro_cm REAL NOT NULL,
        tiro_atras_cm REAL DEFAULT 0.0,
        cadera_plano_cm REAL NOT NULL,
        largo_inseam_cm REAL NOT NULL,
        basta_cm REAL DEFAULT 0.0,
        categoria_tiro VARCHAR(20) NOT NULL,
        talla_sugerida VARCHAR(15) NOT NULL,
        elasticidad VARCHAR(25) DEFAULT 'Rígida',
        costo_inversion INTEGER DEFAULT 0,
        precio INTEGER NOT NULL,
        detalles TEXT,
        imagen_url TEXT NULL,
        estado VARCHAR(20) DEFAULT 'Disponible',
        reservado_at DATETIME NULL,
        comprador_ig VARCHAR(50) NULL,
        fecha_movimiento DATE DEFAULT CURRENT_DATE
    );
    """)

    cursor.execute("PRAGMA table_info(jeans)")
    columnas = [col[1] for col in cursor.fetchall()]
    
    if "imagen_url" not in columnas:
        cursor.execute("ALTER TABLE jeans ADD COLUMN imagen_url TEXT NULL")
    if "elasticidad" not in columnas:
        cursor.execute("ALTER TABLE jeans ADD COLUMN elasticidad VARCHAR(25) DEFAULT 'Rígida'")
    if "tiro_atras_cm" not in columnas:
        cursor.execute("ALTER TABLE jeans ADD COLUMN tiro_atras_cm REAL DEFAULT 0.0")
    
    conn.commit()
    conn.close()