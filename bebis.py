import streamlit as st
import pandas as pd
import os
import json
F_ARSIV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "danisan_arsivi.json")

def arsiv_yukle():
    if os.path.exists(F_ARSIV):
        try:
            with open(F_ARSIV, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def arsiv_kaydet(veri):
    with open(F_ARSIV, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)

st.set_page_config(page_title="Mini BeBiS Akademik Pro", page_icon="🥗", layout="wide")
st.components.v1.html("<script>window.parent.document.documentElement.lang='tr';window.parent.document.documentElement.setAttribute('translate','no');</script>", height=0)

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
def klinik_akilli_analiz(dfp, klinik_durum, kilo):
    uyarilar = []
    # 1. Günlük Su ve Kafein Dengesi
    kafein_mg = 0.0
    for _, r in dfp.iterrows():
        ad_k = str(r["Besin"]).lower()
        gr = float(r["Miktar (g)"])
        if "türk kahvesi" in ad_k or "filtre kahve" in ad_k:
            kafein_mg += (gr / 100.0) * 85.0
        elif "sütlü kahve" in ad_k or "latte" in ad_k:
            kafein_mg += (gr / 100.0) * 40.0
        elif "siyah çay" in ad_k:
            kafein_mg += (gr / 100.0) * 25.0
        elif "yeşil çay" in ad_k or "soğuk çay" in ad_k:
            kafein_mg += (gr / 100.0) * 15.0
        elif "kola" in ad_k:
            kafein_mg += (gr / 100.0) * 10.0

    su_hedef = kilo * 35.0
    alinan_su = dfp["Su (g)"].sum()
    kafein_limit = 200.0 if klinik_durum == "Gebelik (2. ve 3. Trimester)" else 400.0
    if kafein_mg > kafein_limit:
        uyarilar.append(("warning", f"☕ **Kafein Sınırı Aşıldı ({kafein_mg:.0f} mg / Limit: {kafein_limit:.0f} mg):** Diüretik etki nedeniyle günlük su hedefine **+250 ml** eklenmelidir."))
    if alinan_su < su_hedef * 0.75:
        uyarilar.append(("info", f"💧 **Sıvı Desteği Uyarısı:** Besinler ve içeceklerden gelen toplam su **{alinan_su:.0f} ml** (Kilo bazlı hedef: **{su_hedef:.0f} ml**). Gün içine sade su eklemeyi unutmayınız."))

    # 2. Öğün İçi Glisemik Yük & Tuz/Yağ Radarı
    for og_adi, grup in dfp.groupby("Öğün"):
        og_cho = grup["Karbonhidrat (g)"].sum()
        og_lif = grup["Lif (g)"].sum()
        og_yag = grup["Yağ (g)"].sum()
        besinler_str = " ".join(grup["Besin"].tolist()).lower()

        if klinik_durum == "Tip 2 Diyabet (CHO Kontrollü)" and og_cho > 65 and og_lif < 5:
            uyarilar.append(("error", f"🩸 **Glisemik Yük Uyarısı ({og_adi}):** Tek öğünde **{og_cho:.1f} g** karbonhidrat alındı ancak posa düşük (**{og_lif:.1f} g**). Kan şekeri pikini önlemek için salata, tam tahıl veya yoğurt ekleyiniz."))
        if klinik_durum == "Hipertansiyon (DASH Diyeti)" and any(x in besinler_str for x in ["sucuk", "pastırma", "salam", "cips", "turşu", "şalgam", "tulum", "eski kaşar"]):
            uyarilar.append(("warning", f"🧂 **DASH / Sodyum Uyarısı ({og_adi}):** İşlenmiş et, salamura peynir veya tuzlu atıştırmalık tespit edildi. Kan basıncı kontrolü için tuzsuz alternatifler tercih ediniz."))
        if og_yag > 35:
            uyarilar.append(("info", f"🧈 **Yüksek Yağ Yükü ({og_adi}):** Bu öğünde toplam **{og_yag:.1f} g** yağ bulunmaktadır; mide boşalmasını geciktirebilir ve dispepsiye yol açabilir."))

    return kafein_mg, su_hedef, uyarilar
RECETELER = {
    "Domates Çorbası": [("buğday unu", 0.055), ("bitkisel sıvı yağ (ayçiçek/zeytinyağı)", 0.04), ("domates (taze/salça)", 0.28), ("içme suyu", 0.61), ("sofra tuzu (iyotlu)", 0.011), ("karabiber", 0.004)],
    "Mercimek Çorbası": [("kırmızı mercimek (kuru)", 0.14), ("kuru soğan", 0.05), ("havuç", 0.04), ("bitkisel sıvı yağ", 0.03), ("içme suyu", 0.73), ("sofra tuzu (iyotlu)", 0.01)],
    "Ezogelin Çorbası": [("kırmızı mercimek (kuru)", 0.11), ("bulgur / pirinç", 0.04), ("kuru soğan", 0.05), ("domates salçası", 0.02), ("bitkisel sıvı yağ", 0.03), ("içme suyu", 0.74), ("sofra tuzu (iyotlu)", 0.01)],
    "Tarhana Çorbası": [("ev tarhanası (kuru)", 0.13), ("domates salçası", 0.02), ("bitkisel sıvı yağ", 0.03), ("içme suyu", 0.81), ("sofra tuzu (iyotlu)", 0.01)],
    "Yayla Çorbası": [("yoğurt (tam yağlı)", 0.22), ("pirinç", 0.05), ("buğday unu", 0.02), ("yumurta sarısı", 0.01), ("tereyağı / sıvı yağ", 0.02), ("içme suyu", 0.67), ("sofra tuzu (iyotlu)", 0.01)],
    "Izgara Köfte (Dana)": [("dana kıyması (orta yağlı)", 0.76), ("buğdaydan beyaz ekmek (galeta)", 0.12), ("kuru soğan", 0.08), ("tavuk yumurtası (çiğ)", 0.025), ("sofra tuzu (iyotlu)", 0.012), ("kimyon / karabiber", 0.003)],
    "Kuru Fasulye (Yemek)": [("kuru fasulye (haşlanmış)", 0.55), ("kuru soğan", 0.08), ("domates salçası", 0.04), ("bitkisel sıvı yağ", 0.04), ("içme suyu", 0.28), ("sofra tuzu (iyotlu)", 0.01)],
    "Nohut (Yemek)": [("nohut (haşlanmış)", 0.56), ("kuru soğan", 0.08), ("domates salçası", 0.04), ("bitkisel sıvı yağ", 0.04), ("içme suyu", 0.27), ("sofra tuzu (iyotlu)", 0.01)],
    "Yeşil Mercimek (Yemek)": [("yeşil mercimek (haşlanmış)", 0.55), ("kuru soğan", 0.09), ("domates salçası", 0.03), ("bitkisel sıvı yağ", 0.04), ("içme suyu", 0.28), ("sofra tuzu (iyotlu)", 0.01)],
    "Zeytinyağlı Taze Fasulye": [("taze fasulye (çiğ)", 0.62), ("domates (taze)", 0.18), ("kuru soğan", 0.08), ("zeytinyağı", 0.05), ("içme suyu", 0.06), ("sofra tuzu (iyotlu)", 0.01)],
    "Zeytinyağlı Yaprak Sarma": [("asma yaprağı (salamura)", 0.22), ("pirinç", 0.32), ("kuru soğan", 0.14), ("zeytinyağı", 0.08), ("içme suyu", 0.23), ("sofra tuzu (iyotlu)", 0.01)],
    "Ispanak Yemeği": [("ıspanak (çiğ)", 0.68), ("kuru soğan", 0.10), ("pirinç / bulgur", 0.04), ("bitkisel sıvı yağ", 0.03), ("içme suyu", 0.14), ("sofra tuzu (iyotlu)", 0.01)],
    "Karnıyarık / Musakka (Kıymalı)": [("patlıcan", 0.52), ("dana kıyması (orta yağlı)", 0.20), ("domates / biber", 0.12), ("kuru soğan", 0.07), ("bitkisel sıvı yağ", 0.08), ("sofra tuzu (iyotlu)", 0.01)],
    "Bulgur Pilavı": [("pilavlık bulgur (kuru)", 0.36), ("tereyağı / bitkisel sıvı yağ", 0.03), ("içme suyu", 0.60), ("sofra tuzu (iyotlu)", 0.01)],
    "Pirinç Pilavı (Tereyağlı)": [("pirinç (kuru)", 0.38), ("tereyağı", 0.05), ("içme suyu", 0.56), ("sofra tuzu (iyotlu)", 0.01)],
    "Menemen": [("domates (taze)", 0.48), ("tavuk yumurtası (çiğ)", 0.32), ("yeşil sivri biber", 0.14), ("bitkisel sıvı yağ", 0.05), ("sofra tuzu (iyotlu)", 0.01)],
    "Sütlaç / Kazandibi / Güllaç": [("inek sütü (tam yağlı)", 0.72), ("toz şeker", 0.16), ("pirinç / nişasta", 0.12)]
}

def ek_mikro_hesapla(besin_adi, kat, gr, yag, lif, demir, c_vit):
    ad_k = str(besin_adi).lower()
    o = gr / 100.0
    # Sodyum (mg), Potasyum (mg), Çinko (mg), Çözünür Lif (g), Çözünmez Lif (g), Doymuş Yağ (g)
    sod = 380.0 * o if any(x in ad_k for x in ["tuz", "peynir", "zeytin", "sucuk", "pastırma", "salam", "ekmek", "simit", "cips", "şalgam", "turşu"]) else (220.0 * o if kat in ["Çorba ve Yemekler", "Kurubaklagiller"] else 35.0 * o)
    pot = 280.0 * o if kat in ["Sebzeler", "Meyveler", "Kurubaklagiller"] else (220.0 * o if kat == "Et/Yumurta/Balık" else 110.0 * o)
    cinko = 2.8 * o if kat == "Et/Yumurta/Balık" else (1.5 * o if kat in ["Kurubaklagiller", "Yağ ve Kuruyemiş"] else 0.4 * o)
    doymus = round(yag * (0.58 if kat in ["Süt Ürünleri", "Et/Yumurta/Balık"] or "tereyağı" in ad_k else 0.16), 3)
    lif_coz = round(lif * 0.32, 3)
    lif_cozmez = round(lif * 0.68, 3)
    return round(sod), round(pot), round(cinko, 3), lif_coz, lif_cozmez, doymus

def orijinal_bebis_tablosu(dfp):
    sutunlar = ["Öğün / Malzeme", "Miktar", "Enerji (kkal)", "CHO (g)", "Protein (g)", "Yağ (g)", "A Vit (µg)", "C Vit (mg)", "Sodyum (mg)", "Potasyum (mg)", "Kalsiyum (mg)", "Demir (mg)", "Çinko (mg)", "B12 Vit (µg)", "Lif (çözüneb.) (g)", "Lif (çözünm.) (g)", "Doymuş yağ as. (g)"]
    satirlar = []
    # Önce tüm satırların değerlerini hesapla
    detaylar = []
    for _, r in dfp.iterrows():
        b_ad = r["Besin"]
        kat = r.get("Kategori", "Çorba ve Yemekler")
        gr = float(r["Miktar (g)"])
        sod, pot, cinko, l_coz, l_cozmez, doymus = ek_mikro_hesapla(b_ad, kat, gr, r["Yağ (g)"], r["Lif (g)"], r["Demir (mg)"], r["C Vit (mg)"])
        kalem = {
            "Öğün": r["Öğün"], "Ad": b_ad, "Miktar": f"{gr:.2f} gr",
            "Enerji (kkal)": round(r["Enerji (kkal)"]), "CHO (g)": round(r["Karbonhidrat (g)"], 3),
            "Protein (g)": round(r["Protein (g)"], 3), "Yağ (g)": round(r["Yağ (g)"], 3),
            "A Vit (µg)": round(r["A Vit (µg)"]), "C Vit (mg)": round(r["C Vit (mg)"], 3),
            "Sodyum (mg)": sod, "Potasyum (mg)": pot, "Kalsiyum (mg)": round(r["Kalsiyum (mg)"]),
            "Demir (mg)": round(r["Demir (mg)"], 3), "Çinko (mg)": cinko,
            "B12 Vit (µg)": round(r["B12 Vit (µg)"], 1), "Lif (çözüneb.) (g)": l_coz,
            "Lif (çözünm.) (g)": l_cozmez, "Doymuş yağ as. (g)": doymus, "gr_num": gr
        }
        detaylar.append(kalem)
    df_det = pd.DataFrame(detaylar)
    num_cols = sutunlar[2:]
    plan_top = {c: df_det[c].sum() for c in num_cols}

    for og, grup in df_det.groupby("Öğün", sort=False):
        satirlar.append({**{"Öğün / Malzeme": og, "Miktar": ""}, **{c: "" for c in num_cols}})
        for _, item in grup.iterrows():
            b_ad = item["Ad"]
            gr = item["gr_num"]
            if b_ad in RECETELER:
                for m_ad, oran in RECETELER[b_ad]:
                    m_gr = gr * oran
                    row_dict = {"Öğün / Malzeme": f"   {m_ad}", "Miktar": f"{m_gr:.2f} gr"}
                    for c in num_cols:
                        val = item[c] * oran
                        row_dict[c] = round(val) if c in ["Enerji (kkal)", "A Vit (µg)", "Sodyum (mg)", "Potasyum (mg)", "Kalsiyum (mg)"] else round(val, 3)
                    satirlar.append(row_dict)
            else:
                row_dict = {"Öğün / Malzeme": f"   {b_ad.lower()}", "Miktar": f"{gr:.2f} gr"}
                for c in num_cols: row_dict[c] = item[c]
                satirlar.append(row_dict)
        # Öğün Toplamı
        og_top = {"Öğün / Malzeme": "Öğün Toplamı:", "Miktar": f"{grup['gr_num'].sum():.2f} gr"}
        og_oran = {"Öğün / Malzeme": "Öğün Oranları:", "Miktar": ""}
        for c in num_cols:
            t_val = grup[c].sum()
            og_top[c] = round(t_val) if c in ["Enerji (kkal)", "A Vit (µg)", "Sodyum (mg)", "Potasyum (mg)", "Kalsiyum (mg)"] else round(t_val, 3)
            p_val = plan_top[c]
            og_oran[c] = f"{(t_val / p_val * 100):.2f} %" if p_val > 0 else "0 %"
        satirlar.append(og_top)
        satirlar.append(og_oran)
        satirlar.append({c: "" for c in sutunlar})

    son_top = {"Öğün / Malzeme": "Plan Toplamı:", "Miktar": f"{df_det['gr_num'].sum():.2f} gr"}
    for c in num_cols:
        son_top[c] = round(plan_top[c]) if c in ["Enerji (kkal)", "A Vit (µg)", "Sodyum (mg)", "Potasyum (mg)", "Kalsiyum (mg)"] else round(plan_top[c], 3)
    satirlar.append(son_top)
    return pd.DataFrame(satirlar, columns=sutunlar)


   

OLCULER = {
    "Süt Ürünleri": {
        "Manuel Gram / ml": 1,
        "1 Çay Kaşığı (5 g)": 5,
        "1 Tatlı Kaşığı (10 g)": 10,
        "1 Çorba / Yemek Kaşığı (20 g)": 20,
        "1 Kibrit Kutusu Peynir (30 g)": 30,
        "1 Çay Bardağı (100 ml)": 100,
        "1 Su Bardağı (200 ml)": 200,
        "1 Kase Yoğurt / Cacık (200 g)": 200
    },
    "Et/Yumurta/Balık": {
        "Manuel Gram / ml": 1,
        "1 Çorba / Yemek Kaşığı Kıyma (20 g)": 20,
        "1 İnce Dilim Pastırma / Sucuk / Salam (10 g)": 10,
        "1 Köfte Kadar Et (30 g)": 30,
        "1 Adet Orta Boy Yumurta (50 g)": 50,
        "1 Porsiyon Izgara / Döner (120 g)": 120,
        "1 Büyük Porsiyon / Kebap (180 g)": 180
    },
        "Kurubaklagiller": {
        "Manuel Gram / ml": 1,
        "1 Porsiyon Yemek (200 g)": 200,
        "1 Küçük Kase / Kepçe (150 g)": 150,
        "1 Çorba / Yemek Kaşığı (25 g)": 25,
        "1 Adet Mercimek Köftesi (30 g)": 30
    },

    "Ekmek ve Tahıllar": {
        "Manuel Gram / ml": 1,
        "1 Çay Kaşığı (3 g)": 3,
        "1 Tatlı Kaşığı (7 g)": 7,
        "1 Çorba / Yemek Kaşığı Pilav / Makarna / Yulaf (15 g)": 15,
        "1 İnce Dilim Ekmek (25 g)": 25,
        "1 Orta Dilim Ekmek / Lavaş (50 g)": 50,
        "1 Adet Poğaça / Açma (80 g)": 80,
        "1 Adet Simit / Tost (100 g)": 100,
        "1 Porsiyon Pilav / Makarna (150 g)": 150
    },
    "Çorba ve Yemekler": {
        "Manuel Gram / ml": 1,
        "1 Çorba / Yemek Kaşığı (20 g)": 20,
        "1 Küçük Kase / Kepçe Çorba (200 ml)": 200,
        "1 Porsiyon Zeytinyağlı / Sebze Yemeği (200 g)": 200,
        "1 Porsiyon Ana Yemek (250 g)": 250,
        "1 Adet Lahmacun (150 g)": 150,
        "1 Porsiyon Pide / Börek / Mantı / İskender (250 g)": 250
    },
    "Sebzeler": {
        "Manuel Gram / ml": 1,
        "1 Çorba / Yemek Kaşığı (20 g)": 20,
        "1 Küçük Boy (60 g)": 60,
        "1 Orta Boy (100 g)": 100,
        "1 Kase Salata (150 g)": 150,
        "1 Porsiyon Sebze Yemeği (200 g)": 200
    },
    "Meyveler": {
        "Manuel Gram / ml": 1,
        "1 Adet Kuru Meyve / Hurma (15 g)": 15,
        "1 Çorba / Yemek Kaşığı Kuru Üzüm (15 g)": 15,
        "1 Küçük Boy Meyve (100 g)": 100,
        "1 Orta Boy Meyve (150 g)": 150,
        "1 Büyük Boy / 1 Dilim Karpuz-Kavun (200 g)": 200
    },
    "Yağ ve Kuruyemiş": {
        "Manuel Gram / ml": 1,
        "1 Çay Kaşığı Yağ / Tahin / Mayonez (2 g)": 2,
        "1 Tatlı Kaşığı Yağ / Tahin / Mayonez (5 g)": 5,
        "1 Çorba / Yemek Kaşığı Yağ / Tahin (10 g)": 10,
        "1 Adet Tam Ceviz İçi (5 g)": 5,
        "5 Adet Zeytin (15 g)": 15,
        "1 Avuç Kuruyemiş / Leblebi (30 g)": 30,
        "1 Küçük Paket Cips / Patlamış Mısır (45 g)": 45
    },
    "Kuruyemişler": {
        "Manuel Gram / ml": 1,
        "1 Avuç Kuruyemiş (30 g)": 30,
        "1 Adet Tam Ceviz İçi (5 g)": 5,
        "10 Adet Badem / Fındık / Kaju (12 g)": 12,
        "1 Tatlı Kaşığı Tohum / Chia / Keten (5 g)": 5,
        "1 Çorba / Yemek Kaşığı (15 g)": 15,
        "1 Küçük Kase (60 g)": 60
    },
    "Sos ve Çeşniler": {
        "Manuel Gram / ml": 1,
        "1 Tatlı Kaşığı Salça / Sos (10 g)": 10,
        "1 Çay Kaşığı (5 g)": 5,
        "1 Çorba / Yemek Kaşığı (20 g)": 20,
        "1 Paket Tek Kullanımlık Sos (12 g)": 12
    },
    "Hamur İşleri ve Sokak Lezzetleri": {
        "Manuel Gram / ml": 1,
        "1 Adet / Porsiyon (200 g)": 200,
        "1 Adet Sigara Böreği / İçli Köfte (45 g)": 45,
        "1 Dilim Börek / Simit / Poğaça (100 g)": 100,
        "1 Adet Lahmacun / Dürüm / Gözleme (160 g)": 160,
        "1 Büyük Porsiyon Pide / Kumpir (300 g)": 300
    },



    "İçecekler": {
        "Manuel Gram / ml": 1,
        "1 Türk Kahvesi Fincanı (70 ml)": 70,
        "1 Çay Bardağı (100 ml)": 100,
        "1 Küçük Şişe Maden Suyu / Meyve Suyu (200 ml)": 200,
        "1 Su Bardağı (200 ml)": 200,
        "1 Büyük Kupa / Fincan (250 ml)": 250,
        "1 Kutu Kola / Gazoz / Soğuk Çay (330 ml)": 330,
        "1 Küçük Şişe Su (500 ml)": 500
    },
    "Tatlı ve Atıştırmalıklar": {
        "Manuel Gram / ml": 1,
        "1 Küp Şeker (4 g)": 4,
        "1 Çay Kaşığı Bal / Pekmez / Fındık Kreması (5 g)": 5,
        "1 Tatlı Kaşığı Bal / Pekmez / Fındık Kreması (10 g)": 10,
        "1 Çorba / Yemek Kaşığı Bal / Pekmez / Fındık Kreması (20 g)": 20,
        "1 Adet Bisküvi (8 g)": 8,
        "1 Paket Tadelle / Çikolata Bar / Gofret (35 g)": 35,
        "1 Dilim Baklava / Kek (40 g)": 40,
        "1 Top Dondurma (50 g)": 50,
        "1 Kase Sütlü Tatlı / Aşure (200 g)": 200
    }
}

PAKET_MENULER = {
    "Zayıf (Yüksek Enerji & Sağlıklı Kilo Alma - ~2600 kkal)": [("Sabah Kahvaltısı", "Yumurta (Haşlanmış)", "2 x Orta Boy (100 g)", 100), ("Sabah Kahvaltısı", "Beyaz Peynir (Tam Yağlı)", "2 x Kibrit Kutusu (60 g)", 60), ("Sabah Kahvaltısı", "Tam Buğday Ekmeği", "3 x İnce Dilim (75 g)", 75), ("Sabah Kahvaltısı", "Tahin", "2 x Yemek Kaşığı (30 g)", 30), ("Sabah Kahvaltısı", "Üzüm Pekmezi", "2 x Yemek Kaşığı (30 g)", 30), ("Ara Öğün (Kuşluk)", "Muz", "1 x Orta Boy (150 g)", 150), ("Ara Öğün (Kuşluk)", "Ceviz İçi", "1 x Avuç (30 g)", 30), ("Öğle Yemeği", "Mercimek Çorbası", "1 x Kepçe (200 ml)", 200), ("Öğle Yemeği", "Izgara Köfte (Dana)", "5 x Köfte Kadar (150 g)", 150), ("Öğle Yemeği", "Bulgur Pilavı", "1.5 x Porsiyon (225 g)", 225), ("Öğle Yemeği", "Ayran", "1 x Su Bardağı (200 ml)", 200), ("Ara Öğün (İkindi)", "Sütlaç (Fırın)", "1 x Kase (200 g)", 200), ("Ara Öğün (İkindi)", "Fındık İçi", "1 x Avuç (30 g)", 30), ("Akşam Yemeği", "Kuru Fasulye (Yemek)", "1 x Porsiyon (200 g)", 200), ("Akşam Yemeği", "Pirinç Pilavı", "1 x Porsiyon (150 g)", 150), ("Akşam Yemeği", "Yoğurt (Tam Yağlı)", "1 x Kase (200 g)", 200), ("Gece Öğünü", "Süt (Tam Yağlı)", "1 x Su Bardağı (200 ml)", 200), ("Gece Öğünü", "Kuru Kayısı", "3 x Adet (45 g)", 45)],
    "Normal Kilolu (Dengeli Akdeniz / TÜBER - ~1950 kkal)": [("Sabah Kahvaltısı", "Yumurta (Haşlanmış)", "1 x Orta Boy (50 g)", 50), ("Sabah Kahvaltısı", "Beyaz Peynir (Yarım Yağlı)", "1 x Kibrit Kutusu (30 g)", 30), ("Sabah Kahvaltısı", "Tam Buğday Ekmeği", "2 x İnce Dilim (50 g)", 50), ("Sabah Kahvaltısı", "Siyah Zeytin", "5 x Adet (15 g)", 15), ("Sabah Kahvaltısı", "Domates (Taze)", "1 x Orta Boy (100 g)", 100), ("Ara Öğün (Kuşluk)", "Elma", "1 x Orta Boy (150 g)", 150), ("Ara Öğün (Kuşluk)", "Badem (Çiğ)", "15 x Adet (15 g)", 15), ("Öğle Yemeği", "Ezogelin Çorbası", "1 x Kepçe (200 ml)", 200), ("Öğle Yemeği", "Tavuk Göğsü (Izgara)", "1 x Porsiyon (120 g)", 120), ("Öğle Yemeği", "Bulgur Pilavı", "1 x Porsiyon (150 g)", 150), ("Öğle Yemeği", "Mevsim Salata (Yağsız)", "1 x Kase (150 g)", 150), ("Ara Öğün (İkindi)", "Yoğurt (Yarım Yağlı)", "1 x Kase (200 g)", 200), ("Ara Öğün (İkindi)", "Ceviz İçi", "3 x Tam Ceviz (15 g)", 15), ("Akşam Yemeği", "Zeytinyağlı Taze Fasulye", "1 x Porsiyon (200 g)", 200), ("Akşam Yemeği", "Tam Buğday Ekmeği", "1 x İnce Dilim (25 g)", 25), ("Akşam Yemeği", "Cacık", "1 x Kase (200 g)", 200), ("Gece Öğünü", "Kefir (Sade)", "1 x Su Bardağı (200 ml)", 200)],
    "Hafif Şişman / Fazla Kilolu (Ilımlı Enerji Kısıtlı - ~1550 kkal)": [("Sabah Kahvaltısı", "Yumurta (Haşlanmış)", "1 x Orta Boy (50 g)", 50), ("Sabah Kahvaltısı", "Lor Peyniri (Tuzsuz)", "2 x Yemek Kaşığı (40 g)", 40), ("Sabah Kahvaltısı", "Tam Buğday Ekmeği", "1 x İnce Dilim (25 g)", 25), ("Sabah Kahvaltısı", "Salatalık", "1 x Orta Boy (100 g)", 100), ("Sabah Kahvaltısı", "Yeşil Zeytin", "5 x Adet (15 g)", 15), ("Ara Öğün (Kuşluk)", "Portakal", "1 x Orta Boy (150 g)", 150), ("Öğle Yemeği", "Sebze Çorbası", "1 x Kepçe (200 ml)", 200), ("Öğle Yemeği", "Izgara Köfte (Dana)", "3 x Köfte Kadar (90 g)", 90), ("Öğle Yemeği", "Mevsim Salata (Yağsız)", "1 x Kase (150 g)", 150), ("Öğle Yemeği", "Ayran", "1 x Su Bardağı (200 ml)", 200), ("Ara Öğün (İkindi)", "Yoğurt (Yarım Yağlı)", "1 x Kase (150 g)", 150), ("Ara Öğün (İkindi)", "Badem (Çiğ)", "10 x Adet (10 g)", 10), ("Akşam Yemeği", "Ispanak Yemeği", "1 x Porsiyon (200 g)", 200), ("Akşam Yemeği", "Tam Buğday Ekmeği", "1 x İnce Dilim (25 g)", 25), ("Akşam Yemeği", "Yoğurt (Yarım Yağlı)", "1 x Kase (150 g)", 150), ("Gece Öğünü", "Kivi", "1 x Orta Boy (100 g)", 100)],
    "Obez (Klinik Zayıflatma & Yüksek Posa/Protein - ~1300 kkal)": [("Sabah Kahvaltısı", "Yumurta (Haşlanmış)", "1 x Orta Boy (50 g)", 50), ("Sabah Kahvaltısı", "Beyaz Peynir (Yarım Yağlı)", "1 x Kibrit Kutusu (30 g)", 30), ("Sabah Kahvaltısı", "Çavdar Ekmeği", "1 x İnce Dilim (25 g)", 25), ("Sabah Kahvaltısı", "Domates (Taze)", "1 x Orta Boy (100 g)", 100), ("Sabah Kahvaltısı", "Yeşil Sivri Biber", "2 x Adet (50 g)", 50), ("Ara Öğün (Kuşluk)", "Elma", "1 x Küçük Boy (100 g)", 100), ("Öğle Yemeği", "Tavuk Göğsü (Izgara)", "1 x Porsiyon (120 g)", 120), ("Öğle Yemeği", "Mevsim Salata (Yağsız)", "1 x Büyük Kase (200 g)", 200), ("Öğle Yemeği", "Zeytinyağı", "1 x Tatlı Kaşığı (5 g)", 5), ("Öğle Yemeği", "Ayran", "1 x Su Bardağı (200 ml)", 200), ("Ara Öğün (İkindi)", "Kefir (Sade)", "1 x Su Bardağı (200 ml)", 200), ("Ara Öğün (İkindi)", "Ceviz İçi", "2 x Tam Ceviz (10 g)", 10), ("Akşam Yemeği", "Kabak Yemeği", "1 x Porsiyon (200 g)", 200), ("Akşam Yemeği", "Yoğurt (Yarım Yağlı)", "1 x Kase (150 g)", 150), ("Akşam Yemeği", "Çavdar Ekmeği", "1 x İnce Dilim (25 g)", 25)]
}
if "bekleyen_yukleme" in st.session_state:
    veri = st.session_state.pop("bekleyen_yukleme")
    st.session_state.list = veri.get("liste", [])
    st.session_state["k_danisan"] = veri.get("ad_kod", "Vaka Analizi #1")
    st.session_state["k_cins"] = veri.get("cins", "Kadın")
    st.session_state["k_yas"] = int(veri.get("yas", 25))
    st.session_state["k_boy"] = int(veri.get("boy", 165))
    st.session_state["k_kilo"] = float(veri.get("kilo", 60.0))
    st.session_state["k_tanı"] = veri.get("klinik_durum", "Sağlıklı / Standart")
    st.session_state["k_alerjen"] = veri.get("alerjenler", [])


with st.sidebar:
    st.header("🎓 Akademik & Klinik Bilgiler")
    ad = st.text_input("Hazırlayan", "Stj. Dyt. ...")
    bolum = st.text_input("Kurum / Bölüm", "Beslenme ve Diyetetik Bölümü")
    st.divider()
    st.header("🩺 Klinik Tanı & Alerjen Kalkanı")
    tanilar = ["Sağlıklı / Standart", "Tip 2 Diyabet (CHO Kontrollü)", "Hipertansiyon (DASH Diyeti)", "Demir Eksikliği Anemisi", "Gebelik (2. ve 3. Trimester)", "Emziklilik Dönemi"]
    klinik_durum = st.selectbox("Klinik Tanı / Özel Durum", tanilar, key="k_tanı")
    alerjenler = st.multiselect("Alerjen / İntolerans Kısıtları", ["Gluten (Çölyak)", "Laktoz / Süt Ürünleri", "Kuruyemiş / Yağlı Tohum", "Yumurta"], key="k_alerjen")
    st.divider()
    st.header("👤 Danışan Antropometrisi")
    danisan = st.text_input("Danışan Kodu / Adı", "Vaka Analizi #1", key="k_danisan")
    cins = st.selectbox("Cinsiyet", ["Kadın", "Erkek"], key="k_cins")
    yas = st.number_input("Yaş (yıl)", 1, 120, 25, key="k_yas")
    boy = st.number_input("Boy Uzunluğu (cm)", 50, 250, 165, key="k_boy")
    kilo = st.number_input("Vücut Ağırlığı (kg)", 10.0, 300.0, 60.0, 0.5, key="k_kilo")
    pals = {"Yatağa Bağımlı / Hareketsiz (1.2)": 1.2, "Hafif Aktif / Masa Başı (1.375)": 1.375, "Orta Aktif / Düzenli Yürüyüş (1.55)": 1.55, "Çok Aktif / Ağır Egzersiz (1.725)": 1.725}
    pal = pals[st.selectbox("Fiziksel Aktivite Düzeyi (PAL)", list(pals.keys()), index=1, key="k_pal")]

    arsiv = arsiv_yukle()
    c_ar1, c_ar2 = st.columns(2)
    if c_ar1.button("💾 Kaydet", use_container_width=True):
        arsiv[danisan] = {
            "cins": cins, "yas": yas, "boy": boy, "kilo": kilo,
            "klinik_durum": klinik_durum, "alerjenler": alerjenler,
            "liste": st.session_state.list
        }
        arsiv_kaydet(arsiv)
        st.success(f"'{danisan}' kaydedildi!")
    if arsiv:
        secili_kayit = st.selectbox("Kayıtlı Danışanlar", list(arsiv.keys()))
        c_y1, c_s1 = st.columns(2)
        if c_y1.button("📂 Yükle", use_container_width=True):
            veri = arsiv[secili_kayit]
            veri["ad_kod"] = secili_kayit
            st.session_state["bekleyen_yukleme"] = veri
            st.rerun()

            veri = arsiv[secili_kayit]
            veri["ad_kod"] = secili_kayit
            st.session_state.list = veri.get("liste", [])
            st.session_state["yuklenen_veri"] = veri
            st.rerun()
        if c_s1.button("🗑️ Sil", use_container_width=True):
            del arsiv[secili_kayit]
            arsiv_kaydet(arsiv)
            st.rerun()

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

def tamir_metin(s):
    s = str(s).strip()
    if "Ã" in s or "Ä" in s or "Å" in s:
        try:
            return s.encode("latin1").decode("utf-8")
        except Exception:
            return s
    return s

def hazirla_df(df):
    if df.empty:
        return pd.DataFrame(columns=K)
    if df.shape[1] == 1:
        df = df.iloc[:, 0].astype(str).str.split(";", expand=True)
    if df.shape[1] > 1 and "Kategori" in str(df.iloc[0, 0]):
        df = df.iloc[1:].reset_index(drop=True)
    
    veriler = []
    for i in range(len(df)):
        satir = df.iloc[i].tolist()
        if len(satir) < 2 or not str(satir[1]).strip() or str(satir[1]).strip() == "nan":
            continue
        while len(satir) < len(K):
            satir.append("0.0")
        yeni_satir = [tamir_metin(satir[0]), tamir_metin(satir[1])]
        for val in satir[2:len(K)]:
            try:
                yeni_satir.append(float(str(val).replace(",", ".").strip()))
            except Exception:
                yeni_satir.append(0.0)
        veriler.append(yeni_satir)
    return pd.DataFrame(veriler, columns=K)


def oku_guvenli(dosya):
    for enc in ["utf-8-sig", "utf-8", "cp1254", "latin1"]:
        try:
            return pd.read_csv(dosya, header=None, dtype=str, encoding=enc, on_bad_lines="skip")
        except Exception:
            continue
    return pd.DataFrame()

def yukle():
    if os.path.exists(F_ANA):
        df = oku_guvenli(F_ANA)
    else:
        df = pd.DataFrame([["Meyveler", "Elma", "52", "13.8", "0.3", "0.2", "2.4", "85.6", "0.1", "6", "3", "0.18", "0.02", "0.0", "4.6", "0.0"]])
    df = hazirla_df(df)
    if os.path.exists(F_OZEL):
        df_oz = oku_guvenli(F_OZEL)
        if not df_oz.empty:
            df = pd.concat([df, hazirla_df(df_oz)], ignore_index=True)
    return df.dropna(subset=["Besin Adı"])




db = yukle()
if "list" not in st.session_state: st.session_state.list = []
if "tarif_malzeme" not in st.session_state: st.session_state.tarif_malzeme = []

t1, t2, t3, t4, t5, t6, t7, t8, t9 = st.tabs(["🍽️ Diyet Planlama & Muadil", "🩺 Paket Diyet Önerici", "📏 Vücut Analizi", "📊 TÜBER / DRI & Grafik", "📄 BeBiS Klinik Raporu", "🍲 Fireli Tarif", "🔄 Değişim Listesi", "➕ Yeni Besin", "📚 Veri Tabanı"])

with t1:
    c1, c2, c3 = st.columns([1.5, 1.5, 2.5])
    kat = c1.selectbox("Besin Grubu", ["Tümü"] + sorted(db["Kategori"].dropna().unique().tolist()))
    ogun = c2.selectbox("Öğün", ["Sabah Kahvaltısı", "Ara Öğün (Kuşluk)", "Öğle Yemeği", "Ara Öğün (İkindi)", "Akşam Yemeği", "Gece Öğünü"])
    secenek = db["Besin Adı"].tolist() if kat == "Tümü" else db[db["Kategori"] == kat]["Besin Adı"].tolist()
    besin = c3.selectbox("Besin Seçimi", secenek)
    secili_satir = db[db["Besin Adı"] == besin].iloc[0] if besin else None
    secili_kat = str(secili_satir["Kategori"]).strip() if secili_satir is not None else "Sebzeler"
   
    for u in alerjen_kontrol(besin, secili_kat, alerjenler):
        st.error(u)
        
    kat_olculeri = OLCULER.get(secili_kat, {"Manuel Gram/ml": 1, "1 Porsiyon (100 g)": 100})
    p1, p2, p3, p4 = st.columns([2, 1.2, 1.5, 1])
    ham_liste = list(kat_olculeri.keys())
    ad_k = str(besin).lower()
    
    # Besin adına göre alakasız ölçüleri listeden ele
    olcu_listesi = ["Manuel Gram / ml"]
    for sec in ham_liste[1:]:
        s_k = sec.lower()
        if "yumurta" in ad_k or "menemen" in ad_k:
            if "yumurta" in s_k: olcu_listesi.append(sec)
        elif "peynir" in ad_k:
            if "peynir" in s_k or "kaşığı" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["süt", "ayran", "kefir"]):
            if "bardağı" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["yoğurt", "cacık"]):
            if "kase" in s_k or "kaşığı" in s_k: olcu_listesi.append(sec)
        elif "maden suyu" in ad_k:
            if "maden suyu" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["kola", "gazoz", "soğuk çay"]):
            if "kutu" in s_k or "bardağı" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["çay", "boza"]):
            if "çay bardağı" in s_k or "kupa" in s_k: olcu_listesi.append(sec)
        elif "kahve" in ad_k:
            if "fincan" in s_k or "kupa" in s_k: olcu_listesi.append(sec)
        elif "ekmek" in ad_k or "lavaş" in ad_k or "bazlama" in ad_k:
            if "dilim" in s_k: olcu_listesi.append(sec)
        elif "simit" in ad_k or "tost" in ad_k:
            if "simit" in s_k: olcu_listesi.append(sec)
        elif "poğaça" in ad_k or "açma" in ad_k:
            if "poğaça" in s_k: olcu_listesi.append(sec)
        elif "pilav" in ad_k or "makarna" in ad_k or "erişte" in ad_k or "kuskus" in ad_k or "yulaf" in ad_k:
            if "pilav" in s_k or "kaşığı" in s_k: olcu_listesi.append(sec)
        elif "çorba" in ad_k:
            if "çorba" in s_k: olcu_listesi.append(sec)
        elif "lahmacun" in ad_k:
            if "lahmacun" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["pide", "börek", "gözleme", "mantı", "iskender"]):
            if "pide" in s_k or "porsiyon" in s_k: olcu_listesi.append(sec)
        elif "köfte" in ad_k:
            if "köfte" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["pastırma", "sucuk", "salam", "sosis"]):
            if "dilim" in s_k: olcu_listesi.append(sec)
        elif "kıyma" in ad_k:
            if "kıyma" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["bal", "pekmez", "reçel", "fındık kreması", "fıstık ezmesi"]):
            if "kaşığı" in s_k: olcu_listesi.append(sec)
        elif "şeker" in ad_k:
            if "şeker" in s_k or "kaşığı" in s_k: olcu_listesi.append(sec)
        elif "bisküvi" in ad_k:
            if "bisküvi" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["tadelle", "çikolata", "gofret"]):
            if "tadelle" in s_k: olcu_listesi.append(sec)
        elif "baklava" in ad_k or "kadayıf" in ad_k or "kek" in ad_k or "brownie" in ad_k:
            if "dilim" in s_k: olcu_listesi.append(sec)
        elif "dondurma" in ad_k:
            if "dondurma" in s_k: olcu_listesi.append(sec)
        elif any(w in ad_k for w in ["sütlaç", "kazandibi", "güllaç", "aşure"]):
            if "kase" in s_k: olcu_listesi.append(sec)
        else:
            olcu_listesi.append(sec)

    # Eğer filtre sonrası sadece Manuel Gram kaldıysa kategori listesini geri yükle
    if len(olcu_listesi) == 1 and len(ham_liste) > 1:
        olcu_listesi = ham_liste

    varsayilan_idx = 1 if len(olcu_listesi) > 1 else 0
    olcu_birimi = p1.selectbox("Ölçü Birimi", olcu_listesi, index=varsayilan_idx)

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
        kafein_top, su_hed, akilli_uyarilar = klinik_akilli_analiz(dfp, klinik_durum, kilo)
        st.caption(f"💧 Toplam Sıvı Alımı: **{dfp['Su (g)'].sum():.0f} ml** (Hedef: {su_hed:.0f} ml) | ☕ Günlük Kafein: **{kafein_top:.0f} mg**")
        for tur, mesaj in akilli_uyarilar:
            if tur == "error": st.error(mesaj)
            elif tur == "warning": st.warning(mesaj)
            else: st.info(mesaj)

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

