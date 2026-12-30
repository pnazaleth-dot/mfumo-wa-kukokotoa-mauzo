import streamlit as st
import pandas as pd
import os
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="Daftari la Biashara", page_icon="🧮", layout="centered")
EAT = timezone(timedelta(hours=3))

F_STOO = "stoo_biashara.csv"
F_SASA = "mauzo_sasa_kamili.csv"
F_HIST = "historia_mauzo_kamili.csv"

def pakia(faili, msingi):
    if os.path.exists(faili) and os.path.getsize(faili) > 0:
        try:
            df = pd.read_csv(faili)
            if not df.empty:
                return df.to_dict("records")
        except Exception:
            pass
    return [dict(x) for x in msingi]

def hifadhi(data, faili):
    try:
        if len(data) > 0:
            pd.DataFrame(data).to_csv(faili, index=False)
        elif os.path.exists(faili):
            os.remove(faili)
    except Exception as e:
        st.error(f"Hitilafu ya kuhifadhi: {e}")

STOO_AWALI = [
    {"Bidhaa": "Sufuria", "Kipimo": "pcs", "Stoo": 20, "Bei": 100.0},
    {"Bidhaa": "Laptop", "Kipimo": "pcs", "Stoo": 5, "Bei": 500000.0},
    {"Bidhaa": "Simu", "Kipimo": "pcs", "Stoo": 10, "Bei": 250000.0},
    {"Bidhaa": "Radio", "Kipimo": "pcs", "Stoo": 8, "Bei": 45000.0}
]

for k, v in [("stoo", pakia(F_STOO, STOO_AWALI)), ("sasa", pakia(F_SASA, [])), ("hist", pakia(F_HIST, [])), ("moduli", None)]:
    if k not in st.session_state:
        st.session_state[k] = v

st.markdown(
    "<style>"
    ".badge {background:#0056D2; color:#fff; padding:5px 14px; border-radius:20px; font-size:13px; font-weight:bold; display:inline-block; margin-bottom:8px;}"
    ".stoo-box {background:#F4F6F9; padding:10px 14px; border-radius:8px; font-size:14px; font-weight:bold; color:#111; margin:10px 0;}"
    ".pesa {background:#0066CC; color:#fff; padding:3px 9px; border-radius:6px; font-weight:bold; display:inline-block;}"
    ".tbl {overflow-x:auto; width:100%;}"
    "table {width:100%; border-collapse:collapse; font-size:14px;}"
    "th, td {padding:8px; text-align:left; border-bottom:1px solid #ddd; white-space:nowrap;}"
    "</style>",
    unsafe_allow_html=True
)

def tag_pesa(val):
    try:
        return f'<span class="pesa">TZS {float(val):,.0f}</span>'
    except Exception:
        return '<span class="pesa">TZS 0</span>'

def tag_jina(txt):
    return f'<span style="color:#D90429;font-weight:bold;">{txt}</span>'

st.markdown('<div class="badge">✨ Paul MWASAMBAPA designer</div>', unsafe_allow_html=True)
st.title("🧮 Daftari Kamili la Biashara")

c1, c2 = st.columns(2)
if c1.button("➕ Sajili / Ongeza Stoo", use_container_width=True):
    st.session_state.moduli = "sajili" if st.session_state.moduli != "sajili" else None
    st.rerun()
if c2.button("🗑️ Ondoa Bidhaa", use_container_width=True):
    st.session_state.moduli = "ondoa" if st.session_state.moduli != "ondoa" else None
    st.rerun()

