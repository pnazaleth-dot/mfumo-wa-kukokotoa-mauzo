import streamlit as st
import pandas as pd
import os
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="Daftari la Mauzo", page_icon="🧮", layout="centered")
EAT = timezone(timedelta(hours=3))

ORODHA_BIDHAA = ["Sufuria", "Laptop", "Simu", "Radio"]
ORODHA_VIPIMO = ["pcs", "katoni", "kg", "lita", "dozi", "mfuko"]
FILE_SASA = "mauzo_sasa_v2.csv"
FILE_HISTORIA = "historia_mauzo_v2.csv"
SAFU_SASA = ["Tarehe na Muda", "Bidhaa", "Kipimo", "Kiasi", "Bei", "Mauzo"]

def safisha_data(data):
    if not isinstance(data, list):
        return []
    return [r for r in data if isinstance(r, dict) and all(k in r for k in SAFU_SASA)]

def pakia_csv(faili):
    if os.path.exists(faili) and os.path.getsize(faili) > 0:
        try:
            return safisha_data(pd.read_csv(faili).to_dict('records'))
        except Exception:
            return []
    return []

def hifadhi_csv(data, faili):
    try:
        if data:
            pd.DataFrame(data).to_csv(faili, index=False)
        elif os.path.exists(faili):
            os.remove(faili)
    except Exception:
        pass

if 'miamala_v2' not in st.session_state:
    st.session_state.miamala_v2 = pakia_csv(FILE_SASA)
else:
    st.session_state.miamala_v2 = safisha_data(st.session_state.miamala_v2)

if 'historia_v2' not in st.session_state:
    if os.path.exists(FILE_HISTORIA) and os.path.getsize(FILE_HISTORIA) > 0:
        try:
            st.session_state.historia_v2 = pd.read_csv(FILE_HISTORIA).to_dict('records')
        except Exception:
            st.session_state.historia_v2 = []
    else:
        st.session_state.historia_v2 = []

st.markdown("""
<style>
.table-container {overflow-x: auto; width: 100%;}
table {width: 100%; border-collapse: collapse; font-size: 14px;}
th, td {padding: 8px; text-align: left; border-bottom: 1px solid #ddd; white-space: nowrap;}
</style>
""", unsafe_allow_html=True)

def kitufe_buluu(kiasi):
    try:
        val = float(kiasi)
    except Exception:
        val = 0.0
    return f'<span style="background-color:#0066CC;color:white;padding:4px 10px;border-radius:6px;font-weight:bold;display:inline-block;">TZS {val:,.0f}</span>'

def maandishi_mekundu(jina):
    return f'<span style="color:#D90429;font-weight:bold;">{jina}</span>'

st.title("🧮 Daftari la Mauzo ya Biashara")
st.caption("Rekodi mauzo, funga hesabu za siku, na pakua ripoti ya Excel.")

with st.container(border=True):
    st.subheader("📝 Ingiza Mauzo Mapya")
    c1, c2 = st.columns([2, 1])
    bidhaa = c1.selectbox("Chagua Bidhaa:", ORODHA_BIDHAA)
    kipimo = c2.selectbox("Kipimo:", ORODHA_VIPIMO)
    
    col1, col2 = st.columns(2)
    kiasi = col1.number_input("Kiasi:", min_value=1, value=1, step=1)
    bei = col2.number_input("Bei ya Moja (TZS):", min_value=0, step=1000)

    if st.button("➕ Jumlisha Mauzo", use_container_width=True, type="primary"):
        if kiasi > 0 and bei > 0:
            mauzo = int(kiasi) * float(bei)
            muda = datetime.now(EAT).strftime("%Y-%m-%d %H:%M")
            st.session_state.miamala_v2.append({
                "Tarehe na Muda": muda,
                "Bidhaa": bidhaa,
                "Kipimo": kipimo,
                "Kiasi": int(kiasi),
                "Bei": float(bei),
                "Mauzo": mauzo
            })
            hifadhi_csv(st.session_state.miamala_v2, FILE_SASA)
            st.markdown(f"✅ Imehifadhiwa ({muda}): {maandishi_mekundu(bidhaa)} ({kiasi} {kipimo}) kwa {kitufe_buluu(mauzo)}", unsafe_allow_html=True)
        else:
            st.warning("⚠️ Hakikisha Kiasi na Bei zote ni kubwa kuliko 0.")

st.divider()
st.subheader("🟢 Mauzo ya Sasa (Zamu/Siku Hii)")

if not st.session_state.miamala_v2:
    st.info("Ubao ni mweupe (TZS 0). Ingiza mauzo mapya hapo juu.")
