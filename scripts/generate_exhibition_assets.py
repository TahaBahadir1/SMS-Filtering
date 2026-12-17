"""
SMS-Filtering Sergi Materyalleri Üreticisi (QR Kod, Masa Kartı ve A3 Sergi Afişi).

Kullanım:
  python scripts/generate_exhibition_assets.py
  python scripts/generate_exhibition_assets.py --url http://192.168.1.45:8088/download/sms-filtering.apk
"""

import argparse
import base64
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import qrcode
from qrcode.constants import ERROR_CORRECT_Q

DEFAULT_APK_URL = (
    "https://github.com/TahaBahadir1/SMS-Filtering/releases/latest/download/sms-filtering.apk"
)

ROOT = Path(__file__).resolve().parent.parent
EXHIBITION_DIR = ROOT / "exhibition"
ASSETS_DIR = EXHIBITION_DIR / "assets"


def find_browser() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Chrome veya Edge tarayıcısı bulunamadı.")


def to_data_uri(path: Path, mime: str = "image/png") -> str:
    raw = path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def generate_qr_image(url: str, out_path: Path, box_size: int = 24) -> Path:
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_Q,
        box_size=box_size,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0F172A", back_color="#FFFFFF").convert("RGB")
    img.save(out_path, format="PNG")
    return out_path


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    font_candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in font_candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def generate_desk_card(qr_path: Path, icon_path: Path, url: str, out_path: Path) -> Path:
    """Sergi masası için dikey QR kurulum kartı (1200x1650 px) üretir."""
    w, h = 1200, 1650
    card = Image.new("RGB", (w, h), "#0F172A")
    draw = ImageDraw.Draw(card)

    # Dış çerçeve ve iç beyaz QR alanı
    draw.rounded_rectangle([36, 36, w - 36, h - 36], radius=44, fill="#111827", outline="#334155", width=3)

    # Üst uygulama ikonu ve başlık
    icon = Image.open(icon_path).convert("RGBA").resize((124, 124), Image.LANCZOS)
    card.paste(icon, (92, 92), icon)

    font_title = load_font(54, bold=True)
    font_sub = load_font(30, bold=False)
    font_cta = load_font(42, bold=True)
    font_hint = load_font(28, bold=False)
    font_url = load_font(19, bold=False)

    draw.text((246, 98), "SMS-Filtering", font=font_title, fill="#F8FAFC")
    draw.text((246, 166), "VaultTech · Gizlilik Odaklı SMS Kalkanı", font=font_sub, fill="#94A3B8")

    # QR beyaz kutu
    qr_box_top = 270
    qr_box_bottom = 1190
    draw.rounded_rectangle(
        [120, qr_box_top, w - 120, qr_box_bottom],
        radius=36,
        fill="#FFFFFF",
    )

    qr_img = Image.open(qr_path).convert("RGB").resize((820, 820), Image.NEAREST)
    card.paste(qr_img, ((w - 820) // 2, qr_box_top + 50))

    # Alt yönlendirme metni
    cta_text = "Android Cihazına Kur & Dene"
    bbox = draw.textbbox((0, 0), cta_text, font=font_cta)
    draw.text(((w - (bbox[2] - bbox[0])) // 2, 1240), cta_text, font=font_cta, fill="#34D399")

    steps = "1. Kamerayı okut   ·   2. APK'yı indir   ·   3. İzin ver & test et"
    bbox2 = draw.textbbox((0, 0), steps, font=font_hint)
    draw.text(((w - (bbox2[2] - bbox2[0])) // 2, 1315), steps, font=font_hint, fill="#E2E8F0")

    spec = "Android 7.0+ (API 24+)  ·  Sürüm v1.0.0  ·  Çevrimdışı Çalışır"
    bbox3 = draw.textbbox((0, 0), spec, font=font_hint)
    draw.text(((w - (bbox3[2] - bbox3[0])) // 2, 1385), spec, font=font_hint, fill="#94A3B8")

    clean_url = url.replace("https://", "").replace("http://", "")
    bbox4 = draw.textbbox((0, 0), clean_url, font=font_url)
    if (bbox4[2] - bbox4[0]) > (w - 140) and "/" in clean_url:
        mid = clean_url.find("/releases") if "/releases" in clean_url else len(clean_url) // 2
        line1, line2 = clean_url[:mid], clean_url[mid:]
        b1 = draw.textbbox((0, 0), line1, font=font_url)
        b2 = draw.textbbox((0, 0), line2, font=font_url)
        draw.text(((w - (b1[2] - b1[0])) // 2, 1495), line1, font=font_url, fill="#94A3B8")
        draw.text(((w - (b2[2] - b2[0])) // 2, 1528), line2, font=font_url, fill="#64748B")
    else:
        draw.text(((w - (bbox4[2] - bbox4[0])) // 2, 1510), clean_url, font=font_url, fill="#94A3B8")

    card.save(out_path, format="PNG")
    return out_path


def build_poster_html(url: str, qr_path: Path, icon_path: Path, screen_path: Path, out_html: Path) -> Path:
    qr_uri = to_data_uri(qr_path)
    icon_uri = to_data_uri(icon_path)
    screen_uri = to_data_uri(screen_path)
    display_url = url.replace("https://", "").replace("http://", "")
    if "/releases" in display_url:
        display_url = display_url.replace("/releases", "<br/>/releases")

    html = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <title>SMS-Filtering Sergi Afişi</title>
  <style>
    @page {
      size: 297mm 420mm;
      margin: 0;
    }
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }
    html, body {
      width: 1240px;
      height: 1754px;
      overflow: hidden;
      font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, Arial, sans-serif;
      background: #0B1120;
      color: #F8FAFC;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }
    .poster {
      width: 1240px;
      height: 1754px;
      padding: 52px 56px 42px 56px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      background:
        radial-gradient(circle at 86% 12%, rgba(37, 99, 235, 0.16), transparent 36%),
        radial-gradient(circle at 12% 84%, rgba(16, 185, 129, 0.12), transparent 38%),
        linear-gradient(180deg, #0B1120 0%, #0F172A 55%, #0B1120 100%);
      position: relative;
    }

    /* Üst Kurumsal Şerit */
    .topbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid rgba(148, 163, 184, 0.2);
      padding-bottom: 20px;
    }
    .brand-left {
      display: flex;
      align-items: center;
      gap: 16px;
    }
    .app-icon {
      width: 62px;
      height: 62px;
      border-radius: 15px;
      box-shadow: 0 10px 24px rgba(0, 0, 0, 0.45);
    }
    .uni-label {
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 1.4px;
      color: #94A3B8;
      text-transform: uppercase;
    }
    .product-name {
      font-size: 26px;
      font-weight: 800;
      color: #FFFFFF;
      letter-spacing: -0.3px;
      margin-top: 2px;
    }
    .team-pill {
      background: rgba(30, 41, 59, 0.9);
      border: 1px solid rgba(148, 163, 184, 0.28);
      padding: 10px 18px;
      border-radius: 999px;
      font-size: 16px;
      font-weight: 700;
      color: #E2E8F0;
      letter-spacing: 0.6px;
    }
    .team-pill span {
      color: #34D399;
    }

    /* Hero Alanı */
    .hero {
      margin-top: 24px;
    }
    .hero-tag {
      display: inline-block;
      background: rgba(16, 185, 129, 0.14);
      border: 1px solid rgba(16, 185, 129, 0.4);
      color: #6EE7B7;
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 0.8px;
      text-transform: uppercase;
      padding: 6px 14px;
      border-radius: 999px;
      margin-bottom: 14px;
    }
    .hero h1 {
      font-size: 56px;
      font-weight: 850;
      line-height: 1.08;
      letter-spacing: -1.2px;
      color: #FFFFFF;
      max-width: 1060px;
    }
    .hero h1 em {
      font-style: normal;
      color: #34D399;
    }
    .hero p {
      margin-top: 14px;
      font-size: 22px;
      line-height: 1.42;
      color: #CBD5E1;
      max-width: 1020px;
    }

    /* Ana 2 Sütunlu Gövde */
    .grid {
      display: grid;
      grid-template-columns: 1.12fr 0.88fr;
      gap: 34px;
      margin-top: 26px;
      flex: 1;
      align-items: stretch;
    }
    .col-left {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 22px;
    }
    .col-right {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 22px;
    }

    .section-title {
      font-size: 16px;
      font-weight: 800;
      letter-spacing: 1.2px;
      text-transform: uppercase;
      color: #93C5FD;
      margin-bottom: 12px;
    }

    /* Kontrast SMS Senaryo Kartları */
    .sms-stack {
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .sms-card {
      background: #162033;
      border: 1px solid #293548;
      border-radius: 16px;
      padding: 18px 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
    }
    .sms-card.allow { border-left: 6px solid #10B981; }
    .sms-card.block { border-left: 6px solid #EF4444; }
    .sms-sender {
      font-size: 18px;
      font-weight: 800;
      color: #FFFFFF;
    }
    .sms-body {
      font-size: 15.5px;
      color: #CBD5E1;
      margin-top: 4px;
      line-height: 1.38;
    }
    .sms-note {
      font-size: 13.5px;
      color: #94A3B8;
      margin-top: 5px;
      font-weight: 600;
    }
    .verdict {
      flex-shrink: 0;
      font-size: 14px;
      font-weight: 800;
      padding: 8px 14px;
      border-radius: 10px;
      letter-spacing: 0.4px;
      text-align: center;
      min-width: 112px;
    }
    .verdict.allow {
      background: rgba(16, 185, 129, 0.16);
      color: #4ADE80;
      border: 1px solid rgba(16, 185, 129, 0.45);
    }
    .verdict.block {
      background: rgba(239, 68, 68, 0.16);
      color: #FCA5A5;
      border: 1px solid rgba(239, 68, 68, 0.45);
    }

    /* 3 Adımlı Mimari Şeridi */
    .pipeline {
      background: #131C2E;
      border: 1px solid #263349;
      border-radius: 18px;
      padding: 22px 22px;
    }
    .steps {
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .step {
      display: flex;
      align-items: flex-start;
      gap: 14px;
    }
    .step-num {
      width: 36px;
      height: 36px;
      border-radius: 10px;
      background: #1E3A8A;
      color: #93C5FD;
      font-size: 16px;
      font-weight: 800;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      margin-top: 2px;
    }
    .step h3 {
      font-size: 18px;
      font-weight: 700;
      color: #F8FAFC;
    }
    .step p {
      font-size: 15px;
      color: #94A3B8;
      line-height: 1.42;
      margin-top: 3px;
    }

    /* 2x2 Kanıtlanmış Metrik Kutuları */
    .metrics {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
    }
    .metric {
      background: #162033;
      border: 1px solid #293548;
      border-radius: 16px;
      padding: 18px 20px;
    }
    .metric-val {
      font-size: 42px;
      font-weight: 850;
      letter-spacing: -0.8px;
      line-height: 1.05;
    }
    .metric-val.green { color: #34D399; }
    .metric-val.blue { color: #60A5FA; }
    .metric-val.amber { color: #FBBF24; }
    .metric-lbl {
      font-size: 16px;
      font-weight: 700;
      color: #F1F5F9;
      margin-top: 7px;
    }
    .metric-sub {
      font-size: 13.5px;
      color: #94A3B8;
      margin-top: 3px;
    }

    /* Sağ Sütun: Gerçek Telefon Mockup + QR Kutusu */
    .phone-stage {
      background: linear-gradient(145deg, #162033, #0F172A);
      border: 1px solid #293548;
      border-radius: 22px;
      padding: 22px 22px;
      display: flex;
      flex-direction: column;
      align-items: center;
      flex: 1;
      justify-content: center;
    }
    .phone-frame {
      width: 342px;
      border-radius: 32px;
      padding: 9px;
      background: #020617;
      border: 2px solid #475569;
      box-shadow: 0 24px 48px rgba(0, 0, 0, 0.55);
    }
    .phone-screen {
      width: 100%;
      display: block;
      border-radius: 23px;
    }
    .phone-caption {
      margin-top: 14px;
      font-size: 14.5px;
      color: #94A3B8;
      font-weight: 600;
      text-align: center;
    }
    .chip-row {
      display: flex;
      gap: 8px;
      margin-top: 10px;
      flex-wrap: wrap;
      justify-content: center;
    }
    .chip {
      font-size: 12.5px;
      font-weight: 700;
      color: #E2E8F0;
      background: #1E293B;
      border: 1px solid #334155;
      padding: 5px 11px;
      border-radius: 999px;
    }

    /* QR Kod Kurulum Kutusu (Yüksek Kontrast Beyaz Alan) */
    .qr-box {
      background: #FFFFFF;
      color: #0F172A;
      border-radius: 22px;
      padding: 20px 22px;
      display: flex;
      align-items: center;
      gap: 18px;
      box-shadow: 0 18px 36px rgba(0, 0, 0, 0.38);
    }
    .qr-img {
      width: 172px;
      height: 172px;
      flex-shrink: 0;
      border-radius: 10px;
    }
    .qr-info h2 {
      font-size: 21px;
      font-weight: 850;
      color: #0F172A;
      line-height: 1.15;
    }
    .qr-info p {
      font-size: 14px;
      color: #334155;
      margin-top: 6px;
      line-height: 1.38;
    }
    .qr-meta {
      margin-top: 8px;
      display: inline-block;
      background: #ECFDF5;
      color: #065F46;
      border: 1px solid #A7F3D0;
      font-size: 11.5px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      white-space: nowrap;
    }
    .qr-url {
      margin-top: 6px;
      font-size: 10.2px;
      color: #64748B;
      line-height: 1.35;
      font-family: Consolas, monospace;
    }

    /* Alt Bilgi */
    .footer {
      margin-top: 20px;
      padding-top: 16px;
      border-top: 1px solid rgba(148, 163, 184, 0.2);
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 15px;
      color: #94A3B8;
    }
    .footer strong {
      color: #F8FAFC;
    }
  </style>
</head>
<body>
  <div class="poster">
    <header class="topbar">
      <div class="brand-left">
        <img class="app-icon" src="__ICON_URI__" alt="SMS-Filtering İkon" />
        <div>
          <div class="uni-label">Fırat Üniversitesi · Bilgisayar Mühendisliği Tasarım Projesi</div>
          <div class="product-name">SMS-Filtering — Gizlilik Odaklı SMS &amp; RCS Kalkanı</div>
        </div>
      </div>
      <div class="team-pill">EKİP: <span>VAULTTECH</span> · v1.0.0</div>
    </header>

    <section class="hero">
      <div class="hero-tag">Sıfır İçerik Paylaşımı · %100 Cihaz İçi Koruma</div>
      <h1>Sahte Kargo ve Banka SMS’lerini<br /><em>Telefonunuzdan Çıkmadan</em> Durdurun.</h1>
      <p>
        Gelen SMS ve RCS mesajlarını hiçbir dış sunucuya göndermeden, tamamen cihaz içinde milisaniyeler
        içinde analiz eden yeni nesil Android mesaj güvenlik sistemi.
      </p>
    </section>

    <main class="grid">
      <div class="col-left">
        <div>
          <div class="section-title">Gerçek Senaryolarda Akıllı Ayrım</div>
          <div class="sms-stack">
            <div class="sms-card allow">
              <div>
                <div class="sms-sender">GARANTİ · Doğrulama Kodu</div>
                <div class="sms-body">“123456 tek kullanımlık onay kodunuz ile işleminizi...”</div>
                <div class="sms-note">Meşru gönderici + kademeli koruma → Gelen kutusuna düşer</div>
              </div>
              <div class="verdict allow">İZİN VER</div>
            </div>

            <div class="sms-card block">
              <div>
                <div class="sms-sender">PTT-BILGI · Sahte Kargo Bağlantısı</div>
                <div class="sms-body">“Kargonuz teslim edilemedi, adres güncelleyin: bit.ly/...”</div>
                <div class="sms-note">Konu + şüpheli URL kuralı → Oltalama girişimi yakalandı</div>
              </div>
              <div class="verdict block">ENGELLE</div>
            </div>

            <div class="sms-card block">
              <div>
                <div class="sms-sender">B-0-N-U-S · Gizlenmiş Saldırı Yazımı</div>
                <div class="sms-body">“10.000 TL h3d1y3 b.a.h.i.s için tıkla...” (Unicode/Leetspeak)</div>
                <div class="sms-note">Özel karakter normalizasyonu → Gizli kelime hileleri çözüldü</div>
              </div>
              <div class="verdict block">ENGELLE</div>
            </div>
          </div>
        </div>

        <div class="pipeline">
          <div class="section-title">Nasıl Çalışır? (3 Aşamalı Kademeli Mimari)</div>
          <div class="steps">
            <div class="step">
              <div class="step-num">1</div>
              <div>
                <h3>Kullanıcı Önceliği &amp; Yerel Önbellek</h3>
                <p>Kendi verdiğiniz izin/engel kararları her zaman geçerlidir; internet olmasa da 7 günlük yerel önbellekle anında çalışır.</p>
              </div>
            </div>
            <div class="step">
              <div class="step-num">2</div>
              <div>
                <h3>Cihaz İçi Çıkarım &amp; Türkçe Ön İşleme</h3>
                <p>12.038 terimli hafif ağırlık matrisi harici kütüphane olmadan saf Kotlin ile doğrudan telefonunuzda çalışır.</p>
              </div>
            </div>
            <div class="step">
              <div class="step-num">3</div>
              <div>
                <h3>Karantina Güvencesi &amp; Anonim Topluluk Havuzu</h3>
                <p>Şüpheli linkler silinmek yerine metni gizli Karantina’ya alınır; sunucuya yalnızca metinsiz gönderen risk sinyali gider.</p>
              </div>
            </div>
          </div>
        </div>

        <div>
          <div class="section-title">Doğrulanmış Sistem Performansı</div>
          <div class="metrics">
            <div class="metric">
              <div class="metric-val green">0 Bayt</div>
              <div class="metric-lbl">Sunucuya Giden SMS Metni</div>
              <div class="metric-sub">Tam KVKK veri minimizasyonu</div>
            </div>
            <div class="metric">
              <div class="metric-val green">%0,0</div>
              <div class="metric-lbl">Meşru Mesajda Yanlış Alarm</div>
              <div class="metric-sub">40 zorlayıcı banka/kargo SMS’inde</div>
            </div>
            <div class="metric">
              <div class="metric-val blue">%99,2</div>
              <div class="metric-lbl">Sınıflandırma Doğruluğu</div>
              <div class="metric-sub">4.998 Türkçe SMS · %100 saldırı yakalama</div>
            </div>
            <div class="metric">
              <div class="metric-val amber">3,8 ms</div>
              <div class="metric-lbl">Ortalama Analiz Süresi</div>
              <div class="metric-sub">Samsung Galaxy M34 canlı cihaz ölçümü</div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-right">
        <div class="phone-stage">
          <div class="phone-frame">
            <img class="phone-screen" src="__SCREEN_URI__" alt="Samsung Galaxy M34 Canlı Ekran" />
          </div>
          <div class="phone-caption">Gerçek Cihaz Ekranı · Samsung Galaxy M34 (Android 14)</div>
          <div class="chip-row">
            <span class="chip">Güvenlik Özeti Panosu</span>
            <span class="chip">SMS &amp; RCS Yakalama</span>
            <span class="chip">CSV Yedekleme</span>
          </div>
        </div>

        <div class="qr-box">
          <img class="qr-img" src="__QR_URI__" alt="Android APK QR Kodu" />
          <div class="qr-info">
            <h2>HEMEN TELEFONUNA KUR &amp; DENE</h2>
            <p>
              Android kameranızla okutun, APK’yı indirin. İçerideki <b>“Demo Yükle”</b> ve <b>“Test Et”</b>
              ekranlarıyla anında deneyebilirsiniz.
            </p>
            <div class="qr-meta">Android 7.0+ · Çevrimdışı Çalışır · v1.0.0</div>
            <div class="qr-url">__DISPLAY_URL__</div>
          </div>
        </div>
      </div>
    </main>

    <footer class="footer">
      <div><strong>Geliştirici Ekip:</strong> Arda Yusuf ÖZTEMÜR · Taha BAHADIR · Muhammed KANCA</div>
      <div><strong>Kaynak &amp; Docker Kurulumu:</strong> github.com/TahaBahadir1/SMS-Filtering</div>
    </footer>
  </div>
</body>
</html>
"""
    html = (
        html.replace("__ICON_URI__", icon_uri)
        .replace("__SCREEN_URI__", screen_uri)
        .replace("__QR_URI__", qr_uri)
        .replace("__DISPLAY_URL__", display_url)
    )
    out_html.write_text(html, encoding="utf-8")
    return out_html


def render_with_browser(browser: str, html_path: Path, out_png: Path, out_pdf: Path) -> None:
    file_url = html_path.resolve().as_uri()
    with tempfile.TemporaryDirectory() as profile_dir:
        common = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--user-data-dir={profile_dir}",
            "--hide-scrollbars",
        ]
        subprocess.run(
            common
            + [
                "--window-size=1240,1754",
                "--force-device-scale-factor=2",
                f"--screenshot={out_png}",
                file_url,
            ],
            check=True,
        )
        subprocess.run(
            common
            + [
                "--no-pdf-header-footer",
                f"--print-to-pdf={out_pdf}",
                file_url,
            ],
            check=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="QR kod ve sergi afişi üreticisi")
    parser.add_argument("--url", default=DEFAULT_APK_URL, help="QR kodunun yönlendireceği APK URL'si")
    args = parser.parse_args()

    EXHIBITION_DIR.mkdir(parents=True, exist_ok=True)
    icon_path = ASSETS_DIR / "app-icon.png"
    screen_path = ASSETS_DIR / "demo_galaxy_m34_ekran.png"
    qr_path = EXHIBITION_DIR / "qr-apk-indir.png"
    desk_card_path = EXHIBITION_DIR / "qr-masa-karti.png"
    poster_png = EXHIBITION_DIR / "SMS-Filtering-Sergi-Afisi.png"
    poster_pdf = EXHIBITION_DIR / "SMS-Filtering-Sergi-Afisi.pdf"

    generate_qr_image(args.url, qr_path)
    generate_desk_card(qr_path, icon_path, args.url, desk_card_path)

    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp_dir:
        html_path = Path(tmp_dir) / "afis.html"
        build_poster_html(args.url, qr_path, icon_path, screen_path, html_path)
        render_with_browser(browser, html_path, poster_png, poster_pdf)

    print("Üretilen dosyalar:")
    for p in (qr_path, desk_card_path, poster_png, poster_pdf):
        print(f" - {p} ({p.stat().st_size:,} byte)")


if __name__ == "__main__":
    main()