if st.session_state.moduli == "sajili":
    with st.container(border=True):
        st.subheader("📦 Sajili Bidhaa au Ongeza Stoo")
        j_b = st.text_input("Jina la Bidhaa:")
        s1, s2, s3 = st.columns(3)
        k_kip = s1.selectbox("Kipimo:", ["pcs", "katoni", "kg", "lita", "dozi", "mfuko"])
        k_sto = s2.number_input("Idadi Stoo:", min_value=1, value=10, step=1)
        k_bei = s3.number_input("Bei ya Kuuzia:", min_value=100, value=1000, step=500)
        if st.button("💾 Hifadhi Bidhaa", use_container_width=True, type="primary"):
            if j_b.strip():
                jina = j_b.strip()
                ipo = False
                for x in st.session_state.stoo:
                    if str(x.get("Bidhaa", "")).lower() == jina.lower():
                        x["Stoo"] = int(x.get("Stoo", 0)) + int(k_sto)
                        x["Bei"] = float(k_bei)
                        x["Kipimo"] = k_kip
                        ipo = True
                        break
                if not ipo:
                    st.session_state.stoo.append({"Bidhaa": jina, "Kipimo": k_kip, "Stoo": int(k_sto), "Bei": float(k_bei)})
                hifadhi(st.session_state.stoo, F_STOO)
                st.session_state.moduli = None
                st.rerun()
            else:
                st.warning("⚠️ Andika jina la bidhaa.")

if st.session_state.moduli == "ondoa":
    with st.container(border=True):
        st.subheader("🗑️ Ondoa Bidhaa")
        if st.session_state.stoo:
            futa = st.selectbox("Chagua Bidhaa:", [x["Bidhaa"] for x in st.session_state.stoo])
            if st.button("❌ Futa Kabisa", use_container_width=True, type="primary"):
                st.session_state.stoo = [x for x in st.session_state.stoo if x["Bidhaa"] != futa]
                hifadhi(st.session_state.stoo, F_STOO)
                st.session_state.moduli = None
                st.rerun()
        else:
            st.info("Hakuna bidhaa.")

with st.container(border=True):
    st.subheader("📝 Rekodi Mauzo")
    if not st.session_state.stoo:
        st.warning("⚠️ Hakuna bidhaa. Bonyeza 'Sajili / Ongeza Stoo' hapo juu.")
    else:
        chagua = st.selectbox("Chagua Bidhaa:", [x["Bidhaa"] for x in st.session_state.stoo])
        info = next((x for x in st.session_state.stoo if x["Bidhaa"] == chagua), None)
        if info:
            kip = str(info.get("Kipimo", "pcs"))
            sto = int(info.get("Stoo", 0))
            b_msingi = float(info.get("Bei", 0.0))
            m1, m2 = st.columns(2)
            idadi = m1.number_input(f"Idadi ({kip}):", min_value=1, value=1, step=1, key=f"id_{chagua}")
            bei = m2.number_input(f"Bei ya 1 {kip} (TZS):", min_value=0.0, value=b_msingi, step=100.0, key=f"pr_{chagua}")
            st.markdown(f'<div class="stoo-box">Stoo: {sto} {kip} &nbsp;|&nbsp; Thamani Stoo: {tag_pesa(sto * bei)}</div>', unsafe_allow_html=True)

            if st.button("➕ Jumlisha Bidhaa", use_container_width=True, type="primary"):
                if idadi > sto:
                    st.warning(f"⚠️ Stoo haitoshi! Zimebaki {sto} {kip} tu.")
                elif idadi > 0 and bei > 0:
                    st.session_state.sasa.append({
                        "Muda": datetime.now(EAT).strftime("%Y-%m-%d %H:%M"),
                        "Bidhaa": chagua, "Kipimo": kip, "Kiasi": int(idadi), "Bei": float(bei), "Mauzo": int(idadi) * float(bei)
                    })
                    for x in st.session_state.stoo:
                        if x["Bidhaa"] == chagua:
                            x["Stoo"] = max(0, int(x["Stoo"]) - int(idadi))
                            break
                    hifadhi(st.session_state.sasa, F_SASA)
                    hifadhi(st.session_state.stoo, F_STOO)
                    st.rerun()

st.divider()
st.subheader("🟢 Mauzo ya Sasa")

if not st.session_state.sasa:
    st.info("Ubao ni mweupe (TZS 0). Rekodi mauzo hapo juu.")
