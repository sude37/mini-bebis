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

K = ["Kategori", "Besin Adı", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)", "Demir (mg)", "Kalsiyum (mg)", "C Vitamini (mg)"]
KLASOR = os.path.dirname(os.path.abspath(__file__))
F_ANA = os.path.join(KLASOR, "besinler.csv")
F_OZEL = os.path.join(KLASOR, "ozel_besinler.csv")

def yukle():
    if os.path.exists(F_ANA):
        df = pd.read_csv(F_ANA, on_bad_lines="skip")
        if "Kategori" not in df.columns:
            df = pd.read_csv(F_ANA, names=K, header=None, on_bad_lines="skip")
    else:
        df = pd.DataFrame([["Meyveler", "Elma (Taze)", 52, 13.8, 0.3, 0.2, 2.4, 0.1, 6, 4.6]], columns=K)
    if os.path.exists(F_OZEL):
        df = pd.concat([df, pd.read_csv(F_OZEL, on_bad_lines="skip")], ignore_index=True)
    return df.dropna(subset=["Besin Adı"])

db = yukle()
if "list" not in st.session_state: st.session_state.list = []

t1, t2, t3, t4 = st.tabs(["🍽️ Diyet Planlama", "🔄 Değişim Listesi", "➕ Yeni Besin Ekle", "📚 Veri Tabanı"])

with t1:
    c1, c2, c3, c4, c5 = st.columns([2, 1.5, 3, 1.5, 1])
    kat = c1.selectbox("Kategori", ["Tümü"] + sorted(db["Kategori"].dropna().unique().tolist()))
    ogun = c2.selectbox("Öğün", ["Kahvaltı", "Kuşluk", "Öğle Yemeği", "İkindi", "Akşam Yemeği", "Gece"])
    secenek = db["Besin Adı"].tolist() if kat == "Tümü" else db[db["Kategori"] == kat]["Besin Adı"].tolist()
    besin = c3.selectbox("Besin", secenek)
    miktar = c4.number_input("Gram / ml", 1, 2000, 100, 10)
    c5.write(""); c5.write("")
    if c5.button("Ekle", type="primary", use_container_width=True) and besin:
        s = db[db["Besin Adı"] == besin].iloc[0]
        o = miktar / 100.0
        st.session_state.list.append({"Öğün": ogun, "Besin": besin, "Miktar (g)": miktar, "Enerji (kkal)": round(float(s[K[2]])*o, 1), "Karbonhidrat (g)": round(float(s[K[3]])*o, 1), "Protein (g)": round(float(s[K[4]])*o, 1), "Yağ (g)": round(float(s[K[5]])*o, 1), "Lif (g)": round(float(s[K[6]])*o, 1), "Demir (mg)": round(float(s[K[7]])*o, 2), "Kalsiyum (mg)": round(float(s[K[8]])*o, 1), "C Vitamini (mg)": round(float(s[K[9]])*o, 1)})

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
    st.subheader("Türkiye Değişim Listeleri Hesaplayıcı")
    d1, d2, d3 = st.columns(3)
    sut_y = d1.number_input("Süt (Tam Yağlı)", 0.0, 20.0, 0.0, 0.5)
    sut_yy = d1.number_input("Süt (Yarım Yağlı)", 0.0, 20.0, 0.0, 0.5)
    et = d1.number_input("Et / Tavuk / Balık / Peynir", 0.0, 20.0, 0.0, 0.5)
    eyg = d2.number_input("Ekmek / Tahıl (EYG)", 0.0, 25.0, 0.0, 0.5)
    kuru = d2.number_input("Kurubaklagil", 0.0, 10.0, 0.0, 0.5)
    sebze = d2.number_input("Sebze", 0.0, 15.0, 0.0, 0.5)
    meyve = d3.number_input("Meyve", 0.0, 15.0, 0.0, 0.5)
    yag = d3.number_input("Yağ / Kuruyemiş", 0.0, 20.0, 0.0, 0.5)
    seker = d3.number_input("Şeker / Bal / Pekmez", 0.0, 15.0, 0.0, 0.5)
    d_kh = sut_y*9 + sut_yy*9 + eyg*15 + kuru*15 + sebze*6 + meyve*15 + seker*10
    d_pr = sut_y*6 + sut_yy*6 + et*6 + eyg*2 + kuru*5 + sebze*2
    d_ya = sut_y*6 + sut_yy*3 + et*5 + yag*5
    d_en = d_kh*4 + d_pr*4 + d_ya*9
    st.divider()
    x1, x2, x3, x4 = st.columns(4)
    x1.metric("Değişim Enerjisi", f"{d_en:.0f} kkal", f"Hedef: {hedef_en:.0f}")
    x2.metric("Karbonhidrat", f"{d_kh:.0f} g", f"%{(d_kh*4/d_en*100 if d_en>0 else 0):.1f}")
    x3.metric("Protein", f"{d_pr:.0f} g", f"%{(d_pr*4/d_en*100 if d_en>0 else 0):.1f}")
    x4.metric("Yağ", f"{d_ya:.0f} g", f"%{(d_ya*9/d_en*100 if d_en>0 else 0):.1f}")

with t3:
    with st.form("f"):
        a1, a2 = st.columns(2)
        yk = a1.selectbox("Kategori", ["Çorba ve Yemekler", "Et/Yumurta/Balık", "Süt Ürünleri", "Kurubaklagiller", "Ekmek ve Tahıllar", "Sebzeler", "Meyveler", "Yağ ve Kuruyemiş", "Tatlı ve İçecekler"])
        ya = a2.text_input("Besin Adı")
        k1, k2, k3, k4 = st.columns(4)
        yen, ykh, ypr, yya = k1.number_input("Enerji", 0.0), k2.number_input("Karbonhidrat", 0.0), k3.number_input("Protein", 0.0), k4.number_input("Yağ", 0.0)
        k5, k6, k7, k8 = st.columns(4)
        yli, yfe, yca, ycv = k5.number_input("Lif", 0.0), k6.number_input("Demir", 0.0), k7.number_input("Kalsiyum", 0.0), k8.number_input("C Vitamini", 0.0)
        if st.form_submit_button("Kalıcı Kaydet") and ya.strip():
            ykayit = pd.DataFrame([[yk, ya.strip().replace(",", " -"), yen, ykh, ypr, yya, yli, yfe, yca, ycv]], columns=K)
            (pd.concat([pd.read_csv(F_OZEL, on_bad_lines="skip"), ykayit], ignore_index=True) if os.path.exists(F_OZEL) else ykayit).to_csv(F_OZEL, index=False)
            st.success(f"'{ya}' kaydedildi! Sayfayı yenileyin.")

with t4:
    ara = st.text_input("Besin Ara...")
    st.dataframe(db[db["Besin Adı"].str.contains(ara, case=False, na=False)] if ara else db, use_container_width=True)

