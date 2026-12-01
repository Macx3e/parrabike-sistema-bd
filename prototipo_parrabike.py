import sqlite3

DB_NAME = "parrabike.db"

def conectar():
    con = sqlite3.connect(DB_NAME)
    con.execute("PRAGMA foreign_keys = ON;")
    return con

def imprimir_tabla(cursor, filas):
    if not filas:
        print("\n(Sin resultados para mostrar)")
        return
    encabezados = [desc[0] for desc in cursor.description]
    anchos = [len(str(h)) for h in encabezados]
    for fila in filas:
        for i, val in enumerate(fila):
            anchos[i] = max(anchos[i], len(str(val)))

    linea_sep = "+-" + "-+-".join("-" * a for a in anchos) + "-+"
    formato = "| " + " | ".join(f"{{:<{a}}}" for a in anchos) + " |"

    print("\n" + linea_sep)
    print(formato.format(*encabezados))
    print(linea_sep)
    for fila in filas:
        print(formato.format(*[str(v) if v is not None else "" for v in fila]))
    print(linea_sep)
    print(f"Total registros: {len(filas)}")

def menu_crud_productos():
    while True:
        print("\n--- GESTIÓN DE INVENTARIO (CRUD PRODUCTOS) ---")
        print("1. [CREATE] Registrar nuevo repuesto/producto")
        print("2. [READ]   Listar catálogo de productos")
        print("3. [UPDATE] Actualizar stock y precio de un producto")
        print("4. [DELETE] Eliminar un producto por código")
        print("0. Volver al menú principal")
        op = input("Seleccione una opción: ").strip()

        if op == "1":
            cod = input("Código interno (ej. PB-051): ").strip()
            nombre = input("Nombre del producto: ").strip()
            desc = input("Descripción breve: ").strip()
            unidad = input("Unidad de medida (Unidad/Par/Frasco): ").strip()
            stock_act = int(input("Stock actual: "))
            stock_min = int(input("Stock mínimo crítico: "))
            precio = int(input("Precio de venta ($): "))
            print("Categorías: 1=Frenos, 2=Transmisión, 3=Neumáticos, 4=Suspensión, 5=Accesorios")
            id_cat = int(input("ID Categoría (1-5): "))

            con = conectar()
            try:
                con.execute("""
                    INSERT INTO producto (codigo_interno, nombre, descripcion, unidad_medida, stock_actual, stock_minimo, precio_venta, id_categoria)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """, (cod, nombre, desc, unidad, stock_act, stock_min, precio, id_cat))
                con.commit()
                print(f"✅ Producto '{nombre}' ({cod}) registrado con éxito.")
            except sqlite3.IntegrityError as e:
                print(f"❌ Error de integridad: {e}")
            finally:
                con.close()

        elif op == "2":
            con = conectar()
            cur = con.cursor()
            cur.execute("""
                SELECT p.codigo_interno AS Codigo, cp.nombre_categoria AS Categoria,
                       p.nombre AS Producto, p.stock_actual AS Stock,
                       p.stock_minimo AS Minimo, p.precio_venta AS Precio
                FROM producto p
                JOIN categoria_producto cp ON p.id_categoria = cp.id_categoria
                ORDER BY p.id_producto DESC LIMIT 15;
            """)
            imprimir_tabla(cur, cur.fetchall())
            con.close()

        elif op == "3":
            cod = input("Ingrese el código del producto a actualizar (ej. PB-051): ").strip()
            nuevo_stock = int(input("Nuevo stock actual: "))
            nuevo_precio = int(input("Nuevo precio de venta ($): "))
            con = conectar()
            cur = con.cursor()
            cur.execute("UPDATE producto SET stock_actual = ?, precio_venta = ? WHERE codigo_interno = ?;",
                        (nuevo_stock, nuevo_precio, cod))
            con.commit()
            if cur.rowcount > 0:
                print(f"✅ Producto {cod} actualizado correctamente.")
            else:
                print("⚠️ No se encontró ningún producto con ese código.")
            con.close()

        elif op == "4":
            cod = input("Ingrese el código del producto a eliminar (ej. PB-051): ").strip()
            con = conectar()
            cur = con.cursor()
            try:
                cur.execute("DELETE FROM producto WHERE codigo_interno = ?;", (cod,))
                con.commit()
                if cur.rowcount > 0:
                    print(f"✅ Producto {cod} eliminado del catálogo.")
                else:
                    print("⚠️ No se encontró ese código.")
            except sqlite3.IntegrityError:
                print("❌ No se puede eliminar: el producto está asociado a ventas u órdenes históricas.")
            finally:
                con.close()

        elif op == "0":
            break

