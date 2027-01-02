---
name: topluluk-etkinlik
description: Üniversite öğrenci toplulukları, kulüpler ve gönüllü gruplar için etkinliği uçtan uca planlar ve gereken tüm metinleri yazar. Etkinlik konsepti, geri sayım planı, görev dağılımı, okul/SKS etkinlik başvuru metni, konuşmacı davet maili, sosyal medya duyurusu, kayıt formu soruları, etkinlik günü akışı, risk listesi, etkinlik sonrası rapor ve teşekkür mailleri. Kullanıcı "etkinlik yapacağız", "workshop / atölye düzenlemek istiyoruz", "söyleşi", "konuşmacı davet et", "SKS başvurusu", "kulüp etkinliği", "topluluk etkinliği planı", "kayıt formu", "etkinlik duyurusu", "etkinlik raporu" dediğinde bu skill'i KULLAN.
---

# Topluluk Etkinliği

Öğrenci etkinlikleri genelde içerik kötü olduğu için değil; izin geç alındığı, konuşmacı son gün iptal ettiği ya da duyuru geç yapıldığı için batar. Bu skill işi zamana yayar ve hiçbir parçanın unutulmamasını sağlar.

## 1. Konsepti netleştir

Eksikleri tek mesajda sor:

- **Amaç:** Bu etkinlikten sonra katılımcı ne bilecek ya da ne yapabilecek?
- **Hedef kitle ve kapasite:** kimler, kaç kişi, salon kaç kişilik
- **Format:** söyleşi, panel, atölye, kariyer günü, yarışma, gezi, online yayın
- **Tarih ve saat:** sınav haftasına, bayrama, büyük bir başka etkinliğe denk geliyor mu?
- **Bütçe ve kaynaklar:** salon, ikram, ödül, sponsor (sponsor gerekiyorsa `sponsorluk-dosyasi` skill'i işe yarar)
- **Ekip:** kaç kişi var, kim neye bakacak

Amaç belirsizse kullanıcıyla birlikte tek cümleye indir. Diğer tüm kararlar bu cümleden çıkar.

## 2. Geri sayım planı

Etkinlik tarihinden geriye doğru bir tablo oluştur. Süreleri etkinliğin büyüklüğüne göre uzat ya da kısalt.

| Zaman | Yapılacak | Sorumlu |
|---|---|---|
| T−6 hafta | Konsept, tarih, bütçe; konuşmacılara ilk davet | |
| T−5 hafta | Okul izni ve salon başvurusu | |
| T−4 hafta | Konuşmacı onayları; afiş tasarımı; kayıt formu | |
| T−3 hafta | Duyuru başlar; sponsor/ikram kesinleşir | |
| T−1 hafta | Hatırlatma duyurusu; teknik prova; görev listesi | |
| T−1 gün | Katılımcılara hatırlatma maili; malzeme kontrolü | |
| T (gün) | Etkinlik akışı | |
| T+1–3 gün | Teşekkür mailleri, anket, fotoğraf paylaşımı | |
| T+1 hafta | Etkinlik raporu | |

**Okul izinleri:** Çoğu üniversitede etkinlik izni, salon rezervasyonu ve dış konuşmacı bildirimi SKS (Sağlık, Kültür ve Spor Daire Başkanlığı) ya da benzer bir birim üzerinden yapılır. Başvuru süreleri okula göre değişir. Skill süre uydurmaz, kullanıcıdan kendi okulunun kuralını öğrenmesini ister. Bu genelde en geç yapılıp en çok sorun çıkaran adımdır.

## 3. Metinler

### Okul / SKS başvuru metni
Resmî ve kısa olsun: etkinliğin adı, amacı, tarih–saat–yer, beklenen katılımcı sayısı, konuşmacılar ve unvanları, ihtiyaçlar (salon, ses sistemi, projeksiyon), sorumlu öğrenci ve danışman akademisyen. Okulun kendi formu varsa yalnızca o formun alanlarını doldur.

### Konuşmacı davet maili
```
Konu: [Topluluk] – [Konu] söyleşisi için davet

Merhaba [İsim] Hanım/Bey,

[Üniversite] [Topluluk] olarak [tarih aralığı]'nda [konu] üzerine bir
[söyleşi/atölye] düzenlemek istiyoruz. [Konuşmacıyı neden seçtiğinizi anlatan
tek somut cümle. Ör. bir yazısı, projesi ya da konuşması.]

Planımız:
• Format: [45 dk konuşma + 15 dk soru-cevap]
• Kitle: [yaklaşık 80 bilgisayar mühendisliği öğrencisi]
• Yer: [kampüs / online]
• Tarih: [2–3 seçenek]

Ulaşım ve ağırlama konusunda [neyi karşılayabildiğinizi dürüstçe yazın].
Uygunsanız detayları konuşmak için kısa bir görüşme ayarlayabiliriz.

Saygılarımla,
[Ad Soyad], [Görev] – [Topluluk]
```

### Sosyal medya duyurusu
Ne, ne zaman, nerede, nasıl kayıt olunur, kontenjan bilgisi ilk satırlarda olmalı. Başlık dikkat çekici, gövde kısa. Platforma göre uzunluğu değiştir. Hatırlatma postu için farklı bir açı seç ("Son 20 kontenjan", konuşmacıdan kısa bir alıntı).

### Kayıt formu
- Yalnızca gerçekten gereken bilgiyi iste: ad, e-posta, bölüm, sınıf. TC kimlik numarası, adres gibi bilgileri gerekmiyorsa isteme.
- Bir KVKK aydınlatma notu ekle: verinin ne için toplandığı, kimle paylaşılacağı, ne kadar saklanacağı.
- Veriler sponsorla paylaşılacaksa bunun için ayrı ve isteğe bağlı bir onay kutusu koy.
- Katılım oranını tahmin etmek için şunu sor: "Katılımınız kesin mi?"

## 4. Etkinlik günü akışı (run of show)

Dakika dakika bir tablo hazırla: saat, ne oluyor, kim sorumlu, gereken malzeme. Bu tabloya şunları ekle: kapı açılış saati, konuşmacının karşılanması, ses ve projeksiyon testi, fotoğraf sorumlusu, soru-cevap moderatörü, kapanış ve toplu fotoğraf.

## 5. Risk listesi

| Risk | Önlem |
|---|---|
| Konuşmacı son anda iptal ediyor | Yedek konuşmacı ya da online bağlantı seçeneği |
| Kayıt olanların yarısı gelmiyor | Kapasitenin %130–150'si kadar kayıt al, bir gün önce hatırlatma at |
| Salon ya da teknik sorun | Bir gün önce prova, yedek laptop ve adaptör |
| Geç başlama | Konuşmacıyı 30 dk erken çağır |

Ücretsiz etkinliklerde katılım oranı genelde düşüktür. Kayıt sayısını buna göre planla, ama salonun güvenli kapasitesini aşma.

## 6. Etkinlik sonrası

- **Teşekkür mailleri:** konuşmacıya, sponsora ve gönüllülere ayrı ayrı. Her mailde somut bir sayı ya da an olsun.
- **Geri bildirim anketi:** en fazla 5 soru. Bir memnuniyet puanı, bir "en çok neyi beğendin", bir "neyi değiştirelim", bir "bir sonraki etkinlikte hangi konu olsun".
- **Etkinlik raporu:** kayıt ve katılım sayısı, katılım oranı, anket özeti, harcanan bütçe, öğrenilenler, fotoğraflar. Bu rapor bir sonraki sponsorluk dosyasının ve okul başvurusunun kanıtı olacağı için rakamlar gerçek olmalı.

## 7. Çıktı

Kullanıcının o an ihtiyacı olanı ver. Her seferinde bütün paketi üretme. Plan isteyene tablo, mail isteyene kopyalanmaya hazır metin ver. İlk kullanımda kısa bir "Bu etkinlik için sırada ne var" listesi sunmak işe yarar.
