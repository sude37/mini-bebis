import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Mini BeBiS", page_icon="🥗", layout="wide")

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

st.title(f"🥗 {ad} — Mini BeBiS")
st.caption(f"{bolum} | Aktif Dosya: **{danisan}**")

V = [
    ("Süt Ürünleri", "Süt (Yarım Yağlı)", 46, 4.8, 3.3, 1.5, 0, 0, 120, 1),
    ("Süt Ürünleri", "Yoğurt (Yarım Yağlı)", 63, 4.7, 3.5, 3.3, 0, 0.1, 121, 0.5),
    ("Süt Ürünleri", "Ayran", 37, 2.8, 2.0, 1.9, 0, 0.1, 75, 0.3),
    ("Süt Ürünleri", "Kefir", 52, 4.5, 3.3, 2.2, 0, 0.1, 120, 0.5),
    ("Süt Ürünleri", "Beyaz Peynir", 289, 2.5, 17.5, 23.0, 0, 0.4, 450, 0),
    ("Süt Ürünleri", "Kaşar Peyniri", 353, 1.5, 27.0, 26.6, 0, 0.6, 700, 0),
    ("Süt Ürünleri", "Lor Peyniri", 98, 3.4, 11.1, 4.3, 0, 0.2, 83, 0),
    ("Et/Yumurta/Balık", "Yumurta (Haşlanmış)", 155, 1.1, 12.6, 10.6, 0, 1.2, 50, 0),
    ("Et/Yumurta/Balık", "Menemen", 115, 4.2, 6.8, 7.9, 1.1, 1.0, 32, 18),
    ("Et/Yumurta/Balık", "Tavuk Göğsü (Izgara)", 165, 0, 31.0, 3.6, 0, 1.0, 15, 0),
    ("Et/Yumurta/Balık", "Dana Kıyma", 254, 0, 26.0, 16.0, 0, 2.6, 18, 0),
    ("Et/Yumurta/Balık", "Izgara Köfte", 245, 5.5, 21.0, 15.2, 0.4, 2.3, 24, 0.5),
    ("Et/Yumurta/Balık", "Somon Balığı", 206, 0, 22.1, 12.4, 0, 0.8, 13, 0),
    ("Et/Yumurta/Balık", "Hamsi (Izgara)", 150, 0, 21.5, 6.8, 0, 3.2, 147, 0),
    ("Et/Yumurta/Balık", "Ton Balığı (Suda)", 116, 0, 25.5, 0.8, 0, 1.5, 11, 0),
    ("Kurubaklagiller", "Kuru Fasulye Yemeği", 142, 19.5, 7.8, 3.5, 6.0, 2.0, 28, 1.5),
    ("Kurubaklagiller", "Nohut Yemeği", 164, 23.0, 7.5, 4.6, 6.5, 2.4, 45, 1.2),
    ("Kurubaklagiller", "Yeşil Mercimek Yemeği", 128, 18.2, 8.1, 2.5, 7.2, 3.1, 22, 1.8),
    ("Ekmek ve Tahıllar", "Beyaz Ekmek", 265, 51.0, 8.2, 1.8, 2.4, 1.4, 40, 0),
    ("Ekmek ve Tahıllar", "Tam Buğday Ekmeği", 247, 41.0, 13.0, 3.4, 7.0, 2.5, 107, 0),
    ("Ekmek ve Tahıllar", "Çavdar Ekmeği", 259, 48.3, 8.5, 3.3, 5.8, 2.8, 73, 0),
    ("Ekmek ve Tahıllar", "Simit", 310, 56.0, 9.5, 5.2, 3.1, 2.1, 65, 0),
    ("Ekmek ve Tahıllar", "Yulaf Ezmesi", 379, 67.7, 13.2, 6.5, 10.1, 4.3, 52, 0),
    ("Ekmek ve Tahıllar", "Bulgur Pilavı", 118, 22.5, 3.5, 1.8, 3.2, 1.0, 12, 0.5),
    ("Ekmek ve Tahıllar", "Pirinç Pilavı", 165, 28.0, 2.7, 4.5, 0.5, 0.4, 10, 0),
    ("Ekmek ve Tahıllar", "Makarna (Haşlanmış)", 131, 25.0, 5.0, 1.1, 1.8, 0.7, 7, 0),
    ("Çorba ve Yemekler", "Mercimek Çorbası", 68, 10.2, 3.8, 1.4, 2.5, 1.1, 14, 1.2),
    ("Çorba ve Yemekler", "Tarhana Çorbası", 64, 10.5, 2.4, 1.5, 1.4, 0.7, 28, 2.5),
    ("Çorba ve Yemekler", "Yayla Çorbası", 58, 7.5, 2.3, 2.1, 0.3, 0.2, 55, 0.2),
    ("Çorba ve Yemekler", "Ezogelin Çorbası", 72, 11.4, 3.6, 1.5, 2.2, 1.0, 16, 1.5),
    ("Çorba ve Yemekler", "Zeytinyağlı Taze Fasulye", 65, 6.2, 1.6, 3.8, 2.9, 0.8, 35, 8.5),
    ("Çorba ve Yemekler", "Zeytinyağlı Yaprak Sarma", 145, 21.0, 2.5, 5.6, 3.4, 1.5, 48, 4.0),
    ("Çorba ve Yemekler", "Karnıyarık", 138, 6.8, 7.4, 9.2, 2.6, 1.1, 19, 6.2),
    ("Çorba ve Yemekler", "Ispanak Yemeği", 48, 4.5, 3.1, 2.1, 2.4, 3.4, 130, 9.0),
    ("Çorba ve Yemekler", "Kabak Mücver", 112, 11.5, 5.4, 4.8, 1.6, 0.8, 42, 7.5),
    ("Sebzeler", "Domates", 18, 3.9, 0.9, 0.2, 1.2, 0.3, 10, 13.7),
    ("Sebzeler", "Salatalık", 15, 3.6, 0.7, 0.1, 0.5, 0.3, 16, 2.8),
    ("Sebzeler", "Yeşil Sivri Biber", 22, 4.6, 0.9, 0.2, 1.7, 0.4, 10, 80.4),
    ("Sebzeler", "Havuç", 41, 9.6, 0.9, 0.2, 2.8, 0.3, 33, 5.9),
    ("Sebzeler", "Brokoli", 35, 7.2, 2.4, 0.4, 3.3, 0.7, 40, 64.9),
    ("Sebzeler", "Mevsim Salata", 20, 4.1, 1.0, 0.2, 1.5, 0.5, 22, 15.0),
    ("Sebzeler", "Patates (Haşlanmış)", 87, 20.1, 1.9, 0.1, 1.8, 0.3, 5, 13.0),
    ("Meyveler", "Elma", 52, 13.8, 0.3, 0.2, 2.4, 0.1, 6, 4.6),
    ("Meyveler", "Muz", 89, 22.8, 1.1, 0.3, 2.6, 0.3, 5, 8.7),
    ("Meyveler", "Portakal", 47, 11.8, 0.9, 0.1, 2.4, 0.1, 40, 53.2),
    ("Meyveler", "Çilek", 32, 7.7, 0.7, 0.3, 2.0, 0.4, 16, 58.8),
    ("Meyveler", "Kuru Kayısı", 241, 62.6, 3.4, 0.5, 7.3, 2.7, 55, 1.0),
    ("Meyveler", "Hurma", 282, 75.0, 2.5, 0.4, 8.0, 1.0, 39, 0.4),
    ("Yağ ve Kuruyemiş", "Zeytinyağı", 884, 0, 0, 100.0, 0, 0.6, 1, 0),
    ("Yağ ve Kuruyemiş", "Tereyağı", 717, 0.1, 0.9, 81.1, 0, 0, 24, 0),
    ("Yağ ve Kuruyemiş", "Siyah Zeytin", 115, 6.3, 0.8, 10.7, 3.2, 3.3, 88, 0.9),
    ("Yağ ve Kuruyemiş", "Ceviz İçi", 654, 13.7, 15.2, 65.2, 6.7, 2.9, 98, 1.3),
    ("Yağ ve Kuruyemiş", "Badem", 579, 21.6, 21.2, 49.9, 12.5, 3.7, 269, 0),
    ("Yağ ve Kuruyemiş", "Fındık İçi", 628, 16.7, 15.0, 60.8, 9.7, 4.7, 114, 6.3),
    ("Yağ ve Kuruyemiş", "Tahin", 595, 21.2, 17.0, 53.8, 9.3, 9.0, 426, 0)
]

