import streamlit as st
import sqlite3
import numpy as np
from sklearn.linear_model import LinearRegression

# --- 1. CONFIGURACIÓN DE BASE DE DATOS 🗄️ ---
def conectar_db():
    return sqlite3.connect("predictastock.db", check_same_thread=False)

def iniciar_base_datos():
    conn = conectar_db()
    cursor = conn.cursor()
    # Tabla de productos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            cantidad_actual INTEGER CHECK(cantidad_actual >= 0),
            stock_minimo INTEGER CHECK(stock_minimo >= 0)
        )
    """)
    # Tabla de ventas históricas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_id INTEGER,
            mes INTEGER,
            unidades INTEGER,
            FOREIGN KEY(producto_id) REFERENCES productos(id)
        )
    """)
    conn.commit()
    conn.close()

iniciar_base_datos()

# --- 2. NAVEGACIÓN ---
st.sidebar.title("Navegación")
opcion = st.sidebar.selectbox("Seleccione una pantalla", ["Inventario", "Predicción de IA"])

# --- PANTALLA 1: GESTIÓN DE INVENTARIO 📦 ---
if opcion == "Inventario":
    st.title("📦 Gestión de Inventario")
    
    # Formulario 1: Agregar Productos
    with st.form("nuevo_producto"):
        st.subheader("Registrar Nuevo Producto")
        nombre = st.text_input("Nombre del Producto")
        cantidad = st.number_input("Cantidad Inicial", min_value=0)
        minimo = st.number_input("Stock Mínimo Alerta", min_value=0)
        btn_guardar = st.form_submit_button("Guardar Producto")
        
        if btn_guardar:
            conn = conectar_db()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO productos (nombre, cantidad_actual, stock_minimo) VALUES (?, ?, ?)", 
                           (nombre, cantidad, minimo))
            conn.commit()
            conn.close()
            st.success(f"{nombre} guardado correctamente.")

    # Obtenemos productos vigentes para el formulario de ventas
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre FROM productos")
    productos_db = cursor.fetchall()
    conn.close()
    
    nombres_productos = {p[1]: p[0] for p in productos_db}

    # Formulario 2: Registrar Ventas Históricas (Solo si hay productos)
    if nombres_productos:
        st.write("---")
        with st.form("nueva_venta"):
            st.subheader("Registrar Venta Histórica (Para la IA)")
            producto_seleccionado = st.selectbox("Seleccione el producto vendido", list(nombres_productos.keys()))
            id_prod = nombres_productos[producto_seleccionado]
            
            mes = st.number_input("Número de Mes (1 al 6)", min_value=1, max_value=6)
            unidades = st.number_input("Unidades Vendidas", min_value=0)
            btn_guardar_venta = st.form_submit_button("Guardar Venta")
            
            if btn_guardar_venta:
                conn = conectar_db()
                cursor = conn.cursor()
                cursor.execute("INSERT INTO ventas (producto_id, mes, unidades) VALUES (?, ?, ?)", 
                               (id_prod, mes, unidades))
                conn.commit()
                conn.close()
                st.success(f"✅ Venta del mes {mes} registrada para {producto_seleccionado}.")

    # Mostrar tabla de stock actual
    st.write("---")
    st.subheader("📋 Stock Actual en Sistema")
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre, cantidad_actual, stock_minimo FROM productos")
    datos = cursor.fetchall()
    conn.close()
    
    if datos:
        st.table(datos)
    else:
        st.info("No hay productos registrados aún.")

# --- PANTALLA 2: PREDICCIÓN DE VENTAS (IA) ---
elif opcion == "Predicción de IA":
    st.title("Predicción de Demanda con IA")
    
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre FROM productos")
    productos = cursor.fetchall()
    conn.close()

    if not productos:
        st.warning("Primero debes registrar productos en la pestaña de Inventario.")
    else:
        nombres_productos = {p[1]: p[0] for p in productos}
        seleccion = st.selectbox("Elija un producto para analizar", list(nombres_productos.keys()))
        id_prod = nombres_productos[seleccion]

        if st.button("Calcular Predicción"):
            # Buscamos el historial real en la base de datos
            conn = conectar_db()
            cursor = conn.cursor()
            cursor.execute("SELECT mes, unidades FROM ventas WHERE producto_id = ?", (id_prod,))
            registros = cursor.fetchall()
            conn.close()

            # Validación del caso de prueba (Mínimo 3 meses)
            if len(registros) < 3:
                st.warning(f"Datos insuficientes para predecir. Se necesitan 3 meses de historial. (Actuales: {len(registros)})")
            else:
                # Procesamos los datos para Scikit-Learn
                X = []
                Y = []
                for registro in registros:
                    X.append([registro[0]])
                    Y.append(registro[1])

                # Entrenamos el modelo de Regresión Lineal
                modelo = LinearRegression()
                modelo.fit(X, Y)
                
                # Predicción para el mes 7
                resultado_array = modelo.predict([[7]])
                resultado = round(resultado_array[0])

                st.metric(label=f"Ventas estimadas para el próximo mes ({seleccion})", value=f"{resultado} unidades")
                st.info("Sugerencia: Asegurá este stock para evitar faltantes según la tendencia analizada.")