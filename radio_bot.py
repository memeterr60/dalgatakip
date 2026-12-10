liste_aktif = True
import re
import time
import requests

BOT_TOKEN = "9190537342:AAHIRf8wodhI5XwPlSM2A8ejcFxM3Q2owbw"
CHAT_ID = "6834317176"
KAYNAK_URL = "https://radyo.io/simdi"
FREKANS_KAYNAK_URL = "https://radyotara.com/radyo-kanallari/istanbul/"
CHECK_INTERVAL = 30

MANUEL_FREKANSLAR: dict[str, str] = {
    "Damla FM": "87.6",
    "Radyo Arabesk": "87.8",
    "Bizim FM": "87.9",
    "Radyo 34": "88.0",
    "TRT Radyo 3": "88.2",
    "Lalegül FM": "88.4",
    "İstanbul FM": "88.6",
    "A Haber Radyo": "88.8",
    "JoyTürk FM": "89.0",
    "Joy Turk": "89.0",
    "Alem FM": "89.2",
    "Kalp FM": "89.4",
    "Can FM": "89.5",
    "Müjde FM": "89.6",
    "Show Radyo": "89.8",
    "Radyo Viva": "90.0",
    "A Spor Radyo": "90.2",
    "Habertürk Radyo": "90.4",
    "RD 2000 FM": "90.6",
    "Süper FM": "90.8",
    "Super FM": "90.8",
    "Radyo Alaturka": "91.0",
    "Radyo 45'lik": "91.2",
    "TRT FM": "91.4",
    "Kiss FM": "91.6",
    "Kral FM": "92.0",
    "CNN Türk Radyo": "92.5",
    "Bloomberg HT Radyo": "92.7",
    "TGRT FM": "93.1",
    "Radyo Turkuvaz": "93.5",
    "Radio FG": "93.7",
    "Polis Radyosu": "94.1",
    "Radyo Ekin": "94.4",
    "Rock FM": "94.5",
    "Kral Pop": "94.7",
    "Slow Türk": "95.4",
    "TRT Radyo 1": "95.6",
    "Radyo Eksen": "96.2",
    "Cem Radyo": "96.4",
    "Erkam Radyo": "96.8",
    "Radyo Fenerbahçe": "97.0",
    "Metro FM": "97.2",
    "Best FM": "98.4",
    "TRT Türkü": "98.6",
    "PAL FM": "99.0",
    "PAL Nostalji": "99.2",
    "Pal Nostalji": "99.2",
    "PowerTürk FM": "99.8",
    "Power FM": "100.0",
    "Kral Türk FM": "100.2",
    "Radyo Fenomen": "100.4",
    "Joy FM": "100.6",
    "Semerkand Radyo": "101.2",
    "Number One FM": "102.4",
    "NTV Radyo": "102.8",
    "TRT Radyo 4": "103.4",
    "Radyo D": "104.0",
    "Radyo Trafik": "104.2",
    "Radyo 7": "104.6",
    "Pal Doğa": "104.8",
    "Moral FM": "105.0",
    "Vav Radyo": "105.2",
    "Baba Radyo": "105.6",
    "Virgin Radio": "106.2",
    "Akra FM": "107.6",
}

ISTANBUL_DISI_SEHIRLER = {
    "adana",
    "adiyaman",
    "afyon",
    "agri",
    "aksaray",
    "amasya",
    "ankara",
    "antalya",
    "ardahan",
    "artvin",
    "aydin",
    "balikesir",
    "bartin",
    "batman",
    "bayburt",
    "bilecik",
    "bingol",
    "bitlis",
    "bolu",
    "burdur",
    "bursa",
    "canakkale",
    "cankiri",
    "corum",
    "denizli",
    "diyarbakir",
    "duzce",
    "edirne",
    "elazig",
    "erzincan",
    "erzurum",
    "eskisehir",
    "gaziantep",
    "giresun",
    "gumushane",
    "hakkari",
    "hatay",
    "igdir",
    "isparta",
    "kahramanmaras",
    "karabuk",
    "karaman",
    "kars",
    "kastamonu",
    "kayseri",
    "kilis",
    "kirikkale",
    "kirklareli",
    "kirsehir",
    "kocaeli",
    "konya",
    "kutahya",
    "malatya",
    "manisa",
    "mardin",
    "mersin",
    "mugla",
    "mus",
    "nevsehir",
    "nigde",
    "ordu",
    "osmaniye",
    "rize",
    "sakarya",
    "samsun",
    "sanliurfa",
    "siirt",
    "sinop",
    "sirnak",
    "sivas",
    "tekirdag",
    "tokat",
    "trabzon",
    "tunceli",
    "munzur",
    "usak",
    "van",
    "yalova",
    "yozgat",
    "zonguldak",
}

