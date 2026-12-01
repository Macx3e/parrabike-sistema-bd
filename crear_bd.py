import sqlite3
import random

def crear_base_datos():
    conexion = sqlite3.connect('parrabike.db')
    cursor = conexion.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    tablas = [
        "detalle_venta", "venta", "metodo_pago",
        "detalle_compra_insumo", "orden_compra_insumo", "proveedor",
        "detalle_repuesto_usado", "detalle_servicio", "orden_trabajo",
        "servicio", "mecanico", "producto", "categoria_producto",
        "bicicleta", "tipo_bicicleta", "cliente"
    ]
    for t in tablas:
        cursor.execute(f"DROP TABLE IF EXISTS {t};")

    # 1. 16 Tablas (Esquema 3FN actualizado con tipos estrictos y FKs en venta)
    cursor.executescript("""
    CREATE TABLE cliente (
        id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
        rut TEXT UNIQUE NOT NULL,
        nombre TEXT NOT NULL,
        apellido TEXT NOT NULL,
        telefono TEXT,
        correo TEXT,
        direccion TEXT
    );

    CREATE TABLE tipo_bicicleta (
        id_tipo_bicicleta INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_tipo TEXT NOT NULL,
        descripcion TEXT
    );

    CREATE TABLE bicicleta (
        id_bicicleta INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_serie_marco TEXT UNIQUE NOT NULL,
        marca TEXT NOT NULL,
        modelo TEXT NOT NULL,
        color TEXT,
        id_tipo_bicicleta INTEGER NOT NULL,
        id_cliente INTEGER NOT NULL,
        FOREIGN KEY (id_tipo_bicicleta) REFERENCES tipo_bicicleta(id_tipo_bicicleta),
        FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente)
    );

    CREATE TABLE mecanico (
        id_mecanico INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        apellido TEXT NOT NULL,
        telefono TEXT,
        especialidad TEXT
    );

    CREATE TABLE servicio (
        id_servicio INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_servicio TEXT NOT NULL,
        descripcion TEXT,
        precio_mano_obra INTEGER NOT NULL
    );

    CREATE TABLE categoria_producto (
        id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_categoria TEXT NOT NULL,
        descripcion TEXT
    );

    CREATE TABLE producto (
        id_producto INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_interno TEXT UNIQUE NOT NULL,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        unidad_medida TEXT,
        stock_actual INTEGER NOT NULL,
        stock_minimo INTEGER NOT NULL,
        precio_venta INTEGER NOT NULL,
        id_categoria INTEGER NOT NULL,
        FOREIGN KEY (id_categoria) REFERENCES categoria_producto(id_categoria)
    );

    CREATE TABLE proveedor (
        id_proveedor INTEGER PRIMARY KEY AUTOINCREMENT,
        rut TEXT UNIQUE NOT NULL,
        razon_social TEXT NOT NULL,
        telefono TEXT,
        correo TEXT,
        direccion TEXT
    );

    CREATE TABLE orden_compra_insumo (
        id_orden_compra INTEGER PRIMARY KEY AUTOINCREMENT,
        id_proveedor INTEGER NOT NULL,
        fecha_orden TEXT NOT NULL,
        fecha_recepcion TEXT,
        estado TEXT NOT NULL,
        FOREIGN KEY (id_proveedor) REFERENCES proveedor(id_proveedor)
    );

    CREATE TABLE detalle_compra_insumo (
        id_detalle_compra INTEGER PRIMARY KEY AUTOINCREMENT,
        id_orden_compra INTEGER NOT NULL,
        id_producto INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        costo_unitario INTEGER NOT NULL,
        subtotal INTEGER NOT NULL,
        FOREIGN KEY (id_orden_compra) REFERENCES orden_compra_insumo(id_orden_compra),
        FOREIGN KEY (id_producto) REFERENCES producto(id_producto)
    );

    CREATE TABLE orden_trabajo (
        id_orden_trabajo INTEGER PRIMARY KEY AUTOINCREMENT,
        id_bicicleta INTEGER NOT NULL,
        id_mecanico INTEGER NOT NULL,
        fecha_ingreso TEXT NOT NULL,
        fecha_estimada_entrega TEXT,
        falla_reportada TEXT NOT NULL,
        diagnostico TEXT,
        estado TEXT NOT NULL,
        observaciones TEXT,
        FOREIGN KEY (id_bicicleta) REFERENCES bicicleta(id_bicicleta),
        FOREIGN KEY (id_mecanico) REFERENCES mecanico(id_mecanico)
    );

    CREATE TABLE detalle_servicio (
        id_detalle_servicio INTEGER PRIMARY KEY AUTOINCREMENT,
        id_orden_trabajo INTEGER NOT NULL,
        id_servicio INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_unitario INTEGER NOT NULL,
        subtotal INTEGER NOT NULL,
        FOREIGN KEY (id_orden_trabajo) REFERENCES orden_trabajo(id_orden_trabajo),
        FOREIGN KEY (id_servicio) REFERENCES servicio(id_servicio)
    );

    CREATE TABLE detalle_repuesto_usado (
        id_detalle_repuesto_usado INTEGER PRIMARY KEY AUTOINCREMENT,
        id_orden_trabajo INTEGER NOT NULL,
        id_producto INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_unitario INTEGER NOT NULL,
        subtotal INTEGER NOT NULL,
        FOREIGN KEY (id_orden_trabajo) REFERENCES orden_trabajo(id_orden_trabajo),
        FOREIGN KEY (id_producto) REFERENCES producto(id_producto)
    );

    CREATE TABLE metodo_pago (
        id_metodo_pago INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_metodo TEXT NOT NULL,
        descripcion TEXT
    );

    CREATE TABLE venta (
        id_venta INTEGER PRIMARY KEY AUTOINCREMENT,
        id_cliente INTEGER NOT NULL,
        id_metodo_pago INTEGER NOT NULL,
        id_orden_trabajo INTEGER,
        fecha_venta TEXT NOT NULL,
        subtotal_servicios INTEGER DEFAULT 0,
        subtotal_repuestos INTEGER DEFAULT 0,
        descuento INTEGER DEFAULT 0,
        total INTEGER NOT NULL,
        FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente),
        FOREIGN KEY (id_metodo_pago) REFERENCES metodo_pago(id_metodo_pago),
        FOREIGN KEY (id_orden_trabajo) REFERENCES orden_trabajo(id_orden_trabajo)
    );

    CREATE TABLE detalle_venta (
        id_detalle_venta INTEGER PRIMARY KEY AUTOINCREMENT,
        id_venta INTEGER NOT NULL,
        id_producto INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_unitario INTEGER NOT NULL,
        subtotal INTEGER NOT NULL,
        FOREIGN KEY (id_venta) REFERENCES venta(id_venta),
        FOREIGN KEY (id_producto) REFERENCES producto(id_producto)
    );
    """)

    # 2. Catálogos Base
    cursor.executemany("INSERT INTO tipo_bicicleta (nombre_tipo, descripcion) VALUES (?, ?);", [
        ("MTB", "Mountain Bike para cerro y senderos"),
        ("Ruta", "Bicicleta de carretera y velocidad"),
        ("Urbana", "Bicicleta de paseo y transporte diario"),
        ("Gravel", "Mixta para pavimento y tierra"),
        ("E-Bike", "Bicicleta con asistencia eléctrica")
    ])

    cursor.executemany("INSERT INTO categoria_producto (nombre_categoria, descripcion) VALUES (?, ?);", [
        ("Frenos", "Pastillas, discos, piolas y líquido hidráulico"),
        ("Transmisión", "Cadenas, piñones, cambios y volantes"),
        ("Neumáticos y Cámaras", "Cubiertas, cámaras y sellantes tubeless"),
        ("Suspensión y Dirección", "Horquillas, retenes y juegos de dirección"),
        ("Accesorios y Lubricantes", "Aceites, luces, cascos y herramientas")
    ])

    cursor.executemany("INSERT INTO metodo_pago (nombre_metodo, descripcion) VALUES (?, ?);", [
        ("Efectivo", "Pago presencial en moneda nacional"),
        ("Débito", "Redcompra / Tarjeta de débito"),
        ("Crédito", "Tarjeta de crédito bancaria"),
        ("Transferencia", "Transferencia electrónica bancaria")
    ])

    cursor.executemany("INSERT INTO servicio (nombre_servicio, descripcion, precio_mano_obra) VALUES (?, ?, ?);", [
        ("Ajuste de Cambios", "Regulación de desviador y pata de cambio", 8000),
        ("Purga de Frenos", "Purgado de circuito hidráulico", 15000),
        ("Mantención Full", "Desarme, limpieza, engrase y ajuste total", 45000),
        ("Centrado de Rueda", "Alineación de rayos y llanta", 7000),
        ("Mantención Horquilla Básica", "Limpieza de botellas y lubricación", 25000),
        ("Cambio de Cámara / Neumático", "Montaje y calibración de presión", 5000)
    ])

    # 3. 30 Clientes
    nombres = ["Carlos", "María", "Juan", "Camila", "Diego", "Valentina", "Sebastián", "Fernanda", "Matías", "Javiera",
               "Felipe", "Constanza", "Nicolás", "Catalina", "Tomás", "Daniela", "Ignacio", "Francisca", "Joaquín", "Sofía",
               "Cristóbal", "Antonia", "Vicente", "Paula", "Martín", "Isidora", "Gabriel", "Rocío", "Andrés", "Bárbara"]
    apellidos = ["González", "Muñoz", "Rojas", "Díaz", "Pérez", "Soto", "Contreras", "Silva", "Martínez", "Sepúlveda",
                 "Morales", "Rodríguez", "López", "Fuentes", "Hernández", "Torres", "Araya", "Flores", "Espinoza", "Valenzuela",
                 "Castillo", "Tapia", "Reyes", "Gutiérrez", "Castro", "Pizarro", "Álvarez", "Vásquez", "Sánchez", "Fernández"]
    sectores = ["Av. del Mar 1200, La Serena", "Balmaceda 450, La Serena", "Cisternas 2100, La Serena",
                "Aldunate 890, Coquimbo", "Regimiento Arica 340, Coquimbo", "Las Compañías 1520, La Serena"]

    clientes = []
    for i in range(30):
        rut = f"{15000000 + i * 213456}-{i % 9}"
        clientes.append((rut, nombres[i], apellidos[i], f"+569{80000000 + i*12345}",
                         f"{nombres[i].lower()}.{apellidos[i].lower()}@correo.cl", sectores[i % len(sectores)]))
    cursor.executemany("INSERT INTO cliente (rut, nombre, apellido, telefono, correo, direccion) VALUES (?, ?, ?, ?, ?, ?);", clientes)

    cursor.executemany("INSERT INTO mecanico (nombre, apellido, telefono, especialidad) VALUES (?, ?, ?, ?);", [
        ("Pedro", "Páez", "+56971112233", "Suspensiones y Frenos Hidráulicos"),
        ("Luis", "Alarcón", "+56974445566", "Transmisiones y Bicicletas de Ruta"),
        ("Héctor", "Mendoza", "+56978889900", "E-Bikes y Mecánica General")
    ])

    cursor.executemany("INSERT INTO proveedor (rut, razon_social, telefono, correo, direccion) VALUES (?, ?, ?, ?, ?);", [
        ("76.123.456-7", "Shimano Chile Distribuidora Ltda.", "+56223334455", "ventas@shimanochile.cl", "Santiago"),
        ("77.987.654-3", "Importadora Ciclista del Norte SpA", "+56512223344", "contacto@ciclistanorte.cl", "Coquimbo")
    ])

    # 4. 50 Productos
    productos_base = [
        ("Pastillas Freno Shimano", "Par", 1, 9900, 3),
        ("Cadena KMC X11", "Unidad", 2, 24900, 2),
        ("Cámara Maxxis Aro 29", "Unidad", 3, 6500, 12),
        ("Sellante Notubes 200ml", "Frasco", 3, 11900, 4),
        ("Casco MTB Polisport", "Unidad", 5, 32900, 8),
        ("Disco Freno 160mm Shimano", "Unidad", 1, 12990, 10),
        ("Cadena KMC X11 Silver", "Unidad", 2, 32900, 1),
        ("Aceite Mineral Shimano 100ml", "Frasco", 1, 9990, 15)
    ]
    extra_nombres = [
        ("Piñón Cassette 9v 11-36T", "Unidad", 2, 26990), ("Pata de Cambio Shimano Altus", "Unidad", 2, 22990),
        ("Piola de Cambio Acero Inox", "Unidad", 2, 2500), ("Funda de Cambio Metro", "Metro", 2, 1800),
        ("Volante Triplato Shimano", "Unidad", 2, 31990), ("Motor Central Sellado", "Unidad", 2, 13990),
        ("Shifter Derecho 9v", "Unidad", 2, 19990), ("Desviador Delantero Dual", "Unidad", 2, 15990),
        ("Pastillas Freno Metálicas", "Par", 1, 12990), ("Disco Freno 180mm Centerlock", "Unidad", 1, 16990),
        ("Líquido Frenos DOT 5.1", "Frasco", 1, 8500), ("Piola de Freno MTB", "Unidad", 1, 2200),
        ("Manilla Freno Hidráulico Izq", "Unidad", 1, 24990), ("Caliper Mecánico Delantero", "Unidad", 1, 14990),
        ("Adaptador Freno Post Mount", "Unidad", 1, 6500), ("Neumático Maxxis Ikon 29x2.2", "Unidad", 3, 32990),
        ("Neumático Continental 700x25c", "Unidad", 3, 28990), ("Neumático Kenda 27.5x2.1", "Unidad", 3, 18990),
        ("Neumático Urbano 26x1.95", "Unidad", 3, 13990), ("Cámara 29 Válvula Auto", "Unidad", 3, 5500),
        ("Cámara 27.5 Válvula Presta", "Unidad", 3, 5500), ("Cámara Ruta 700x23/25", "Unidad", 3, 6500),
        ("Kit Parches y Pegamento", "Caja", 3, 2990), ("Juego Dirección Integrado", "Set", 4, 17990),
        ("Retenes Horquilla 32mm", "Par", 4, 19990), ("Espaciadores Dirección Carbono", "Set", 4, 4990),
        ("Tee / Potencia Aluminio 70mm", "Unidad", 4, 15990), ("Manubrio MTB 740mm", "Unidad", 4, 21990),
        ("Puños Silicona Ergonómicos", "Par", 4, 9990), ("Cinta Manubrio Ruta Negra", "Par", 4, 11990),
        ("Horquilla Rígida Aluminio 29", "Unidad", 4, 54990), ("Araña Dirección 1-1/8", "Unidad", 4, 2500),
        ("Grasa Litio Blanca 250g", "Pote", 4, 7990), ("Lubricante Cadena Seco 120ml", "Frasco", 5, 7990),
        ("Lubricante Cadena Húmedo 120ml", "Frasco", 5, 8490), ("Desengrasante Biodegradable", "Botella", 5, 8990),
        ("Luz Delantera LED USB 500lm", "Unidad", 5, 16990), ("Luz Trasera Roja Recargable", "Unidad", 5, 9990),
        ("Caramagiola Térmica 650ml", "Unidad", 5, 6990), ("Portacaramagiola Aluminio", "Unidad", 5, 4990),
        ("Bombín Mano Alta Presión", "Unidad", 5, 14990), ("Multiherramienta 16 Funciones", "Unidad", 5, 13990)
    ]

    productos = []
    for idx, (nom, uni, cat, pre, st) in enumerate(productos_base, start=1):
        productos.append((f"PB-{idx:03d}", nom, f"Insumo {nom}", uni, st, 5, pre, cat))
    for idx, (nom, uni, cat, pre) in enumerate(extra_nombres, start=9):
        st = 3 if idx % 10 == 0 else random.randint(9, 28)
        productos.append((f"PB-{idx:03d}", nom, f"Insumo {nom}", uni, st, 5, pre, cat))

    cursor.executemany("""
        INSERT INTO producto (codigo_interno, nombre, descripcion, unidad_medida, stock_actual, stock_minimo, precio_venta, id_categoria)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, productos)

    # 5. 18 Bicicletas
    bicicletas = [
        ("TREK-100101A", "Trek", "Marlin 7", "Rojo", 1, 1),
        ("GIANT-200202B", "Giant", "ATX 830", "Negro", 1, 2),
        ("SPEC-300303C", "Specialized", "Rockhopper", "Azul", 1, 3),
        ("TREK-400404D", "Trek", "FX 2 Disc", "Gris", 3, 4),
        ("CANN-500505E", "Cannondale", "Trail 5", "Verde", 1, 5),
        ("OXF-600606F", "Oxford", "Citispeed", "Celeste", 3, 6),
        ("GIANT-700707G", "Giant", "Contend 3", "Blanco", 2, 7),
        ("SPEC-800808H", "Specialized", "Allez", "Rojo", 2, 8),
        ("TREK-900909I", "Trek", "Checkpoint ALR", "Oliva", 4, 10),
        ("SPEC-101010J", "Specialized", "Turbo Vado", "Negro", 5, 12),
        ("TREK-661209F", "Trek", "Dual Sport 3", "Azul", 4, 9),
        ("GIANT-338901G", "Giant", "Talon 2", "Verde Oliva", 1, 11),
        ("SPEC-449012H", "Specialized", "Sirrus X 2.0", "Negro", 3, 13),
        ("OXF-772341J", "Oxford", "Orion 5", "Rojo", 1, 15),
        ("CANN-991023K", "Cannondale", "CAAD Optimo 3", "Amarillo", 2, 18),
        ("SCOTT-558192L", "Scott", "Aspect 950", "Gris", 1, 21),
        ("TREK-883410M", "Trek", "Domane AL 2", "Blanco", 2, 24),
        ("KONA-112938N", "Kona", "Dew Plus", "Naranjo", 3, 28)
    ]
    cursor.executemany("""
        INSERT INTO bicicleta (numero_serie_marco, marca, modelo, color, id_tipo_bicicleta, id_cliente)
        VALUES (?, ?, ?, ?, ?, ?);
    """, bicicletas)

    # 6. 18 Órdenes de Trabajo (16 'Entregado' + 2 'En Reparación')
    ordenes = []
    for i in range(1, 17):
        dia = f"{i:02d}"
        ordenes.append((i, (i % 3) + 1, f"2026-11-{dia}", f"2026-11-{min(i+2, 28):02d}",
                        "Revisión y mantención periódica", "Trabajo completado y probado", "Entregado", ""))
    ordenes.append((17, 1, "2026-11-28", "2026-12-02", "Freno hidráulico trasero con aire y ajuste cambios", "En proceso de purga", "En Reparación", "Avisar al cliente"))
    ordenes.append((18, 2, "2026-11-29", "2026-12-03", "Centrado rueda delantera y revisión transmisión", "Rayos tensionados, falta ajuste fino", "En Reparación", ""))

    cursor.executemany("""
        INSERT INTO orden_trabajo (id_bicicleta, id_mecanico, fecha_ingreso, fecha_estimada_entrega, falla_reportada, diagnostico, estado, observaciones)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, ordenes)

    # 7. 16 Ventas cuadradas
    ventas = [
        (1, 1, 1, "2026-11-02", 8000, 0, 0, 8000),
        (2, 2, 2, "2026-11-03", 15000, 0, 0, 15000),
        (3, 4, 3, "2026-11-04", 45000, 0, 0, 45000),
        (4, 3, 4, "2026-11-05", 7000, 0, 0, 7000),
        (5, 1, 5, "2026-11-06", 8000, 0, 0, 8000),
        (6, 2, 6, "2026-11-07", 15000, 0, 0, 15000),
        (7, 4, 7, "2026-11-08", 45000, 0, 0, 45000),
        (8, 1, 8, "2026-11-09", 8000, 0, 0, 8000),
        (10, 2, 9, "2026-11-10", 0, 32900, 0, 32900),
        (12, 4, 10, "2026-11-11", 45000, 9900, 0, 54900),
        (9, 3, 11, "2026-11-12", 23000, 11900, 0, 34900),
        (11, 1, 12, "2026-11-13", 8000, 0, 0, 8000),
        (13, 4, 13, "2026-11-14", 15000, 24900, 0, 39900),
        (15, 2, 14, "2026-11-15", 45000, 0, 0, 45000),
        (18, 1, 15, "2026-11-16", 15000, 6500, 0, 21500),
        (21, 4, 16, "2026-11-17", 22000, 32900, 0, 54900)
    ]
    cursor.executemany("""
        INSERT INTO venta (id_cliente, id_metodo_pago, id_orden_trabajo, fecha_venta, subtotal_servicios, subtotal_repuestos, descuento, total)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, ventas)

    # 8. Detalles de servicio y repuestos
    cursor.executemany("""
        INSERT INTO detalle_servicio (id_orden_trabajo, id_servicio, cantidad, precio_unitario, subtotal)
        VALUES (?, ?, ?, ?, ?);
    """, [
        (11, 2, 1, 15000, 15000), (11, 1, 1, 8000, 8000), (12, 1, 1, 8000, 8000),
        (13, 2, 1, 15000, 15000), (14, 3, 1, 45000, 45000), (15, 2, 1, 15000, 15000),
        (16, 2, 1, 15000, 15000), (16, 4, 1, 7000, 7000)
    ])

    cursor.executemany("""
        INSERT INTO detalle_repuesto_usado (id_orden_trabajo, id_producto, cantidad, precio_unitario, subtotal)
        VALUES (?, ?, ?, ?, ?);
    """, [
        (10, 1, 1, 9900, 9900), (11, 4, 1, 11900, 11900), (13, 2, 1, 24900, 24900),
        (15, 3, 1, 6500, 6500), (16, 7, 1, 32900, 32900)
    ])

    cursor.execute("INSERT INTO detalle_venta (id_venta, id_producto, cantidad, precio_unitario, subtotal) VALUES (9, 5, 1, 32900, 32900);")

    conexion.commit()
    conexion.close()
    print("✅ Base de datos 'parrabike.db' creada exitosamente.")

if __name__ == "__main__":
    crear_base_datos()