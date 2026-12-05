# SAT Arauca V1

1. Descomprimir. Instalar Python 3.11 o 3.12 si no está instalado.
2. Abrir una terminal en esta carpeta y ejecutar `python -m pip install -r requirements.txt` una sola vez (requiere conexión).
3. Ejecutar `python -m streamlit run app.py` o abrir iniciar.bat.
4. Opcional: copiar el escudo institucional auténtico como escudo.png en la raíz.

## Fuentes
- estaciones.csv: Datos_integrados_V5.xlsx, hoja Datos_2010_2020. Se retiraron 25 filas sin fecha (incluye fila de conteos), se conservaron 3006 días originales, niveles y precipitaciones IDEAM y CHIRPS; no se imputaron datos.
- caudales.csv: V37/series.csv y Proyecto_V38_E_LAG250/series_V38-HMS-E_promedio_diario_alineadas.csv en V38_HECHMS_RESULTADOS.zip. Se alinearon fechas y se verificó coincidencia de caudal de referencia. El primer día carece de caudal HMS.
- mapa.png: Mapa_estaciones_D8_Alcaravan.png, cartografía existente.

## Alcance
Predicción causal de nivel mediante persistencia y Ridge directo por horizonte, con ajuste hasta 2017. Se elige fecha posterior al corte, ventana y horizonte. Percentiles de entrenamiento: reglas nuevas y experimentales; no son colores oficiales ni el detector V2. La fecha de cruce es estimada, no anticipación real validada. Datos posteriores solo se muestran al activar evaluación. Sin alarmas oficiales ni transmisión externa. V37-C y V38-E son series históricas, no simulaciones nuevas. Faltan pesos y preprocesadores originales LSTM, detectores, escudo original y capa interactiva. No se inventaron resultados. No incluye telemetría en vivo, lluvia futura ni nueva ejecución HMS.

## Prueba
motor.py se prueba localmente con datos reales. El servidor Streamlit no se probó en el entorno de creación porque no estaba instalado. La instalación y prueba visual deben realizarse en el equipo del usuario o Work.
