import streamlit as st
import pandas as pd
import os
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="Daftari la Biashara", page_icon="🧮", layout="centered")
EAT = timezone(timedelta(hours=3))

F_STOO = "stoo_v3.csv"
F_MAUZO = "mauzo_v3.csv"

COLS_STOO = ["Bidhaa", "Kipimo", "Stoo", "Bei"]
COLS_MAUZO = ["Muda", "Bidhaa", "Idadi", "Jumla (TZS)"]

def pakia(faili, msingi, cols_muhimu):
    if os.path.exists(faili) and os.path.getsize(faili) > 0:
        try:
            df = pd.read_csv(faili)
            # Hakikisha faili lina columns zote zinazohitajika na haliko tupu
            if not df.empty and all(col in df.columns for col in cols_muhimu):
                return df[cols_muhimu].to_dict("records")
        except Exception:
            pass
    return [dict(x) for x in msingi]

def hifadhi(data, faili):
    if len(data) > 0:
        pd.DataFrame(data).to_csv(faili, index=False)
    elif os.path.exists(faili):
        os.remove(faili)

STOO_AWALI = [
    {"Bidhaa": "Sufuria", "Kipimo": "pcs", "Stoo": 20, "Bei": 5000.0},
    {"Bidhaa": "Simu", "Kipimo": "pcs", "Stoo": 10, "Bei": 250000.0},
    {"Bidhaa": "Radio", "Kipimo": "pcs", "Stoo": 8, "Bei": 45000.0}
]

if "stoo" not in st.session_state:
    st.session_state.stoo = pakia(F_STOO, STOO_AWALI, COLS_STOO)
if "mauzo" not in st.session_state:
    st.session_state.mauzo = pakia(F_MAUZO, [], COLS_MAUZO)

st.title("🧮 Daftari Kamili la Biashara")
st.caption("✨ Paul MWASAMBAPA designer")

# 1. Kuongeza Bidhaa Mpya
with st.expander("➕ Sajili Bidhaa Mpya au Ongeza Stoo"):
    jina_b = st.text_input("Jina la Bidhaa:")
    c1, c2, c3 = st.columns(3)
    kipimo_b = c1.selectbox("Kipimo:", ["pcs", "katoni", "kg", "lita", "dozi", "mfuko"])
    idadi_b = c2.number_input("Idadi Stoo:", min_value=1, value=10, step=1)
    bei_b = c3.number_input("Bei (TZS):", min_value=100, value=1000, step=500)
    if st.button("💾 Hifadhi Bidhaa", use_container_width=True):
        if jina_b.strip():
            st.session_state.stoo.append({
                "Bidhaa": jina_b.strip(),
                "Kipimo": kipimo_b,
                "Stoo": int(idadi_b),
                "Bei": float(bei_b)
            })
            hifadhi(st.session_state.stoo, F_STOO)
            st.success(f"{jina_b} imehifadhiwa!")
            st.rerun()

# 2. Kurekodi Mauzo
with st.container(border=True):
    st.subheader("📝 Rekodi Mauzo")
    if not st.session_state.stoo:
        st.warning("Hakuna bidhaa kwenye stoo. Tafadhali sajili bidhaa kwanza.")
    else:
        majina = [x["Bidhaa"] for x in st.session_state.stoo]
        chagua = st.selectbox("Chagua Bidhaa:", majina)
        info = next((x for x in st.session_state.stoo if x["Bidhaa"] == chagua), st.session_state.stoo[0])
        
        kipimo_sasa = info.get("Kipimo", "pcs")
        stoo_sasa = int(info.get("Stoo", 0))
        bei_sasa = float(info.get("Bei", 0.0))

        col1, col2 = st.columns(2)
        idadi_uza = col1.number_input(f"Idadi ({kipimo_sasa}):", min_value=1, value=1, step=1, key=f"q_{chagua}")
        bei_uza = col2.number_input("Bei ya Kuuzia (TZS):", min_value=0.0, value=bei_sasa, step=100.0, key=f"p_{chagua}")
        
        st.info(f"📦 Stoo iliyobaki: **{stoo_sasa} {kipimo_sasa}**")

        if st.button("➕ Jumlisha Mauzo", type="primary", use_container_width=True):
            if idadi_uza > stoo_sasa:
                st.error("⚠️ Stoo haitoshi!")
            else:
                st.session_state.mauzo.append({
                    "Muda": datetime.now(EAT).strftime("%H:%M"),
                    "Bidhaa": chagua,
                    "Idadi": int(idadi_uza),
                    "Jumla (TZS)": int(idadi_uza) * float(bei_uza)
                })
                info["Stoo"] = stoo_sasa - int(idadi_uza)
                hifadhi(st.session_state.mauzo, F_MAUZO)
                hifadhi(st.session_state.stoo, F_STOO)
                st.rerun()

# 3. Kuonyesha Mauzo ya Sasa
st.subheader("🟢 Mauzo ya Sasa")
if not st.session_state.mauzo:
    st.info("Bado hakuna mauzo yaliyorekodiwa.")
else:
    df = pd.DataFrame(st.session_state.mauzo)
    st.dataframe(df, use_container_width=True, hide_index=True)
    if "Jumla (TZS)" in df.columns:
        jumla_kuu = df["Jumla (TZS)"].sum()
        st.success(f"💰 **JUMLA KUU: TZS {jumla_kuu:,.0f}**")