YASAKLI_KELIMELER = {
    "radyo.io",
    "radyotara",
    "keşfet",
    "şu an",
    "en çok çalanlar",
    "türler",
    "harita",
    "şarkı bul",
    "radyo hafızası",
    "iller",
    "light",
    "dark",
    "true",
    "false",
    "null",
    "children",
}

LISTE_KOMUTLARI = {"radyo", "/radyo", "radio", "/radio", "/tumu", "/calan"}


def send_telegram_message(text: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    response = requests.post(
        url,
        data={"chat_id": CHAT_ID, "text": text},
        timeout=15,
    )
    response.raise_for_status()


def turkce_duzelt(metin: str) -> str:
    if not metin:
        return metin
    try:
        return metin.encode("latin1").decode("utf-8")
    except Exception:
        return metin


def norm_metin(metin: str) -> str:
    tr_map = str.maketrans(
        {
            "ı": "i",
            "İ": "i",
            "ğ": "g",
            "Ğ": "g",
            "ü": "u",
            "Ü": "u",
            "ş": "s",
            "Ş": "s",
            "ö": "o",
            "Ö": "o",
            "ç": "c",
            "Ç": "c",
        }
    )
    temiz = metin.translate(tr_map).lower().replace("-", " ")
    return re.sub(r"\s+", " ", temiz).strip()


def kanal_anahtari(kanal: str) -> str:
    return re.sub(r"[^a-z0-9]", "", norm_metin(kanal))


def istanbul_frekanslarini_yukle() -> dict[str, str]:
    frekanslar: dict[str, str] = {}
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        }
        resp = requests.get(FREKANS_KAYNAK_URL, headers=headers, timeout=15)
        resp.raise_for_status()

        temiz_html = re.sub(r"<[^>]+>", " ", resp.text)
        temiz_html = re.sub(r"\s+", " ", turkce_duzelt(temiz_html))

        eslesmeler = re.findall(
            r"([A-ZÇĞİÖŞÜa-zçğıöşü0-9\s'&.-]{2,45}?)\s+(8[7-9]\.\d|9\d\.\d|10[0-8]\.\d)\s*MHz",
            temiz_html,
            flags=re.I,
        )
        for radyo_adi, frk in eslesmeler:
            temiz_ad = re.sub(
                r"\b(İlçe|Yeniden İletim|Detaylar):.*$", "", radyo_adi, flags=re.I
            ).strip()
            anahtar = norm_metin(temiz_ad)
            if len(anahtar) >= 2 and not anahtar.startswith("frekans"):
                frekanslar.setdefault(anahtar, frk.strip())
    except Exception as exc:
        print(f"Frekans listesi alınamadı (manuel liste kullanılacak): {exc}")

    for ad, frk in MANUEL_FREKANSLAR.items():
        frekanslar[norm_metin(ad)] = frk

    print(f"Yüklenen İstanbul frekans kaydı: {len(frekanslar)}")
    return frekanslar


def gecerli_kanal_adi_mi(aday: str) -> bool:
    temiz = aday.strip()
    if len(temiz) < 2 or len(temiz) > 36:
        return False
    if temiz.startswith(("/", "http", "$", "Radyo #")):
        return False
    if temiz.lower() in YASAKLI_KELIMELER:
        return False
    if re.fullmatch(r"[\d\s._-]+", temiz):
        return False
    return True


def slug_temizle(aday: str) -> str:
    temiz = aday.strip()
    if "-" in temiz and " " not in temiz:
        kelimeler = [k.capitalize() for k in temiz.split("-") if k]
        return " ".join(kelimeler)
    return temiz


