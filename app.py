import io
import pandas as pd
import streamlit as st
from collector import collect_all, relevance
from sources import SOURCES, KEYWORDS

st.set_page_config(page_title="UNISELL TENDER AI PRO", page_icon="📡", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1450px}
h1,h2,h3 {letter-spacing: -.02em}
[data-testid="stMetric"] {background:transparent;border:1px solid rgba(128,128,128,.35);border-radius:12px;padding:14px}
</style>
""", unsafe_allow_html=True)
st.title("📡 UNISELL TENDER AI PRO")
st.caption("Açıq satınalma mənbələri üçün ödənişsiz kəşf və ilkin uyğunluq paneli · MVP v0.2.1")
st.warning("Diqqət: bu paneldəki avtomatik nəticələr yalnız namizəd elan keçidləridir. Aktivlik, tarix, məbləğ və uyğunluq rəsmi səhifədə yoxlanmalıdır. Ödənişli portallara giriş təmin edilmir.")

@st.cache_data(ttl=1800, show_spinner=False)
def scan():
    return collect_all()

if "manual" not in st.session_state:
    st.session_state.manual = []

with st.sidebar:
    st.header("Naviqasiya")
    page = st.radio("Bölmə", ["Tender paneli","Açıq mənbələr","Əl ilə elan əlavə et","İstifadə qaydası"], label_visibility="collapsed")
    st.divider()
    st.caption("Mənbələr public URL-lərdən oxunur. Bəzi saytlar JavaScript, CAPTCHA və ya giriş tələb etdiyindən əl ilə yoxlanmalıdır.")
    if st.button("🔄 Yenidən axtar", use_container_width=True):
        scan.clear()
        st.rerun()

if page == "Tender paneli":
    with st.spinner("Açıq mənbələr yoxlanılır..."):
        found, statuses = scan()
    found = found + [{"ID":"2026/AT/06104/V1","Başlıq":"2027-ci il üzrə server, kompüter, rabitə və proqram təminatına texniki xidmət","Qurum/Mənbə":"Dövlət Vergi Xidməti","Sektor":"Dövlət","Kateqoriya":"Server və şəbəkə, Proqram təminatı","Uyğunluq":"Uyğundur","Status":"İkinci mənbədə aktiv; rəsmi yoxlama tələb olunur","Dərc tarixi":"2026-12-10","Son tarix":"2027-01-12","URL":"https://gbaru.com/az/etender/363210","Aşkar edilib (UTC)":"2026-12-15"},{"ID":"afb-20261211","Başlıq":"Lenovo serverləri və Nutanix proqram təminatı üzrə illik texniki dəstək","Qurum/Mənbə":"AFB Bank","Sektor":"Özəl sektor","Kateqoriya":"Server və şəbəkə, Proqram təminatı","Uyğunluq":"Uyğundur","Status":"Sənəd qəbulu 18 dekabr 17:00; elan tarixi 21 dekabr göstərir, dəqiqləşdirin","Dərc tarixi":"2026-12-11","Son tarix":"2026-12-18","URL":"https://mail.banco.az/az/news/afb-bank-tender-elan-edir","Aşkar edilib (UTC)":"2026-12-15"}]
    from datetime import date
    today = date.today().isoformat()
    current = [r for r in found + st.session_state.manual if r.get("Son tarix","") >= today]
    show_unverified = st.sidebar.checkbox("Tarixi təsdiqlənməmiş keçidlər (arxiv daxil ola bilər)", value=False)
    all_rows = found + st.session_state.manual if show_unverified else current
    frame = pd.DataFrame(all_rows)
    a,b,c,d = st.columns(4)
    a.metric("Göstərilən elan", len(all_rows))
    b.metric("IT uyğunluğu", sum(x.get("Uyğunluq") == "Uyğundur" for x in all_rows))
    c.metric("Əl ilə daxil edilən", len(st.session_state.manual))
    d.metric("Mənbə", len(SOURCES))
    st.subheader("Tender axtarışı")
    q = st.text_input("Açar söz, məhsul və ya təşkilat", placeholder="server, CCTV, Microsoft, firewall...")
    sector = st.selectbox("Sektor", ["Hamısı","Dövlət","Özəl sektor","Beynəlxalq"])
    only_it = st.checkbox("Yalnız IT uyğun olanlar", value=True)
    if not frame.empty:
        if q:
            mask=frame[["Başlıq","Qurum/Mənbə","Kateqoriya"]].astype(str).apply(lambda col: col.str.contains(q, case=False, regex=False)).any(axis=1)
            frame=frame[mask]
        if sector != "Hamısı": frame=frame[frame["Sektor"] == sector]
        if only_it: frame=frame[frame["Uyğunluq"] == "Uyğundur"]
        st.caption(f"{len(frame)} nəticə · rəqəmlər portalın canlı tender statistikası deyil")
        st.dataframe(frame, use_container_width=True, hide_index=True, column_config={"URL":st.column_config.LinkColumn("Elan mənbəyi")})
        out=io.BytesIO()
        with pd.ExcelWriter(out, engine="openpyxl") as writer:
            frame.to_excel(writer, index=False, sheet_name="Tenderlər")
            pd.DataFrame(statuses).to_excel(writer, index=False, sheet_name="Mənbə statusu")
        st.download_button("⬇️ Excel hesabatını yüklə", out.getvalue(), "unisell_tenderler.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    else:
        st.info("Avtomatik oxunmuş elan tapılmadı. Mənbə statusunu yoxlayın və ya elanları əl ilə əlavə edin.")
    with st.expander("Mənbələrin faktiki yoxlanma statusu"):
        st.dataframe(pd.DataFrame(statuses), hide_index=True, use_container_width=True, column_config={"Keçid":st.column_config.LinkColumn("Aç")})

elif page == "Açıq mənbələr":
    st.subheader("Rəsmi və açıq mənbələrin kataloqu")
    for source in SOURCES:
        with st.container(border=True):
            st.markdown(f"**{source['name']}** · {source['sector']}")
            st.link_button("Mənbəni aç", source["url"])
            st.caption("Avtomatik HTML kəşfi (yoxlanmamış)" if source["mode"] == "html" else "Rəsmi səhifədə əl ilə yoxlama")
elif page == "Əl ilə elan əlavə et":
    st.subheader("Açıq elan əlavə et")
    st.caption("Bu məlumatlar yalnız cari Streamlit sessiyasında saxlanır. Sessiya bitdikdə itə bilər.")
    with st.form("manual"):
        title=st.text_input("Tenderin adı")
        org=st.text_input("Satınalan təşkilat")
        url=st.text_input("Rəsmi elan URL")
        sector=st.selectbox("Sektor",["Dövlət","Özəl sektor","Beynəlxalq"])
        deadline=st.date_input("Son tarix (məlumdursa)",value=None)
        submit=st.form_submit_button("Elanı əlavə et")
    if submit:
        from urllib.parse import urlparse
        p=urlparse(url)
        if not title.strip() or p.scheme not in ("https","http") or not p.netloc:
            st.error("Tender adı və düzgün http(s) linki daxil edilməlidir.")
        else:
            import hashlib
            categories=relevance(title)
            st.session_state.manual.append({
                "ID":hashlib.sha256(url.encode()).hexdigest()[:12],"Başlıq":title.strip(),
                "Qurum/Mənbə":org.strip() or "Əl ilə əlavə edilib","Sektor":sector,
                "Kateqoriya":", ".join(categories) if categories else "Digər",
                "Uyğunluq":"Uyğundur" if categories else "Yoxlanmalıdır",
                "Status":"Əl ilə əlavə edilib","Dərc tarixi":"",
                "Son tarix":deadline.isoformat() if deadline else "",
                "URL":url,"Aşkar edilib (UTC)":"",
            })
            st.success("Elan sessiyaya əlavə edildi. Tender panelinə keçin.")
else:
    st.subheader("Necə işləyir?")
    st.markdown("""
1. **Tender paneli** açıq HTML səhifələrindən mümkün satınalma linklərini axtarır.
2. Açar söz və sektor filtrlərindən istifadə edin.
3. **Rəsmi elan keçidi** üzərindən son tarixi, statusu və şərtləri yoxlayın.
4. Excel faylını endirib komandanızla paylaşın.
5. Dinamik və giriş tələb edən mənbələrə **Açıq mənbələr** bölməsindən keçin.

**Məhdudiyyətlər:** Ödənişli Tender.az məlumatları, qapalı korporativ RFQ-lar, avtomatik Gmail göndərişi, qalıcı verilənlər bazası və gündəlik server-side toplama bu MVP-yə daxil deyil. Pulsuz Streamlit instansiyası yatıma keçə bilər.
""")
    st.markdown("**Açar söz kateqoriyaları:** " + ", ".join(KEYWORDS.keys()))