def menu_consultas():
    while True:
        print("\n--- CONSULTAS SQL DE NEGOCIO (HITO 3) ---")
        print("1. [Simple]     Catálogo de servicios ordenado por precio")
        print("2. [Intermedia] Búsqueda de bicicletas por marca y dueño (JOIN)")
        print("3. [Intermedia] Historial de ventas por método de pago (JOIN)")
        print("4. [Avanzada 1] Auditoría de stock crítico en bodega")
        print("5. [Avanzada 2] Monitoreo de órdenes 'En Reparación' (Multi-JOIN 4 tablas)")
        print("6. [Avanzada +] Total de bicicletas por categoría técnica (GROUP BY)")
        print("0. Volver al menú principal")
        op = input("Seleccione consulta: ").strip()

        con = conectar()
        cur = con.cursor()

        if op == "1":
            cur.execute("SELECT nombre_servicio AS Servicio, descripcion AS Descripcion, precio_mano_obra AS Precio FROM servicio ORDER BY precio_mano_obra DESC;")
            imprimir_tabla(cur, cur.fetchall())

        elif op == "2":
            marca = input("Ingrese marca a buscar (ej. Trek, Giant, Specialized): ").strip()
            cur.execute("""
                SELECT b.id_bicicleta AS ID, b.marca AS Marca, b.modelo AS Modelo,
                       b.numero_serie_marco AS Serie, c.nombre || ' ' || c.apellido AS Cliente
                FROM bicicleta b
                JOIN cliente c ON b.id_cliente = c.id_cliente
                WHERE LOWER(b.marca) = LOWER(?);
            """, (marca,))
            imprimir_tabla(cur, cur.fetchall())

        elif op == "3":
            metodo = input("Ingrese método de pago a filtrar (Efectivo/Débito/Crédito/Transferencia): ").strip()
            cur.execute("""
                SELECT v.id_venta AS ID_Venta, v.fecha_venta AS Fecha,
                       c.nombre || ' ' || c.apellido AS Cliente,
                       mp.nombre_metodo AS Metodo_Pago, v.total AS Total
                FROM venta v
                JOIN cliente c ON v.id_cliente = c.id_cliente
                JOIN metodo_pago mp ON v.id_metodo_pago = mp.id_metodo_pago
                WHERE LOWER(mp.nombre_metodo) = LOWER(?)
                ORDER BY v.fecha_venta DESC;
            """, (metodo,))
            imprimir_tabla(cur, cur.fetchall())

        elif op == "4":
            print("\n[ALERTA DE STOCK CRÍTICO]")
            cur.execute("""
                SELECT p.codigo_interno AS Codigo, cp.nombre_categoria AS Categoria,
                       p.nombre AS Repuesto, p.stock_actual AS Stock_Actual,
                       p.stock_minimo AS Stock_Minimo, p.precio_venta AS Precio
                FROM producto p
                JOIN categoria_producto cp ON p.id_categoria = cp.id_categoria
                WHERE p.stock_actual <= p.stock_minimo
                ORDER BY p.stock_actual ASC, p.nombre ASC;
            """)
            imprimir_tabla(cur, cur.fetchall())

        elif op == "5":
            print("\n[ÓRDENES ACTIVAS EN TALLER]")
            cur.execute("""
                SELECT ot.id_orden_trabajo AS Orden,
                       c.nombre || ' ' || c.apellido AS Cliente,
                       b.marca || ' ' || b.modelo AS Bicicleta,
                       m.nombre || ' ' || m.apellido AS Mecanico,
                       ot.estado AS Estado
                FROM orden_trabajo ot
                JOIN bicicleta b ON ot.id_bicicleta = b.id_bicicleta
                JOIN cliente c ON b.id_cliente = c.id_cliente
                JOIN mecanico m ON ot.id_mecanico = m.id_mecanico
                WHERE ot.estado = 'En Reparación';
            """)
            imprimir_tabla(cur, cur.fetchall())

        elif op == "6":
            cur.execute("""
                SELECT tb.nombre_tipo AS Categoria_Bicicleta,
                       COUNT(b.id_bicicleta) AS Total_Registradas
                FROM tipo_bicicleta tb
                JOIN bicicleta b ON tb.id_tipo_bicicleta = b.id_tipo_bicicleta
                GROUP BY tb.nombre_tipo
                ORDER BY Total_Registradas DESC;
            """)
            imprimir_tabla(cur, cur.fetchall())

        con.close()
        if op == "0":
            break

