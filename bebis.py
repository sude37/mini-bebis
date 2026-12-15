import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Mini BeBiS Akademik Pro", page_icon="🥗", layout="wide")

def getir_dri(cins, yas, klinik="Sağlıklı / Standart"):
    if yas < 19:
        d = {"Lif (g)": 26.0, "Su (g)": 2100.0, "Demir (mg)": 15.0 if cins=="Kadın" else 11.0, "Kalsiyum (mg)": 1300.0, "A Vit (µg)": 700.0 if cins=="Kadın" else 900.0, "E Vit (mg)": 15.0, "B1 Vit (mg)": 1.0 if cins=="Kadın" else 1.2, "B12 Vit (µg)": 2.4, "C Vit (mg)": 65.0 if cins=="Kadın" else 75.0, "D Vit (µg)": 15.0}
    elif yas <= 50:
        d = {"Lif (g)": 25.0 if cins=="Kadın" else 38.0, "Su (g)": 2700.0 if cins=="Kadın" else 3700.0, "Demir (mg)": 18.0 if cins=="Kadın" else 8.0, "Kalsiyum (mg)": 1000.0, "A Vit (µg)": 700.0 if cins=="Kadın" else 900.0, "E Vit (mg)": 15.0, "B1 Vit (mg)": 1.1 if cins=="Kadın" else 1.2, "B12 Vit (µg)": 2.4, "C Vit (mg)": 75.0 if cins=="Kadın" else 90.0, "D Vit (µg)": 15.0}
    else:
        d = {"Lif (g)": 21.0 if cins=="Kadın" else 30.0, "Su (g)": 2700.0 if cins=="Kadın" else 3700.0, "Demir (mg)": 8.0, "Kalsiyum (mg)": 1200.0, "A Vit (µg)": 700.0 if cins=="Kadın" else 900.0, "E Vit (mg)": 15.0, "B1 Vit (mg)": 1.1 if cins=="Kadın" else 1.2, "B12 Vit (µg)": 2.4, "C Vit (mg)": 75.0 if cins=="Kadın" else 90.0, "D Vit (µg)": 20.0}
    if klinik == "Tip 2 Diyabet (CHO Kontrollü)": d["Lif (g)"] = 35.0
    elif klinik == "Hipertansiyon (DASH Diyeti)": d["Kalsiyum (mg)"], d["Lif (g)"] = 1250.0, 32.0
    elif klinik == "Demir Eksikliği Anemisi": d["Demir (mg)"], d["C Vit (mg)"] = 25.0, 120.0
    elif klinik == "Gebelik (2. ve 3. Trimester)": d["Demir (mg)"], d["Kalsiyum (mg)"], d["B12 Vit (µg)"], d["C Vit (mg)"], d["Su (g)"] = 27.0, 1300.0, 2.6, 85.0, d["Su (g)"] + 300.0
    elif klinik == "Emziklilik Dönemi": d["A Vit (µg)"], d["C Vit (mg)"], d["B12 Vit (µg)"], d["Su (g)"] = 1300.0, 120.0, 2.8, d["Su (g)"] + 700.0
    return d

def bki_yorum(bki):
    if bki < 18.5: return "Zayıf (DSÖ)"
    elif bki < 25.0: return "Normal Kilolu (DSÖ)"
    elif bki < 30.0: return "Hafif Şişman / Fazla Kilolu (DSÖ)"
    else: return "Obez (DSÖ)"

def alerjen_kontrol(besin_adi, kat, alerjenler):
    uyarilar = []
    ad_k = besin_adi.lower()
    if "Gluten (Çölyak)" in alerjenler and (kat == "Ekmek ve Tahıllar" or any(x in ad_k for x in ["ekmek", "makarna", "bulgur", "börek", "pide", "lahmacun", "simit", "poğaça", "açma", "erişte", "kuskus", "tarhana", "baklava", "güllaç", "mantı"])):
        uyarilar.append("🚫 GLUTEN RİSKİ: Çölyak / Gluten hassasiyeti olan danışan için uygun değildir!")
    if "Laktoz / Süt Ürünleri" in alerjenler and (kat == "Süt Ürünleri" or any(x in ad_k for x in ["süt", "yoğurt", "peynir", "ayran", "kefir", "cacık", "sütlaç", "güllaç", "yayla"])):
        uyarilar.append("🚫 LAKTOZ RİSKİ: Süt ürünü / laktoz içerir!")
    if "Kuruyemiş / Yağlı Tohum" in alerjenler and any(x in ad_k for x in ["ceviz", "badem", "fındık", "fıstık", "çekirdek", "tahin", "baklava"]):
        uyarilar.append("🚫 ALERJEN RİSKİ: Kuruyemiş / susam türevi içerir!")
    if "Yumurta" in alerjenler and any(x in ad_k for x in ["yumurta", "menemen", "mücver", "börek"]):
        uyarilar.append("🚫 ALERJEN RİSKİ: Yumurta içerir!")
    return uyarilar
   

