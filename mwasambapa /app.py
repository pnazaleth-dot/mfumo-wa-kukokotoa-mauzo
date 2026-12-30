import streamlit as st
import pandas as pd
import os
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="Daftari Kamili la Biashara", page_icon="🧮", layout="centered")

EAT = timezone(timedelta(hours=3))

NAMBA_MALIPO = "0748354474"
JINA_MPOKEAJI = "Paulo Nazaleth Mwasambapa"

F_STOO = "stoo_biashara.csv"
F_SASA = "mauzo_sasa_kamili.csv"
F_HIST = "historia_mauzo_kamili.csv"

def pakia_csv(faili, chaguo_msingi):
    if os.path.exists(faili) and os.path.getsize(faili) > 0:
        try:
            df_temp = pd.read_csv(faili)
            if not df_temp.empty:
                return df_temp.to_dict('records')
        except Exception:
            pass
    return [dict(item) for item in chaguo_msingi]

def hifadhi_csv(data, faili):
    try:
        if len(data) > 0:
            pd.DataFrame(data).to_csv(faili, index=False)
        elif os.path.exists(faili):
            os.remove(faili)
    except Exception as e:
        st.error(f"Hitilafu wakati wa kuhifadhi kumbukumbu: {e}")

STOO_AWALI = [
    {"Bidhaa": "Sufuria", "Kipimo": "pcs", "Stoo": 20, "Bei": 100.0},
    {"Bidhaa": "Laptop", "Kipimo": "pcs", "Stoo": 5, "Bei": 500000.0},
    {"Bidhaa": "Simu", "Kipimo": "pcs", "Stoo": 10, "Bei": 250000.0},
    {"Bidhaa": "Radio", "Kipimo": "pcs", "Stoo": 8, "Bei": 45000.0}
]

if 'stoo_list' not in st.session_state:
    st.session_state.stoo_list = pakia_csv(F_STOO, STOO_AWALI)
if 'mauzo_sasa' not in st.session_state:
    st.session_state.mauzo_sasa = pakia_csv(F_SASA, [])
if 'historia_list' not in st.session_state:
    st.session_state.historia_list = pakia_csv(F_HIST, [])
if 'majaribio' not in st.session_state:
    st.session_state.majaribio = len(st.session_state.mauzo_sasa)
if 'amelipia' not in st.session_state:
    st.session_state.amelipia = False
if 'moduli_wazi' not in st.session_state:
    st.session_state.moduli_wazi = None

st.markdown('''
<style>
.designer-badge {
    background-color: #0056D2;
    color: white;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: bold;
    display: inline-block;
    margin-bottom: 8px;
}
.status-bar {
    background-color: #FFFDF0;
    border: 1px solid #F0E6B2;
    border-radius: 10px;
    padding: 12px 15px;
    color: #5C4B00;
    font-weight: bold;
    font-size: 14px;
}
.stoo-bar {
    background-color: #F4F6F9;
    padding: 10px 14px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: bold;
    color: #111111;
    margin: 10px 0;
}
.badge-buluu {
    background-color: #0066CC;
    color: white;
    padding: 4px 10px;
    border-radius: 6px;
    font-weight: bold;
    display: inline-block;
}
.table-container {overflow-x: auto; width: 100%;}
table {width: 100%; border-collapse: collapse; font-size: 14px;}
th, td {padding: 8px; text-align: left; border-bottom: 1px solid #ddd; white-space: nowrap;}
</style>
''', unsafe_allow_html=True)

def kitufe_buluu(kiasi):
    try:
        val = float(kiasi)
    except Exception:
        val = 0.0
    return f'<span class="badge-buluu">TZS {val:,.0f}</span>'

def maandishi_mekundu(jina):
    return f'<span style="color:#D90429;font-weight:bold;">{jina}</span>'

st.markdown('<div class="designer-badge">✨ Paul MWASAMBAPA designer</div>', unsafe_allow_html=True)
st.title("🧮 Daftari Kamili la Biashara")

