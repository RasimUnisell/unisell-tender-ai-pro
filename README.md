# UNISELL TENDER AI PRO

Azərbaycan üzrə IT/texnologiya satınalmaları üçün açıq mənbə tender-kəşf paneli (MVP v0.1).

## Streamlit Cloud-da yerləşdir
1. https://share.streamlit.io/ ünvanına GitHub ilə daxil olun.
2. **Create app** → **Deploy a public app from GitHub** seçin.
3. Repo: `RasimUnisell/unisell-tender-ai-pro`
4. Branch: `main`
5. Main file path: `app.py`
6. Deploy.

**Vacib:** Repository hazırda public-dır. Gizli açarlar, e-poçt parolları, kommersiya məlumatları və özəl Excel faylları buraya yüklənməməlidir.

## Lokal quraşdırma
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Funksiyalar
- Rəsmi satınalma mənbələri kataloqu
- İcazəli açıq HTML səhifələrindən ehtimal olunan elan linklərinin toplanması (best effort)
- Azərbaycan, ingilis və rus dilində IT açar sözləri ilə filtr
- Sektor və sərbəst mətn axtarışı
- Excel ixracı
- Sessiya müddətində əl ilə tender əlavə etmə
- Mənbə işləmədikdə aydın status

## Məlumatların doğruluğu
Bu məhsul **tenderlərin tam, real vaxt bazası deyil**. Dinamik eTender, SOCAR və UNGM səhifələri hazırda rəsmi link kimi verilir; avtomatik məzmun üçün rəsmi API/uyğun icazə lazımdır. Digər HTML səhifələrdə yalnız namizəd linklər aşkar edilir: tenderin açıq olduğu, son tarix və qiymət təsdiqlənmir. Heç bir ödənişli/giriş məhdudiyyəti aşılmır.

## Gələcək mərhələlər
Davamlı verilənlər bazası, təsdiqlənmiş spesifik mənbə adapterləri, tarix ayrıştırma, GitHub Actions və Gmail bildirişləri.