OLCULER = {
    "Süt Ürünleri": {"Manuel Gram/ml": 1, "1 Su Bardağı (200 ml)": 200, "1 Kase Yoğurt (200 g)": 200, "1 Kibrit Kutusu Peynir (30 g)": 30, "1 Yemek Kaşığı (20 g)": 20},
    "Et/Yumurta/Balık": {"Manuel Gram/ml": 1, "1 Adet Orta Boy Yumurta (50 g)": 50, "1 Köfte Kadar Et (30 g)": 30, "1 Porsiyon Izgara (120 g)": 120, "1 İnce Dilim Pastırma (10 g)": 10},
    "Kurubaklagiller": {"Manuel Gram/ml": 1, "1 Porsiyon Yemek (200 g)": 200, "1 Yemek Kaşığı (25 g)": 25, "1 Kepçe (150 g)": 150},
    "Ekmek ve Tahıllar": {"Manuel Gram/ml": 1, "1 İnce Dilim Ekmek (25 g)": 25, "1 Orta Dilim Ekmek (50 g)": 50, "1 Porsiyon Pilav/Makarna (150 g)": 150, "1 Yemek Kaşığı (15 g)": 15, "1 Adet Simit (100 g)": 100},
    "Çorba ve Yemekler": {"Manuel Gram/ml": 1, "1 Kepçe Çorba (200 ml)": 200, "1 Porsiyon Ana Yemek (250 g)": 250, "1 Porsiyon Zeytinyağlı (200 g)": 200, "1 Adet Lahmacun (150 g)": 150},
    "Sebzeler": {"Manuel Gram/ml": 1, "1 Orta Boy (100 g)": 100, "1 Kase Salata (150 g)": 150, "1 Porsiyon Sebze Yemeği (200 g)": 200},
    "Meyveler": {"Manuel Gram/ml": 1, "1 Küçük Boy (100 g)": 100, "1 Orta Boy (150 g)": 150, "1 Adet Kuru Meyve (15 g)": 15},
    "Yağ ve Kuruyemiş": {"Manuel Gram/ml": 1, "1 Tatlı Kaşığı Yağ (5 g)": 5, "1 Yemek Kaşığı Yağ (10 g)": 10, "1 Avuç Kuruyemiş (30 g)": 30, "5 Adet Zeytin (15 g)": 15},
    "Tatlı ve İçecekler": {"Manuel Gram/ml": 1, "1 Tatlı Kaşığı Bal/Pekmez (10 g)": 10, "1 Kase Sütlü Tatlı (200 g)": 200, "1 Dilim Baklava (40 g)": 40, "1 Küp Şeker (4 g)": 4}
}
PAKET_MENULER = {
    "Zayıf (Yüksek Enerji & Sağlıklı Kilo Alma - ~2600 kkal)": [("Sabah Kahvaltısı", "Yumurta (Haşlanmış)", "2 x Orta Boy (100 g)", 100), ("Sabah Kahvaltısı", "Beyaz Peynir (Tam Yağlı)", "2 x Kibrit Kutusu (60 g)", 60), ("Sabah Kahvaltısı", "Tam Buğday Ekmeği", "3 x İnce Dilim (75 g)", 75), ("Sabah Kahvaltısı", "Tahin", "2 x Yemek Kaşığı (30 g)", 30), ("Sabah Kahvaltısı", "Üzüm Pekmezi", "2 x Yemek Kaşığı (30 g)", 30), ("Ara Öğün (Kuşluk)", "Muz", "1 x Orta Boy (150 g)", 150), ("Ara Öğün (Kuşluk)", "Ceviz İçi", "1 x Avuç (30 g)", 30), ("Öğle Yemeği", "Mercimek Çorbası", "1 x Kepçe (200 ml)", 200), ("Öğle Yemeği", "Izgara Köfte (Dana)", "5 x Köfte Kadar (150 g)", 150), ("Öğle Yemeği", "Bulgur Pilavı", "1.5 x Porsiyon (225 g)", 225), ("Öğle Yemeği", "Ayran", "1 x Su Bardağı (200 ml)", 200), ("Ara Öğün (İkindi)", "Sütlaç (Fırın)", "1 x Kase (200 g)", 200), ("Ara Öğün (İkindi)", "Fındık İçi", "1 x Avuç (30 g)", 30), ("Akşam Yemeği", "Kuru Fasulye (Yemek)", "1 x Porsiyon (200 g)", 200), ("Akşam Yemeği", "Pirinç Pilavı", "1 x Porsiyon (150 g)", 150), ("Akşam Yemeği", "Yoğurt (Tam Yağlı)", "1 x Kase (200 g)", 200), ("Gece Öğünü", "Süt (Tam Yağlı)", "1 x Su Bardağı (200 ml)", 200), ("Gece Öğünü", "Kuru Kayısı", "3 x Adet (45 g)", 45)],
    "Normal Kilolu (Dengeli Akdeniz / TÜBER - ~1950 kkal)": [("Sabah Kahvaltısı", "Yumurta (Haşlanmış)", "1 x Orta Boy (50 g)", 50), ("Sabah Kahvaltısı", "Beyaz Peynir (Yarım Yağlı)", "1 x Kibrit Kutusu (30 g)", 30), ("Sabah Kahvaltısı", "Tam Buğday Ekmeği", "2 x İnce Dilim (50 g)", 50), ("Sabah Kahvaltısı", "Siyah Zeytin", "5 x Adet (15 g)", 15), ("Sabah Kahvaltısı", "Domates (Taze)", "1 x Orta Boy (100 g)", 100), ("Ara Öğün (Kuşluk)", "Elma", "1 x Orta Boy (150 g)", 150), ("Ara Öğün (Kuşluk)", "Badem (Çiğ)", "15 x Adet (15 g)", 15), ("Öğle Yemeği", "Ezogelin Çorbası", "1 x Kepçe (200 ml)", 200), ("Öğle Yemeği", "Tavuk Göğsü (Izgara)", "1 x Porsiyon (120 g)", 120), ("Öğle Yemeği", "Bulgur Pilavı", "1 x Porsiyon (150 g)", 150), ("Öğle Yemeği", "Mevsim Salata (Yağsız)", "1 x Kase (150 g)", 150), ("Ara Öğün (İkindi)", "Yoğurt (Yarım Yağlı)", "1 x Kase (200 g)", 200), ("Ara Öğün (İkindi)", "Ceviz İçi", "3 x Tam Ceviz (15 g)", 15), ("Akşam Yemeği", "Zeytinyağlı Taze Fasulye", "1 x Porsiyon (200 g)", 200), ("Akşam Yemeği", "Tam Buğday Ekmeği", "1 x İnce Dilim (25 g)", 25), ("Akşam Yemeği", "Cacık", "1 x Kase (200 g)", 200), ("Gece Öğünü", "Kefir (Sade)", "1 x Su Bardağı (200 ml)", 200)],
    "Hafif Şişman / Fazla Kilolu (Ilımlı Enerji Kısıtlı - ~1550 kkal)": [("Sabah Kahvaltısı", "Yumurta (Haşlanmış)", "1 x Orta Boy (50 g)", 50), ("Sabah Kahvaltısı", "Lor Peyniri (Tuzsuz)", "2 x Yemek Kaşığı (40 g)", 40), ("Sabah Kahvaltısı", "Tam Buğday Ekmeği", "1 x İnce Dilim (25 g)", 25), ("Sabah Kahvaltısı", "Salatalık", "1 x Orta Boy (100 g)", 100), ("Sabah Kahvaltısı", "Yeşil Zeytin", "5 x Adet (15 g)", 15), ("Ara Öğün (Kuşluk)", "Portakal", "1 x Orta Boy (150 g)", 150), ("Öğle Yemeği", "Sebze Çorbası", "1 x Kepçe (200 ml)", 200), ("Öğle Yemeği", "Izgara Köfte (Dana)", "3 x Köfte Kadar (90 g)", 90), ("Öğle Yemeği", "Mevsim Salata (Yağsız)", "1 x Kase (150 g)", 150), ("Öğle Yemeği", "Ayran", "1 x Su Bardağı (200 ml)", 200), ("Ara Öğün (İkindi)", "Yoğurt (Yarım Yağlı)", "1 x Kase (150 g)", 150), ("Ara Öğün (İkindi)", "Badem (Çiğ)", "10 x Adet (10 g)", 10), ("Akşam Yemeği", "Ispanak Yemeği", "1 x Porsiyon (200 g)", 200), ("Akşam Yemeği", "Tam Buğday Ekmeği", "1 x İnce Dilim (25 g)", 25), ("Akşam Yemeği", "Yoğurt (Yarım Yağlı)", "1 x Kase (150 g)", 150), ("Gece Öğünü", "Kivi", "1 x Orta Boy (100 g)", 100)],
    "Obez (Klinik Zayıflatma & Yüksek Posa/Protein - ~1300 kkal)": [("Sabah Kahvaltısı", "Yumurta (Haşlanmış)", "1 x Orta Boy (50 g)", 50), ("Sabah Kahvaltısı", "Beyaz Peynir (Yarım Yağlı)", "1 x Kibrit Kutusu (30 g)", 30), ("Sabah Kahvaltısı", "Çavdar Ekmeği", "1 x İnce Dilim (25 g)", 25), ("Sabah Kahvaltısı", "Domates (Taze)", "1 x Orta Boy (100 g)", 100), ("Sabah Kahvaltısı", "Yeşil Sivri Biber", "2 x Adet (50 g)", 50), ("Ara Öğün (Kuşluk)", "Elma", "1 x Küçük Boy (100 g)", 100), ("Öğle Yemeği", "Tavuk Göğsü (Izgara)", "1 x Porsiyon (120 g)", 120), ("Öğle Yemeği", "Mevsim Salata (Yağsız)", "1 x Büyük Kase (200 g)", 200), ("Öğle Yemeği", "Zeytinyağı", "1 x Tatlı Kaşığı (5 g)", 5), ("Öğle Yemeği", "Ayran", "1 x Su Bardağı (200 ml)", 200), ("Ara Öğün (İkindi)", "Kefir (Sade)", "1 x Su Bardağı (200 ml)", 200), ("Ara Öğün (İkindi)", "Ceviz İçi", "2 x Tam Ceviz (10 g)", 10), ("Akşam Yemeği", "Kabak Yemeği", "1 x Porsiyon (200 g)", 200), ("Akşam Yemeği", "Yoğurt (Yarım Yağlı)", "1 x Kase (150 g)", 150), ("Akşam Yemeği", "Çavdar Ekmeği", "1 x İnce Dilim (25 g)", 25)]
}

