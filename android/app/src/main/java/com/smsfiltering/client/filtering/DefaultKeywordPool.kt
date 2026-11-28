package com.smsfiltering.client.filtering

/**
 * Cihaz içi yerleşik (offline-first) tehlikeli kelime ve konu havuzu.
 *
 * Sunucu kapalıyken veya ilk senkronizasyon yapılmamışken bile uygulamanın
 * Türkçe spam, bahis/kumar, sahte kargo, icra/ödeme ve oltalama kalıplarını
 * eksiksiz yakalayabilmesi için Room veritabanındaki listeyle birleştirilir.
 */
object DefaultKeywordPool {

    val CATEGORIES: Map<String, List<String>> = mapOf(
        "IBAN" to listOf(
            "iban", "hesap numarası", "hesap no", "banka hesabı",
            "para transferi", "havale", "eft", "fast transfer",
            "alici iban", "iban bilgisi", "papara"
        ),
        "PIN" to listOf(
            "pin kodu", "kart şifresi", "güvenlik kodu", "cvv",
            "onay kodu", "doğrulama pini", "mobil pin", "sim pin",
            "tek kullanımlık pin", "pin girişi"
        ),
        "SIFRE" to listOf(
            "şifre", "parola", "şifrenizi paylaşmayın", "geçici şifre",
            "parola sıfırlama", "giriş şifresi", "şifre yenileme",
            "tek kullanımlık şifre", "otp doğrulama", "şifre talebi"
        ),
        "LINK" to listOf(
            "tıklayınız", "linke tıklayın", "bağlantıya git", "detaylar için tıkla",
            "link", "web sitemiz", "güncellemek için tıklayın", "formu doldurun",
            "adrese giriniz", "hemen tıkla", "hemen katıl", "giriş için tıkla"
        ),
        "ACIL_ODEME" to listOf(
            "acil ödeme", "son ödeme tarihi", "borcunuz bulunmaktadır", "haciz işlemi",
            "icra takibi", "icra dosyası", "ödenmemiş fatura", "gecikmiş borç",
            "derhal ödeyiniz", "son gün bugün", "askıya alınacaktır",
            "uzlaşma", "hgs borcu", "köprü geçiş", "trafik cezası",
            "ceza puanı", "vergi borcu", "hesabınız bloke", "kartınız kapatılacak",
            "hukuki işlem", "avukatlık bürosu", "ödeme yapılmazsa",
            "hediye kazandınız", "çekiliş kazandınız", "ödül kazandınız", "tebrikler kazandınız"
        )
    )

    val TOPICS: Map<String, List<String>> = mapOf(
        "BANKA" to listOf(
            "kredi kartı", "hesap ekstresi", "kredi başvurusu", "vadeli mevduat",
            "şube", "bankamatik", "kart aidatı", "kredi borcu"
        ),
        "KUMAR" to listOf(
            "spin", "freespin", "free spin", "slot", "slot oyunu",
            "rulet", "canlı rulet", "blackjack", "jackpot", "casino",
            "canlı bahis", "güvenilir bahis", "bahis oranları", "bahis sitesi",
            "deneme bonusu", "çevrimsiz bonus", "kayıp bonusu", "hoş geldin bonusu",
            "ilk yatırım bonusu", "yatırım şartsız", "freebet", "free bet",
            "sweet bonanza", "aviator", "gates of olympus", "yüksek oran"
        ),
        "BELEDIYE" to listOf(
            "belediye başkanlığı", "su kesintisi", "çevre temizlik vergisi", "fen işleri",
            "emlak vergisi", "muhtarlık", "belediye duyurusu", "askıda fatura"
        ),
        "KARGO" to listOf(
            "kargo takip", "teslimat şubesi", "gönderiniz yola çıktı", "dağıtıma çıkarıldı",
            "kurye", "kargo takip no", "adreste bulunamadı", "teslim kodu",
            "kargo ücreti", "adres eksik", "adres hatası", "teslimat ücreti",
            "gümrük ücreti", "paketiniz bekliyor", "kargonuz teslim edilemedi"
        ),
        "OPERATOR" to listOf(
            "fatura dönemi", "kalan internet paketi", "taahhüt yenileme", "tarife değişikliği",
            "faturalı hat", "tl yükleme", "data paketi", "paket aşımı"
        )
    )

    fun mergeWith(
        base: Map<String, List<String>>,
        incoming: Map<String, List<String>>
    ): MutableMap<String, MutableList<String>> {
        val merged = mutableMapOf<String, LinkedHashSet<String>>()
        for ((k, v) in base) {
            merged.getOrPut(k.uppercase()) { LinkedHashSet() }.addAll(v)
        }
        for ((k, v) in incoming) {
            merged.getOrPut(k.uppercase()) { LinkedHashSet() }.addAll(v)
        }
        return merged.mapValues { it.value.toMutableList() }.toMutableMap()
    }
}
