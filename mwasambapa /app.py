import streamlit as st
import pandas as pd
import os
from datetime import datetime, timezone, timedelta

# 1. Mpangilio wa ukurasa kwa ajili ya simu za mkononi
st.set_page_config(page_title="Daftari la Mauzo", page_icon="🧮", layout="centered")

# Saa za Tanzania (EAT - UTC+3)
EAT = timezone(timedelta(hours=3))

# Orodha ya bidhaa na vipimo
ORODHA_BIDHAA = ["Sufuria", "Laptop", "Simu", "Radio"]
ORODHA_VIPIMO = ["pcs", "katoni", "kg", "lita", "dozi", "mfuko"]

# Mafaili ya kuhifadhi kumbukumbu
FILE_SASA = "mauzo_sasa_clean.csv"
FILE_HISTORIA = "historia_mauzo_clean.csv"

def pakia_data(jina_faili):
    if os.path.exists(jina_faili) and os.path.getsize(jina_faili) > 0:
        try:
            return pd.read_csv(jina_faili).to_dict('records')
        except Exception:
            return []
    return []

def hifadhi_data(data, jina_faili):
    try:
        if len(data) > 0:
            pd.DataFrame(data).to_csv(jina_faili, index=False)
        elif os.path.exists(jina_faili):
            os.remove(jina_faili)
    except Exception:
        pass

# 2. Kumbukumbu ya muda na kudumu
if 'miamala_clean' not in st.session_state:
    st.session_state.miamala_clean = pakia_data(FILE_SASA)
if 'historia_clean' not in st.session_state:
    st.session_state.historia_clean = pakia_data(FILE_HISTORIA)

# CSS kwa ajili ya simu
st.markdown("""
<style>
.table-container {overflow-x: auto; width: 100%;}
table {width: 100%; border-collapse: collapse; font-size: 14px;}
th, td {padding: 8px; text-align: left; border-bottom: 1px solid #ddd; white-space: nowrap;}
</style>
""", unsafe_allow_html=True)

def kitufe_buluu(kiasi):
    try:
        namba = float(kiasi)
    except Exception:
        namba = 0.0
    return f'<span style="background-color:#0066CC;color:white;padding:4px 10px;border-radius:6px;font-weight:bold;display:inline-block;">TZS {namba:,.0f}</span>'

def maandishi_mekundu(jina):
    return f'<span style="color:#D90429;font-weight:bold;">{jina}</span>'

st.title("🧮 Daftari la Mauzo ya Biashara")
st.caption("Rekodi mauzo, funga hesabu za siku, na pakua ripoti ya Excel.")

# 3. Sehemu ya kuingiza mauzo
with st.container(border=True):
    st.subheader("📝 Ingiza Mauzo Mapya")
    
    c1, c2 = st.columns([2, 1])
    with c1:
        bidhaa = st.selectbox("Chagua Bidhaa:", ORODHA_BIDHAA)
    with c2:
        kipimo = st.selectbox("Kipimo:", ORODHA_VIPIMO)
        
    col1, col2 = st.columns(2)
    with col1:
        kiasi = st.number_input("Kiasi:", min_value=1, value=1, step=1)
    with col2:
        bei = st.number_input("Bei ya Moja (TZS):", min_value=0, step=1000)

    if st.button("➕ Jumlisha Mauzo", use_container_width=True, type="primary"):
        if kiasi > 0 and bei > 0:
            mauzo = int(kiasi) * float(bei)
            muda = datetime.now(EAT).strftime("%Y-%m-%d %H:%M")
            
            st.session_state.miamala_clean.append({
                "Tarehe na Muda": muda,
                "Bidhaa": bidhaa,
                "Kipimo": kipimo,
                "Kiasi": int(kiasi),
                "Bei": float(bei),
                "Mauzo": mauzo
            })
            hifadhi_data(st.session_state.miamala_clean, FILE_SASA)
            st.markdown(f"✅ Imehifadhiwa ({muda}): {maandishi_mekundu(bidhaa)} ({kiasi} {kipimo}) kwa {kitufe_buluu(mauzo)}", unsafe_allow_html=True)
        else:
            st.warning("⚠️ Hakikisha Kiasi na Bei zote ni kubwa kuliko 0.")

st.divider()

# 4. Mauzo ya Sasa
st.subheader("🟢 Mauzo ya Sasa (Zamu/Siku Hii)")

if len(st.session_state.miamala_clean) == 0:
    st.info("Ubao ni mweupe (TZS 0). Ingiza mauzo mapya hapo juu.")
