import streamlit as st
import pandas as pd

# Caricamento dati
@st.cache_data
def load_data():
    return pd.read_excel("dati_stima.xlsx")

df = load_data()

tariffe = {
    "TPIL": 22.1,
    "SoGePro": 28.5,
    "PPC": 27,
    "TPBaku": 25.7,
    "PES": 28,
    "Energeco": 31,
    "Sengim": 36,
}

st.set_page_config(page_title="Stima Documenti", layout="centered")

st.title("🛠️ Stima Ore Documenti - PFD / P&ID")

tipo_stima = st.selectbox("Tipo di stima", ["QUICK", "DETAILED"])
documento = st.selectbox("Tipo documento", sorted(df["DOCUMENTO"].unique()))
tool = st.selectbox("Tool utilizzato", sorted(df["TOOL"].unique()))
emissione = st.selectbox("Numero di emissione (o AS BUILT)", sorted(df["EMISSIONI"].astype(str).unique()))
complessita = st.selectbox("Complessità / Tipologia", sorted(df["COMPLESSITA'"].unique()))
numero_documenti = st.number_input("Numero di documenti", min_value=1, value=10)
durata_progetto = st.number_input("Durata del progetto (in mesi)", min_value=1, value=6)
centro_operativo = st.selectbox("Centro operativo", list(tariffe.keys()))

st.divider()

if st.button("🧮 Calcola stima"):
    match = df[
        (df["STIMA"] == tipo_stima)
        & (df["DOCUMENTO"] == documento)
        & (df["TOOL"] == tool)
        & (df["EMISSIONI"].astype(str) == emissione)
        & (df["COMPLESSITA'"] == complessita)
    ]

    if match.empty:
        st.error("❌ Combinazione non trovata nei dati.")
    else:
        ore_per_doc = match["ORE"].values[0]
        ore_totali = ore_per_doc * numero_documenti
        tariffa = tariffe[centro_operativo]
        costo = ore_totali * tariffa

        st.success(f"🔧 Ore Totali ({tipo_stima}): {ore_totali} h")
        st.info(f"💶 Costo Totale: € {costo:,.2f}")

        if tipo_stima == "DETAILED":
            persone = (numero_documenti // 150) + 1
            ore_supporto = persone * 160 * durata_progetto
            ore_finali = ore_totali + ore_supporto
            costo_finale = ore_finali * tariffa

            st.subheader("📌 Dettagli Supporto")
            st.write(f"- Persone impiegate: {persone}")
            st.write(f"- Ore supporto: {ore_supporto} h")
            st.success(f"🧮 Totale complessivo con supporto: {ore_finali} h")
            st.info(f"💰 Costo complessivo con supporto: € {costo_finale:,.2f}")
