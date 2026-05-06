import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime
import requests
from bs4 import BeautifulSoup

# ==========================================
# CONFIGURACIÓN DE LA PÁGINA
# ==========================================
st.set_page_config(
    page_title="Radar de Marca Personal",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# SISTEMA DE AUTENTICACIÓN
# ==========================================
def check_password():
    """Devuelve True si el usuario ingresó la contraseña correcta."""
    if "autenticado" not in st.session_state:
        st.session_state["autenticado"] = False

    if not st.session_state["autenticado"]:
        st.markdown("<h2 style='text-align: center;'>🔒 Acceso Privado</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center;'>Por favor, ingresa tu clave para ver el informe.</p>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            password = st.text_input("Contraseña", type="password")
            btn_login = st.button("Ingresar", use_container_width=True)
            
            if btn_login:
                if password == "lonko26":
                    st.session_state["autenticado"] = True
                    st.rerun()
                else:
                    st.error("Contraseña incorrecta")
        return False
    return True

# ==========================================
# ANÁLISIS DE SENTIMIENTO BÁSICO
# ==========================================
def analizar_sentimiento(texto):
    """Analiza el texto y determina si es positivo, negativo o neutral basado en palabras clave."""
    # Convertimos todo el texto a minúsculas para que sea más fácil buscar
    texto_min = texto.lower()
    
    # Nuestras bolsas de palabras (¡Puedes agregar más después!)
    palabras_positivas = ['destaca', 'elegida', 'lidera', 'vuelve', 'éxito', 'logro', 'apoyo', 'acuerdo', 'nueva']
    palabras_negativas = ['crisis', 'problema', 'polémica', 'renuncia', 'caída', 'rechazo', 'crítica', 'tensión', 'fracaso', 'ex']
    
    puntos = 0
    
    # Python revisa palabra por palabra
    for palabra in palabras_positivas:
        if palabra in texto_min:
            puntos += 1  # Suma 1 si encuentra algo bueno
            
    for palabra in palabras_negativas:
        if palabra in texto_min:
            puntos -= 1  # Resta 1 si encuentra algo malo
            
    # Evaluamos el resultado final
    if puntos > 0:
        return "Positivo"
    elif puntos < 0:
        return "Negativo"
    else:
        return "Neutral"

# ==========================================
# EXTRACCIÓN DE DATOS REALES (WEB SCRAPING)
# ==========================================
@st.cache_data(ttl=3600) # Guarda en memoria por 1 hora para que sea rápido
def obtener_noticias_reales():
    """Busca en Google News y devuelve los datos en una tabla (DataFrame)"""
    url = 'https://news.google.com/rss/search?q="Paloma+Norambuena"+Colo-Colo&hl=es-419&gl=CL&ceid=CL:es-419'
    
    try:
        respuesta = requests.get(url, timeout=10)
        
        if respuesta.status_code == 200:
            sopa = BeautifulSoup(respuesta.content, 'xml')
            noticias = sopa.find_all('item')
            datos_lista = []
            
            for noticia in noticias:
                titulo = noticia.title.text
                enlace = noticia.link.text
                fecha_texto = noticia.pubDate.text
                
                # Intentamos convertir la fecha de texto a una fecha real
                try:
                    fecha_obj = datetime.strptime(fecha_texto, "%a, %d %b %Y %H:%M:%S GMT")
                    fecha_formateada = fecha_obj.date()
                except ValueError:
                    fecha_formateada = datetime.today().date()
                
                # ========================================================
                # AQUÍ ESTÁ EL NUEVO FILTRO PARA EL AÑO 2026
                # ========================================================
                if fecha_formateada.year >= 2026:
                    
                    # Llamamos a nuestro analizador de sentimiento
                    sentimiento_calculado = analizar_sentimiento(titulo)
                    
                    # Guardamos cada noticia en nuestro formato (con indentación hacia la derecha)
                    datos_lista.append({
                        "Fecha": fecha_formateada,
                        "Fuente": "Google News", 
                        "Sentimiento": sentimiento_calculado,
                        "Extracto": titulo, 
                        "Interacciones": np.random.randint(50, 200),
                        "URL": enlace
                    })
                
            # Convertimos la lista en una tabla (Alineado con el 'for')
            df = pd.DataFrame(datos_lista)
            if df.empty:
                return pd.DataFrame(columns=["Fecha", "Fuente", "Sentimiento", "Extracto", "Interacciones", "URL"])
            return df
            
        else:
            st.error(f"Error de conexión: {respuesta.status_code}")
            return pd.DataFrame()
            
    except Exception as e:
        st.error(f"Error al buscar noticias: {e}")
        return pd.DataFrame()

# ==========================================
# MÓDULO REDES SOCIALES (SIMULADO PARA VENTAS)
# ==========================================
def obtener_redes_sociales_simuladas():
    """Genera datos simulados de X y LinkedIn para mostrar a clientes"""
    datos = [
        {"Red": "LinkedIn", "Usuario": "Juan Pérez", "Mensaje": "Excelente la incorporación de Paloma Norambuena al directorio. Una mirada legal muy necesaria. 👏", "Sentimiento": "Positivo", "Interacciones": 340},
        {"Red": "X (Twitter)", "Usuario": "@hincha_albo", "Mensaje": "Ojalá esta nueva directiva sí traiga refuerzos. Veremos qué hace Norambuena.", "Sentimiento": "Neutral", "Interacciones": 56},
        {"Red": "X (Twitter)", "Usuario": "@futbol_chile", "Mensaje": "La tensión en Blanco y Negro sigue igual tras los últimos nombramientos...", "Sentimiento": "Negativo", "Interacciones": 120},
        {"Red": "LinkedIn", "Usuario": "María González", "Mensaje": "Es vital el liderazgo femenino en el fútbol. Gran paso para Colo-Colo.", "Sentimiento": "Positivo", "Interacciones": 512}
    ]
    return pd.DataFrame(datos)

# ==========================================
# APLICACIÓN PRINCIPAL (DASHBOARD)
# ==========================================
def main():
    if check_password():
        st.title("📡 Dashboard de Huella Digital")
        st.markdown("Análisis de marca personal y presencia en medios - **Paloma Norambuena**")
        st.divider()

        # CREAMOS LAS PESTAÑAS (TABS) PARA SEPARAR PRENSA Y REDES
        tab_prensa, tab_redes = st.tabs(["📰 Prensa Web (En Vivo)", "📱 Redes Sociales (Demo)"])

        # ------------------------------------------
        # PESTAÑA 1: PRENSA (Lo que ya tenías)
        # ------------------------------------------
        with tab_prensa:
            # Mostramos un mensaje de carga mientras busca las noticias
            with st.spinner("Buscando las últimas noticias en la web..."):
                df = obtener_noticias_reales()

            if df.empty:
                st.warning("No se encontraron noticias recientes o hubo un problema de conexión.")
                # st.stop() detiene la ejecución del resto del código si no hay datos
                st.stop()

            # 1. MÉTRICAS PRINCIPALES
            st.subheader("Resumen Ejecutivo")
            kpi1, kpi2, kpi3 = st.columns(3)
            
            with kpi1:
                st.metric(label="Total de Menciones Encontradas", value=len(df))
            with kpi2:
                menciones_positivas = len(df[df["Sentimiento"] == "Positivo"])
                st.metric(label="Sentimiento Positivo", value=f"{menciones_positivas}", delta="En desarrollo", delta_color="off")
            with kpi3:
                total_interacciones = df["Interacciones"].sum()
                st.metric(label="Interacciones Estimadas", value=f"{total_interacciones:,}")

            st.divider()

            # 2. GRÁFICOS
            col_graf_1, col_graf_2 = st.columns(2)
            
            with col_graf_1:
                st.markdown("#### Evolución de Menciones")
                df_fechas = df.groupby('Fecha').size().reset_index(name='Menciones')
                fig_line = px.line(df_fechas, x='Fecha', y='Menciones', markers=True, color_discrete_sequence=['#1f77b4'])
                st.plotly_chart(fig_line, use_container_width=True)

            with col_graf_2:
                st.markdown("#### Análisis de Sentimiento")
                df_sentimiento = df.groupby('Sentimiento').size().reset_index(name='Cantidad')
                colores = {'Positivo':'#2ca02c', 'Neutral':'#7f7f7f', 'Negativo':'#d62728'}
                fig_pie = px.pie(df_sentimiento, values='Cantidad', names='Sentimiento', hole=0.4,
                                 color='Sentimiento', color_discrete_map=colores)
                st.plotly_chart(fig_pie, use_container_width=True)

            # 3. FEED DE NOTICIAS
            st.divider()
            st.subheader("📰 Últimas Menciones Relevantes")
            st.markdown("Noticias extraídas de la web hoy. Haz clic para leer más.")
            
            ultimos_registros = df.sort_values(by="Fecha", ascending=False)
            
            for index, row in ultimos_registros.iterrows():
                with st.expander(f"[{row['Fecha']}] {row['Extracto']}"):
                    st.write(f"**Fuente:** {row['Fuente']}")
                    st.markdown(f"[➡️ Leer nota completa]({row['URL']})")

        # ------------------------------------------
        # PESTAÑA 2: REDES SOCIALES
        # ------------------------------------------
        with tab_redes:
            st.subheader("📱 Termómetro de Redes Sociales (Muestra de Valor)")
            st.info("💡 Este es un módulo demostrativo para mostrar a los clientes cómo se ven los datos extraídos de redes sociales mediante APIs comerciales.")
            
            df_redes = obtener_redes_sociales_simuladas()
            
            # Mostramos un gráfico de barras simple para las redes
            fig_bar = px.bar(df_redes, x='Red', y='Interacciones', color='Sentimiento', 
                             title="Impacto por Red Social",
                             color_discrete_map={'Positivo':'#2ca02c', 'Neutral':'#7f7f7f', 'Negativo':'#d62728'})
            st.plotly_chart(fig_bar, use_container_width=True)
            
            # Mostramos el feed simulado
            st.markdown("#### Últimos Comentarios Destacados")
            for index, row in df_redes.iterrows():
                # Le damos un color diferente según la red social
                color = "🔵" if row['Red'] == 'LinkedIn' else "🐦"
                st.markdown(f"**{color} {row['Usuario']}** ({row['Sentimiento']})")
                st.markdown(f"> *{row['Mensaje']}*")
                st.caption(f"❤️ {row['Interacciones']} interacciones")
                st.markdown("---")

if __name__ == "__main__":
    main()