import streamlit as st
import pandas as pd
import plotly.express as px

# ============================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================
st.set_page_config(
    page_title="Dashboard de RRHH",
    page_icon="📊",
    layout="wide"
)

# ============================================
# CARGA DE DATOS
# ============================================
@st.cache_data
def load_data():
    return pd.read_csv("employees.csv")

df = load_data()

# ============================================
# TÍTULO PRINCIPAL
# ============================================
st.title("📊 Dashboard de Fuerza Laboral")
st.markdown("Tablero interactivo para entender la composición de la fuerza laboral, distribución salarial y antigüedad de los empleados.")
st.markdown("---")

# ============================================
# SIDEBAR - FILTROS
# ============================================
st.sidebar.header("🔍 Filtros")

# Filtro por Departamento
departamentos = st.sidebar.multiselect(
    "Departamento:",
    options=df["Department"].unique(),
    default=df["Department"].unique()
)

# Filtro por Género
generos = st.sidebar.multiselect(
    "Género:",
    options=df["Gender"].unique(),
    default=df["Gender"].unique()
)

# Filtro por Rango Salarial
salario_min, salario_max = st.sidebar.slider(
    "Rango Salarial ($):",
    min_value=int(df["Salary"].min()),
    max_value=int(df["Salary"].max()),
    value=(int(df["Salary"].min()), int(df["Salary"].max()))
)

# Aplicar filtros
df_filtered = df[
    (df["Department"].isin(departamentos)) &
    (df["Gender"].isin(generos)) &
    (df["Salary"].between(salario_min, salario_max))
]

# ============================================
# 📈 KPIs - 3 TARJETAS PRINCIPALES
# ============================================
st.subheader("📈 Métricas Clave de RRHH")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="👥 Total de Empleados",
        value=len(df_filtered),
        help="Número total de empleados que coinciden con los filtros"
    )

with col2:
    st.metric(
        label="💰 Salario Promedio",
        value=f"${df_filtered['Salary'].mean():,.0f}",
        help="Salario promedio anual del grupo filtrado"
    )

with col3:
    st.metric(
        label="⭐ Performance Promedio",
        value=f"{df_filtered['PerformanceScore'].mean():.1f}",
        help="Puntaje promedio de desempeño (escala 0-100)"
    )

st.markdown("---")

# ============================================
# SECCIÓN 1: COMPOSICIÓN DE LA FUERZA LABORAL
# ============================================
st.subheader("👥 Composición de la Fuerza Laboral")

col1, col2 = st.columns(2)

with col1:
    # Distribución por Departamento
    fig_dept = px.pie(
        df_filtered,
        names="Department",
        title="Distribución por Departamento",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    st.plotly_chart(fig_dept, use_container_width=True)

with col2:
    # Distribución por Género
    df_gender = df_filtered.groupby("Gender").size().reset_index(name="Count")
    fig_gender = px.bar(
        df_gender,
        x="Gender",
        y="Count",
        title="Distribución por Género",
        color="Gender"
    )
    st.plotly_chart(fig_gender, use_container_width=True)

# Edad por Departamento
fig_age = px.box(
    df_filtered,
    x="Department",
    y="Age",
    title="Distribución de Edad por Departamento",
    color="Department"
)
st.plotly_chart(fig_age, use_container_width=True)

st.markdown("---")

# ============================================
# SECCIÓN 2: DISTRIBUCIÓN SALARIAL
# ============================================
st.subheader("💰 Distribución Salarial")

col1, col2 = st.columns(2)

with col1:
    # Histograma de Salarios
    fig_salary_hist = px.histogram(
        df_filtered,
        x="Salary",
        nbins=10,
        title="Distribución de Salarios",
        color_discrete_sequence=["#636EFA"]
    )
    st.plotly_chart(fig_salary_hist, use_container_width=True)

with col2:
    # Salario por Departamento
    fig_salary_dept = px.box(
        df_filtered,
        x="Department",
        y="Salary",
        title="Salarios por Departamento",
        color="Department"
    )
    st.plotly_chart(fig_salary_dept, use_container_width=True)

# Salario vs Antigüedad
fig_salary_tenure = px.scatter(
    df_filtered,
    x="YearsAtCompany",
    y="Salary",
    color="Department",
    size="PerformanceScore",
    title="Salario vs Antigüedad (tamaño = Performance)",
    hover_data=["Name", "Position"]
)
st.plotly_chart(fig_salary_tenure, use_container_width=True)

st.markdown("---")

# ============================================
# SECCIÓN 3: ANTIGÜEDAD DE EMPLEADOS
# ============================================
st.subheader("📅 Antigüedad de Empleados")

col1, col2 = st.columns(2)

with col1:
    # Distribución de Antigüedad
    fig_tenure_hist = px.histogram(
        df_filtered,
        x="YearsAtCompany",
        nbins=10,
        title="Distribución de Antigüedad",
        color_discrete_sequence=["#00CC96"]
    )
    st.plotly_chart(fig_tenure_hist, use_container_width=True)

with col2:
    # Antigüedad por Género y Departamento
    df_tenure = df_filtered.groupby(["Gender", "Department"])["YearsAtCompany"].mean().reset_index()
    fig_tenure_gender = px.bar(
        df_tenure,
        x="Department",
        y="YearsAtCompany",
        color="Gender",
        barmode="group",
        title="Antigüedad Promedio por Dept. y Género"
    )
    st.plotly_chart(fig_tenure_gender, use_container_width=True)

# Heatmap: Performance vs Antigüedad
fig_heatmap = px.density_heatmap(
    df_filtered,
    x="YearsAtCompany",
    y="PerformanceScore",
    title="Densidad: Antigüedad vs Performance",
    color_continuous_scale="Viridis"
)
st.plotly_chart(fig_heatmap, use_container_width=True)

st.markdown("---")

# ============================================
# SECCIÓN 4: TABLA DE DATOS
# ============================================
st.subheader("📋 Datos de Empleados")

with st.expander("Ver tabla completa de empleados"):
    st.dataframe(
        df_filtered.style.format({"Salary": "${:,.0f}"}),
        use_container_width=True
    )

# Descargar datos filtrados
csv = df_filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    label="📥 Descargar Datos Filtrados (CSV)",
    data=csv,
    file_name="empleados_filtrados.csv",
    mime="text/csv"
)

# ============================================
# FOOTER
# ============================================
st.markdown("---")
st.markdown("*Dashboard creado con Streamlit • Datos actualizados en tiempo real*")