col_top1, col_top2 = st.columns([3, 1])
with col_top1:
    if st.session_state.amelipia:
        st.markdown(f'<div class="status-bar">✅ {NAMBA_MALIPO} ({JINA_MPOKEAJI}) | Akaunti Kamili</div>', unsafe_allow_html=True)
    else:
        baki = max(0, 3 - st.session_state.majaribio)
        st.markdown(f'<div class="status-bar">⏳ {NAMBA_MALIPO} | Majaribio yaliyobaki: {baki}/3</div>', unsafe_allow_html=True)

with col_top2:
    if st.button("🚪 Toka", use_container_width=True):
        st.session_state.amelipia = False
        st.session_state.moduli_wazi = None
        st.rerun()

if not st.session_state.amelipia and st.session_state.majaribio >= 3:
    with st.container(border=True):
        st.error("🔒 Majaribio 3 ya bure yameisha!")
        st.info(f"Lipia kupitia Namba ya Simu: **{NAMBA_MALIPO}** (Jina: **{JINA_MPOKEAJI}**) kisha ingiza namba yako hapa chini kufungua daftari.")
        namba_ingiza = st.text_input("Ingiza Namba ya Simu Iliyolipia:", placeholder="Mfano: 07XXXXXXXX")
        if st.button("🔓 Fungua Daftari Kamili", use_container_width=True, type="primary"):
            if namba_ingiza.strip() == NAMBA_MALIPO:
                st.session_state.amelipia = True
                st.rerun()
            else:
                st.warning(f"⚠️ Namba si sahihi. Tumia {NAMBA_MALIPO}.")
    st.stop()

st.write("")

col_btn1, col_btn2 = st.columns(2)
with col_btn1:
    if st.button("➕ Sajili Bidhaa", use_container_width=True):
        st.session_state.moduli_wazi = "sajili" if st.session_state.moduli_wazi != "sajili" else None
        st.rerun()
with col_btn2:
    if st.button("🗑️ Ondoa Bidhaa", use_container_width=True):
        st.session_state.moduli_wazi = "ondoa" if st.session_state.moduli_wazi != "ondoa" else None
        st.rerun()

if st.session_state.moduli_wazi == "sajili":
    with st.container(border=True):
        st.subheader("📦 Sajili Bidhaa Mpya au Ongeza Stoo")
        j_bidhaa = st.text_input("Jina la Bidhaa:")
        c_s1, c_s2, c_s3 = st.columns(3)
        k_kipimo = c_s1.selectbox("Kipimo:", ["pcs", "katoni", "kg", "lita", "dozi", "mfuko"])
        k_stoo = c_s2.number_input("Idadi Stoo:", min_value=1, value=10, step=1)
        k_bei = c_s3.number_input("Bei ya Kuuzia:", min_value=100, value=1000, step=500)
        if st.button("💾 Hifadhi Bidhaa", use_container_width=True, type="primary"):
            if j_bidhaa.strip():
                jina_safi = j_bidhaa.strip()
                imepatikana = False
                for item in st.session_state.stoo_list:
                    if str(item.get("Bidhaa", "")).lower() == jina_safi.lower():
                        item["Stoo"] = int(item.get("Stoo", 0)) + int(k_stoo)
                        item["Bei"] = float(k_bei)
                        item["Kipimo"] = k_kipimo
                        imepatikana = True
                        break
                if not imepatikana:
                    st.session_state.stoo_list.append({
                        "Bidhaa": jina_safi, 
                        "Kipimo": k_kipimo,
                        "Stoo": int(k_stoo), 
                        "Bei": float(k_bei)
                    })
                hifadhi_csv(st.session_state.stoo_list, F_STOO)
                st.session_state.moduli_wazi = None
                st.rerun()
            else:
                st.warning("⚠️ Tafadhali andika jina la bidhaa.")

if st.session_state.moduli_wazi == "ondoa":
    with st.container(border=True):
        st.subheader("🗑️ Ondoa Bidhaa Kwenye Orodha")
        if st.session_state.stoo_list:
            majina = [x["Bidhaa"] for x in st.session_state.stoo_list]
            ya_kufuta = st.selectbox("Chagua Bidhaa ya Kuondoa:", majina)
            if st.button("❌ Futa Kabisa", use_container_width=True, type="primary"):
                st.session_state.stoo_list = [x for x in st.session_state.stoo_list if x["Bidhaa"] != ya_kufuta]
                hifadhi_csv(st.session_state.stoo_list, F_STOO)
                st.session_state.moduli_wazi = None
                st.rerun()
        else:
            st.info("Hakuna bidhaa za kuondoa.")