K = ["Kategori", "Besin Adı", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)", "Demir (mg)", "Kalsiyum (mg)", "C Vitamini (mg)"]
F = "ozel_besinler.csv"

def yukle():
    df = pd.DataFrame(V, columns=K)
    return pd.concat([df, pd.read_csv(F)], ignore_index=True) if os.path.exists(F) else df

if "db" not in st.session_state: st.session_state.db = yukle()
if "list" not in st.session_state: st.session_state.list = []

t1, t2, t3 = st.tabs(["🍽️ Diyet Planlama", "➕ Yeni Besin Ekle", "📚 Veri Tabanı"])

with t1:
    c1, c2, c3, c4, c5 = st.columns([2, 1.5, 3, 1.5, 1])
    kat = c1.selectbox("Kategori", ["Tümü"] + sorted(st.session_state.db["Kategori"].unique().tolist()))
    ogun = c2.selectbox("Öğün", ["Kahvaltı", "Kuşluk", "Öğle", "İkindi", "Akşam", "Gece"])
    secenek = st.session_state.db["Besin Adı"].tolist() if kat == "Tümü" else st.session_state.db[st.session_state.db["Kategori"] == kat]["Besin Adı"].tolist()
    besin = c3.selectbox("Besin", secenek)
    miktar = c4.number_input("Gram / ml", 1, 2000, 100, 10)
    c5.write(""); c5.write("")
    if c5.button("Ekle", type="primary", use_container_width=True):
        s = st.session_state.db[st.session_state.db["Besin Adı"] == besin].iloc[0]
        o = miktar / 100.0
        st.session_state.list.append({"Öğün": ogun, "Besin": besin, "Miktar (g)": miktar, "Enerji (kkal)": round(s[K[2]]*o, 1), "Karbonhidrat (g)": round(s[K[3]]*o, 1), "Protein (g)": round(s[K[4]]*o, 1), "Yağ (g)": round(s[K[5]]*o, 1), "Lif (g)": round(s[K[6]]*o, 1), "Demir (mg)": round(s[K[7]]*o, 2), "Kalsiyum (mg)": round(s[K[8]]*o, 1), "C Vitamini (mg)": round(s[K[9]]*o, 1)})

    if st.session_state.list:
        dfp = pd.DataFrame(st.session_state.list)
        st.dataframe(dfp, use_container_width=True)
        b1, b2 = st.columns([1, 5])
        if b1.button("Son Ekleneni Sil"): st.session_state.list.pop(); st.rerun()
        if b2.button("Listeyi Temizle"): st.session_state.list = []; st.rerun()
        st.divider()
        ten, tkh, tpr, tya = dfp[K[2]].sum(), dfp[K[3]].sum(), dfp[K[4]].sum(), dfp[K[5]].sum()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Alınan Enerji", f"{ten:.0f} kkal", f"Hedef: {hedef_en:.0f} kkal")
        m2.metric("Karbonhidrat", f"{tkh:.1f} g", f"%{(tkh*4/ten*100 if ten>0 else 0):.1f}")
        m3.metric("Protein", f"{tpr:.1f} g", f"%{(tpr*4/ten*100 if ten>0 else 0):.1f}")
        m4.metric("Yağ", f"{tya:.1f} g", f"%{(tya*9/ten*100 if ten>0 else 0):.1f}")
        m5, m6, m7, m8 = st.columns(4)
        m5.metric("Lif", f"{dfp[K[6]].sum():.1f} g")
        m6.metric("Demir", f"{dfp[K[7]].sum():.2f} mg")
        m7.metric("Kalsiyum", f"{dfp[K[8]].sum():.1f} mg")
        m8.metric("C Vitamini", f"{dfp[K[9]].sum():.1f} mg")
        st.download_button(f"📥 {danisan} Raporu İndir (CSV)", dfp.to_csv(index=False).encode("utf-8-sig"), f"{danisan}.csv", "text/csv")