with st.sidebar:
    st.header("🎓 Akademik & Klinik Bilgiler")
    ad = st.text_input("Hazırlayan", "Stj. Dyt. ...")
    bolum = st.text_input("Kurum / Bölüm", "Beslenme ve Diyetetik Bölümü")
    st.divider()
    st.header("🩺 Klinik Tanı & Alerjen Kalkanı")
    klinik_durum = st.selectbox("Klinik Tanı / Özel Durum", ["Sağlıklı / Standart", "Tip 2 Diyabet (CHO Kontrollü)", "Hipertansiyon (DASH Diyeti)", "Demir Eksikliği Anemisi", "Gebelik (2. ve 3. Trimester)", "Emziklilik Dönemi"])
    alerjenler = st.multiselect("Alerjen / İntolerans Kısıtları", ["Gluten (Çölyak)", "Laktoz / Süt Ürünleri", "Kuruyemiş / Yağlı Tohum", "Yumurta"])
    st.divider()
    st.header("👤 Danışan Antropometrisi")
    danisan = st.text_input("Danışan Kodu / Adı", "Vaka Analizi #1")
    cins = st.selectbox("Cinsiyet", ["Kadın", "Erkek"])
    yas = st.number_input("Yaş (yıl)", 1, 120, 25)
    boy = st.number_input("Boy Uzunluğu (cm)", 50, 250, 165)
    kilo = st.number_input("Vücut Ağırlığı (kg)", 10.0, 300.0, 60.0, 0.5)
    pals = {"Yatağa Bağımlı / Hareketsiz (1.2)": 1.2, "Hafif Aktif / Masa Başı (1.375)": 1.375, "Orta Aktif / Düzenli Yürüyüş (1.55)": 1.55, "Çok Aktif / Ağır Egzersiz (1.725)": 1.725}
    pal = pals[st.selectbox("Fiziksel Aktivite Düzeyi (PAL)", list(pals.keys()), index=1)]
    bki = kilo / ((boy / 100) ** 2)
    iva = max((45.5 if cins == "Kadın" else 50.0) + 2.3 * ((boy / 2.54) - 60), 35.0)
    bmh = (10 * kilo) + (6.25 * boy) - (5 * yas) + (-161 if cins == "Kadın" else 5)
    ek_enerji = 350 if klinik_durum == "Gebelik (2. ve 3. Trimester)" else (500 if klinik_durum == "Emziklilik Dönemi" else 0)
    hedef_en = (bmh * pal) + ek_enerji
    st.divider()
    c_m1, c_m2 = st.columns(2)
    c_m1.metric("BKİ (kg/m²)", f"{bki:.1f}")
    c_m2.metric("İdeal Kilo (İVA)", f"{iva:.1f} kg")
    st.caption(f"DSÖ Sınıfı: {bki_yorum(bki)}")
    st.metric("BMH (Mifflin-St Jeor)", f"{bmh:.0f} kkal/gün")
    st.metric("Hedef Enerji (TEG)", f"{hedef_en:.0f} kkal/gün", f"+{ek_enerji} kkal klinik ek" if ek_enerji > 0 else None)