with st.container(border=True):
    st.subheader("📝 Rekodi Mauzo")
    
    if not st.session_state.stoo_list:
        st.warning("⚠️ Hakuna bidhaa iliyosajiliwa. Bonyeza 'Sajili Bidhaa' hapo juu.")
    else:
        majina_bidhaa = [x["Bidhaa"] for x in st.session_state.stoo_list]
        bidhaa_chaguliwa = st.selectbox("Chagua Bidhaa:", majina_bidhaa)
        
        info_bidhaa = next((x for x in st.session_state.stoo_list if x["Bidhaa"] == bidhaa_chaguliwa), None)
        
        if info_bidhaa is not None:
            kipimo_sasa = str(info_bidhaa.get("Kipimo", "pcs"))
            stoo_sasa = int(info_bidhaa.get("Stoo", 0))
            bei_msingi = float(info_bidhaa.get("Bei", 0.0))

            col_m1, col_m2 = st.columns(2)
            with col_m1:
                idadi = st.number_input(f"Idadi ({kipimo_sasa}):", min_value=1, value=1, step=1, key=f"idadi_{bidhaa_chaguliwa}")
            with col_m2:
                bei = st.number_input(f"Bei ya 1 {kipimo_sasa} (TZS):", min_value=0.0, value=bei_msingi, step=100.0, key=f"bei_{bidhaa_chaguliwa}")

            thamani_stoo = stoo_sasa * bei
            st.markdown(f'''
            <div class="stoo-bar">
                Stoo: {stoo_sasa} {kipimo_sasa} &nbsp;|&nbsp; Thamani Stoo Yote: {kitufe_buluu(thamani_stoo)}
            </div>
            ''', unsafe_allow_html=True)

            if st.button("➕ Jumlisha Bidhaa", use_container_width=True, type="primary"):
                if idadi > 0 and bei > 0:
                    if idadi > stoo_sasa:
                        st.warning(f"⚠️ Stoo haitoshi! Zimebaki {stoo_sasa} {kipimo_sasa} tu.")
                    else:
                        mauzo_mapya = int(idadi) * float(bei)
                        muda_sasa = datetime.now(EAT).strftime("%Y-%m-%d %H:%M")
                        
                        rekodi_mpya = {
                            "Muda": muda_sasa,
                            "Bidhaa": bidhaa_chaguliwa,
                            "Kipimo": kipimo_sasa,
                            "Kiasi": int(idadi),
                            "Bei": float(bei),
                            "Mauzo": mauzo_mapya
                        }
                        st.session_state["mauzo_sasa"].append(rekodi_mpya)
                        
                        for item in st.session_state.stoo_list:
                            if item["Bidhaa"] == bidhaa_chaguliwa:
                                item["Stoo"] = max(0, int(item["Stoo"]) - int(idadi))
                                break
                                
                        st.session_state.majaribio += 1
                        hifadhi_csv(st.session_state["mauzo_sasa"], F_SASA)
                        hifadhi_csv(st.session_state.stoo_list, F_STOO)
                        st.rerun()
                else:
                    st.warning("⚠️ Hakikisha Idadi na Bei ni kubwa kuliko 0.")

st.divider()

st.subheader("🟢 Mauzo ya Sasa")

if len(st.session_state["mauzo_sasa"]) == 0:
    st.info("Ubao ni mweupe (TZS 0). Rekodi mauzo hapo juu.")