def frekans_bul(
    kanal: str,
    kanal_bulundu: bool,
    frekans_tablosu: dict[str, str],
) -> str:
    if not kanal_bulundu:
        return ""

    kanal_norm = norm_metin(kanal)
    kanal_kompakt = kanal_anahtari(kanal)

    if kanal_norm in frekans_tablosu:
        return frekans_tablosu[kanal_norm]

    for ad, frk in frekans_tablosu.items():
        if kanal_anahtari(ad) == kanal_kompakt and kanal_kompakt:
            return frk

    en_iyi_ad = ""
    en_iyi_frk = ""
    for ad, frk in frekans_tablosu.items():
        if len(ad) < 4:
            continue
        kelime_eslesmesi = re.search(rf"\b{re.escape(ad)}\b", kanal_norm)
        ters_kelime_eslesmesi = re.search(rf"\b{re.escape(kanal_norm)}\b", ad)
        if kelime_eslesmesi or ters_kelime_eslesmesi:
            if len(ad) > len(en_iyi_ad):
                en_iyi_ad = ad
                en_iyi_frk = frk

    return en_iyi_frk


def istanbul_radyosu_mu(kanal: str, frekans: str, frekans_tablosu: dict[str, str]) -> bool:
    kanal_norm = norm_metin(kanal)
    if not kanal_norm:
        return False

    for sehir in ISTANBUL_DISI_SEHIRLER:
        if re.search(rf"\b{re.escape(sehir)}\b", kanal_norm):
            return False

    if frekans:
        return True
    if "istanbul" in kanal_norm:
        return True

    kanal_kompakt = kanal_anahtari(kanal)
    for ad in frekans_tablosu:
        if kanal_anahtari(ad) == kanal_kompakt:
            return True

    return False


def kanal_adi_bul(onceki_metin: str, sonraki_metin: str, sira_no: int) -> tuple[str, bool]:
    isim_deseni = r'"(?:radioName|stationName|channelName|radyo_adi|station_name|name)"\s*:\s*"([^"]{2,40})"'
    slug_deseni = r'"slug"\s*:\s*"([^"]{2,40})"'

    for aday in re.findall(isim_deseni, sonraki_metin[:300]):
        temiz = turkce_duzelt(aday).strip()
        if gecerli_kanal_adi_mi(temiz):
            return temiz, True

    for aday in reversed(re.findall(isim_deseni, onceki_metin[-1400:])):
        temiz = turkce_duzelt(aday).strip()
        if gecerli_kanal_adi_mi(temiz):
            return temiz, True

    for aday in re.findall(slug_deseni, sonraki_metin[:300]):
        temiz = slug_temizle(turkce_duzelt(aday))
        if gecerli_kanal_adi_mi(temiz):
            return temiz, True

    for aday in reversed(re.findall(slug_deseni, onceki_metin[-1400:])):
        temiz = slug_temizle(turkce_duzelt(aday))
        if gecerli_kanal_adi_mi(temiz):
            return temiz, True

    return f"Radyo #{sira_no}", False


def parca_formatla(kanal: str, parca: str, frekans: str) -> str:
    frk_eki = f" ({frekans} FM)" if frekans else ""
    return f"[{kanal}{frk_eki}] {parca}"


def fetch_radyo_io_tracks(frekans_tablosu: dict[str, str]) -> dict[str, str]:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    resp = requests.get(KAYNAK_URL, headers=headers, timeout=15)
    resp.raise_for_status()
    html = resp.text

    next_push = "\n".join(re.findall(r"self\.__next_f\.push\(\[.*?\]\)", html, flags=re.S))
    temiz_metin = (
        next_push.replace('\\"', '"')
        .replace("\\u003c", "<")
        .replace("\\u003e", ">")
        .replace("\\u0026", "&")
    )
    temiz_metin = temiz_metin.encode("utf-8").decode("unicode_escape", errors="ignore")

    etiketler = list(re.finditer(r'"(np_artist|np_title)"\s*:\s*"([^"]*)"', temiz_metin))
    kayitlar: list[tuple[int, int, str, str]] = []
    bekleyen_artist: tuple[int, str] | None = None

    for m in etiketler:
        tur = m.group(1)
        deger = turkce_duzelt(m.group(2)).strip()
        if tur == "np_artist":
            bekleyen_artist = (m.start(), deger)
        elif tur == "np_title" and bekleyen_artist is not None:
            art_pos, art_val = bekleyen_artist
            if m.end() - art_pos <= 600:
                kayitlar.append((art_pos, m.end(), art_val, deger))
            bekleyen_artist = None

    sonuclar: dict[str, str] = {}
    onceki_bitis = 0

    for idx, (art_pos, title_end, sanatci, sarki) in enumerate(kayitlar, start=1):
        if not sanatci and not sarki:
            onceki_bitis = title_end
            continue

        parca = f"{sanatci} - {sarki}".strip(" -")
        aralik_metni = temiz_metin[onceki_bitis:art_pos]
        sonraki_metin = temiz_metin[art_pos : title_end + 300]

        kanal, kanal_bulundu = kanal_adi_bul(aralik_metni, sonraki_metin, idx)
        frekans = frekans_bul(kanal, kanal_bulundu, frekans_tablosu)
        onceki_bitis = title_end

        if not istanbul_radyosu_mu(kanal, frekans, frekans_tablosu):
            continue

        anahtar = kanal_anahtari(kanal) or f"radyo{idx}"
        if anahtar not in sonuclar:
            sonuclar[anahtar] = parca_formatla(kanal, parca, frekans)

    print(f"Bulunan İstanbul radyo kaydı: {len(sonuclar)}")
    return sonuclar


