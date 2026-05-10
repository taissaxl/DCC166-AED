import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configuração visual
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# --- PASSO 1: Carga de Dados Históricos (Apenas Ocorrências) ---
print("Iniciando carregamento dos dados (2023-2026)...")

arquivos = ['datatran2023.csv', 'datatran2024.csv', 'datatran2025.csv', 'datatran2026.csv']
lista_df = []

for arquivo in arquivos:
    try:
        temp_df = pd.read_csv(arquivo, sep=';', encoding='latin-1')
        # Adiciona o ano para análise temporal
        temp_df['ano_referencia'] = arquivo.replace('datatran', '').replace('.csv', '')
        lista_df.append(temp_df)
        print(f"Arquivo {arquivo} carregado.")
    except FileNotFoundError:
        print(f"Aviso: {arquivo} não encontrado na pasta.")

df = pd.concat(lista_df, ignore_index=True)

# --- PASSO 2: Engenharia de Dados (Criação de métricas) ---
# Extraindo a hora para análise de período
df['hora_h'] = pd.to_datetime(df['horario'], format='%H:%M:%S', errors='coerce').dt.hour

def definir_periodo(h):
    if 6 <= h < 12: return 'Manhã'
    elif 12 <= h < 18: return 'Tarde'
    elif 18 <= h < 24: return 'Noite'
    else: return 'Madrugada'

df['periodo_dia'] = df['hora_h'].apply(definir_periodo)

# --- PASSO 3: Geração dos 4 Gráficos Acadêmicos ---

# 1. Evolução de Acidentes e Óbitos (Tendência Temporal)
print("\nGerando Gráfico 1: Tendência Histórica...")
tendencia = df.groupby('ano_referencia').agg({'id': 'count', 'mortos': 'sum'}).rename(columns={'id': 'total'})
plt.figure(figsize=(10, 5))
sns.lineplot(data=tendencia, x='ano_referencia', y='total', marker='o', label='Total de Acidentes')
sns.lineplot(data=tendencia, x='ano_referencia', y='mortos', marker='s', label='Total de Óbitos', color='red')
plt.title('Evolução de Acidentes e Óbitos nas Rodovias Federais (2023-2026)')
plt.show()

# 2. Matriz de Correlação (Análise Multivariada de Severidade)
print("Gerando Gráfico 2: Matriz de Correlação...")
plt.figure(figsize=(8, 6))
# Correlacionando variáveis numéricas disponíveis
corr = df[['pessoas', 'veiculos', 'mortos', 'feridos_graves', 'feridos_leves', 'ilesos']].corr()
sns.heatmap(corr, annot=True, cmap='RdBu_r', center=0, fmt=".2f")
plt.title('Correlação entre Variáveis de Severidade (Consolidado 2023-2026)')
plt.show()

# 3. Taxa de Letalidade por Condição Climática (Métrica de BI)
print("Gerando Gráfico 3: Letalidade por Clima...")
letal_clima = df.groupby('condicao_metereologica').agg({'id': 'count', 'mortos': 'sum'})
letal_clima['taxa'] = (letal_clima['mortos'] / letal_clima['id']) * 100
plt.figure(figsize=(10, 6))
letal_clima['taxa'].sort_values(ascending=False).head(10).plot(kind='barh', color='teal')
plt.title('Top 10 Condições Climáticas com Maior Letalidade (%)')
plt.xlabel('Óbitos por 100 acidentes')
plt.show()

# 4. Boxplot de Veículos por Período do Dia (Análise de Dispersão e Outliers)
print("Gerando Gráfico 4: Dispersão por Período...")
plt.figure(figsize=(10, 6))
sns.boxplot(data=df, x='periodo_dia', y='veiculos', palette='Set2', order=['Manhã', 'Tarde', 'Noite', 'Madrugada'])
plt.title('Dispersão do Número de Veículos por Período do Dia')
plt.show()

# --- PASSO 4: Exportação ---
print("\nExportando base consolidada para o BI...")
df.to_csv('base_historica_BI_completa.csv', index=False, sep=';', encoding='utf-8-sig')
print("Sucesso! Use 'base_historica_BI_completa.csv' no seu Dashboard.")