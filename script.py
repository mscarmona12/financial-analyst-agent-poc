import pandas as pd
import json

df = pd.read_csv("dados.csv")

columns_to_exclude = ["cnpj"]

result = {}

for cnpj, grupo in df.groupby("cnpj"):
    cleaned_data = grupo.drop(columns=columns_to_exclude)
    pedidos = cleaned_data.to_dict(orient="records")

    result[cnpj] = {
        "cnpj": cnpj,
        "pedidos": pedidos
    }

with open("resultado.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=4)