def handle_commands(
    last_update_id: int | None,
    son_calanlar: dict[str, str],
frekans_tablosu: dict[str, str],
) -> tuple[int | None, dict[str, str]]:
    global liste_aktif
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    params = {"timeout": 1}
    if last_update_id is not None:
        params["offset"] = last_update_id + 1

    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    for item in data.get("result", []):
        update_id = item["update_id"]
        last_update_id = update_id

        msg = item.get("message") or {}
        chat_id = str((msg.get("chat") or {}).get("id", ""))
        raw_text = (msg.get("text") or "").strip()
        text_lower = raw_text.lower()
        if chat_id != CHAT_ID:
            continue
        if text_lower in {"durdur", "/durdur"}:
            liste_aktif = False
            send_telegram_message("Bot komutları durduruldu. Yeniden açmak için 'baslat' yazabilirsin.")
            continue

        if text_lower in {"baslat", "/baslat"}:
            liste_aktif = True
            send_telegram_message("Bot komutları tekrar aktif.")
            continue

        if not liste_aktif:
            send_telegram_message("Bot şu an durdurulmuş durumda. Açmak için 'baslat' yaz.")
            continue

        if text_lower in LISTE_KOMUTLARI:
            canli = fetch_radyo_io_tracks(frekans_tablosu)
            if canli:
                son_calanlar = canli.copy()
            if not son_calanlar:
                send_telegram_message("Şu an canlı İstanbul radyo verisi çekilemedi.")
            else:
                satirlar = [f"• {deger}" for deger in list(son_calanlar.values())[:25]]
                send_telegram_message("İstanbul canlı çalan parçalar:\n" + "\n".join(satirlar))

        elif text_lower.startswith("/ara"):
            aranan = raw_text[4:].strip().lower()
            if not aranan:
                send_telegram_message("Kullanım: /ara sanatçı, şarkı veya İstanbul radyo adı")
                continue

            canli = fetch_radyo_io_tracks(frekans_tablosu)
            if canli:
                son_calanlar = canli.copy()

            eslesenler = [
                f"• {deger}"
                for anahtar, deger in son_calanlar.items()
                if aranan in deger.lower() or aranan in anahtar
            ]

            if not eslesenler:
                send_telegram_message(
                    f'"{raw_text[4:].strip()}" için İstanbul radyolarında canlı kayıt bulunamadı.'
                )
            else:
                send_telegram_message(
                    f'"{raw_text[4:].strip()}" için İstanbul sonuçları ({len(eslesenler)}):\n'
                    + "\n".join(eslesenler[:25])
                )

    return last_update_id, son_calanlar


def main() -> None:
    frekans_tablosu = istanbul_frekanslarini_yukle()
    send_telegram_message("DalgaTakip aktif. 'radyo' veya '/radyo' yazarak canlı liste alabilirsin.")
    son_calanlar: dict[str, str] = {}
    last_update_id: int | None = None
    ilk_tarama = True

    while True:
        try:
            last_update_id, son_calanlar = handle_commands(
                last_update_id,
                son_calanlar,
                frekans_tablosu,
            )
            guncel = fetch_radyo_io_tracks(frekans_tablosu)

            if ilk_tarama:
                son_calanlar = guncel.copy()
                ilk_tarama = False
            else:
                for anahtar, deger in guncel.items():
                    if son_calanlar.get(anahtar) != deger:
                        send_telegram_message(deger)
                        son_calanlar[anahtar] = deger
        except Exception as exc:
            print(f"Hata: {exc}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()