import os
from flask import Flask
from supabase import create_client, Client
from dotenv import load_dotenv
import pandas as pd
import matplotlib.pyplot as plt

load_dotenv()

app = Flask(__name__)

supabase: Client = create_client(
    os.environ.get("SUPABASE_URL"),
    os.environ.get("SUPABASE_KEY")
)

class Tabela:
        def __init__(self, nome):
            self.nome = nome

        def listarConteudo(self):
            response = (
                supabase.table(self.nome)
                .select("*")
                .execute()
            )
            return response

        def criarDataframe(self):
            return pd.DataFrame(self.listarConteudo().data)


@app.route('/')
def index():
    tempo_estudo = Tabela("tempoEstudo")
    df = tempo_estudo.criarDataframe()
    
    df["horasSemanais"] = pd.to_numeric(df["horasSemanais"])
    
    media = df["horasSemanais"].mean()
    mediana = df["horasSemanais"].median()
   
    moda = df["horasSemanais"].mode().iloc[0]

    desvio_padrao = df["horasSemanais"].std()
    variancia = df["horasSemanais"].var()
    minimo = df["horasSemanais"].min()
    maximo = df["horasSemanais"].max()
    amplitude = maximo - minimo

    
    plt.figure(figsize=(12, 6))
    plt.bar(df["nome"], df["horasSemanais"], color="skyblue")
    plt.title("Horas de Estudo por Aluno")
    plt.xlabel("Alunos")
    plt.ylabel("Horas Semanais")
    plt.xticks(rotation=45)  
    plt.tight_layout()       
    
    if not os.path.exists('static'):
        os.makedirs('static')

    plt.savefig("static/horas_estudo_alunos.png")
    plt.close()

    
    return (
        "<h2>Tabela de Dados:</h2>"
        + df.to_html(index=False, border=1)
        + "<h2>Estatísticas das Horas Semanais de Estudo:</h2>"
        + f"<p><b>Média:</b> {media:.2f} horas</p>"
        + f"<p><b>Mediana:</b> {mediana:.2f} horas</p>"
        + f"<p><b>Moda:</b> {moda} horas</p>"
        + f"<p><b>Desvio Padrão:</b> {desvio_padrao:.2f}</p>"
        + f"<p><b>Variância:</b> {variancia:.2f}</p>"
        + f"<p><b>Valor Mínimo:</b> {minimo} horas</p>"
        + f"<p><b>Valor Máximo:</b> {maximo} horas</p>"
        + f"<p><b>Amplitude:</b> {amplitude} horas</p>"
        + "<br><hr><br>"
        + "<img src='/static/horas_estudo_alunos.png' alt='Gráfico de Horas de Estudo'>"
)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)