with t4:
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
            ten_g = dfp["Enerji (kkal)"].sum()
            if ten_g > 0:
                p_cho = round((dfp["Karbonhidrat (g)"].sum() * 4 / ten_g) * 100, 1)
                p_pro = round((dfp["Protein (g)"].sum() * 4 / ten_g) * 100, 1)
                p_yag = round(max(100.0 - p_cho - p_pro, 0.0), 1)
                st.write("**Makro Besin Enerji Dağılımı (%)**")
                halka_html = f"""
                <div style="display:flex; align-items:center; gap:20px; background:#f8f9fa; padding:15px; border-radius:10px; border:1px solid #ddd;">
                    <div style="width:120px; height:120px; border-radius:50%; background: conic-gradient(#2e7d32 0% {p_cho}%, #1565c0 {p_cho}% {p_cho+p_pro}%, #ef6c00 {p_cho+p_pro}% 100%); display:flex; align-items:center; justify-content:center;">
                        <div style="width:65px; height:65px; background:white; border-radius:50%; display:flex; align-items:center; justify-content:center; font-weight:bold; font-size:12px; color:#333;">{ten_g:.0f} kkal</div>
                    </div>
                    <div style="font-size:13px; color:#222; line-height:1.8;">
                        <div><span style="color:#2e7d32; font-weight:bold;">● Karbonhidrat:</span> %{p_cho} <small>(Ref: %45-60)</small></div>
                        <div><span style="color:#1565c0; font-weight:bold;">● Protein:</span> %{p_pro} <small>(Ref: %12-20)</small></div>
                        <div><span style="color:#ef6c00; font-weight:bold;">● Yağ:</span> %{p_yag} <small>(Ref: %20-35)</small></div>
                    </div>
                </div>
                """
                st.markdown(halka_html, unsafe_allow_html=True)


