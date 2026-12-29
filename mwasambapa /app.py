import streamlit as st
import pandas as pd
import os
from datetime import datetime, timezone, timedelta

# 1. Mpangilio wa ukurasa kwa ajili ya simu za mkononi
st.set_page_config(page_title="Daftari la Mauzo", page_icon="🧮", layout="centered")

# Saa za Tanzania (EAT - UTC+3)
EAT = timezone(timedelta(hours=3))

# Orodha ya bidhaa na vipimo (Ongeza au badilisha hapa kirahisi)
ORODHA_BIDHAA = ["Sufuria", "Laptop", "Simu", "Radio"]
ORODHA_VIPIMO = ["pcs", "katoni", "kg", "lita", "dozi", "mfuko"]

# Majina ya mafaili ya kuhifadhi kumbukumbu kudumu
FILE_SASA = "mauzo_sasa.csv"
FILE_HISTORIA = "historia_mauzo.csv"

# Safu zinazotakiwa kwenye mafaili (kuzuia KeyError ya mafaili ya zamani)
SAFU_SASA = ["Tarehe na Muda", "Bidhaa", "Kipimo", "Kiasi", "Bei", "Mauzo"]

def pakia_data(jina_faili, safu_zinazotakiwa=None):
    if os.path.exists(jina_faili) and os.path.getsize(jina_faili) > 0:
        try:
            df_temp = pd.read_csv(jina_faili)
            if safu_zinazotakiwa:
                if not all(col in df_temp.columns for col in safu_zinazotakiwa):
                    return []
            return df_temp.to_dict('records')
        except Exception:
            return []
    return []

def hifadhi_data(data, jina_faili):
    if len(data) > 0:
        pd.DataFrame(data).to_csv(jina_faili, index=False)
    elif os.path.exists(jina_faili):
        os.remove(jina_faili)

# 2. Kumbukumbu inayodumu
if 'miamala_sasa' not in st.session_state:
    st.session_state.miamala_sasa = pakia_data(FILE_SASA, SAFU_SASA)
if 'kumbukumbu_zilizofungwa' not in st.session_state:
    st.session_state.kumbukumbu_zilizofungwa = pakia_data(FILE_HISTORIA)

# Mitindo ya CSS kwa ajili ya muonekano mzuri kwenye simu
st.markdown("""
    <style>
    .table-container {
        overflow-x: auto;
        width: 100%;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
    }
    th, td {
        padding: 8px;
        text-align: left;
        border-bottom: 1px solid #ddd;
        white-space: nowrap;
    }
    </style>
""", unsafe_allow_html=True)

def kitufe_buluu(kiasi):
    try:
        kiasi_namba = float(kiasi)
    except (ValueError, TypeError):
        kiasi_namba = 0.0
    return f'<span style="background-color: #0066CC; color: white; padding: 4px 10px; border-radius: 6px; font-weight: bold; display: inline-block;">TZS {kiasi_namba:,.0f}</span>'

def maandishi_mekundu(jina_bidhaa):
    return f'<span style="color: #D90429; font-weight: bold;">{jina_bidhaa}</span>'

st.title("🧮 Daftari la Mauzo ya Biashara")
st.caption("Rekodi mauzo, funga hesabu za siku, na pakua ripoti ya Excel kwenye simu yako.")

# 3. Sehemu ya kuingiza mauzo
with st.container(border=True):
    st.subheader("📝 Ingiza Mauzo Mapya")
    
    col_b1, col_b2 = st.columns([2, 1])
    with col_b1:
        bidhaa = st.selectbox("Chagua Bidhaa:", ORODHA_BIDHAA)
    with col_b2:
        kipimo = st.selectbox("Kipimo:", ORODHA_VIPIMO)
    
    col1, col2 = st.columns(2)
    with col1:
        kiasi = st.number_input("Kiasi:", min_value=1, value=1, step=1)
    with col2:
        bei = st.number_input("Bei ya Moja (TZS):", min_value=0, step=1000)

    if st.button("➕ Jumlisha Mauzo", use_container_width=True, type="primary"):
        if kiasi > 0 and bei > 0:
            mauzo_mapya = int(kiasi) * float(bei)
            tarehe_sasa = datetime.now(EAT).strftime("%Y-%m-%d %H:%M")
            
            st.session_state.miamala_sasa.append({
                "Tarehe na Muda": tarehe_sasa,
                "Bidhaa": bidhaa,
                "Kipimo": kipimo,
                "Kiasi": int(kiasi),
                "Bei": float(bei),
                "Mauzo": mauzo_mapya
            })
            hifadhi_data(st.session_state.miamala_sasa, FILE_SASA)
            st.markdown(
                f"✅ Imehifadhiwa ({tarehe_sasa}): {maandishi_mekundu(bidhaa)} ({kiasi} {kipimo}) kwa {kitufe_buluu(mauzo_mapya)}",
                unsafe_allow_html=True
            )
        else:
            st.warning("⚠️ Hakikisha Kiasi na Bei zote ni kubwa kuliko 0.")

st.divider()

# 4. SEHEMU YA 1: MAUZO YA SASA (KABLA YA KUFUNGA)
st.subheader("🟢 Mauzo ya Sasa (Zamu/Siku Hii)")

