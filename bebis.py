import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Mini BeBiS Akademik Pro", page_icon="🥗", layout="wide")

def getir_dri(cins, yas):
    if yas < 19:
        return {"Lif (g)": 26.0, "Su (g)": 2100.0, "Demir (mg)": 15.0 if cins=="Kadın" else 11.0, "Kalsiyum (mg)": 1300.0, "A Vit (µg)": 700.0 if cins=="Kadın" else 900.0, "E Vit (mg)": 15.0, "B1 Vit (mg)": 1.0 if cins=="Kadın" else 1.2, "B12 Vit (µg)": 2.4, "C Vit (mg)": 65.0 if cins=="Kadın" else 75.0, "D Vit (µg)": 15.0}
    elif yas <= 50:
        return {"Lif (g)": 25.0 if cins=="Kadın" else 38.0, "Su (g)": 2700.0 if cins=="Kadın" else 3700.0, "Demir (mg)": 18.0 if cins=="Kadın" else 8.0, "Kalsiyum (mg)": 1000.0, "A Vit (µg)": 700.0 if cins=="Kadın" else 900.0, "E Vit (mg)": 15.0, "B1 Vit (mg)": 1.1 if cins=="Kadın" else 1.2, "B12 Vit (µg)": 2.4, "C Vit (mg)": 75.0 if cins=="Kadın" else 90.0, "D Vit (µg)": 15.0}
    else:
        return {"Lif (g)": 21.0 if cins=="Kadın" else 30.0, "Su (g)": 2700.0 if cins=="Kadın" else 3700.0, "Demir (mg)": 8.0, "Kalsiyum (mg)": 1200.0, "A Vit (µg)": 700.0 if cins=="Kadın" else 900.0, "E Vit (mg)": 15.0, "B1 Vit (mg)": 1.1 if cins=="Kadın" else 1.2, "B12 Vit (µg)": 2.4, "C Vit (mg)": 75.0 if cins=="Kadın" else 90.0, "D Vit (µg)": 20.0}

def bki_yorum(bki):
    if bki < 18.5: return "Zayıf (DSÖ)"
    elif bki < 25.0: return "Normal Kilolu (DSÖ)"
    elif bki < 30.0: return "Hafif Şişman / Fazla Kilolu (DSÖ)"
    else: return "Obez (DSÖ)"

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

with st.sidebar:
    st.header("🎓 Akademik & Klinik Bilgiler")
    ad = st.text_input("Hazırlayan", "Stj. Dyt. ...")
    bolum = st.text_input("Kurum / Bölüm", "Beslenme ve Diyetetik Bölümü")
    st.divider()
    st.header("👤 Danışan Antropometrisi")
    danisan = st.text_input("Danışan Kodu / Adı", "Vaka Analizi #1")
    cins = st.selectbox("Cinsiyet", ["Kadın", "Erkek"])
    yas = st.number_input("Yaş (yıl)", 1, 120, 25)
    boy = st.number_input("Boy Uzunluğu (cm)", 50, 250, 165)
    kilo = st.number_input("Vücut Ağırlığı (kg)", 10.0, 300.0, 60.0, 0.5)
    pals = {
        "Yatağa Bağımlı / Hareketsiz (1.2)": 1.2,
        "Hafif Aktif / Masa Başı (1.375)": 1.375,
        "Orta Aktif / Düzenli Yürüyüş (1.55)": 1.55,
        "Çok Aktif / Ağır Egzersiz (1.725)": 1.725
    }
    pal = pals[st.selectbox("Fiziksel Aktivite Düzeyi (PAL)", list(pals.keys()), index=1)]
    bki = kilo / ((boy / 100) ** 2)
    iva = (45.5 if cins == "Kadın" else 50.0) + 2.3 * ((boy / 2.54) - 60)
    iva = max(iva, 35.0)
    bmh = (10 * kilo) + (6.25 * boy) - (5 * yas) + (-161 if cins == "Kadın" else 5)
    hedef_en = bmh * pal
    st.divider()
    c_m1, c_m2 = st.columns(2)
    c_m1.metric("BKİ (kg/m²)", f"{bki:.1f}")
    c_m2.metric("İdeal Kilo (İVA)", f"{iva:.1f} kg")
    st.caption(f"DSÖ Sınıfı: {bki_yorum(bki)}")
    st.metric("BMH (Mifflin-St Jeor)", f"{bmh:.0f} kkal/gün")
    st.metric("Toplam Enerji Gereksinimi (TEG)", f"{hedef_en:.0f} kkal/gün")

