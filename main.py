import sqlite3
from colorama import Fore, Style, init

# CONFIGURACION
RUTA_DB = "inventario.db"
init(autoreset=True)

# COLORES PERSONALIZABLES (podés cambiarlos por Fore.BLUE, Fore.MAGENTA, Fore.WHITE, etc.)
COLOR_EXITO = Fore.LIGHTBLUE_EX
COLOR_ERROR = Fore.RED
COLOR_AVISO = Fore.WHITE
COLOR_TITULO = Fore.GREEN

# MENSAJES CON COLORAMA
def mostrar_exito(texto):
    print(COLOR_EXITO + f"✔ {texto}")


def mostrar_error(texto):
    print(COLOR_ERROR + f"✘ {texto}")


def mostrar_aviso(texto):
    print(COLOR_AVISO + f"! {texto}")


def mostrar_titulo(texto):
    print()
    print(COLOR_TITULO + Style.BRIGHT + f"=== {texto} ===")


# BASE DE DATOS
def ejecutar_consulta(sql, parametros=(), traer_datos=False):
    # Ejecuta una consulta SQL y gestiona conexión, errores y cierre
    conexion = sqlite3.connect(RUTA_DB)
    try:
        cursor = conexion.cursor()
        cursor.execute(sql, parametros)

        if traer_datos:
            return cursor.fetchall()

        conexion.commit()
        return cursor.rowcount
    except sqlite3.Error as error:
        mostrar_error(f"Error en la base de datos: {error}")
        return [] if traer_datos else 0
    finally:
        conexion.close()


def crear_tabla():
    # Crea la tabla 'productos' si aún no existe
    sql = """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL,
            categoria TEXT
        )
    """
    ejecutar_consulta(sql)


# VALIDACIONES
def pedir_texto(mensaje, obligatorio=True):
    # Solicita texto y valida si es obligatorio
    while True:
        texto = input(f"{mensaje}: ").strip()
        if texto == "" and obligatorio:
            mostrar_error("Este campo no puede estar vacío.")
            continue
        return texto


def pedir_entero(mensaje):
    # Solicita un número entero no negativo
    while True:
        texto = input(f"{mensaje}: ").strip()
        try:
            numero = int(texto)
            if numero < 0:
                mostrar_error("El número no puede ser negativo.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingresá un número entero válido (ej: 10).")


def pedir_decimal(mensaje):
    # Solicita un número decimal no negativo (acepta coma o punto)
    while True:
        texto = input(f"{mensaje}: ").strip()
        try:
            numero = float(texto.replace(",", "."))
            if numero < 0:
                mostrar_error("El número no puede ser negativo.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingresá un número válido (ej: 1500.50).")

# LOGICA DE CRUD / CONSULTA
def mostrar_tabla(productos):
    # Muestra los productos en formato tabular en consola
    if not productos:
        mostrar_aviso("No hay productos para mostrar.")
        return

    encabezado = f"{'ID':<5}{'NOMBRE':<22}{'CANT.':<8}{'PRECIO':<12}{'CATEGORÍA':<16}DESCRIPCIÓN"
    print(COLOR_TITULO + Style.BRIGHT + encabezado)
    print(COLOR_TITULO + "-" * 85)

    for producto in productos:
        id_, nombre, descripcion, cantidad, precio, categoria = producto
        print(
            f"{id_:<5}{nombre[:20]:<22}{cantidad:<8}"
            f"${precio:<11.2f}{(categoria or '')[:14]:<16}{descripcion or ''}"
        )

    print(COLOR_TITULO + "-" * 85)
    print(f"Total: {len(productos)} producto(s)")


def obtener_producto_por_id(id_producto):
    # Busca un producto por ID y retorna la fila o None
    resultado = ejecutar_consulta(
        "SELECT * FROM productos WHERE id = ?",
        (id_producto,),
        traer_datos=True
    )
    return resultado[0] if resultado else None


# FUNCIONALIDADES
def registrar_producto():
    # Registra un nuevo producto en la base de datos
    mostrar_titulo("REGISTRAR PRODUCTO")
    nombre = pedir_texto("Nombre", obligatorio=True)
    descripcion = pedir_texto("Descripción (opcional)", obligatorio=False)
    cantidad = pedir_entero("Cantidad")
    precio = pedir_decimal("Precio")
    categoria = pedir_texto("Categoría (opcional)", obligatorio=False)

    sql = """
        INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
        VALUES (?, ?, ?, ?, ?)
    """
    filas = ejecutar_consulta(sql, (nombre, descripcion, cantidad, precio, categoria))
    if filas > 0:
        mostrar_exito(f"Producto '{nombre}' registrado correctamente.")


def ver_productos():
    # Muestra todos los productos ordenados por ID
    mostrar_titulo("LISTADO DE PRODUCTOS")
    productos = ejecutar_consulta(
        "SELECT * FROM productos ORDER BY id",
        traer_datos=True
    )
    mostrar_tabla(productos)


def buscar_producto():
    # Busca un producto por su ID y lo muestra si existe
    print("BUSCAR PRODUCTO POR ID")
    id_producto = pedir_entero("ID del producto")
    producto = obtener_producto_por_id(id_producto)

    if producto is None:
        mostrar_error(f"No existe un producto con ID {id_producto}.")
        return
    
    mostrar_tabla([producto])


def mostrar_menu():
    # Muestra el menú principal en la terminal
    print(COLOR_TITULO + Style.BRIGHT +"\n==================================")
    print(COLOR_TITULO + Style.BRIGHT +"       SISTEMA DE INVENTARIO      ")
    print(COLOR_TITULO + Style.BRIGHT +"==================================")
    print("1. Registrar producto")
    print("2. Ver productos")
    print("3. Buscar producto por ID")
    print("0. Salir")


def main():
    # Inicializa la base de datos y ejecuta el bucle principal
    crear_tabla()
    acciones = {
        "1": registrar_producto,
        "2": ver_productos,
        "3": buscar_producto,
    }

    while True:
        mostrar_menu()
        opcion = input("Elegí una opción: ").strip()

        if opcion == "0":
            print(COLOR_TITULO +"¡Hasta luego!")
            break
        elif opcion in acciones:
            acciones[opcion]()
        else:
            mostrar_error("Opción inválida. Probá de nuevo.")


if __name__ == "__main__":
    main()