else:
    muht = {}
    j_kiasi, j_pesa = 0, 0.0
    for r in st.session_state.sasa:
        b, k, q, m = str(r.get("Bidhaa", "Bidhaa")), str(r.get("Kipimo", "pcs")), int(r.get("Kiasi", 0)), float(r.get("Mauzo", 0.0))
        j_kiasi += q
        j_pesa += m
        if (b, k) not in muht:
            muht[(b, k)] = {"Bidhaa": b, "Kipimo": k, "Kiasi": 0, "Mauzo": 0.0}
        muht[(b, k)]["Kiasi"] += q
        muht[(b, k)]["Mauzo"] += m

    df_m = pd.DataFrame(list(muht.values()))
    df_m["Bidhaa"] = df_m["Bidhaa"].apply(tag_jina)
    df_m["Mauzo"] = df_m["Mauzo"].apply(tag_pesa)
    st.write("**📊 Muhtasari kwa Kila Bidhaa:**")
    st.markdown(f'<div class="tbl">{df_m.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)

    st.markdown(
        f'<div style="font-size:16px;font-weight:bold;color:#111;margin:15px 0;padding:12px;background:#F4F6F8;border-radius:8px;border-left:5px solid #004C99;">'
        f'JUMLA YA BIDHAA: {j_kiasi} &nbsp;|&nbsp; JUMLA KUU: {tag_pesa(j_pesa)}</div>',
        unsafe_allow_html=True
    )

    with st.expander("📅 Orodha ya Miamala ya Sasa"):
        df_d = pd.DataFrame(st.session_state.sasa)
        df_d["Bidhaa"] = df_d["Bidhaa"].apply(tag_jina)
        df_d["Bei"] = df_d["Bei"].apply(tag_pesa)
        df_d["Mauzo"] = df_d["Mauzo"].apply(tag_pesa)
        st.markdown(f'<div class="tbl">{df_d.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        if st.button("↩️ Futa Muamala wa Mwisho", use_container_width=True):
            mwisho = st.session_state.sasa.pop()
            for x in st.session_state.stoo:
                if x["Bidhaa"] == mwisho.get("Bidhaa"):
                    x["Stoo"] = int(x["Stoo"]) + int(mwisho.get("Kiasi", 0))
                    break
            hifadhi(st.session_state.sasa, F_SASA)
            hifadhi(st.session_state.stoo, F_STOO)
            st.rerun()

    if st.button("🔒 Funga Mahesabu ya Siku", use_container_width=True):
        st.session_state.hist.append({
            "Tarehe ya Kufunga": datetime.now(EAT).strftime("%Y-%m-%d %H:%M"),
            "Jumla Bidhaa": j_kiasi,
            "Jumla ya Mauzo (TZS)": j_pesa
        })
        hifadhi(st.session_state.hist, F_HIST)
        st.session_state.sasa = []
        hifadhi([], F_SASA)
        st.rerun()

if st.session_state.hist:
    st.divider()
    st.subheader("📚 Kumbukumbu za Siku Zilizofungwa")
    df_h = pd.DataFrame(st.session_state.hist).fillna(0)
    if "Jumla ya Mauzo (TZS)" in df_h.columns:
        j_hist = pd.to_numeric(df_h["Jumla ya Mauzo (TZS)"], errors="coerce").fillna(0.0).sum()
        df_hd = df_h.copy()
        df_hd["Jumla ya Mauzo (TZS)"] = df_hd["Jumla ya Mauzo (TZS)"].apply(tag_pesa)
        st.markdown(f'<div class="tbl">{df_hd.to_html(escape=False, index=False)}</div>', unsafe_allow_html=True)
        st.markdown(f"<br>**JUMLA YA PESA ZOTE ZILIZOFUNGWA:** {tag_pesa(j_hist)}", unsafe_allow_html=True)
        tarehe_leo = datetime.now(EAT).strftime("%Y-%m-%d")
        csv_data = df_h.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Pakua Ripoti Kuu (Excel / CSV)", csv_data, f"daftari_{tarehe_leo}.csv", "text/csv", use_container_width=True)