else:
    miamala = st.session_state.miamala_v2
    jumla_kiasi = sum(int(m.get("Kiasi", 0)) for m in miamala)
    jumla_pesa = sum(float(m.get("Mauzo", 0.0)) for m in miamala)

    # Muhtasari salama bila kutumia groupby yenye utata
    st.write("**📊 Muhtasari kwa Kila Bidhaa:**")
    muht_dict = {}
    for m in miamala:
        ufunguo = (m.get("Bidhaa", ""), m.get("Kipimo", ""))
        if ufunguo not in muht_dict:
            muht_dict[ufunguo] = {"Bidhaa": ufunguo[0], "Kipimo": ufunguo[1], "Kiasi": 0, "Mauzo": 0.0}
        muht_dict[ufunguo]["Kiasi"] += int(m.get("Kiasi", 0))
        muht_dict[ufunguo]["Mauzo"] += float(m.get("Mauzo", 0.0))

    muht_df = pd.DataFrame(list(muht_dict.values()))
    muht_df["Bidhaa"] = muht_df["Bidhaa"].apply(maandishi_mekundu)
    muht_df["Mauzo"] = muht_df["Mauzo"].apply(kitufe_buluu)
    st.markdown(f'<div class="table-container">{muht_df.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div style="font-size:16px;font-weight:bold;color:#111;margin:15px 0;padding:12px;background:#F4F6F8;border-radius:8px;border-left:5px solid #004C99;">
        JUMLA YA BIDHAA: {jumla_kiasi} &nbsp;|&nbsp; JUMLA KUU: <span style="background:#004C99;color:white;padding:5px 12px;border-radius:6px;">TZS {jumla_pesa:,.0f}</span>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("📅 Tazama au Futa Miamala ya Sasa"):
        df_disp = pd.DataFrame(miamala)
        df_disp["Bidhaa"] = df_disp["Bidhaa"].apply(maandishi_mekundu)
        df_disp["Bei"] = df_disp["Bei"].apply(kitufe_buluu)
        df_disp["Mauzo"] = df_disp["Mauzo"].apply(kitufe_buluu)
        st.markdown(f'<div class="table-container">{df_disp.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        
        if st.button("↩️ Futa Muamala wa Mwisho", use_container_width=True):
            st.session_state.miamala_v2.pop()
            hifadhi_csv(st.session_state.miamala_v2, FILE_SASA)
            st.rerun()

    if st.button("🔒 Funga Mahesabu ya Siku", use_container_width=True):
        rekodi = {"Tarehe ya Kufunga": datetime.now(EAT).strftime("%Y-%m-%d %H:%M")}
        for b in ORODHA_BIDHAA:
            rekodi[b] = sum(int(m.get("Kiasi", 0)) for m in miamala if m.get("Bidhaa") == b)
        rekodi["Jumla Bidhaa"] = jumla_kiasi
        rekodi["Jumla ya Mauzo (TZS)"] = jumla_pesa
        
        st.session_state.historia_v2.append(rekodi)
        hifadhi_csv(st.session_state.historia_v2, FILE_HISTORIA)
        st.session_state.miamala_v2 = []
        hifadhi_csv([], FILE_SASA)
        st.rerun()

if st.session_state.historia_v2:
    st.divider()
    st.subheader("📚 Kumbukumbu za Siku Zilizofungwa")
    df_hist = pd.DataFrame(st.session_state.historia_v2).fillna(0)
    if "Jumla ya Mauzo (TZS)" in df_hist.columns:
        df_hist["Jumla ya Mauzo (TZS)"] = pd.to_numeric(df_hist["Jumla ya Mauzo (TZS)"], errors='coerce').fillna(0.0)
        jumla_hist = float(df_hist["Jumla ya Mauzo (TZS)"].sum())
        
        df_h_disp = df_hist.copy()
        df_h_disp["Jumla ya Mauzo (TZS)"] = df_h_disp["Jumla ya Mauzo (TZS)"].apply(kitufe_buluu)
        df_h_disp = df_h_disp.rename(columns={b: maandishi_mekundu(b) for b in ORODHA_BIDHAA if b in df_h_disp.columns})
        
        st.markdown(f'<div class="table-container">{df_h_disp.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        st.markdown(f"<br>**JUMLA YA PESA ZOTE ZILIZOFUNGWA:** {kitufe_buluu(jumla_hist)}", unsafe_allow_html=True)
        
        st.download_button(
            label="📥 Pakua Ripoti Kuu (Excel / CSV)",
            data=df_hist.to_csv(index=False).encode('utf-8'),
            file_name=f"daftari_mauzo_{datetime.now(EAT).strftime('%Y-%m-%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
