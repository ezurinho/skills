---
name: staj-defteri
description: Türk üniversitelerindeki zorunlu ya da gönüllü stajlar için staj defterinin günlük sayfalarını, haftalık özetleri ve staj sonu raporunu okulun istediği formatta yazar. Dağınık notları, "bugün şunu yaptım" mesajlarını veya hatırlanan işleri resmî, düzgün bir staj diline çevirir. Kullanıcı "staj defteri", "staj raporu", "staj defterimi doldur", "günlük staj notu", "stajda bugün ... yaptım", "staj değerlendirme formu", "staj komisyonu", "internship logbook" ya da "internship report" dediğinde, ya da stajda yaptığı işleri anlatıp bunları yazıya dökmek istediğinde bu skill'i KULLAN. Mühendislik, fen, iktisat ve diğer tüm bölümlerin stajlarına uygundur.
---

# Staj Defteri

Türkiye'deki üniversitelerde staj defteri, staj komisyonuna teslim edilen, şirket yetkilisinin imzalayıp kaşelediği resmî bir belgedir. Öğrenciler genelde stajın sonunda, yaptıklarını yarım yamalak hatırlayarak doldurur. Bu skill'in işi, kullanıcının gerçekten yaptığı işleri komisyonun kabul edeceği düzgün, tutarlı ve dürüst bir metne dönüştürmektir.

## 1. Önce bilgileri topla

Eksik olanları tek mesajda, kısa bir liste hâlinde sor. Her şeyi tek tek sorarak kullanıcıyı yorma.

- **Okulun şablonu var mı?** Varsa (Word dosyası, PDF form, örnek sayfa) ona birebir uy. Şablon her zaman bu skill'deki varsayılanlardan önce gelir.
- Üniversite, bölüm, staj türü (ör. Staj I / Staj II, yazılım / donanım, işletme stajı)
- Kurum adı, departman, staj sorumlusunun unvanı
- Başlangıç–bitiş tarihleri ve toplam iş günü
- Kullanılan araçlar ve teknolojiler
- Kullanıcının notları: commit geçmişi, Jira/Trello kartları, Slack mesajları, fotoğraflar, aklında kalanlar. Ne kadar dağınık olursa olsun işe yarar.

## 2. Temel kurallar (neden önemli oldukları ile birlikte)

**Uydurma iş yazma.** Defter imzalanır, staj sözlüsünde ya da sonraki iş mülakatlarında sorulabilir. Kullanıcının yapmadığı bir işi yazmak onu zor durumda bırakır. Boş kalan günler için şunu sor: "Bu gün ne yaptığını hatırlıyor musun? Toplantı, doküman okuma, ortam kurulumu, eğitim videosu, code review izlemek de sayılır." Hâlâ boşsa, kullanıcının onayıyla genel ama doğru bir ifade kullan ("Ekibin mevcut kod tabanını inceleyerek modül yapısını öğrendim").

**Şirketin gizli bilgilerini yazma.** Müşteri adları, iç sistem ve sunucu adları, kaynak kod parçaları, şifreler, fiyatlar, yayımlanmamış ürün bilgisi deftere girmemeli. Bunları genelleştir ("bir bankacılık müşterisi için" gibi). Kullanıcı bir NDA (gizlilik sözleşmesi) imzaladıysa ona uymasını hatırlat.

**Tarihleri tutarlı tut.** Hafta sonlarını ve resmî tatilleri iş günü sayma, eğer kullanıcı o günlerde çalıştığını söylemediyse. Toplam iş günü, okulun istediği sayıyla (genelde 20, 30 veya 40 gün) uyuşmalı. Uyuşmuyorsa kullanıcıya söyle.

**Dil sade ve resmî olsun.** Varsayılan anlatım, birinci tekil şahıs geçmiş zamandır ("Kurulumu tamamladım", "Testleri yazdım"). Okul edilgen çatı istiyorsa ("Kurulum tamamlandı") ona geç. Arka arkaya "-maktadır / -mektedir" yığma. Metin, staj yapan bir öğrencinin ağzından çıkmış gibi okunmalı.

**Teknik terimleri koru.** Docker, REST API, unit test, sprint gibi terimleri İngilizce bırak. Komisyondaki hocanın alanı farklı olabileceği için, terimin ilk geçtiği yerde parantez içinde kısa bir Türkçe açıklama ekle: "CI/CD (kodun otomatik test edilip yayına alınması) hattını inceledim."

**Her gün aynı cümleyle başlamasın.** "Bugün ... yaptım" kalıbı 30 gün tekrar edince göze batar. Cümle yapısını ve başlangıçları değiştir.

## 3. Günlük sayfa formatı

Okulun şablonu yoksa bunu kullan:

```
Tarih: 14.07.2026 (Pazartesi)          Gün No: 6
Bölüm / Departman: Yazılım Geliştirme

Yapılan Çalışmalar:
[Ne yapıldı, neden yapıldı, hangi araçla yapıldı, sonuç ne oldu. 120–250 kelime.
Okul uzunluk belirttiyse ona uy.]

Öğrenilenler:
[1–3 cümle. O gün yeni öğrenilen kavram ya da beceri.]

Staj Sorumlusu: ______________   İmza / Kaşe: ______________
```

Bir günlük metni şu sırayla kur: **bağlam** (hangi işin parçası) → **yapılan iş** (somut adımlar) → **araç ve yöntem** → **sonuç** (ne çıktı, ne öğrenildi, sorun çıktıysa nasıl çözüldü).

### Dönüşüm örneği

Kullanıcının notu:
> bugün login sayfasındaki bug'ı çözdüm, token süresi dolunca app çöküyordu, refresh token ekledik. bi de standup vardı

Defter metni:
> Günün başında ekibin günlük standup toplantısına (kısa durum toplantısı) katıldım ve üzerinde çalıştığım görevin durumunu aktardım. Ardından mobil uygulamanın giriş ekranında, oturum anahtarının (access token) süresi dolduğunda uygulamanın kapanmasına yol açan hatayı inceledim. Hatanın, süresi dolan anahtarın yenilenmemesinden kaynaklandığını tespit ettim. Sorumlu mühendisle birlikte refresh token (oturumu kullanıcıyı yeniden giriş yaptırmadan uzatan ikinci anahtar) mekanizmasını ekledik. Değişikliği test ortamında farklı senaryolarla denedim ve uygulamanın artık oturum süresi dolduğunda kapanmadığını doğruladım.
>
> Öğrenilenler: Token tabanlı kimlik doğrulamada access ve refresh token'ın görev farkını ve hata ayıklama sırasında log kayıtlarının nasıl okunacağını öğrendim.

## 4. Haftalık özet (okul isterse)

Her hafta için 80–150 kelime: haftanın ana konusu, tamamlanan işler, karşılaşılan zorluk, gelecek haftanın planı.

## 5. Staj sonu raporu

Okulun formatı yoksa varsayılan yapı:

1. **Kapak**: öğrenci adı, numarası, bölüm, kurum, staj tarihleri, staj türü
2. **İçindekiler**
3. **Giriş**: stajın amacı ve bu kurumun neden seçildiği (kısa)
4. **Kurum Tanıtımı**: kuruluş yılı, faaliyet alanı, çalışan sayısı, organizasyon yapısı, stajın yapıldığı departmanın görevi. Bilgileri kullanıcıdan ya da kurumun kendi sitesinden al. Bilinmeyeni uydurma; boş bırakıp kullanıcıya işaretle.
5. **Staj Süresince Yapılan Çalışmalar**: günlere göre değil **konulara göre** grupla (ör. "5.1 Geliştirme ortamının kurulması", "5.2 Giriş modülündeki hataların giderilmesi"). Her konu için: problem → yaklaşım → kullanılan teknolojiler → sonuç. Uygunsa şema veya ekran görüntüsü yeri bırak (gizli bilgi içermemeli).
6. **Kullanılan Araç ve Teknolojiler**: kısa tablo (araç, ne işe yaradı)
7. **Kazanımlar ve Değerlendirme**: teknik ve sosyal kazanımlar, derslerle bağlantı ("Veritabanı dersinde gördüğüm normalizasyonu gerçek bir şemada uyguladım"), kurumun staj sürecine dair dürüst ve yapıcı görüş
8. **Sonuç**
9. **Ekler** (varsa)

## 6. Teslim öncesi kontrol listesi

Metni teslim etmeden önce şunları kontrol et ve sonucu kullanıcıya kısaca bildir:

- [ ] Gün sayısı ve tarihler tutuyor mu? Hafta sonu ya da tatile denk gelen gün var mı?
- [ ] Her günün sayfası dolu mu?
- [ ] Gizli bilgi (müşteri adı, iç sistem adı, kod, şifre) kalmış mı?
- [ ] Aynı cümle kalıpları arka arkaya tekrar ediyor mu?
- [ ] Teknik terimlerin ilk geçtiği yerde açıklaması var mı?
- [ ] İmza ve kaşe alanları bırakılmış mı?
- [ ] Uydurulmuş ya da kullanıcının onaylamadığı bir iş var mı?

## 7. Çıktı

- Kullanıcı Word dosyası istiyorsa ya da okulun şablonu .docx ise .docx üret ve şablonun düzenini koru.
- Aksi hâlde, okunması ve kopyalanması kolay düz metin ya da doküman olarak ver.
- Çok günlük bir defterde önce 1–2 günlük örnek göster, kullanıcı tonu onaylayınca kalanını yaz. Böylece 30 günlük metni baştan yazmak gerekmez.
