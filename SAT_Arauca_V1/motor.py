"""Motor sencillo y causal: persistencia, Ridge directo y reglas experimentales."""
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge

CORTE = pd.Timestamp('2017-12-31')

def ajustar(nivel, ventana, horizonte):
    # Los objetivos de entrenamiento también deben terminar antes del corte.
    nivel = nivel.sort_index().asfreq('D')
    base = pd.DataFrame({f'lag{i}': nivel.shift(i) for i in range(ventana)})
    modelos = []
    for h in range(1, horizonte + 1):
        tabla = base.assign(objetivo=nivel.shift(-h)).loc[:CORTE-pd.Timedelta(days=h)].dropna()
        if len(tabla) < max(30, ventana + 5):
            raise ValueError('Historial de entrenamiento insuficiente.')
        modelo = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
        modelo.fit(tabla.drop(columns='objetivo').to_numpy(), tabla.objetivo.to_numpy())
        modelos.append(modelo)
    return modelos

def pronosticar(nivel, fecha, ventana, horizonte, algoritmo, modelos=None):
    fecha = pd.Timestamp(fecha)
    if fecha <= CORTE:
        raise ValueError('Seleccione una fecha posterior al entrenamiento (2017).')
    historial = nivel.loc[:fecha].reindex(pd.date_range(end=fecha, periods=ventana))
    if pd.isna(historial.iloc[-1]):
        raise ValueError('No existe un nivel de referencia para esa fecha.')
    if algoritmo == 'Persistencia':
        valores = [float(historial.iloc[-1])] * horizonte
    else:
        if historial.isna().any():
            raise ValueError('La ventana contiene datos faltantes. No se imputan.')
        if modelos is None:
            modelos = ajustar(nivel, ventana, horizonte)
        entrada = historial.to_numpy()[::-1].reshape(1, -1)
        valores = [float(m.predict(entrada)[0]) for m in modelos]
    return pd.Series(valores, index=pd.date_range(fecha+pd.Timedelta(days=1), periods=horizonte), name='Pronóstico')

def umbrales(nivel):
    train = nivel.loc[:CORTE].dropna()
    if len(train)<30: raise ValueError('Datos insuficientes para estimar percentiles.')
    return float(train.quantile(.95)), float(train.quantile(.99))

def alerta(actual, prediccion, p95, p99):
    # No son umbrales oficiales; se muestran tres estados experimentales.
    serie = pd.concat([pd.Series([actual], index=[prediccion.index[0]-pd.Timedelta(days=1)]), prediccion])
    for umbral, nombre in [(p99,'P99'),(p95,'P95')]:
        cruces = serie[serie>=umbral]
        if not cruces.empty:
            fecha = cruces.index[0]
            return nombre, fecha, int((fecha-serie.index[0]).days)
    return 'Sin superación', None, None