with t5:
    if st.session_state.list:
        dfp, dri = pd.DataFrame(st.session_state.list), getir_dri(cins, yas, klinik_durum)
        klinik_not = st.text_area("Klinik Değerlendirme Notu", f"Danışan '{klinik_durum}' protokolü ve {bki_yorum(bki)} sınıfı kapsamında TÜBER 2022 standartlarına göre değerlendirilmiştir.")
        md = [f"# BESLENME VE DİYETETİK KLİNİK RAPORU\n**Hazırlayan:** {ad} ({bolum}) | **Danışan:** {danisan} ({cins}, {yas} yaş) | **Tanı:** {klinik_durum}\n**Boy/Kilo:** {boy} cm / {kilo} kg | **BKİ:** {bki:.1f} kg/m² ({bki_yorum(bki)}) | **İVA:** {iva:.1f} kg | **Hedef Enerji:** {hedef_en:.0f} kkal\n"]
        cols_r = ["Öğün", "Besin", "Ölçü", "Miktar (g)", "Enerji (kkal)", "Karbonhidrat (g)", "Protein (g)", "Yağ (g)", "Lif (g)"]
        md.append("| " + " | ".join(cols_r) + " |\n| " + " | ".join(["---"]*len(cols_r)) + " |")
        for _, r in dfp[cols_r].iterrows(): md.append("| " + " | ".join(str(v) for v in r.values) + " |")

        md.append(f"\n**Klinik Not:** {klinik_not}")
        rapor_txt = "\n".join(md)
        st.divider()
        st.subheader("📋 Orijinal BeBiS Standart Excel Çıktısı (Reçete Kırılımlı & Öğün Oranlı)")
        df_bebis_excel = orijinal_bebis_tablosu(dfp)
        st.download_button("📗 Orijinal BeBiS Excel Dosyasını İndir (.csv)", df_bebis_excel.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"), f"{danisan}_Orijinal_BeBiS.csv", "text/csv", type="primary")
        st.dataframe(df_bebis_excel, use_container_width=True, hide_index=True)

        c1, c2 = st.columns(2)
        c1.download_button("📄 Klinik Raporu İndir (Yazdır / Kaydet)", rapor_txt.encode("utf-8"), f"{danisan}_Klinik_Rapor.md", "text/markdown", type="primary")
        c2.download_button("📥 Excel (CSV) İndir", dfp.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"), f"{danisan}_Veri.csv", "text/csv")
        st.markdown(rapor_txt)

with t6:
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

with t7:
    d1, d2, d3 = st.columns(3)
    sut_y, sut_yy, et = d1.number_input("Süt (Tam Yağlı)", 0.0, 20.0, 0.0, 0.5), d1.number_input("Süt (Yarım Yağlı)", 0.0, 20.0, 0.0, 0.5), d1.number_input("Et / Peynir", 0.0, 20.0, 0.0, 0.5)
    eyg, kuru, sebze = d2.number_input("Ekmek / Tahıl", 0.0, 25.0, 0.0, 0.5), d2.number_input("Kurubaklagil", 0.0, 10.0, 0.0, 0.5), d2.number_input("Sebze", 0.0, 15.0, 0.0, 0.5)
    meyve, yag, seker = d3.number_input("Meyve", 0.0, 15.0, 0.0, 0.5), d3.number_input("Yağ", 0.0, 20.0, 0.0, 0.5), d3.number_input("Şeker / Bal", 0.0, 15.0, 0.0, 0.5)
    d_kh = (sut_y*9)+(sut_yy*9)+(eyg*15)+(kuru*15)+(sebze*6)+(meyve*15)+(seker*10)
    d_pr = (sut_y*6)+(sut_yy*6)+(et*6)+(eyg*2)+(kuru*5)+(sebze*2)
    d_ya = (sut_y*6)+(sut_yy*3)+(et*5)+(yag*5)
    st.metric("Değişim Toplam Enerjisi", f"{(d_kh*4 + d_pr*4 + d_ya*9):.0f} kkal", f"Hedef: {hedef_en:.0f} kkal")

with t8:
    with st.form("f"):
        yk = st.selectbox("Kategori", ["Çorba ve Yemekler", "Et/Yumurta/Balık", "Süt Ürünleri", "Kurubaklagiller", "Ekmek ve Tahıllar", "Sebzeler", "Meyveler", "Yağ ve Kuruyemiş", "Tatlı ve İçecekler"])
        ya = st.text_input("Besin Adı (100 g için)")
        k1, k2, k3, k4 = st.columns(4)
        yen, ykh, ypr, yya = k1.number_input("Enerji", 0.0), k2.number_input("CHO", 0.0), k3.number_input("Protein", 0.0), k4.number_input("Yağ", 0.0)
        if st.form_submit_button("Kalıcı Kaydet", type="primary") and ya.strip():
            ykayit = pd.DataFrame([[yk, ya.strip().replace(",", " -"), yen, ykh, ypr, yya, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], columns=K)
            (pd.concat([hazirla_df(pd.read_csv(F_OZEL, on_bad_lines="skip")), ykayit], ignore_index=True) if os.path.exists(F_OZEL) else ykayit).to_csv(F_OZEL, index=False)
            st.rerun()

with t9:
    ara = st.text_input("Veri Tabanında Besin Ara...")
    st.dataframe(db[db["Besin Adı"].str.contains(ara, case=False, na=False)] if ara else db, use_container_width=True)
with t3:
    st.subheader("📏 Klinik Antropometri & Vücut Bileşimi Analizi")
    st.caption("Mezura ölçümleri (US Navy Formülü & DSÖ Kriterleri) kullanılarak vücut yağ yüzdesi, yağsız doku kütlesi ve metabolik risk analizi yapılır.")
    import math
    v1, v2, v3 = st.columns(3)
    bel = v1.number_input("Bel Çevresi (cm)", 40.0, 200.0, 75.0, 0.5, help="Göbek deliği hizasından ölçülür.")
    boyun = v2.number_input("Boyun Çevresi (cm)", 20.0, 70.0, 34.0, 0.5, help="Adem elmasının hemen altından ölçülür.")
    kalca = v3.number_input("Kalça Çevresi (cm)", 50.0, 220.0, 98.0, 0.5, help="Kalçanın en geniş noktasından ölçülür.")

    if cins == "Erkek":
        yag_yuzde = 495 / (1.0324 - 0.19077 * math.log10(max(bel - boyun, 1)) + 0.15456 * math.log10(boy)) - 450
        yag_sinif = "Sporcu (%6-13)" if yag_yuzde < 14 else ("Fit (%14-17)" if yag_yuzde < 18 else ("Kabul Edilebilir (%18-24)" if yag_yuzde < 25 else "Yüksek / Obez (%25+)"))
        bk_risk = "⚠️ Yüksek Metabolik Risk (DSÖ > 0.90)" if (bel / kalca) > 0.90 else "✅ Normal Metabolik Risk (DSÖ ≤ 0.90)"
    else:
        yag_yuzde = 495 / (1.29579 - 0.35004 * math.log10(max(bel + kalca - boyun, 1)) + 0.22100 * math.log10(boy)) - 450
        yag_sinif = "Sporcu (%14-20)" if yag_yuzde < 21 else ("Fit (%21-24)" if yag_yuzde < 25 else ("Kabul Edilebilir (%25-31)" if yag_yuzde < 32 else "Yüksek / Obez (%32+)"))
        bk_risk = "⚠️ Yüksek Metabolik Risk (DSÖ > 0.85)" if (bel / kalca) > 0.85 else "✅ Normal Metabolik Risk (DSÖ ≤ 0.85)"

    yag_yuzde = max(min(yag_yuzde, 65.0), 3.0)
    yag_kg = kilo * (yag_yuzde / 100.0)
    yagsiz_kg = kilo - yag_kg
    bel_kalca = bel / kalca
    bel_boy = bel / boy
    bb_risk = "⚠️ Artmış Kardiyometabolik Risk (≥ 0.50)" if bel_boy >= 0.50 else "✅ İdeal Sınırda (< 0.50)"

    st.divider()
    m_v1, m_v2, m_v3, m_v4 = st.columns(4)
    m_v1.metric("Tahmini Vücut Yağ Oranı", f"%{yag_yuzde:.1f}", yag_sinif)
    m_v2.metric("Vücut Yağ Kütlesi", f"{yag_kg:.1f} kg", f"Toplam: {kilo:.1f} kg")
    m_v3.metric("Yağsız Vücut Kütlesi (LBM)", f"{yagsiz_kg:.1f} kg", f"%{(100 - yag_yuzde):.1f} Aktif Doku")
    m_v4.metric("Bel / Kalça Oranı", f"{bel_kalca:.2f}", f"Bel / Boy: {bel_boy:.2f}")

    st.info(f"**Klinik Değerlendirme Özeti:**\n* **Bel / Kalça Analizi:** {bk_risk}\n* **Bel / Boy Analizi:** {bb_risk} *(Kural: Bel çevresi, boy uzunluğunun yarısından az olmalıdır)*")
    st.bar_chart(pd.DataFrame({"Kütle (kg)": [round(yagsiz_kg, 1), round(yag_kg, 1)]}, index=["Yağsız Doku Kütlesi (Kas/Su/Kemik)", "Vücut Yağ Kütlesi"]))