else:
    df = pd.DataFrame(st.session_state["mauzo_sasa"])
    
    if "Bidhaa" not in df.columns:
        df["Bidhaa"] = "Bidhaa"
    if "Kipimo" not in df.columns:
        df["Kipimo"] = "pcs"
    if "Kiasi" not in df.columns:
        df["Kiasi"] = 0
    if "Mauzo" not in df.columns:
        df["Mauzo"] = 0.0

    df["Bidhaa"] = df["Bidhaa"].fillna("Bidhaa").astype(str)
    df["Kipimo"] = df["Kipimo"].fillna("pcs").astype(str)
    df["Kiasi"] = pd.to_numeric(df["Kiasi"], errors='coerce').fillna(0).astype(int)
    df["Mauzo"] = pd.to_numeric(df["Mauzo"], errors='coerce').fillna(0.0)
    
    jumla_kiasi = int(df["Kiasi"].sum())
    jumla_pesa = float(df["Mauzo"].sum())

    st.write("**📊 Muhtasari kwa Kila Bidhaa:**")
    muht = df.groupby(["Bidhaa", "Kipimo"], as_index=False)[["Kiasi", "Mauzo"]].sum()
    muht_disp = muht.copy()
    muht_disp["Bidhaa"] = muht_disp["Bidhaa"].apply(maandishi_mekundu)
    muht_disp["Mauzo"] = muht_disp["Mauzo"].apply(kitufe_buluu)
    st.markdown(f'<div class="table-container">{muht_disp.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)

    st.markdown(f'''
    <div style="font-size:16px;font-weight:bold;color:#111;margin:15px 0;padding:12px;background:#F4F6F8;border-radius:8px;border-left:5px solid #004C99;">
        JUMLA YA BIDHAA: {jumla_kiasi} &nbsp;|&nbsp; JUMLA KUU: {kitufe_buluu(jumla_pesa)}
        <div style="font-size:13px;font-weight:normal;margin-top:6px;color:#333;">
            Malipo: <b>{NAMBA_MALIPO}</b> ({JINA_MPOKEAJI})
        </div>
    </div>
    ''', unsafe_allow_html=True)

    with st.expander("📅 Orodha ya Miamala ya Sasa"):
        df_d = df.copy()
        df_d["Bidhaa"] = df_d["Bidhaa"].apply(maandishi_mekundu)
        if "Bei" in df_d.columns:
            df_d["Bei"] = df_d["Bei"].apply(kitufe_buluu)
        df_d["Mauzo"] = df_d["Mauzo"].apply(kitufe_buluu)
        st.markdown(f'<div class="table-container">{df_d.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        
        if st.button("↩️ Futa Muamala wa Mwisho", use_container_width=True):
            mwisho = st.session_state["mauzo_sasa"].pop()
            for item in st.session_state.stoo_list:
                if item["Bidhaa"] == mwisho.get("Bidhaa"):
                    item["Stoo"] = int(item["Stoo"]) + int(mwisho.get("Kiasi", 0))
                    break
            hifadhi_csv(st.session_state["mauzo_sasa"], F_SASA)
            hifadhi_csv(st.session_state.stoo_list, F_STOO)
            st.rerun()

    if st.button("🔒 Funga Mahesabu ya Siku", use_container_width=True):
        rekodi = {
            "Tarehe ya Kufunga": datetime.now(EAT).strftime("%Y-%m-%d %H:%M"),
            "Jumla Bidhaa": jumla_kiasi,
            "Jumla ya Mauzo (TZS)": jumla_pesa
        }
        st.session_state.historia_list.append(rekodi)
        hifadhi_csv(st.session_state.historia_list, F_HIST)
        st.session_state["mauzo_sasa"] = []
        hifadhi_csv([], F_SASA)
        st.rerun()

if len(st.session_state.historia_list) > 0:
    st.divider()
    st.subheader("📚 Kumbukumbu za Siku Zilizofungwa")
    df_h = pd.DataFrame(st.session_state.historia_list).fillna(0)
    if "Jumla ya Mauzo (TZS)" in df_h.columns:
        j_hist = pd.to_numeric(df_h["Jumla ya Mauzo (TZS)"], errors='coerce').fillna(0.0).sum()
        df_hd = df_h.copy()
        df_hd["Jumla ya Mauzo (TZS)"] = df_hd["Jumla ya Mauzo (TZS)"].apply(kitufe_buluu)
        st.markdown(f'<div class="table-container">{df_hd.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        st.markdown(f"<br>**JUMLA YA PESA ZOTE ZILIZOFUNGWA:** {kitufe_buluu(j_hist)}", unsafe_allow_html=True)
        
        st.download_button(
            label="📥 Pakua Ripoti Kuu (Excel / CSV)",
            data=df_h.to_csv(index=False).encode('utf-8'),
            file_name=f"daftari_biashara_{datetime.now(EAT).strftime('%Y-%m-%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