else:
    data_sasa = st.session_state.miamala_clean
    jumla_kiasi = sum(int(x.get("Kiasi", 0)) for x in data_sasa)
    jumla_pesa = sum(float(x.get("Mauzo", 0.0)) for x in data_sasa)

    # Muhtasari uliorekebishwa (Bila groupby yenye mabano ya utata)
    st.write("**📊 Muhtasari kwa Kila Bidhaa:**")
    muhtasari_dict = {}
    for item in data_sasa:
        b_jina = item.get("Bidhaa", "")
        k_jina = item.get("Kipimo", "")
        ufunguo = f"{b_jina}_{k_jina}"
        if ufunguo not in muhtasari_dict:
            muhtasari_dict[ufunguo] = {
                "Bidhaa": b_jina,
                "Kipimo": k_jina,
                "Kiasi": 0,
                "Mauzo": 0.0
            }
        muhtasari_dict[ufunguo]["Kiasi"] += int(item.get("Kiasi", 0))
        muhtasari_dict[ufunguo]["Mauzo"] += float(item.get("Mauzo", 0.0))

    muht_df = pd.DataFrame(list(muhtasari_dict.values()))
    muht_df["Bidhaa"] = muht_df["Bidhaa"].apply(maandishi_mekundu)
    muht_df["Mauzo"] = muht_df["Mauzo"].apply(kitufe_buluu)
    st.markdown(f'<div class="table-container">{muht_df.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)

    # Sanduku la Jumla Kuu
    st.markdown(f"""
        <div style="font-size:16px;font-weight:bold;color:#111111;margin:15px 0;padding:12px;background-color:#F4F6F8;border-radius:8px;border-left:5px solid #004C99;">
            JUMLA YA BIDHAA: {jumla_kiasi} &nbsp;|&nbsp; 
            JUMLA KUU: <span style="background-color:#004C99;color:white;padding:5px 12px;border-radius:6px;">TZS {jumla_pesa:,.0f}</span>
        </div>
    """, unsafe_allow_html=True)

    # Orodha ya miamala
    with st.expander("📅 Tazama au Futa Miamala ya Sasa"):
        df_disp = pd.DataFrame(data_sasa)
        df_disp["Bidhaa"] = df_disp["Bidhaa"].apply(maandishi_mekundu)
        df_disp["Bei"] = df_disp["Bei"].apply(kitufe_buluu)
        df_disp["Mauzo"] = df_disp["Mauzo"].apply(kitufe_buluu)
        st.markdown(f'<div class="table-container">{df_disp.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        
        if st.button("↩️ Futa Muamala wa Mwisho", use_container_width=True):
            st.session_state.miamala_clean.pop()
            hifadhi_data(st.session_state.miamala_clean, FILE_SASA)
            st.rerun()

    # Kufunga mahesabu
    if st.button("🔒 Funga Mahesabu ya Siku", use_container_width=True):
        rekodi_mpya = {"Tarehe ya Kufunga": datetime.now(EAT).strftime("%Y-%m-%d %H:%M")}
        for b in ORODHA_BIDHAA:
            rekodi_mpya[b] = sum(int(x.get("Kiasi", 0)) for x in data_sasa if x.get("Bidhaa") == b)
        rekodi_mpya["Jumla Bidhaa"] = jumla_kiasi
        rekodi_mpya["Jumla ya Mauzo (TZS)"] = jumla_pesa
        
        st.session_state.historia_clean.append(rekodi_mpya)
        hifadhi_data(st.session_state.historia_clean, FILE_HISTORIA)
        st.session_state.miamala_clean = []
        hifadhi_data([], FILE_SASA)
        st.rerun()

# 5. Historia ya Siku Zilizofungwa
if len(st.session_state.historia_clean) > 0:
    st.divider()
    st.subheader("📚 Kumbukumbu za Siku Zilizofungwa")
    
    df_hist = pd.DataFrame(st.session_state.historia_clean).fillna(0)
    if "Jumla ya Mauzo (TZS)" in df_hist.columns:
        df_hist["Jumla ya Mauzo (TZS)"] = pd.to_numeric(df_hist["Jumla ya Mauzo (TZS)"], errors='coerce').fillna(0.0)
        jumla_hist = float(df_hist["Jumla ya Mauzo (TZS)"].sum())
        
        df_h_disp = df_hist.copy()
        df_h_disp["Jumla ya Mauzo (TZS)"] = df_h_disp["Jumla ya Mauzo (TZS)"].apply(kitufe_buluu)
        df_h_disp = df_h_disp.rename(columns={b: maandishi_mekundu(b) for b in ORODHA_BIDHAA if b in df_h_disp.columns})
        
        st.markdown(f'<div class="table-container">{df_h_disp.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        st.markdown(f"<br>**JUMLA YA PESA ZOTE ZILIZOFUNGWA:** {kitufe_buluu(jumla_hist)}", unsafe_allow_html=True)
        
        csv_data = df_hist.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Pakua Ripoti Kuu (Excel / CSV)",
            data=csv_data,
            file_name=f"daftari_mauzo_{datetime.now(EAT).strftime('%Y-%m-%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