if len(st.session_state.miamala_sasa) == 0:
    st.info("Ubao ni mweupe (TZS 0). Ingiza mauzo mapya hapo juu.")
else:
    df = pd.DataFrame(st.session_state.miamala_sasa)
    df['Kiasi'] = pd.to_numeric(df['Kiasi'], errors='coerce').fillna(0).astype(int)
    df['Mauzo'] = pd.to_numeric(df['Mauzo'], errors='coerce').fillna(0.0)
    
    jumla_kiasi = int(df['Kiasi'].sum())
    jumla_pesa = float(df['Mauzo'].sum())

    # Muhtasari kwa kila bidhaa na kipimo (Mabano ya mraba yamerekebishwa hapa)
    st.write("**📊 Muhtasari kwa Kila Bidhaa:**")
    muht = df.groupby(["Bidhaa", "Kipimo"], as_index=False)[["Kiasi", "Mauzo"]].sum()
    muht["Bidhaa"] = muht["Bidhaa"].apply(maandishi_mekundu)
    muht["Mauzo"] = muht["Mauzo"].apply(kitufe_buluu)
    st.markdown(f'<div class="table-container">{muht.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)

    # Jumla Kuu ya Sasa
    st.markdown(f"""
        <div style="font-size: 16px; font-weight: bold; color: #111111; margin: 15px 0; padding: 12px; background-color: #F4F6F8; border-radius: 8px; border-left: 5px solid #004C99;">
            JUMLA YA BIDHAA: {jumla_kiasi} &nbsp;|&nbsp; 
            JUMLA KUU: <span style="background-color: #004C99; color: white; padding: 5px 12px; border-radius: 6px;">TZS {jumla_pesa:,.0f}</span>
        </div>
    """, unsafe_allow_html=True)

    # Orodha ya miamala yote ya sasa + Kitufe cha kufuta muamala uliokosewa
    with st.expander("📅 Tazama au Futa Miamala ya Sasa"):
        df_display = df.copy()
        df_display["Bidhaa"] = df_display["Bidhaa"].apply(maandishi_mekundu)
        df_display["Bei"] = df_display["Bei"].apply(kitufe_buluu)
        df_display["Mauzo"] = df_display["Mauzo"].apply(kitufe_buluu)
        st.markdown(f'<div class="table-container">{df_display.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        
        st.write("")
        if st.button("↩️ Futa Muamala wa Mwisho (Endapo Umekosea)", use_container_width=True):
            st.session_state.miamala_sasa.pop()
            hifadhi_data(st.session_state.miamala_sasa, FILE_SASA)
            st.rerun()

    # Kitufe cha Kufunga Mahesabu ya Siku
    if st.button("🔒 Funga Mahesabu ya Siku", use_container_width=True):
        muda_wa_kufunga = datetime.now(EAT).strftime("%Y-%m-%d %H:%M")
        
        rekodi_mpya = {"Tarehe ya Kufunga": muda_wa_kufunga}
        for b in ORODHA_BIDHAA:
            rekodi_mpya[b] = int(df[df["Bidhaa"] == b]["Kiasi"].sum())
            
        rekodi_mpya["Jumla Bidhaa"] = jumla_kiasi
        rekodi_mpya["Jumla ya Mauzo (TZS)"] = jumla_pesa
        
        st.session_state.kumbukumbu_zilizofungwa.append(rekodi_mpya)
        hifadhi_data(st.session_state.kumbukumbu_zilizofungwa, FILE_HISTORIA)
        
        st.session_state.miamala_sasa = []
        hifadhi_data([], FILE_SASA)
        st.rerun()

# 5. SEHEMU YA 2: KUMBUKUMBU ZA SIKU ZILIZOFUNGWA (HISTORY)
if len(st.session_state.kumbukumbu_zilizofungwa) > 0:
    st.divider()
    st.subheader("📚 Kumbukumbu za Siku Zilizofungwa")
    
    df_hist = pd.DataFrame(st.session_state.kumbukumbu_zilizofungwa).fillna(0)
    df_hist["Jumla ya Mauzo (TZS)"] = pd.to_numeric(df_hist["Jumla ya Mauzo (TZS)"], errors='coerce').fillna(0.0)
    jumla_kuu_historia = float(df_hist["Jumla ya Mauzo (TZS)"].sum())
    
    df_hist_display = df_hist.copy()
    df_hist_display["Jumla ya Mauzo (TZS)"] = df_hist_display["Jumla ya Mauzo (TZS)"].apply(kitufe_buluu)
    
    badili_majina = {b: maandishi_mekundu(b) for b in ORODHA_BIDHAA if b in df_hist_display.columns}
    df_hist_display = df_hist_display.rename(columns=badili_majina)
    
    st.markdown(f'<div class="table-container">{df_hist_display.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
    st.markdown(f"<br>**JUMLA YA PESA ZOTE ZILIZOFUNGWA:** {kitufe_buluu(jumla_kuu_historia)}", unsafe_allow_html=True)
    
    # Kitufe cha kupakua Excel kwenye simu
    csv = df_hist.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Pakua Ripoti Kuu (Excel / CSV)",
        data=csv,
        file_name=f"daftari_mauzo_{datetime.now(EAT).strftime('%Y-%m-%d')}.csv",
        mime="text/csv",
        use_container_width=True
    )
