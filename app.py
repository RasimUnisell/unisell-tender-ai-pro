import io
import pandas as pd
import streamlit as st
from collector import collect_all, relevance
from sources import SOURCES, KEYWORDS, INDUSTRIES, PENDING_ORGANIZATIONS

st.set_page_config(page_title="UNISELL TENDER AI PRO", page_icon="📡", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1450px}
h1,h2,h3 {letter-spacing: -.02em}
[data-testid="stAppViewContainer"] {background:#0b1320;color:#e9edf5}
[data-testid="stSidebar"] {background:#101d2e}
[data-testid="stSidebar"] label,[data-testid="stSidebar"] p,[data-testid="stSidebar"] h2,[data-testid="stAppViewContainer"] label,[data-testid="stAppViewContainer"] p {color:#e5eaf2}
[data-testid="stHeader"] {background:#0b1320}
[data-testid="stCaptionContainer"] p {color:#aabbd0}
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums}
.brand h1 {letter-spacing:-1px}
div[data-testid="stExpander"] {border-color:#40516a}

[data-testid="stMetric"] {background:#142338;border:1px solid #625438;border-radius:14px;padding:20px}
[data-testid="stMetric"] * {color:#f0dfb3 !important}
.brand {background:linear-gradient(120deg,#152b45,#0e1828);border:1px solid #8b7448;border-radius:18px;padding:28px;margin-bottom:16px}
.brand span {color:#d7b879;font-size:12px;letter-spacing:3px}
.brand h1 {color:#f4e6c7;font-size:42px;margin:8px 0}
.brand p {color:#aabbd0;letter-spacing:2px;font-size:12px}
[data-testid="stAppViewContainer"] h2,[data-testid="stAppViewContainer"] h3 {color:#e8d5aa}
.stButton button,.stDownloadButton button {border:1px solid #b89a60;border-radius:9px}

</style>
""", unsafe_allow_html=True)
st.markdown('<div class="brand"><span>UNISELL / PROCUREMENT INTELLIGENCE</span><h1>TENDER AI PRO</h1><p>AZERBAIJAN · PROCUREMENT INTELLIGENCE</p></div>', unsafe_allow_html=True)
st.caption("Açıq satınalma mənbələri üçün ödənişsiz kəşf və ilkin uyğunluq paneli · INTELLIGENCE · v0.5.1")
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
    found += [{"ID":"abb-20261210","Başlıq":"HP serverlərin satın alınması","Qurum/Mənbə":"ABB","Sektor":"Özəl sektor","Kateqoriya":"Server və şəbəkə","Uyğunluq":"Uyğundur","Status":"Rəsmi elan; 15:00","Dərc tarixi":"2026-12-10","Son tarix":"2026-12-21","URL":"https://abb-bank.az/en/haqqimizda/satinalmalar/musabiqelerin-elani/bank-terefinden-hp-serverlerin-satin-alinmasi-10122026","Aşkar edilib (UTC)":"2026-12-15"},{"ID":"adif-20261125","Başlıq":"34 ədəd kompüter və çap avadanlığı","Qurum/Mənbə":"Əmanətlərin Sığortalanması Fondu","Sektor":"Dövlət","Kateqoriya":"Kompüter və periferik","Uyğunluq":"Uyğundur","Status":"Rəsmi elan; 12:00","Dərc tarixi":"2026-11-25","Son tarix":"2026-12-21","URL":"https://adif.gov.az/az/sale/","Aşkar edilib (UTC)":"2026-12-15"},{"ID":"2026/AT/06079/V1","Başlıq":"Şəbəkə, server infrastrukturu və turniket avadanlığı","Qurum/Mənbə":"Azərbaycan Texnologiya Universiteti","Sektor":"Dövlət","Kateqoriya":"Server və şəbəkə","Uyğunluq":"Uyğundur","Status":"İkinci mənbə; qalan günlərdən hesablanıb","Dərc tarixi":"2026-12-08","Son tarix":"2026-12-30","URL":"https://gbaru.com/en/etender?page=7","Aşkar edilib (UTC)":"2026-12-15"},{"ID":"2026/AT/06105/V1","Başlıq":"Videonəzarət, səsyazma və giriş sistemlərinə texniki xidmət","Qurum/Mənbə":"Milli Məclis","Sektor":"Dövlət","Kateqoriya":"CCTV və rabitə","Uyğunluq":"Uyğundur","Status":"İkinci mənbə; qalan günlərdən hesablanıb","Dərc tarixi":"2026-12-10","Son tarix":"2027-01-05","URL":"https://gbaru.com/en/etender?page=7","Aşkar edilib (UTC)":"2026-12-15"},{"ID":"2026/AT/06106/V1","Başlıq":"Printer və skaner texniki xidməti","Qurum/Mənbə":"Milli Məclis","Sektor":"Dövlət","Kateqoriya":"Kompüter və periferik","Uyğunluq":"Uyğundur","Status":"İkinci mənbə; qalan günlərdən hesablanıb","Dərc tarixi":"2026-12-10","Son tarix":"2027-01-05","URL":"https://gbaru.com/en/etender?page=7","Aşkar edilib (UTC)":"2026-12-15"},{"ID":"2026/AT/06130/V1","Başlıq":"Uptime Institute Tier 2 Design sertifikatı","Qurum/Mənbə":"Mərkəzi Bank","Sektor":"Dövlət","Kateqoriya":"Server və şəbəkə","Uyğunluq":"Uyğundur","Status":"İkinci mənbə; qalan günlərdən hesablanıb","Dərc tarixi":"2026-12-11","Son tarix":"2027-01-11","URL":"https://gbaru.com/az/etender?page=10","Aşkar edilib (UTC)":"2026-12-15"}]
    for record in found + st.session_state.manual:
        matches = relevance(record.get("Başlıq", ""))
        existing = [x.strip() for x in record.get("Kateqoriya", "").split(",") if x.strip() and x.strip() != "Digər"]
        if matches:
            record["Kateqoriya"] = ", ".join(dict.fromkeys(existing + matches))
            record["Uyğunluq"] = "Uyğundur"
    from datetime import date
    today = date.today().isoformat()
    current = [r for r in found + st.session_state.manual if r.get("Son tarix","") >= today]
    show_unverified = st.sidebar.checkbox("Tarixi təsdiqlənməmiş keçidlər (arxiv daxil ola bilər)", value=False)
    all_rows = found + st.session_state.manual if show_unverified else current
    frame = pd.DataFrame(all_rows).drop_duplicates(subset=['ID']).sort_values('Son tarix') if all_rows else pd.DataFrame()
    a,b,c,d = st.columns(4)
    a.metric("Göstərilən elan", len(all_rows))
    b.metric("IT uyğunluğu", sum(x.get("Uyğunluq") == "Uyğundur" for x in all_rows))
    c.metric("7 gün ərzində bitir", sum(today <= r.get("Son tarix","") <= (date.today() + __import__("datetime").timedelta(days=7)).isoformat() for r in current))
    d.metric("Mənbə", len(SOURCES))
    st.subheader("Market opportunities / Tender axtarışı")
    search_col, sector_col = st.columns([2,1])
    with search_col:
        q = st.text_input("Açar söz, məhsul və ya təşkilat", placeholder="server, CCTV, Microsoft, firewall...")
    with sector_col:
        sector = st.selectbox("Sektor", ["Hamısı","Dövlət","Özəl sektor","Beynəlxalq"])
    only_it = st.checkbox("Yalnız IT uyğun olanlar", value=True)
    if not frame.empty:
        if q:
            mask=frame[["Başlıq","Qurum/Mənbə","Kateqoriya"]].astype(str).apply(lambda col: col.str.contains(q, case=False, regex=False)).any(axis=1)
            frame=frame[mask]
        if sector != "Hamısı": frame=frame[frame["Sektor"] == sector]
        if only_it: frame=frame[frame["Uyğunluq"] == "Uyğundur"]
        cats = st.multiselect("Kateqoriya", sorted(set(KEYWORDS) | {x.strip() for value in frame["Kateqoriya"] for x in value.split(",")}))
        if cats: frame = frame[frame["Kateqoriya"].apply(lambda value: bool(set(x.strip() for x in value.split(",")) & set(cats)))]
        frame["Qalan gün"] = (pd.to_datetime(frame["Son tarix"], errors="coerce") - pd.Timestamp(today)).dt.days
        frame["Prioritet"] = frame["Qalan gün"].apply(lambda n: "Təcili" if pd.notna(n) and 0 <= n <= 3 else "Yüksək" if pd.notna(n) and 3 < n <= 7 else "Planlaşdır" if pd.notna(n) and n > 7 else "Yoxlanmalıdır")
        f1,f2 = st.columns(2)
        with f1:
            priority = st.multiselect("Prioritet", ["Təcili","Yüksək","Planlaşdır","Yoxlanmalıdır"])
        with f2:
            order = st.selectbox("Sıralama", ["Son tarix (yaxın)","Son tarix (uzaq)","Təşkilat"])
        if priority: frame = frame[frame["Prioritet"].isin(priority)]
        frame = frame.sort_values("Qurum/Mənbə" if order == "Təşkilat" else "Son tarix", ascending=order != "Son tarix (uzaq)")
        st.caption(f"{len(frame)} nəticə · mənbədə təsdiqlənməlidir")
        overview, analytics, details = st.tabs(["Tender siyahısı","Bazar analitikası","Elan kartları"])
        with analytics:
            if not frame.empty:
                left,right = st.columns(2)
                with left:
                    st.markdown("**Sektor bölgüsü**")
                    st.bar_chart(frame["Sektor"].value_counts())
                with right:
                    st.markdown("**Kateqoriya bölgüsü**")
                    st.bar_chart(frame["Kateqoriya"].value_counts())
        with details:
            for _, item in frame.iterrows():
                with st.container(border=True):
                    st.markdown("**" + str(item["Başlıq"]) + "**")
                    st.caption(str(item["Qurum/Mənbə"]) + " · " + str(item["Sektor"]))
                    st.write("Son tarix:", item["Son tarix"], " | ", item["Prioritet"])
                    st.caption(str(item["Status"]))
                    st.link_button("Mənbəni yoxla", item["URL"])
        with overview:
            st.dataframe(frame, use_container_width=True, hide_index=True, column_order=["Prioritet","Başlıq","Qurum/Mənbə","Son tarix","Qalan gün","Sektor","Kateqoriya","Status","URL"], column_config={"URL":st.column_config.LinkColumn("Elan mənbəyi"),"Qalan gün":st.column_config.NumberColumn("Qalan gün",format="%d")})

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
    industry = st.selectbox("Fəaliyyət sahəsi", ["Hamısı"] + sorted(INDUSTRIES))
    source_query = st.text_input("Təşkilat axtar")
    for source in SOURCES:
        if industry != "Hamısı" and source.get("industry") != industry: continue
        if source_query.casefold() not in source["name"].casefold(): continue
        with st.container(border=True):
            st.markdown(f"**{source['name']}** · {source.get('industry', source['sector'])}")
            st.link_button("Mənbəni aç", source["url"])
            st.caption("Avtomatik HTML kəşfi (yoxlanmamış)" if source["mode"] == "html" else "Təşkilatın saytı / əl ilə yoxlama; avtomatik tender axını təsdiqlənməyib")
    with st.expander("Əlavə təşkilatlar — satınalma mənbəyi araşdırılmalıdır"):
        st.write(", ".join(PENDING_ORGANIZATIONS))
        st.caption("Bu siyahı aktiv tender və ya avtomatik inteqrasiya deyil.")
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
