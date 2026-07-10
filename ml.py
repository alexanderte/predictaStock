from sklearn.linear_model import LinearRegression
import numpy as np

def predecir_ventas_proximo_mes():
    # 1. Nuestros datos históricos (X = meses, Y = ventas)
    meses = np.array([[1], [2], [3], [4], [5], [6]])
    ventas = np.array([50, 55, 60, 58, 65, 70])

    # 2. Creamos y entrenamos el modelo
    modelo = LinearRegression()
    modelo.fit(meses, ventas)

    # 3. Le pedimos la predicción exacta para el mes 7
    mes_siguiente = np.array([[7]])
    prediccion = modelo.predict(mes_siguiente)

    # Redondeamos el resultado
    return round(prediccion[0])