with t2:
    with st.form("f"):
        a1, a2 = st.columns(2)
        yk = a1.selectbox("Kategori", ["Çorba ve Yemekler", "Et/Yumurta/Balık", "Süt Ürünleri", "Kurubaklagiller", "Ekmek ve Tahıllar", "Sebzeler", "Meyveler", "Yağ ve Kuruyemiş", "Diğer"])
        ya = a2.text_input("Besin Adı")
        k1, k2, k3, k4 = st.columns(4)
        yen, ykh, ypr, yya = k1.number_input("Enerji", 0.0), k2.number_input("Karbonhidrat", 0.0), k3.number_input("Protein", 0.0), k4.number_input("Yağ", 0.0)
        k5, k6, k7, k8 = st.columns(4)
        yli, yfe, yca, ycv = k5.number_input("Lif", 0.0), k6.number_input("Demir", 0.0), k7.number_input("Kalsiyum", 0.0), k8.number_input("C Vitamini", 0.0)
        if st.form_submit_button("Kalıcı Kaydet") and ya.strip():
            ykayit = pd.DataFrame([[yk, ya.strip(), yen, ykh, ypr, yya, yli, yfe, yca, ycv]], columns=K)
            (pd.concat([pd.read_csv(F), ykayit], ignore_index=True) if os.path.exists(F) else ykayit).to_csv(F, index=False)
            st.session_state.db = yukle()
            st.success(f"'{ya}' kaydedildi!")

with t3:
    ara = st.text_input("Besin Ara...")
    st.dataframe(st.session_state.db[st.session_state.db["Besin Adı"].str.contains(ara, case=False, na=False)] if ara else st.session_state.db, use_container_width=True)
