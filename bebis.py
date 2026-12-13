import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Mini BeBiS Pro", page_icon="🥗", layout="wide")

with st.sidebar:
    st.header("🎓 Hazırlayan Bilgileri")
    ad = st.text_input("Adı Soyadı", "Stj. Dyt. ...")
    bolum = st.text_input("Üniversite / Bölüm", "Beslenme ve Diyetetik Bölümü")
    st.divider()
    st.header("👤 Danışan Profili")
    danisan = st.text_input("Danışan / Vaka", "Vaka #1")
    cins = st.selectbox("Cinsiyet", ["Kadın", "Erkek"])
    yas = st.number_input("Yaş", 1, 120, 25)
    boy = st.number_input("Boy (cm)", 50, 250, 165)
    kilo = st.number_input("Ağırlık (kg)", 10.0, 300.0, 60.0, 0.5)
    pals = {"Hareketsiz (1.2)": 1.2, "Hafif Aktif (1.375)": 1.375, "Orta Aktif (1.55)": 1.55, "Çok Aktif (1.725)": 1.725}
    pal = pals[st.selectbox("Aktivite (PAL)", list(pals.keys()), index=1)]
    bki = kilo / ((boy / 100) ** 2)
    bmh = (10 * kilo) + (6.25 * boy) - (5 * yas) + (-161 if cins == "Kadın" else 5)
    hedef_en = bmh * pal
    st.divider()
    st.metric("BKİ (kg/m²)", f"{bki:.1f}")
    st.metric("BMH (Mifflin-St Jeor)", f"{bmh:.0f} kkal")
    st.metric("Günlük Enerji İhtiyacı", f"{hedef_en:.0f} kkal")

st.title(f"🥗 {ad} — Mini BeBiS Pro")
st.caption(f"{bolum} | Aktif Dosya: **{danisan}**")

K = ["Kategori", "Besin Adı", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)", "Su (g)", "Demir (mg)", "Kalsiyum (mg)", "A Vit (µg)", "E Vit (mg)", "B1 Vit (mg)", "B12 Vit (µg)", "C Vit (mg)", "D Vit (µg)"]
KLASOR = os.path.dirname(os.path.abspath(__file__))
F_ANA = os.path.join(KLASOR, "besinler.csv")
F_OZEL = os.path.join(KLASOR, "ozel_besinler.csv")

MIKRO_VARSAYILAN = {
    "Süt Ürünleri": (87.0, 45.0, 0.1, 0.04, 0.45, 0.05),
    "Et/Yumurta/Balık": (65.0, 15.0, 0.5, 0.12, 2.40, 0.80),
    "Kurubaklagiller": (68.0, 2.0, 0.4, 0.18, 0.00, 0.00),
    "Ekmek ve Tahıllar": (35.0, 0.0, 0.4, 0.15, 0.00, 0.00),
    "Çorba ve Yemekler": (78.0, 65.0, 1.2, 0.08, 0.35, 0.00),
    "Sebzeler": (91.0, 180.0, 0.6, 0.06, 0.00, 0.00),
    "Meyveler": (84.0, 35.0, 0.4, 0.04, 0.00, 0.00),
    "Yağ ve Kuruyemiş": (8.0, 15.0, 8.5, 0.22, 0.00, 0.00),
    "Tatlı ve İçecekler": (45.0, 10.0, 0.2, 0.02, 0.05, 0.00)
}

def tamamla(df):
    for col in K:
        if col not in df.columns:
            df[col] = 0.0
    for idx, row in df.iterrows():
        if float(row.get("Su (g)", 0)) == 0 and float(row.get("A Vit (µg)", 0)) == 0:
            v = MIKRO_VARSAYILAN.get(row["Kategori"], (50.0, 10.0, 0.3, 0.05, 0.0, 0.0))
            df.at[idx, "Su (g)"], df.at[idx, "A Vit (µg)"], df.at[idx, "E Vit (mg)"] = v[0], v[1], v[2]
            df.at[idx, "B1 Vit (mg)"], df.at[idx, "B12 Vit (µg)"], df.at[idx, "D Vit (µg)"] = v[3], v[4], v[5]
    return df[K]