st.title("🥗 Mini BeBiS Akademik & Klinik Pro")
st.caption(f"{bolum} | Hazırlayan: {ad} | Vaka: {danisan} | Klinik Modül: {klinik_durum}")
K = ["Kategori", "Besin Adı", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)", "Su (g)", "Demir (mg)", "Kalsiyum (mg)", "A Vit (µg)", "E Vit (mg)", "B1 Vit (mg)", "B12 Vit (µg)", "C Vit (mg)", "D Vit (µg)"]
KLASOR = os.path.dirname(os.path.abspath(__file__))
F_ANA = os.path.join(KLASOR, "besinler.csv")
F_OZEL = os.path.join(KLASOR, "ozel_besinler.csv")

def hazirla_df(df):
    df = df.iloc[:, :len(K)].copy()
    while len(df.columns) < len(K):
        df[f"ek_{len(df.columns)}"] = 0.0
    df.columns = K
    for col in K[2:]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    return df


def yukle():
    df = pd.read_csv(F_ANA, on_bad_lines="skip") if os.path.exists(F_ANA) else pd.DataFrame([["Meyveler", "Elma", 52, 13.8, 0.3, 0.2, 2.4, 85.6, 0.1, 6, 3, 0.18, 0.02, 0.0, 4.6, 0.0]], columns=K)
    df = hazirla_df(df)
    if os.path.exists(F_OZEL):
        df = pd.concat([df, hazirla_df(pd.read_csv(F_OZEL, on_bad_lines="skip"))], ignore_index=True)
    return df.dropna(subset=["Besin Adı"])

