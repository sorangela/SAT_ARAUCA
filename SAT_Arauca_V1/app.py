"""SAT Arauca V1. Abrir con: python -m streamlit run app.py"""
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from motor import CORTE, ajustar, pronosticar, umbrales, alerta

BASE = Path(__file__).parent
st.set_page_config(page_title='SAT Arauca', layout='wide')
st.markdown('''<style>h1,h2,h3{color:#861d35} [data-testid="stSidebar"]{background:#f4f1f2}</style>''',unsafe_allow_html=True)
@st.cache_data
def cargar():
    d = pd.read_csv(BASE/'datos/estaciones.csv',parse_dates=['FECHA']).set_index('FECHA').asfreq('D')
    q = pd.read_csv(BASE/'datos/caudales.csv',parse_dates=['fecha']).set_index('fecha')
    return d,q
@st.cache_resource
def modelos(nivel, ventana, horizonte):
    return ajustar(nivel, ventana, horizonte)

d,q=cargar()
logo=BASE/'escudo.png'
a,b=st.columns([5,1]); a.title('SAT ARAUCA'); a.caption('Universidad de Pamplona · Prototipo experimental de investigación')
if logo.exists(): b.image(str(logo),width=105)
else: b.caption('Escudo: añadir archivo oficial escudo.png')
st.warning('Simulación histórica experimental. No emite alertas oficiales ni avisos a la población.')
modulo=st.sidebar.radio('Módulo',['Predicción y alertas','Precipitación y estaciones','Hidrología histórica'])
if modulo=='Predicción y alertas':
    estaciones={c.replace('NIVEL_MEDIO_','').replace('_cm','').replace('_',' ').title():c for c in d if c.startswith('NIVEL_MEDIO_')}
    estacion=st.sidebar.selectbox('Estación de nivel',estaciones)
    nivel=d[estaciones[estacion]]
    fecha=pd.Timestamp(st.sidebar.slider('Fecha de emisión (reproducción histórica)',min_value=pd.Timestamp('2018-01-01').date(),max_value=d.index.max().date(),value=pd.Timestamp('2020-06-15').date(),format='DD/MM/YYYY'))
    ventana=st.sidebar.selectbox('Ventana (días)',[7,12,15,20,30,45,60],index=1)
    h=st.sidebar.slider('Horizonte (días)',1,7,3)
    algoritmo=st.sidebar.selectbox('Algoritmo',['Persistencia','Ridge (nivel histórico)'],index=1)
    evaluar=st.sidebar.checkbox('Revelar referencia posterior para evaluar',False)
    st.caption('Entrenamiento fijo: hasta 31/12/2017. Ridge es una nueva referencia sencilla, no el modelo Ridge original de la tesis. Los modelos LSTM e Isolation Forest originales están pendientes de integrar.')
    try:
        p95,p99=umbrales(nivel)
        pr=pronosticar(nivel,fecha,ventana,h,algoritmo,modelos(nivel,ventana,h) if algoritmo.startswith('Ridge') else None)
        estado,cruce,lead=alerta(float(nivel.loc[fecha]),pr,p95,p99)
        c1,c2,c3=st.columns(3); c1.metric('Nivel de referencia al emitir',f'{nivel.loc[fecha]:.1f} cm');c2.metric('Horizonte',f'{h} días');c3.metric('Tiempo hasta superación', 'No prevista' if lead is None else ('Ya superado' if lead==0 else f'{lead} días ({lead*24} h)'))
        if estado=='P99': st.error(f'Semáforo experimental: rojo · supera P99 ({p99:.1f} cm)')
        elif estado=='P95': st.warning(f'Semáforo experimental: amarillo · supera P95 ({p95:.1f} cm)')
        else: st.success('Semáforo experimental: verde · sin superación prevista')
        st.caption('Regla nueva de demostración: P95 y P99 del entrenamiento; no equivale al detector heurístico V2 ni a umbrales oficiales. Naranja pendiente de una regla validada.')
        fig=go.Figure(); pasado=nivel.loc[fecha-pd.Timedelta(days=59):fecha];fig.add_scatter(x=pasado.index,y=pasado,mode='lines',name='Referencia disponible');fig.add_scatter(x=pr.index,y=pr,mode='lines+markers',name='Pronóstico');fig.add_hline(y=p95,line_dash='dash',annotation_text='P95 experimental');fig.add_hline(y=p99,line_dash='dot',annotation_text='P99 experimental');fig.update_layout(xaxis_title='Fecha',yaxis_title='Nivel (cm)',legend_orientation='h')
        resultado=pr.to_frame(); resultado['fecha_emision']=fecha;resultado['algoritmo']=algoritmo;resultado['estacion']=estacion;resultado['estado']=estado;resultado['p95_cm']=p95;resultado['p99_cm']=p99
        if evaluar:
            real=nivel.reindex(pr.index);fig.add_scatter(x=real.index,y=real,mode='lines+markers',name='Referencia posterior (evaluación)');resultado['referencia_cm']=real;valid=resultado[['Pronóstico','referencia_cm']].dropna();
            if not valid.empty: st.metric('MAE del horizonte disponible',f'{(valid.iloc[:,0]-valid.iloc[:,1]).abs().mean():.1f} cm')
            else: st.info('No existe referencia posterior para evaluar.')
        st.plotly_chart(fig,use_container_width=True); st.dataframe(resultado);st.download_button('Exportar pronóstico y estado',resultado.to_csv().encode('utf-8'),'pronostico.csv','text/csv')
    except ValueError as e: st.info(str(e))
elif modulo=='Precipitación y estaciones':
    st.subheader('IDEAM y CHIRPS — series disponibles')
    cols=[c for c in d if 'PRECIP_ESTACION_' in c or 'CHIRPS' in c]; elegidas=st.multiselect('Series',cols,default=cols[:2]); fechas=st.date_input('Periodo',(d.index.min().date(),d.index.max().date()),min_value=d.index.min().date(),max_value=d.index.max().date());
    if len(fechas)==2 and elegidas: st.line_chart(d.loc[str(fechas[0]):str(fechas[1]),elegidas]);st.caption('Precipitación diaria (mm/día). Datos originales del archivo integrado; sin imputar faltantes.')
    st.image(str(BASE/'datos/mapa.png'),caption='Cartografía existente del cierre Alcaraván (mapa estático).')
else:
    st.subheader('V37-C y V38-E — reproducción de caudales simulados')
    st.info('Series históricas precomputadas con meteorología histórica. No son pronósticos en tiempo real ni nuevas ejecuciones de HEC-HMS.')
    fechas=st.date_input('Periodo',(pd.Timestamp('2020-01-01').date(),q.index.max().date()),min_value=q.index.min().date(),max_value=q.index.max().date())
    if len(fechas)==2:
        sub=q.loc[str(fechas[0]):str(fechas[1])];st.line_chart(sub,y_label='Caudal (m³/s)');st.dataframe(sub);st.download_button('Exportar caudales',sub.to_csv().encode('utf-8'),'caudales.csv','text/csv')
    st.caption('Q_ref: caudal de referencia (procedencia por auditar); V37-C: Python; V38-E: HEC-HMS oficial histórico.')