def yukle():
    if os.path.exists(F_ANA):
        df = pd.read_csv(F_ANA, on_bad_lines="skip")
    else:
        df = pd.DataFrame([["Meyveler", "Elma", 52, 13.8, 0.3, 0.2, 2.4, 85.6, 0.1, 6, 3, 0.18, 0.02, 0.0, 4.6, 0.0]], columns=K)
    df = tamamla(df)
    if os.path.exists(F_OZEL):
        df_oz = tamamla(pd.read_csv(F_OZEL, on_bad_lines="skip"))
        df = pd.concat([df, df_oz], ignore_index=True)
    return df.dropna(subset=["Besin Adı"])

db = yukle()
if "list" not in st.session_state: st.session_state.list = []
if "tarif_malzeme" not in st.session_state: st.session_state.tarif_malzeme = []
t1, t2, t3, t4, t5, t6 = st.tabs(["🍽️ Diyet Planlama", "📄 BeBiS Raporu (PDF)", "🍲 Tarif Oluştur", "🔄 Değişim Listesi", "➕ Yeni Besin", "📚 Veri Tabanı"])

with t1:
    c1, c2, c3, c4, c5 = st.columns([2, 1.5, 3, 1.5, 1])
    kat = c1.selectbox("Kategori", ["Tümü"] + sorted(db["Kategori"].dropna().unique().tolist()))
    ogun = c2.selectbox("Öğün", ["Sabah Kahvaltısı", "Ara Öğün (10:00)", "Öğle Yemeği", "Ara Öğün (15:00)", "Akşam Yemeği", "Gece Öğünü"])
    secenek = db["Besin Adı"].tolist() if kat == "Tümü" else db[db["Kategori"] == kat]["Besin Adı"].tolist()
    besin = c3.selectbox("Besin", secenek)
    miktar = c4.number_input("Gram / ml", 0.5, 2000.0, 100.0, 0.5)
    c5.write(""); c5.write("")
    if c5.button("Ekle", type="primary", use_container_width=True) and besin:
        s = db[db["Besin Adı"] == besin].iloc[0]
        o = miktar / 100.0
        kayit = {"Öğün": ogun, "Besin": besin, "Miktar (g)": miktar}
        for col in K[2:]:
            kayit[col] = round(float(s[col]) * o, 3 if "B1" in col or "B12" in col or "D Vit" in col else 2)
        st.session_state.list.append(kayit)

    if st.session_state.list:
        dfp = pd.DataFrame(st.session_state.list)
        st.dataframe(dfp, use_container_width=True)
        b1, b2 = st.columns([1, 5])
        if b1.button("Son Ekleneni Sil"): st.session_state.list.pop(); st.rerun()
        if b2.button("Listeyi Temizle"): st.session_state.list = []; st.rerun()
        st.divider()
        ten, tkh, tpr, tya = dfp["Enerji (kkal)"].sum(), dfp["Karbonhidrat (g)"].sum(), dfp["Protein (g)"].sum(), dfp["Yağ (g)"].sum()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Alınan Enerji", f"{ten:.0f} kkal", f"Hedef: {hedef_en:.0f} kkal")
        m2.metric("CHO", f"{tkh:.1f} g", f"%{(tkh*4/ten*100 if ten>0 else 0):.1f}")
        m3.metric("Protein", f"{tpr:.1f} g", f"%{(tpr*4/ten*100 if ten>0 else 0):.1f}")
        m4.metric("Yağ", f"{tya:.1f} g", f"%{(tya*9/ten*100 if ten>0 else 0):.1f}")
        st.download_button(f"📥 {danisan} Excel İndir (CSV)", dfp.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"), f"{danisan}.csv", "text/csv")

with t2:
    if st.session_state.list:
        dfp = pd.DataFrame(st.session_state.list)
        ogun_sirasi = ["Sabah Kahvaltısı", "Ara Öğün (10:00)", "Öğle Yemeği", "Ara Öğün (15:00)", "Akşam Yemeği", "Gece Öğünü"]
        html = f"""<div style='font-family:Arial,sans-serif; padding:20px; background:white; color:black; border:1px solid #ddd;'>
        <h2 style='text-align:center; border-bottom:2px solid #333; padding-bottom:10px;'>Kişisel Diyet Programı</h2>
        <p><b>Hazırlayan:</b> {ad} ({bolum}) &nbsp;|&nbsp; <b>Danışan:</b> {danisan} ({cins}, {yas} yaş, {boy} cm, {kilo} kg, BKİ: {bki:.1f})</p>
        <table style='width:100%; border-collapse:collapse; font-size:13px;'>
        <tr style='border-bottom:2px solid #333; text-align:left;'><th>Besin</th><th>Miktar</th><th>Enerji (kcal)</th><th>CHO (g)</th><th>Protein (g)</th><th>Yağ (g)</th></tr>"""
        for og in ogun_sirasi:
            alt = dfp[dfp["Öğün"] == og]
            if not alt.empty:
                html += f"<tr><td colspan='6' style='padding-top:14px; font-size:16px; font-weight:bold; border-bottom:1px solid #888;'>{og}</td></tr>"
                for _, r in alt.iterrows():
                    html += f"<tr><td>{r['Besin']}</td><td>{r['Miktar (g)']}</td><td>{r['Enerji (kkal)']:.0f}</td><td>{r['Karbonhidrat (g)']:.3f}</td><td>{r['Protein (g)']:.3f}</td><td>{r['Yağ (g)']:.3f}</td></tr>"
                html += f"<tr style='background:#f4f4f4; font-weight:bold; border-top:1px solid #666; border-bottom:1px solid #666;'><td>Ara Analiz</td><td></td><td>{alt['Enerji (kkal)'].sum():.0f}</td><td>{alt['Karbonhidrat (g)'].sum():.3f}</td><td>{alt['Protein (g)'].sum():.3f}</td><td>{alt['Yağ (g)'].sum():.3f}</td></tr>"
        ten, tkh, tpr, tya = dfp["Enerji (kkal)"].sum(), dfp["Karbonhidrat (g)"].sum(), dfp["Protein (g)"].sum(), dfp["Yağ (g)"].sum()
        html += f"""</table><br><h3 style='text-align:center; border-bottom:2px solid #333;'>Sonuç</h3>
        <table style='width:100%; border-collapse:collapse; font-size:13px;'>
        <tr style='border-bottom:1px solid #333;'><th>Besin Öğeleri</th><th>Analiz Edilmiş Miktarlar / Gün</th></tr>
        <tr><td>Enerji (kcal)</td><td><b>{ten:.0f}</b> (Hedef: {hedef_en:.0f} kcal)</td></tr>
        <tr><td>CHO (%{(tkh*4/ten*100 if ten>0 else 0):.1f}) (g)</td><td>{tkh:.3f}</td></tr>
        <tr><td>Protein (%{(tpr*4/ten*100 if ten>0 else 0):.1f}) (g)</td><td>{tpr:.3f}</td></tr>
        <tr><td>Yağ (%{(tya*9/ten*100 if ten>0 else 0):.1f}) (g)</td><td>{tya:.3f}</td></tr>
        <tr><td>Su (g)</td><td>{dfp['Su (g)'].sum():.3f}</td></tr>
        <tr><td>Lif (g)</td><td>{dfp['Lif (g)'].sum():.3f}</td></tr>
        <tr><td>Demir (mg)</td><td>{dfp['Demir (mg)'].sum():.2f}</td></tr>
        <tr><td>Kalsiyum (mg)</td><td>{dfp['Kalsiyum (mg)'].sum():.1f}</td></tr>
        <tr><td>A Vitamini (µg)</td><td>{dfp['A Vit (µg)'].sum():.1f}</td></tr>
        <tr><td>E Vitamini (mg)</td><td>{dfp['E Vit (mg)'].sum():.3f}</td></tr>
        <tr><td>B1 Vitamini / Tiyamin (mg)</td><td>{dfp['B1 Vit (mg)'].sum():.3f}</td></tr>
        <tr><td>B12 Vitamini / Kobalamin (µg)</td><td>{dfp['B12 Vit (µg)'].sum():.2f}</td></tr>
        <tr><td>C Vitamini (mg)</td><td>{dfp['C Vit (mg)'].sum():.1f}</td></tr>
        <tr><td>D Vitamini (µg)</td><td>{dfp['D Vit (µg)'].sum():.2f}</td></tr></table></div>"""
        st.download_button("🖨️ BeBiS Raporunu İndir (Yazdır / PDF Kaydet)", html.encode("utf-8"), f"{danisan}_BeBiS_Raporu.html", "text/html")
        st.markdown(html, unsafe_allow_html=True)
    else:
        st.info("Rapor oluşturmak için önce 'Diyet Planlama' sekmesinden besin ekleyin.")

with t3:
    st.subheader("🍲 Özel Yemek Tarifi Oluşturucu (100 g Hesaplayıcı)")
    tc1, tc2, tc3 = st.columns([3, 1.5, 1])
    t_besin = tc1.selectbox("Malzeme Seç", db["Besin Adı"].tolist(), key="tb")
    t_gr = tc2.number_input("Malzeme Gramajı (g)", 0.5, 2000.0, 50.0, 0.5, key="tg")
    tc3.write(""); tc3.write("")
    if tc3.button("Malzeme Ekle"):
        s = db[db["Besin Adı"] == t_besin].iloc[0]
        o = t_gr / 100.0
        row = {"Malzeme": t_besin, "Gram": t_gr}
        for col in K[2:]: row[col] = float(s[col]) * o
        st.session_state.tarif_malzeme.append(row)
    if st.session_state.tarif_malzeme:
        dft = pd.DataFrame(st.session_state.tarif_malzeme)
        st.dataframe(dft[["Malzeme", "Gram", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)"]], use_container_width=True)
        top_gr = dft["Gram"].sum()
        st.info(f"Tarifin Toplam Ağırlığı: **{top_gr:.1f} g** | Toplam Enerji: **{dft['Enerji (kkal)'].sum():.0f} kkal**")
        tr_ad = st.text_input("Oluşturulan Yemeğin Adı (Örn: Ev Yapımı Tarhana)")
        if st.button("Tarifi 100 g Olarak Veri Tabanına Kaydet", type="primary") and tr_ad.strip() and top_gr > 0:
            yeni_r = ["Çorba ve Yemekler", tr_ad.strip()] + [round(dft[col].sum() / top_gr * 100.0, 3) for col in K[2:]]
            ykayit = pd.DataFrame([yeni_r], columns=K)
            (pd.concat([tamamla(pd.read_csv(F_OZEL, on_bad_lines="skip")), ykayit], ignore_index=True) if os.path.exists(F_OZEL) else ykayit).to_csv(F_OZEL, index=False)
            st.session_state.tarif_malzeme = []
            st.success(f"'{tr_ad}' tarifi 100 g değerleriyle kaydedildi! Sayfayı yenileyin.")

with t4:
    st.subheader("Türkiye Değişim Listeleri Hesaplayıcı")
    d1, d2, d3 = st.columns(3)
    sut_y, sut_yy, et = d1.number_input("Süt (Tam Yağlı)", 0.0, 20.0, 0.0, 0.5), d1.number_input("Süt (Yarım Yağlı)", 0.0, 20.0, 0.0, 0.5), d1.number_input("Et / Peynir", 0.0, 20.0, 0.0, 0.5)
    eyg, kuru, sebze = d2.number_input("Ekmek / Tahıl (EYG)", 0.0, 25.0, 0.0, 0.5), d2.number_input("Kurubaklagil", 0.0, 10.0, 0.0, 0.5), d2.number_input("Sebze", 0.0, 15.0, 0.0, 0.5)
    meyve, yag, seker = d3.number_input("Meyve", 0.0, 15.0, 0.0, 0.5), d3.number_input("Yağ / Kuruyemiş", 0.0, 20.0, 0.0, 0.5), d3.number_input("Şeker / Bal", 0.0, 15.0, 0.0, 0.5)
    d_kh = sut_y*9 + sut_yy*9 + eyg*15 + kuru*15 + sebze*6 + meyve*15 + seker*10
    d_pr = sut_y*6 + sut_yy*6 + et*6 + eyg*2 + kuru*5 + sebze*2
    d_ya = sut_y*6 + sut_yy*3 + et*5 + yag*5
    d_en = d_kh*4 + d_pr*4 + d_ya*9
    x1, x2, x3, x4 = st.columns(4)
    x1.metric("Değişim Enerjisi", f"{d_en:.0f} kkal", f"Hedef: {hedef_en:.0f}")
    x2.metric("CHO", f"{d_kh:.0f} g", f"%{(d_kh*4/d_en*100 if d_en>0 else 0):.1f}")
    x3.metric("Protein", f"{d_pr:.0f} g", f"%{(d_pr*4/d_en*100 if d_en>0 else 0):.1f}")
    x4.metric("Yağ", f"{d_ya:.0f} g", f"%{(d_ya*9/d_en*100 if d_en>0 else 0):.1f}")

with t5:
    with st.form("f"):
        a1, a2 = st.columns(2)
        yk = a1.selectbox("Kategori", ["Çorba ve Yemekler", "Et/Yumurta/Balık", "Süt Ürünleri", "Kurubaklagiller", "Ekmek ve Tahıllar", "Sebzeler", "Meyveler", "Yağ ve Kuruyemiş", "Tatlı ve İçecekler"])
        ya = a2.text_input("Besin Adı")
        k1, k2, k3, k4 = st.columns(4)
        yen, ykh, ypr, yya = k1.number_input("Enerji", 0.0), k2.number_input("CHO", 0.0), k3.number_input("Protein", 0.0), k4.number_input("Yağ", 0.0)
        k5, k6, k7, k8 = st.columns(4)
        yli, ysu, yfe, yca = k5.number_input("Lif", 0.0), k6.number_input("Su (g)", 0.0), k7.number_input("Demir", 0.0), k8.number_input("Kalsiyum", 0.0)
        k9, k10, k11, k12 = st.columns(4)
        ya_v, ye_v, yb1, yb12 = k9.number_input("A Vit (µg)", 0.0), k10.number_input("E Vit (mg)", 0.0), k11.number_input("B1 Vit (mg)", 0.0), k12.number_input("B12 Vit (µg)", 0.0)
        k13, k14 = st.columns(2)
        yc_v, yd_v = k13.number_input("C Vit (mg)", 0.0), k14.number_input("D Vit (µg)", 0.0)
        if st.form_submit_button("Kalıcı Kaydet") and ya.strip():
            ykayit = pd.DataFrame([[yk, ya.strip().replace(",", " -"), yen, ykh, ypr, yya, yli, ysu, yfe, yca, ya_v, ye_v, yb1, yb12, yc_v, yd_v]], columns=K)
            (pd.concat([tamamla(pd.read_csv(F_OZEL, on_bad_lines="skip")), ykayit], ignore_index=True) if os.path.exists(F_OZEL) else ykayit).to_csv(F_OZEL, index=False)
            st.success(f"'{ya}' kaydedildi! Sayfayı yenileyin.")

with t6:
    ara = st.text_input("Besin Ara...")
    st.dataframe(db[db["Besin Adı"].str.contains(ara, case=False, na=False)] if ara else db, use_container_width=True)