def menu_graficos():
    while True:
        print("\n--- REPORTES GRÁFICOS ESTADÍSTICOS ---")
        print("1. Gráfico de Torta: Distribución de Bicicletas por Categoría Técnica")
        print("2. Gráfico de Barras: Control de Inventario Crítico (Stock Actual vs Mínimo)")
        print("0. Volver al menú principal")
        op = input("Seleccione gráfico a generar: ").strip()

        if op == "0":
            break

        con = conectar()
        cur = con.cursor()

        if op == "1":
            cur.execute("""
                SELECT tb.nombre_tipo, COUNT(b.id_bicicleta)
                FROM tipo_bicicleta tb
                JOIN bicicleta b ON tb.id_tipo_bicicleta = b.id_tipo_bicicleta
                GROUP BY tb.nombre_tipo
                ORDER BY COUNT(b.id_bicicleta) DESC;
            """)
            datos = cur.fetchall()
            con.close()

            categorias = [fila[0] for fila in datos]
            totales = [fila[1] for fila in datos]

            try:
                import matplotlib.pyplot as plt
                plt.figure(figsize=(8, 6))
                plt.pie(totales, labels=categorias, autopct="%1.1f%%", startangle=140,
                        wedgeprops={"edgecolor": "white", "linewidth": 1.5})
                plt.title("ParraBike: Distribución de Bicicletas por Categoría", fontweight="bold")
                plt.axis("equal")
                plt.tight_layout()
                plt.show()
            except Exception as e:
                print(f"\n⚠️ Windows bloqueó DLL de matplotlib ({e}). Gráfico en consola:")
                max_val = max(totales) if totales else 1
                for cat, tot in zip(categorias, totales):
                    barra = "█" * int((tot / max_val) * 30)
                    print(f"{cat:<12} | {barra} ({tot})")

        elif op == "2":
            cur.execute("""
                SELECT nombre, stock_actual, stock_minimo
                FROM producto
                WHERE stock_actual <= stock_minimo
                ORDER BY stock_actual ASC;
            """)
            datos = cur.fetchall()
            con.close()

            nombres = [fila[0] for fila in datos]
            actuales = [fila[1] for fila in datos]
            minimos = [fila[2] for fila in datos]

            try:
                import matplotlib.pyplot as plt
                plt.figure(figsize=(10, 5))
                x = range(len(nombres))
                plt.bar([i - 0.2 for i in x], actuales, width=0.4, label="Stock Actual", color="#d9534f")
                plt.bar([i + 0.2 for i in x], minimos, width=0.4, label="Stock Mínimo", color="#2b5c8f")
                plt.xticks(x, nombres, rotation=25, ha="right")
                plt.ylabel("Unidades en Bodega")
                plt.title("ParraBike: Alerta de Repuestos en Stock Crítico", fontweight="bold")
                plt.legend()
                plt.grid(axis="y", linestyle="--", alpha=0.5)
                plt.tight_layout()
                plt.show()
            except Exception as e:
                print(f"\n⚠️ Windows bloqueó DLL de matplotlib ({e}). Gráfico en consola:")
                for nom, act, min_s in zip(nombres, actuales, minimos):
                    b_act = "█" * (act * 3)
                    b_min = "░" * (min_s * 3)
                    print(f"{nom[:28]:<28} | Actual: {b_act} ({act}) / Mín: {b_min} ({min_s})")

def main():
    while True:
        print("\n==============================================")
        print("   PARRABIKE - SISTEMA DE GESTIÓN DE TALLER   ")
        print("==============================================")
        print("1. Gestión de Inventario (Módulo CRUD)")
        print("2. Consultas SQL Operativas y Analíticas")
        print("3. Reportes Gráficos")
        print("0. Salir")
        opcion = input("Ingrese su opción: ").strip()

        if opcion == "1":
            menu_crud_productos()
        elif opcion == "2":
            menu_consultas()
        elif opcion == "3":
            menu_graficos()
        elif opcion == "0":
            print("Cerrando sistema ParraBike...")
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    main()