db = yukle()
if "list" not in st.session_state: st.session_state.list = []
if "tarif_malzeme" not in st.session_state: st.session_state.tarif_malzeme = []

t1, t2, t3, t4, t5, t6, t7, t8 = st.tabs(["🍽️ Diyet Planlama & Muadil", "🩺 Paket Diyet Önerici", "📊 TÜBER / DRI & Grafik", "📄 BeBiS Klinik Raporu", "🍲 Fireli Tarif", "🔄 Değişim Listesi", "➕ Yeni Besin", "📚 Veri Tabanı"])

with t1:
    c1, c2, c3 = st.columns([1.5, 1.5, 2.5])
    kat = c1.selectbox("Besin Grubu", ["Tümü"] + sorted(db["Kategori"].dropna().unique().tolist()))
    ogun = c2.selectbox("Öğün", ["Sabah Kahvaltısı", "Ara Öğün (Kuşluk)", "Öğle Yemeği", "Ara Öğün (İkindi)", "Akşam Yemeği", "Gece Öğünü"])
    secenek = db["Besin Adı"].tolist() if kat == "Tümü" else db[db["Kategori"] == kat]["Besin Adı"].tolist()
    besin = c3.selectbox("Besin Seçimi", secenek)
    secili_satir = db[db["Besin Adı"] == besin].iloc[0] if besin else None
    secili_kat = secili_satir["Kategori"] if secili_satir is not None else "Sebzeler"
    
    for u in alerjen_kontrol(besin, secili_kat, alerjenler):
        st.error(u)
        
    kat_olculeri = OLCULER.get(secili_kat, {"Manuel Gram/ml": 1, "1 Porsiyon (100 g)": 100})
    p1, p2, p3, p4 = st.columns([2, 1.2, 1.5, 1])
    olcu_birimi = p1.selectbox("Ölçü Birimi", list(kat_olculeri.keys()))
    birim_gr = kat_olculeri[olcu_birimi]
    adet = p2.number_input("Miktar / Adet", 0.25, 2000.0, 100.0 if olcu_birimi == "Manuel Gram/ml" else 1.0, 0.25)
    toplam_gr = adet * birim_gr
    olcu_metin = f"{toplam_gr:.0f} g" if olcu_birimi == "Manuel Gram/ml" else f"{adet:g} x {olcu_birimi.split(' (')[0]} ({toplam_gr:.0f} g)"
    p3.info(f"Net: {toplam_gr:.1f} g")
    if p4.button("Listeye Ekle", type="primary", use_container_width=True) and besin:
        kayit = {"Öğün": ogun, "Besin": besin, "Kategori": secili_kat, "Ölçü": olcu_metin, "Miktar (g)": round(toplam_gr, 1)}
        for col in K[2:]: kayit[col] = round(float(secili_satir[col]) * (toplam_gr / 100.0), 3 if "B1" in col or "B12" in col or "D Vit" in col else 2)
        st.session_state.list.append(kayit)
        st.rerun()
        
    if st.session_state.list:
        dfp = pd.DataFrame(st.session_state.list)
        st.dataframe(dfp[["Öğün", "Besin", "Ölçü", "Miktar (g)", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)", "Demir (mg)", "Kalsiyum (mg)"]], use_container_width=True)
        
        # Akıllı Klinik Besin Etkileşimi Kontrolü
        for og_adi, grup in dfp.groupby("Öğün"):
            besinler_str = " ".join(grup["Besin"].tolist()).lower()
            demir_var = any(x in besinler_str for x in ["et", "köfte", "biftek", "kıyma", "ciğer", "yumurta", "ıspanak", "mercimek", "fasulye", "nohut", "pekmez"])
            cay_var = "çay" in besinler_str or "kahve" in besinler_str
            sut_var = any(x in besinler_str for x in ["süt", "yoğurt", "ayran", "kefir", "cacık"])
            if demir_var and cay_var:
                st.warning(f"⚠️ **Klinik Besin Etkileşimi ({og_adi}):** Demir içeren besinlerle birlikte çay/kahve tüketimi tanen ve polifenoller nedeniyle demir emilimini %50'ye kadar azaltır. Çay/kahveyi öğünden en az 45 dk sonra öneriniz.")
            if demir_var and sut_var and klinik_durum == "Demir Eksikliği Anemisi":
                st.warning(f"⚠️ **Anemi Protokolü Uyarısı ({og_adi}):** Kalsiyum ve demir emilim yarışına girer; demir kaynağı ana öğünlerde süt/yoğurt yerine C vitamini kaynağı (salata/portakal) tercih ediniz.")
            for _, r in grup.iterrows():
                for u in alerjen_kontrol(r["Besin"], r.get("Kategori", ""), alerjenler):
                    st.error(f"**{og_adi} -> {r['Besin']}:** {u}")

        # Akıllı Muadil Yemek Değiştirici
        with st.expander("🔄 Akıllı Muadil (Alternatif Besin Değiştirici)"):
            m_c1, m_c2, m_c3 = st.columns([2, 2, 1])
            degisecek_idx = m_c1.selectbox("Değiştirilecek Besin", range(len(st.session_state.list)), format_func=lambda i: f"{st.session_state.list[i]['Öğün']} - {st.session_state.list[i]['Besin']} ({st.session_state.list[i]['Enerji (kkal)']:.0f} kkal)")
            secili_item = st.session_state.list[degisecek_idx]
            ayni_kat = db[(db["Kategori"] == secili_item.get("Kategori", "Çorba ve Yemekler")) & (db["Besin Adı"] != secili_item["Besin"])]
            if not ayni_kat.empty:
                yeni_besin_ad = m_c2.selectbox("Kalorisi Eşitlenmiş Muadil Önerisi", ayni_kat["Besin Adı"].tolist())
                if m_c3.button("Değiştir", use_container_width=True):
                    ys = db[db["Besin Adı"] == yeni_besin_ad].iloc[0]
                    hedef_kcal = secili_item["Enerji (kkal)"]
                    yeni_gr = round((hedef_kcal / float(ys["Enerji (kkal)"])) * 100.0, 0) if float(ys["Enerji (kkal)"]) > 0 else 100.0
                    yeni_kayit = {"Öğün": secili_item["Öğün"], "Besin": yeni_besin_ad, "Kategori": ys["Kategori"], "Ölçü": f"Muadil ({yeni_gr:.0f} g)", "Miktar (g)": yeni_gr}
                    for col in K[2:]: yeni_kayit[col] = round(float(ys[col]) * (yeni_gr / 100.0), 3 if "B1" in col or "B12" in col or "D Vit" in col else 2)
                    st.session_state.list[degisecek_idx] = yeni_kayit
                    st.rerun()

        b1, b2, _ = st.columns([1.2, 1.2, 4])
        if b1.button("↩️ Son Ekleneni Sil"): st.session_state.list.pop(); st.rerun()
        if b2.button("🗑️ Listeyi Temizle"): st.session_state.list = []; st.rerun()
        ten, tkh, tpr, tya = dfp["Enerji (kkal)"].sum(), dfp["Karbonhidrat (g)"].sum(), dfp["Protein (g)"].sum(), dfp["Yağ (g)"].sum()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Alınan Enerji", f"{ten:.0f} kkal", f"Hedef: {hedef_en:.0f} kkal")
        m2.metric("Karbonhidrat", f"{tkh:.1f} g", f"%{(tkh*4/ten*100 if ten>0 else 0):.1f}")
        m3.metric("Protein", f"{tpr:.1f} g", f"%{(tpr*4/ten*100 if ten>0 else 0):.1f}")
        m4.metric("Yağ", f"{tya:.1f} g", f"%{(tya*9/ten*100 if ten>0 else 0):.1f}")
with t2:
    st.subheader("🩺 BKİ ve Klinik Duruma Özel Hazır Paket Diyet Şablonları")
    otomatik_idx = 0 if bki < 18.5 else (1 if bki < 25.0 else (2 if bki < 30.0 else 3))
    st.info(f"Danışanın BKİ değeri **{bki:.1f} kg/m² ({bki_yorum(bki)})** olduğu için en uygun paket otomatik seçildi.")
    secili_paket = st.selectbox("Paket Diyet Seçimi:", list(PAKET_MENULER.keys()), index=otomatik_idx)
    st.dataframe(pd.DataFrame(PAKET_MENULER[secili_paket], columns=["Öğün", "Besin Adı", "Ölçü", "Gram"]), use_container_width=True, hide_index=True)
    if st.button("🚀 Bu Paket Diyeti Aktif Listeye Yükle", type="primary"):
        yeni_liste = []
        for og, b_ad, olc, gr in PAKET_MENULER[secili_paket]:
            eslesen = db[db["Besin Adı"] == b_ad]
            if not eslesen.empty:
                s = eslesen.iloc[0]
                kayit = {"Öğün": og, "Besin": b_ad, "Kategori": s["Kategori"], "Ölçü": olc, "Miktar (g)": float(gr)}
                for col in K[2:]: kayit[col] = round(float(s[col]) * (gr / 100.0), 3 if "B1" in col or "B12" in col or "D Vit" in col else 2)
                yeni_liste.append(kayit)
        st.session_state.list = yeni_liste
        st.rerun()

with t3:
    if st.session_state.list:
        dfp, dri = pd.DataFrame(st.session_state.list), getir_dri(cins, yas, klinik_durum)
        ten, tpr = dfp["Enerji (kkal)"].sum(), dfp["Protein (g)"].sum()
        pr_kat = 1.1 if klinik_durum in ["Gebelik (2. ve 3. Trimester)", "Emziklilik Dönemi"] else 0.85
        sat = [{"Besin Öğesi": "Enerji (kkal)", "Alınan": round(ten, 1), "Hedef": round(hedef_en, 1), "Karşılama (%)": round(ten/hedef_en*100, 1)}, {"Besin Öğesi": f"Protein (g) [{pr_kat} g/kg]", "Alınan": round(tpr, 1), "Hedef": round(kilo*pr_kat, 1), "Karşılama (%)": round(tpr/(kilo*pr_kat)*100, 1)}]
        for oge, h_val in dri.items(): sat.append({"Besin Öğesi": oge, "Alınan": round(dfp[oge].sum(), 2), "Hedef": h_val, "Karşılama (%)": round(dfp[oge].sum()/h_val*100, 1)})
        df_a = pd.DataFrame(sat)
        df_a["Durum"] = df_a["Karşılama (%)"].apply(lambda x: "⚠️ Yetersiz" if x < 80 else ("✅ Yeterli" if x <= 120 else "⬆️ Yüksek"))
        c_t, c_g = st.columns([1.3, 1])
        c_t.dataframe(df_a, use_container_width=True, hide_index=True)
        with c_g:
            st.write("**TÜBER / DRI Karşılama Yüzdeleri (%)**")
            st.bar_chart(df_a.set_index("Besin Öğesi")["Karşılama (%)"])
            st.write("**Öğün Bazlı Enerji Dağılımı (kkal)**")
            st.bar_chart(dfp.groupby("Öğün")["Enerji (kkal)"].sum())

with t4:
    if st.session_state.list:
        dfp, dri = pd.DataFrame(st.session_state.list), getir_dri(cins, yas, klinik_durum)
        klinik_not = st.text_area("Klinik Değerlendirme Notu", f"Danışan '{klinik_durum}' protokolü ve {bki_yorum(bki)} sınıfı kapsamında TÜBER 2022 standartlarına göre değerlendirilmiştir.")
        md = [f"# BESLENME VE DİYETETİK KLİNİK RAPORU\n**Hazırlayan:** {ad} ({bolum}) | **Danışan:** {danisan} ({cins}, {yas} yaş) | **Tanı:** {klinik_durum}\n**Boy/Kilo:** {boy} cm / {kilo} kg | **BKİ:** {bki:.1f} kg/m² ({bki_yorum(bki)}) | **İVA:** {iva:.1f} kg | **Hedef Enerji:** {hedef_en:.0f} kkal\n"]
        cols_r = ["Öğün", "Besin", "Ölçü", "Miktar (g)", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)"]
        md.append("| " + " | ".join(cols_r) + " |\n| " + " | ".join(["---"]*len(cols_r)) + " |")
        for _, r in dfp[cols_r].iterrows(): md.append("| " + " | ".join(str(v) for v in r.values) + " |")

        md.append(f"\n**Klinik Not:** {klinik_not}")
        rapor_txt = "\n".join(md)
        c1, c2 = st.columns(2)
        c1.download_button("📄 Klinik Raporu İndir (Yazdır / Kaydet)", rapor_txt.encode("utf-8"), f"{danisan}_Klinik_Rapor.md", "text/markdown", type="primary")
        c2.download_button("📥 Excel (CSV) İndir", dfp.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"), f"{danisan}_Veri.csv", "text/csv")
        st.markdown(rapor_txt)

with t5:
    tc1, tc2, tc3 = st.columns([3, 1.5, 1])
    t_besin = tc1.selectbox("Çiğ Malzeme", db["Besin Adı"].tolist(), key="tb")
    t_gr = tc2.number_input("Çiğ Gram (g)", 0.5, 5000.0, 100.0, 0.5, key="tg")
    if tc3.button("Ekle", type="primary"):
        s = db[db["Besin Adı"] == t_besin].iloc[0]
        row = {"Malzeme": t_besin, "Çiğ Gram": t_gr}
        for col in K[2:]: row[col] = float(s[col]) * (t_gr / 100.0)
        st.session_state.tarif_malzeme.append(row); st.rerun()
    if st.session_state.tarif_malzeme:
        dft = pd.DataFrame(st.session_state.tarif_malzeme)
        st.dataframe(dft[["Malzeme", "Çiğ Gram", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)"]], use_container_width=True)
        pismis_gr = st.number_input("Pişme Sonrası Toplam Ağırlık (g)", 1.0, 20000.0, float(dft["Çiğ Gram"].sum()), 5.0)
        tr_ad = st.text_input("Reçete Adı")
        if st.button("Reçeteyi Kaydet", type="primary") and tr_ad.strip():
            ykayit = pd.DataFrame([["Çorba ve Yemekler", tr_ad.strip()] + [round(dft[col].sum() / pismis_gr * 100.0, 3) for col in K[2:]]], columns=K)
            (pd.concat([hazirla_df(pd.read_csv(F_OZEL, on_bad_lines="skip")), ykayit], ignore_index=True) if os.path.exists(F_OZEL) else ykayit).to_csv(F_OZEL, index=False)
            st.session_state.tarif_malzeme = []; st.rerun()

with t6:
    d1, d2, d3 = st.columns(3)
    sut_y, sut_yy, et = d1.number_input("Süt (Tam Yağlı)", 0.0, 20.0, 0.0, 0.5), d1.number_input("Süt (Yarım Yağlı)", 0.0, 20.0, 0.0, 0.5), d1.number_input("Et / Peynir", 0.0, 20.0, 0.0, 0.5)
    eyg, kuru, sebze = d2.number_input("Ekmek / Tahıl", 0.0, 25.0, 0.0, 0.5), d2.number_input("Kurubaklagil", 0.0, 10.0, 0.0, 0.5), d2.number_input("Sebze", 0.0, 15.0, 0.0, 0.5)
    meyve, yag, seker = d3.number_input("Meyve", 0.0, 15.0, 0.0, 0.5), d3.number_input("Yağ", 0.0, 20.0, 0.0, 0.5), d3.number_input("Şeker / Bal", 0.0, 15.0, 0.0, 0.5)
    d_kh = (sut_y*9)+(sut_yy*9)+(eyg*15)+(kuru*15)+(sebze*6)+(meyve*15)+(seker*10)
    d_pr = (sut_y*6)+(sut_yy*6)+(et*6)+(eyg*2)+(kuru*5)+(sebze*2)
    d_ya = (sut_y*6)+(sut_yy*3)+(et*5)+(yag*5)
    st.metric("Değişim Toplam Enerjisi", f"{(d_kh*4 + d_pr*4 + d_ya*9):.0f} kkal", f"Hedef: {hedef_en:.0f} kkal")

with t7:
    with st.form("f"):
        yk = st.selectbox("Kategori", ["Çorba ve Yemekler", "Et/Yumurta/Balık", "Süt Ürünleri", "Kurubaklagiller", "Ekmek ve Tahıllar", "Sebzeler", "Meyveler", "Yağ ve Kuruyemiş", "Tatlı ve İçecekler"])
        ya = st.text_input("Besin Adı (100 g için)")
        k1, k2, k3, k4 = st.columns(4)
        yen, ykh, ypr, yya = k1.number_input("Enerji", 0.0), k2.number_input("CHO", 0.0), k3.number_input("Protein", 0.0), k4.number_input("Yağ", 0.0)
        if st.form_submit_button("Kalıcı Kaydet", type="primary") and ya.strip():
            ykayit = pd.DataFrame([[yk, ya.strip().replace(",", " -"), yen, ykh, ypr, yya, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], columns=K)
            (pd.concat([hazirla_df(pd.read_csv(F_OZEL, on_bad_lines="skip")), ykayit], ignore_index=True) if os.path.exists(F_OZEL) else ykayit).to_csv(F_OZEL, index=False)
            st.rerun()

with t8:
    ara = st.text_input("Veri Tabanında Besin Ara...")
    st.dataframe(db[db["Besin Adı"].str.contains(ara, case=False, na=False)] if ara else db, use_container_width=True)