st.title("🥗 Mini BeBiS Akademik & Klinik Pro")
st.caption(f"{bolum} | Hazırlayan: {ad} | Aktif Vaka: {danisan} | Referans: TÜBER & TürKomp")

K = ["Kategori", "Besin Adı", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)", "Su (g)", "Demir (mg)", "Kalsiyum (mg)", "A Vit (µg)", "E Vit (mg)", "B1 Vit (mg)", "B12 Vit (µg)", "C Vit (mg)", "D Vit (µg)"]
KLASOR = os.path.dirname(os.path.abspath(__file__))
F_ANA = os.path.join(KLASOR, "besinler.csv")
F_OZEL = os.path.join(KLASOR, "ozel_besinler.csv")

def hazirla_df(df):
    for col in K:
        if col not in df.columns:
            df[col] = 0.0
    for col in K[2:]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    return df[K]

def yukle():
    if os.path.exists(F_ANA):
        df = pd.read_csv(F_ANA, on_bad_lines="skip")
    else:
        df = pd.DataFrame([["Meyveler", "Elma", 52, 13.8, 0.3, 0.2, 2.4, 85.6, 0.1, 6, 3, 0.18, 0.02, 0.0, 4.6, 0.0]], columns=K)
    df = hazirla_df(df)
    if os.path.exists(F_OZEL):
        df_oz = hazirla_df(pd.read_csv(F_OZEL, on_bad_lines="skip"))
        df = pd.concat([df, df_oz], ignore_index=True)
    return df.dropna(subset=["Besin Adı"])

db = yukle()
if "list" not in st.session_state: st.session_state.list = []
if "tarif_malzeme" not in st.session_state: st.session_state.tarif_malzeme = []

t1, t2, t3, t4, t5, t6, t7 = st.tabs([
    "🍽️ Diyet Planlama",
    "📊 TÜBER / DRI Karşılama Analizi",
    "📄 BeBiS Klinik Raporu",
    "🍲 Pişirme Fireli Tarif Oluşturucu",
    "🔄 Değişim Listesi",
    "➕ Yeni Besin Ekle",
    "📚 Veri Tabanı & Metodoloji"
])

