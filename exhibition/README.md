# Sergi Kurulum, Docker ve QR Dağıtım Rehberi

Bu klasör, **SMS-Filtering (v1.0.0)** projesini proje sergisinde sorunsuz sunabilmeniz ve ziyaretçilerin Android telefonlarına tek tıkla kurabilmesi için hazırlanmış tüm materyalleri içerir.

## 1. Üretilen Sergi Dosyaları
- `SMS-Filtering-Sergi-Afisi.pdf` — Baskıya hazır dikey A3 sergi afişi (vektörel PDF)
- `SMS-Filtering-Sergi-Afisi.png` — Yüksek çözünürlüklü afiş görseli (`2480 × 3508 px`)
- `qr-masa-karti.png` — Sergi masasında demo telefonun yanına koyulabilecek dikey QR kurulum kartı
- `qr-apk-indir.png` — Tekil yüksek çözünürlüklü QR kod görseli
- `sms-filtering-v1.0.0.apk` — Android 7.0+ (`minSdk 24`) ile uyumlu, **v1/v2/v3 imzalı release APK** (en güncel `RcsNotificationListenerService` dahil)

---

## 2. QR Kodunu Canlıya Alma (2 Seçenek)

### Seçenek A (Önerilen — Basılı Afiş İçin Kalıcı Link)
Afiş ve masa kartındaki QR kod varsayılan olarak şu kalıcı adrese ayarlıdır:
`https://github.com/TahaBahadir1/SMS-Filtering/releases/latest/download/sms-filtering.apk`

1. GitHub deponuzda **Releases → `v1.0.0`** sayfasını açın (yoksa `v1.0.0` etiketi üzerine yeni Release oluşturun).
2. `exhibition/sms-filtering-v1.0.0.apk` dosyasını yükleyip dosya adını **`sms-filtering.apk`** olarak kaydedin (Latest release olarak işaretli olsun).
3. Artık sergi salonunda internet bağlantısı olan her ziyaretçi kamerasını okutarak doğrudan APK’yı indirebilir; dizüstü bilgisayar IP’si değişse bile basılı afiş geçerliliğini korur.

### Seçenek B (Sergi Alanında Yerel Docker Portalı / Tünel ile Sunma)
GitHub yerine doğrudan kendi Docker `portal` konteyneriniz üzerinden dağıtmak isterseniz:

```powershell
# 1. Tüm çalışma zamanı yığınını (PostgreSQL + Server + APK Portalı) başlatın
docker compose up --build -d

# 2. (İsteğe bağlı) Dış ağdan HTTPS erişimi için Cloudflare Tunnel açın
docker compose --profile tunnel up -d
docker logs sms-filtering-tunnel
```

Ardından QR kodunu ve afişi yerel Wi-Fi IP’nize veya tünel adresinize göre **tek komutla** güncelleyin:

```powershell
python scripts/generate_exhibition_assets.py --url "http://<BILGISAYAR-IP>:8088/download/sms-filtering.apk"
```

---

## 3. Tam Docker Komut Özeti

| Amaç | Komut |
|---|---|
| Sunucu + PostgreSQL + APK Dağıtım Portalını başlat | `docker compose up --build -d` |
| Yapay Zeka değerlendirmesini Docker içinde çalıştır | `docker compose --profile ai run --rm ai` |
| AI model kıyaslamasını Docker içinde çalıştır | `docker compose --profile ai run --rm ai python model_comparison.py` |
| Android APK derlemesini Docker içinde çalıştır | `docker compose --profile android-build run --rm android-builder` |
| Portal + API için geçici HTTPS tüneli aç | `docker compose --profile tunnel up -d` |

> **Not:** `portal` servisi (`http://localhost:8088`) hem mobil kurulum sayfasını ve `/download/sms-filtering.apk` dosyasını sunar, hem de `/api/` isteklerini `server:8080` servisine yönlendirir.