with t1:
    st.subheader("Öğün ve Porsiyon Bazlı Besin Girişi")
    c1, c2, c3 = st.columns([1.5, 1.5, 2.5])
    kat = c1.selectbox("Besin Grubu", ["Tümü"] + sorted(db["Kategori"].dropna().unique().tolist()))
    ogun = c2.selectbox("Öğün", ["Sabah Kahvaltısı", "Ara Öğün (Kuşluk)", "Öğle Yemeği", "Ara Öğün (İkindi)", "Akşam Yemeği", "Gece Öğünü"])
    secenek = db["Besin Adı"].tolist() if kat == "Tümü" else db[db["Kategori"] == kat]["Besin Adı"].tolist()
    besin = c3.selectbox("Besin Seçimi", secenek)
    secili_satir = db[db["Besin Adı"] == besin].iloc[0] if besin else None
    secili_kat = secili_satir["Kategori"] if secili_satir is not None else "Sebzeler"
    kat_olculeri = OLCULER.get(secili_kat, {"Manuel Gram/ml": 1, "1 Porsiyon (100 g)": 100})
    p1, p2, p3, p4 = st.columns([2, 1.2, 1.5, 1])
    olcu_birimi = p1.selectbox("Ölçü Birimi (Ev Ölçüsü)", list(kat_olculeri.keys()))
    birim_gr = kat_olculeri[olcu_birimi]
    if olcu_birimi == "Manuel Gram/ml":
        adet = p2.number_input("Miktar (g / ml)", 0.5, 2000.0, 100.0, 0.5)
        toplam_gr = adet
        olcu_metin = f"{toplam_gr:.0f} g"
    else:
        adet = p2.number_input("Adet / Ölçü Miktarı", 0.25, 20.0, 1.0, 0.25)
        toplam_gr = adet * birim_gr
        olcu_metin = f"{adet:g} x {olcu_birimi.split(' (')[0]} ({toplam_gr:.0f} g)"
    p3.info(f"Net Ağırlık: {toplam_gr:.1f} g")
    p4.write("")
    p4.write("")
    if p4.button("Listeye Ekle", type="primary", use_container_width=True) and besin:
        o = toplam_gr / 100.0
        kayit = {"Öğün": ogun, "Besin": besin, "Ölçü": olcu_metin, "Miktar (g)": round(toplam_gr, 1)}
        for col in K[2:]:
            kayit[col] = round(float(secili_satir[col]) * o, 3 if "B1" in col or "B12" in col or "D Vit" in col else 2)
        st.session_state.list.append(kayit)
        st.rerun()
    if st.session_state.list:
        dfp = pd.DataFrame(st.session_state.list)
        st.dataframe(dfp[["Öğün", "Besin", "Ölçü", "Miktar (g)", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)", "Demir (mg)", "Kalsiyum (mg)"]], use_container_width=True)
        b1, b2, _ = st.columns([1.2, 1.2, 4])
        if b1.button("↩️ Son Ekleneni Sil"):
            st.session_state.list.pop()
            st.rerun()
        if b2.button("🗑️ Tüm Listeyi Temizle"):
            st.session_state.list = []
            st.rerun()
        st.divider()
        ten = dfp["Enerji (kkal)"].sum()
        tkh = dfp["Karbonhidrat (g)"].sum()
        tpr = dfp["Protein (g)"].sum()
        tya = dfp["Yağ (g)"].sum()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Alınan Enerji", f"{ten:.0f} kkal", f"Hedef: {hedef_en:.0f} kkal (%{(ten/hedef_en*100 if hedef_en>0 else 0):.0f})")
        m2.metric("Karbonhidrat (CHO)", f"{tkh:.1f} g", f"Enerjiden %{(tkh*4/ten*100 if ten>0 else 0):.1f} (Ref: %45-60)")
        m3.metric("Protein", f"{tpr:.1f} g", f"Enerjiden %{(tpr*4/ten*100 if ten>0 else 0):.1f} ({tpr/kilo:.2f} g/kg)")
        m4.metric("Yağ", f"{tya:.1f} g", f"Enerjiden %{(tya*9/ten*100 if ten>0 else 0):.1f} (Ref: %20-35)")
    else:
        st.info("Diyet analizine başlamak için yukarıdan öğün ve besin seçerek ekleyiniz.")

with t2:
    st.subheader(f"📊 {danisan} — Günlük Gereksinim (TÜBER / DRI) Karşılama Analizi")
    if st.session_state.list:
        dfp = pd.DataFrame(st.session_state.list)
        dri = getir_dri(cins, yas)
        analiz_satirlari = []
        ten = dfp["Enerji (kkal)"].sum()
        tpr = dfp["Protein (g)"].sum()
        hedef_pr = kilo * 0.85
        analiz_satirlari.append({"Besin Öğesi": "Enerji (kkal)", "Alınan Miktar": round(ten, 1), "TÜBER/DRI Hedefi": round(hedef_en, 1), "Karşılama (%)": round(ten/hedef_en*100, 1)})
        analiz_satirlari.append({"Besin Öğesi": "Protein (g) [0.85 g/kg]", "Alınan Miktar": round(tpr, 1), "TÜBER/DRI Hedefi": round(hedef_pr, 1), "Karşılama (%)": round(tpr/hedef_pr*100, 1)})
        for oge, hedef_val in dri.items():
            alinan = dfp[oge].sum() if oge in dfp.columns else 0.0
            yuzde = (alinan / hedef_val * 100) if hedef_val > 0 else 0.0
            analiz_satirlari.append({"Besin Öğesi": oge, "Alınan Miktar": round(alinan, 2), "TÜBER/DRI Hedefi": hedef_val, "Karşılama (%)": round(yuzde, 1)})
        df_analiz = pd.DataFrame(analiz_satirlari)
        df_analiz["Klinik Durum"] = df_analiz["Karşılama (%)"].apply(lambda x: "⚠️ Yetersiz (<%80)" if x < 80 else ("✅ Yeterli (%80-%120)" if x <= 120 else "⬆️ Yüksek (>%120)"))
        col_tab, col_graf = st.columns([1.3, 1])
        with col_tab:
            st.dataframe(df_analiz, use_container_width=True, hide_index=True)
        with col_graf:
            st.write("Gereksinim Karşılama Yüzdeleri (%)")
            st.bar_chart(df_analiz.set_index("Besin Öğesi")["Karşılama (%)"])
    else:
        st.warning("Karşılama analizi için önce 'Diyet Planlama' sekmesinden besin ekleyiniz.")

with t3:
    if st.session_state.list:
        dfp = pd.DataFrame(st.session_state.list)
        klinik_not = st.text_area("Diyetisyen / Klinik Değerlendirme Notu (PDF Raporda Görünür)", "Danışanın antropometrik ölçümleri ve günlük enerji-besin öğesi gereksinimleri TÜBER 2022 referans değerlerine göre değerlendirilmiştir.")
        ogun_sirasi = ["Sabah Kahvaltısı", "Ara Öğün (Kuşluk)", "Öğle Yemeği", "Ara Öğün (İkindi)", "Akşam Yemeği", "Gece Öğünü"]
        ten = dfp["Enerji (kkal)"].sum()
        tkh = dfp["Karbonhidrat (g)"].sum()
        tpr = dfp["Protein (g)"].sum()
        tya = dfp["Yağ (g)"].sum()
        dri = getir_dri(cins, yas)
        
        h = []
        h.append("<div style='font-family:Arial,sans-serif; padding:25px; background:white; color:black; border:1px solid #ccc;'>")
        h.append("<h2 style='text-align:center; border-bottom:2px solid #2c3e50; padding-bottom:10px; color:#2c3e50;'>BESLENME VE DİYETETİK KLİNİK ANALİZ RAPORU</h2>")
        h.append("<p style='text-align:center; font-size:12px; color:#555;'>Mini BeBiS Akademik Pro | Referans Veri Tabanı: TürKomp & TÜBER 2022</p>")
        h.append("<table style='width:100%; background:#f8f9fa; border-collapse:collapse; font-size:13px; margin-bottom:15px;'>")
        h.append(f"<tr><td style='padding:6px; border:1px solid #ddd;'><b>Hazırlayan:</b> {ad}</td><td style='padding:6px; border:1px solid #ddd;'><b>Kurum:</b> {bolum}</td></tr>")
        h.append(f"<tr><td style='padding:6px; border:1px solid #ddd;'><b>Danışan:</b> {danisan} ({cins}, {yas} yaş)</td><td style='padding:6px; border:1px solid #ddd;'><b>Boy / Kilo:</b> {boy} cm / {kilo} kg</td></tr>")
        h.append(f"<tr><td style='padding:6px; border:1px solid #ddd;'><b>BKİ:</b> {bki:.1f} kg/m² ({bki_yorum(bki)})</td><td style='padding:6px; border:1px solid #ddd;'><b>İdeal Kilo (İVA):</b> {iva:.1f} kg | <b>BMH:</b> {bmh:.0f} kkal</td></tr></table>")
        
        h.append("<table style='width:100%; border-collapse:collapse; font-size:12px;'>")
        h.append("<tr style='background:#2c3e50; color:white; text-align:left;'><th style='padding:6px;'>Besin Adı</th><th>Porsiyon / Ölçü</th><th>Gram</th><th>Enerji (kkal)</th><th>CHO (g)</th><th>Protein (g)</th><th>Yağ (g)</th><th>Lif (g)</th></tr>")
        for og in ogun_sirasi:
            alt = dfp[dfp["Öğün"] == og]
            if not alt.empty:
                h.append(f"<tr><td colspan='8' style='padding-top:12px; font-size:14px; font-weight:bold; border-bottom:1px solid #888; color:#1a472a;'>{og}</td></tr>")
                for _, r in alt.iterrows():
                    h.append(f"<tr style='border-bottom:1px solid #eee;'><td style='padding:4px;'>{r['Besin']}</td><td>{r['Ölçü']}</td><td>{r['Miktar (g)']:.0f}</td><td>{r['Enerji (kkal)']:.0f}</td><td>{r['Karbonhidrat (g)']:.2f}</td><td>{r['Protein (g)']:.2f}</td><td>{r['Yağ (g)']:.2f}</td><td>{r['Lif (g)']:.2f}</td></tr>")
                h.append(f"<tr style='background:#f4f4f4; font-weight:bold; border-top:1px solid #666;'><td>Öğün Toplamı</td><td></td><td>{alt['Miktar (g)'].sum():.0f}</td><td>{alt['Enerji (kkal)'].sum():.0f}</td><td>{alt['Karbonhidrat (g)'].sum():.2f}</td><td>{alt['Protein (g)'].sum():.2f}</td><td>{alt['Yağ (g)'].sum():.2f}</td><td>{alt['Lif (g)'].sum():.2f}</td></tr>")
        
        h.append("</table><br><h3 style='border-bottom:2px solid #2c3e50; color:#2c3e50;'>Günlük Makro ve Mikro Besin Öğesi Analizi (TÜBER Kıyaslamalı)</h3>")
        h.append("<table style='width:100%; border-collapse:collapse; font-size:12px;'>")
        h.append("<tr style='background:#2c3e50; color:white; text-align:left;'><th style='padding:6px;'>Besin Öğesi</th><th>Analiz Edilen</th><th>Günlük Hedef (TÜBER/DRI)</th><th>Karşılama Oranı</th></tr>")
        h.append(f"<tr style='border-bottom:1px solid #ddd;'><td style='padding:4px;'><b>Enerji (kkal)</b></td><td><b>{ten:.0f} kkal</b></td><td>{hedef_en:.0f} kkal</td><td><b>%{(ten/hedef_en*100 if hedef_en>0 else 0):.1f}</b></td></tr>")
        h.append(f"<tr style='border-bottom:1px solid #ddd;'><td style='padding:4px;'>Karbonhidrat (g)</td><td>{tkh:.2f} g (Enerjinin %{(tkh*4/ten*100 if ten>0 else 0):.1f}'i)</td><td>Enerjinin %45 - %60'ı</td><td>-</td></tr>")
        h.append(f"<tr style='border-bottom:1px solid #ddd;'><td style='padding:4px;'>Protein (g)</td><td>{tpr:.2f} g ({tpr/kilo:.2f} g/kg)</td><td>{kilo*0.85:.1f} g (0.85 g/kg)</td><td>%{(tpr/(kilo*0.85)*100):.1f}</td></tr>")
        h.append(f"<tr style='border-bottom:1px solid #ddd;'><td style='padding:4px;'>Yağ (g)</td><td>{tya:.2f} g (Enerjinin %{(tya*9/ten*100 if ten>0 else 0):.1f}'i)</td><td>Enerjinin %20 - %35'i</td><td>-</td></tr>")
        for oge, hedef_val in dri.items():
            val = dfp[oge].sum()
            h.append(f"<tr style='border-bottom:1px solid #eee;'><td style='padding:4px;'>{oge}</td><td>{val:.2f}</td><td>{hedef_val}</td><td>%{(val/hedef_val*100):.1f}</td></tr>")
        h.append(f"</table><div style='margin-top:15px; padding:10px; background:#f9f9f9; border-left:4px solid #2c3e50; font-size:12px;'><b>Klinik Değerlendirme / Diyetisyen Notu:</b><br>{klinik_not}</div></div>")
        
        rapor_html = "\n".join(h)
        c_dl1, c_dl2 = st.columns(2)
        c_dl1.download_button("🖨️ BeBiS Raporunu İndir (Yazdır / PDF Kaydet)", rapor_html.encode("utf-8"), f"{danisan}_BeBiS_Raporu.html", "text/html", type="primary")
        c_dl2.download_button("📥 Ham Veriyi Excel (CSV) İndir", dfp.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"), f"{danisan}_Veri.csv", "text/csv")
        st.markdown(rapor_html, unsafe_allow_html=True)
    else:
        st.info("Rapor oluşturmak için önce 'Diyet Planlama' sekmesinden besin ekleyiniz.")

with t4:
    st.subheader("🍲 Pişirme Sonrası Net Ağırlık (Fire / Su Çekme) Hesaplı Tarif Oluşturucu")
    st.caption("Kuru baklagil ve tahılların pişerken su çekmesi veya etlerin su kaybetmesi sonucu değişen 100g besin değerlerini bilimsel olarak hesaplar.")
    tc1, tc2, tc3 = st.columns([3, 1.5, 1])
    t_besin = tc1.selectbox("Çiğ Malzeme Seç", db["Besin Adı"].tolist(), key="tb")
    t_gr = tc2.number_input("Çiğ Gramaj (g)", 0.5, 5000.0, 100.0, 0.5, key="tg")
    tc3.write("")
    tc3.write("")
    if tc3.button("Malzeme Ekle", type="primary"):
        s = db[db["Besin Adı"] == t_besin].iloc[0]
        o = t_gr / 100.0
        row = {"Malzeme": t_besin, "Çiğ Gram": t_gr}
        for col in K[2:]:
            row[col] = float(s[col]) * o
        st.session_state.tarif_malzeme.append(row)
        st.rerun()
    if st.session_state.tarif_malzeme:
        dft = pd.DataFrame(st.session_state.tarif_malzeme)
        st.dataframe(dft[["Malzeme", "Çiğ Gram", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)"]], use_container_width=True)
        cig_top = dft["Çiğ Gram"].sum()
        p_col1, p_col2 = st.columns(2)
        pismis_gr = p_col1.number_input("Pişme Sonrası Toplam Yemek Ağırlığı (g)", 1.0, 20000.0, float(cig_top), 5.0)
        fire_orani = ((pismis_gr - cig_top) / cig_top) * 100
        p_col2.metric("Ağırlık Değişimi (Fire / Su Çekme)", f"{pismis_gr:.0f} g", f"%{fire_orani:+.1f}")
        tr_ad = st.text_input("Reçete / Yemek Adı (Örn: Zeytinyağlı Barbunya - Standart Reçete)")
        c_tr1, c_tr2 = st.columns([2, 1])
        if c_tr1.button("Reçeteyi 100g Pişmiş Değerleriyle Veri Tabanına Kaydet", type="primary") and tr_ad.strip():
            yeni_r = ["Çorba ve Yemekler", tr_ad.strip()] + [round(dft[col].sum() / pismis_gr * 100.0, 3) for col in K[2:]]
            ykayit = pd.DataFrame([yeni_r], columns=K)
            (pd.concat([hazirla_df(pd.read_csv(F_OZEL, on_bad_lines="skip")), ykayit], ignore_index=True) if os.path.exists(F_OZEL) else ykayit).to_csv(F_OZEL, index=False)
            st.session_state.tarif_malzeme = []
            st.success(f"'{tr_ad}' reçetesi pişme sonrası 100g değerleriyle kalıcı olarak kaydedildi!")
            st.rerun()
        if c_tr2.button("Malzemeleri Temizle"):
            st.session_state.tarif_malzeme = []
            st.rerun()

with t5:
    st.subheader("🔄 Türkiye'ye Özgü Besin Değişim Listeleri Hesaplayıcı")
    d1, d2, d3 = st.columns(3)
    sut_y = d1.number_input("Süt / Yoğurt (Tam Yağlı)", 0.0, 20.0, 0.0, 0.5)
    sut_yy = d1.number_input("Süt / Yoğurt (Yarım Yağlı)", 0.0, 20.0, 0.0, 0.5)
    et = d1.number_input("Et / Peynir / Yumurta", 0.0, 20.0, 0.0, 0.5)
    eyg = d2.number_input("Ekmek / Tahıl (EYG)", 0.0, 25.0, 0.0, 0.5)
    kuru = d2.number_input("Kurubaklagil", 0.0, 10.0, 0.0, 0.5)
    sebze = d2.number_input("Sebze", 0.0, 15.0, 0.0, 0.5)
    meyve = d3.number_input("Meyve", 0.0, 15.0, 0.0, 0.5)
    yag = d3.number_input("Yağ / Kuruyemiş", 0.0, 20.0, 0.0, 0.5)
    seker = d3.number_input("Şeker / Bal / Pekmez", 0.0, 15.0, 0.0, 0.5)
    d_kh = (sut_y * 9) + (sut_yy * 9) + (eyg * 15) + (kuru * 15) + (sebze * 6) + (meyve * 15) + (seker * 10)
    d_pr = (sut_y * 6) + (sut_yy * 6) + (et * 6) + (eyg * 2) + (kuru * 5) + (sebze * 2)
    d_ya = (sut_y * 6) + (sut_yy * 3) + (et * 5) + (yag * 5)
    d_en = (d_kh * 4) + (d_pr * 4) + (d_ya * 9)
    st.divider()
    x1, x2, x3, x4 = st.columns(4)
    x1.metric("Değişim Enerjisi", f"{d_en:.0f} kkal", f"Hedef: {hedef_en:.0f} kkal")
    x2.metric("Karbonhidrat", f"{d_kh:.0f} g", f"%{(d_kh*4/d_en*100 if d_en>0 else 0):.1f}")
    x3.metric("Protein", f"{d_pr:.0f} g", f"%{(d_pr*4/d_en*100 if d_en>0 else 0):.1f}")
    x4.metric("Yağ", f"{d_ya:.0f} g", f"%{(d_ya*9/d_en*100 if d_en>0 else 0):.1f}")

with t6:
    st.subheader("➕ Veri Tabanına Yeni Besin / Analiz Ekleme (100 g Bazlı)")
    with st.form("f"):
        a1, a2 = st.columns(2)
        yk = a1.selectbox("Kategori", ["Çorba ve Yemekler", "Et/Yumurta/Balık", "Süt Ürünleri", "Kurubaklagiller", "Ekmek ve Tahıllar", "Sebzeler", "Meyveler", "Yağ ve Kuruyemiş", "Tatlı ve İçecekler"])
        ya = a2.text_input("Besin Adı (100 g için)")
        k1, k2, k3, k4 = st.columns(4)
        yen = k1.number_input("Enerji (kkal)", 0.0)
        ykh = k2.number_input("Karbonhidrat (g)", 0.0)
        ypr = k3.number_input("Protein (g)", 0.0)
        yya = k4.number_input("Yağ (g)", 0.0)
        k5, k6, k7, k8 = st.columns(4)
        yli = k5.number_input("Lif (g)", 0.0)
        ysu = k6.number_input("Su (g)", 0.0)
        yfe = k7.number_input("Demir (mg)", 0.0)
        yca = k8.number_input("Kalsiyum (mg)", 0.0)
        k9, k10, k11, k12 = st.columns(4)
        ya_v = k9.number_input("A Vit (µg)", 0.0)
        ye_v = k10.number_input("E Vit (mg)", 0.0)
        yb1 = k11.number_input("B1 Vit (mg)", 0.0)
        yb12 = k12.number_input("B12 Vit (µg)", 0.0)
        k13, k14 = st.columns(2)
        yc_v = k13.number_input("C Vit (mg)", 0.0)
        yd_v = k14.number_input("D Vit (µg)", 0.0)
        if st.form_submit_button("Kalıcı Kaydet", type="primary") and ya.strip():
            ykayit = pd.DataFrame([[yk, ya.strip().replace(",", " -"), yen, ykh, ypr, yya, yli, ysu, yfe, yca, ya_v, ye_v, yb1, yb12, yc_v, yd_v]], columns=K)
            (pd.concat([hazirla_df(pd.read_csv(F_OZEL, on_bad_lines="skip")), ykayit], ignore_index=True) if os.path.exists(F_OZEL) else ykayit).to_csv(F_OZEL, index=False)
            st.success(f"'{ya}' başarıyla kaydedildi!")
            st.rerun()

with t7:
    st.subheader("📚 Besin Bileşimi Veri Tabanı ve Akademik Metodoloji")
    with st.expander("📖 Bilimsel Kaynakça ve Hesaplama Formülleri (Akademik Bilgi)", expanded=True):
        st.markdown("- Besin Bileşimi Veri Tabanı: Tüm değerler 100 gram yenilebilir kısım baz alınarak TürKomp (Ulusal Gıda Kompozisyon Veri Tabanı) ve USDA FoodData Central referanslarıyla uyumlu olarak yapılandırılmıştır.")
        st.markdown("- Bazal Metabolizma Hızı (BMH): Klinik pratikte en yüksek doğruluk oranına sahip Mifflin-St Jeor (1990) denklemi kullanılmıştır.")
        st.markdown("- İdeal Vücut Ağırlığı (İVA): Devine (1974) formülü ile hesaplanmaktadır.")
        st.markdown("- Besin Öğesi Gereksinimleri: Türkiye Beslenme Rehberi (TÜBER 2022) ve DRI (Dietary Reference Intakes) yaş ve cinsiyet spesifik referans değerleri esas alınmıştır.")
    ara = st.text_input("Veri Tabanında Besin Ara...")
    st.dataframe(db[db["Besin Adı"].str.contains(ara, case=False, na=False)] if ara else db, use_container_width=True)
