# -*- coding: utf-8 -*-
"""MS 79 — Pompeii'de bir fırıncı olsaydın ne olurdu?

Her sahne: id, görsel türü (kind), müzik ruh hali, geçiş efekti ve anlatım satırları.
Satırlarda rakamlar altyazıda rakam olarak görünür; TTS için tts.py sözcüğe çevirir.
"""

TITLE = "MS 79: Pompeii'de bir fırıncı olsaydın ne olurdu?"
YEAR = "MS 79"
RIBBON = "POMPEİİ'DE YAŞASAYDIN?"

SCENES = [
    dict(id="cold_open", kind="cold_open", music="calm", trans="fade", tail=0.6, lines=[
        "Yıl MS 79. Roma İmparatorluğu'nun en gözde kıyı kasabalarından birindesin: Pompeii.",
        "Güneş parlıyor, sokaklar kalabalık ve fırınından taze ekmek kokusu yayılıyor.",
        "Ama şehrin hemen arkasında, kimsenin tehlikeli olduğunu bilmediği bir dağ duruyor.",
        "Ve o dağ, birkaç saat içinde koca bir şehri haritadan silecek.",
        "Peki sen orada olsaydın, hayatta kalabilir miydin?",
    ]),
    dict(id="title", kind="title", music="sting", trans="flash", lead=0.2, tail=4.6, lines=[]),

    dict(id="city", kind="city", music="calm", trans="crack", lines=[
        "Önce kendini tanıyalım. Sen, Pompeii'de yaşayan yaklaşık 11 bin kişiden birisin.",
        "Mesleğin fırıncılık. Ve inan bana, bu şehirde işsiz kalma ihtimalin yok.",
        "Pompeii'de bugüne kadar 30'dan fazla fırın bulundu. Çünkü ekmek, buradaki herkesin ana besini.",
        "Şehrin sokakları taş döşeli. Yağmurda yollar dereye döndüğü için, karşıya geçmek için kocaman basamak taşları var.",
        "Duvarlar ise tam bir sosyal medya. İnsanlar seçim ilanlarından aşk itiraflarına kadar her şeyi duvarlara yazıyor.",
        "Mesela bir duvarda şöyle yazıyor: Ey duvar, bu kadar saçmalığı taşıyıp hâlâ yıkılmamana şaşıyorum!",
    ]),
    dict(id="thermo", kind="thermo", music="calm", trans="slide", lines=[
        "Öğle arasında acıkırsan, şehrin her köşesinde bir thermopolium var: Roma'nın fast food dükkânları.",
        "Tezgâha gömülü büyük küplerde sıcak yemekler, şarap ve baharatlı soslar satılıyor.",
        "Kazılarda bunlardan 80 kadarı bulundu. Yani Pompeii, ayaküstü yemek yiyen bir şehir.",
    ]),
    dict(id="bakery", kind="bakery", music="calm", trans="crack", lines=[
        "Ama senin günün çok daha erken başlıyor. Güneş doğmadan kalkıyorsun.",
        "Fırının arka tarafında, volkanik taştan yapılmış, kum saati biçiminde değirmenler var.",
        "Bu değirmenleri genellikle eşekler, bazen de köleler döndürüyor. Saatlerce, aynı daire etrafında.",
        "2023'te arkeologlar, pencereleri parmaklıklı bir fırın buldu. Köleler ve hayvanlar burada adeta hapsedilmişti.",
        "Sen ise hamuru yoğuruyor, ekmekleri 8 dilime ayrılmış yuvarlak somunlar halinde şekillendiriyorsun.",
        "Her ekmeğe de fırınının mührünü basıyorsun. Çünkü Pompeii'de bile marka önemli.",
        "Ve işin ironik yanı şu: Her gün ekmeğini, volkanik bir taşın arasında öğütüyorsun.",
    ]),
    dict(id="vesuvius", kind="vesuvius", music="mystery", trans="fade", lines=[
        "Evet, o dağ: Vezüv.",
        "Yamaçları üzüm bağlarıyla kaplı. Pompeii'nin ünlü şarapları buradan geliyor.",
        "Ve işin en korkunç tarafı şu: Pompeii halkı, Vezüv'ün bir yanardağ olduğunun farkında değildi.",
        "O dönem Latincede, yanardağ için ayrı bir kelime bile yoktu. Onlar için burası sadece verimli, yeşil bir dağdı.",
    ]),
    dict(id="quake62", kind="quake62", music="mystery", trans="crack", lines=[
        "Aslında doğa, onları çok önceden uyarmıştı.",
        "MS 62 yılında büyük bir deprem Pompeii'yi sarstı. Tapınaklar çöktü, evler yıkıldı.",
        "Ama kimse bu depremi dağla ilişkilendirmedi. Şehir yeniden inşa edilmeye başlandı.",
        "17 yıl sonra bile bazı yapılar hâlâ tamir ediliyordu. Yani sen, yarı şantiye bir şehirde yaşıyorsun.",
        "Patlamadan önceki günlerde de küçük sarsıntılar hissedildi. Ama bu bölgede depremler o kadar sıktı ki, kimse pek umursamadı.",
    ]),
    dict(id="date", kind="date", music="mystery", trans="slide", lines=[
        "Peki tüm bunlar tam olarak ne zaman oldu?",
        "Yüzyıllar boyunca tarih 24 Ağustos olarak bilindi. Ama 2018'de, bir evin duvarında kömürle yazılmış bir not bulundu.",
        "Notun tarihi 17 Ekim'i gösteriyordu. Yani patlama büyük ihtimalle Ekim ayında, sonbaharda yaşandı.",
        "Kazılarda bulunan nar gibi sonbahar meyveleri ve kalın giysiler de bu teoriyi destekliyor.",
    ]),
    dict(id="eruption", kind="eruption", music="tension", trans="crack", lines=[
        "Ve o gün geliyor. Sabah her şey normal. Fırınını açmışsın, ilk ekmekler çıkmış.",
        "Öğleden sonra saat 1 civarında, yerin altından korkunç bir gürültü geliyor.",
        "Başını kaldırıp Vezüv'e bakıyorsun. Dağın tepesinden devasa bir bulut yükseliyor.",
        "Bu bulut, 30 kilometreden daha yükseğe çıkıyor. Yani bugünkü yolcu uçaklarının uçtuğu yükseklikten bile 3 kat yukarı.",
        "Olayı körfezin karşı kıyısından izleyen genç bir Romalı, bu bulutu bir çam ağacına benzetecek. Ama ona birazdan geleceğiz.",
    ]),
    dict(id="pumice", kind="pumice", music="tension", trans="fade", lines=[
        "Kısa süre sonra gökyüzünden taşlar yağmaya başlıyor.",
        "Bunlar süngertaşı: hafif, delik deşik, köpük gibi volkanik taşlar. Ama milyonlarcası birden düşüyor.",
        "Rüzgâr güneydoğuya esiyor. Yani bulutun neredeyse tamamı doğrudan senin şehrinin üstüne geliyor.",
        "Öğleden sonra güneş kayboluyor. Gündüz vakti, ortalık gece kadar karanlık.",
        "Taşlar saatte yaklaşık 15 santimetre birikiyor. Damlar bu ağırlığa dayanamayıp çökmeye başlıyor.",
    ]),
    dict(id="choice", kind="choice", music="tension", trans="crack", lines=[
        "İşte hayatının en önemli kararını vermen gereken an bu.",
        "Seçenek bir: Her şeyi bırakıp kaçmak. Fırınını, eşyalarını, birikimini geride bırakmak.",
        "Seçenek iki: Evine kapanıp bunun geçmesini beklemek. Sonuçta yağan şey sadece taş, değil mi?",
        "Pompeii halkının büyük çoğunluğu ilk saatlerde kaçmayı seçti. Ama yine de yüzlerce kişi kalmaya karar verdi.",
        "Kimisi evini yağmacılara karşı korumak istedi, kimisi yaşlı ya da hastaydı, kimisi de sadece bekledi.",
    ]),
    dict(id="pliny", kind="pliny", music="mystery", trans="slide", lines=[
        "Bu sırada körfezin karşı tarafında, Misenum'da, Roma donanmasının komutanı bulutu izliyor.",
        "Adı Yaşlı Plinius. Ünlü bir doğa bilimci ve yazar. Önce sadece merak ediyor, olayı yakından incelemek istiyor.",
        "Ama ardından kıyıdaki insanlardan yardım çağrısı geliyor. Plinius, savaş gemilerini denize indirip bir kurtarma operasyonu başlatıyor.",
        "Belki de bu, tarihteki ilk büyük doğal afet kurtarma operasyonu.",
        "Ne yazık ki Plinius, Stabiae kıyısında hayatını kaybedecek. Muhtemelen zehirli gazlar ya da bir kalp krizi yüzünden.",
        "Onun 17 yaşındaki yeğeni Genç Plinius ise her şeyi karşı kıyıdan izliyor ve yıllar sonra yaşadıklarını mektuplarla anlatıyor.",
        "Bu mektuplar, Vezüv patlamasının bugüne ulaşan tek görgü tanığı anlatımı.",
    ]),
    dict(id="night", kind="night", music="tension", trans="fade", lines=[
        "Gece çöküyor ama kimse uyuyamıyor. Taş yağmuru hâlâ devam ediyor.",
        "Sokaklar diz boyu süngertaşıyla dolmuş. Kapılar açılmıyor, insanlar pencerelerden çıkmaya çalışıyor.",
        "Gece yarısından sonra ise her şey değişiyor. Yükselen dev bulut artık kendi ağırlığını taşıyamıyor ve çökmeye başlıyor.",
    ]),
    dict(id="flow", kind="flow", music="climax", trans="flash", lines=[
        "Ve volkanların en ölümcül silahı ortaya çıkıyor: piroklastik akıntı.",
        "Yüzlerce derece sıcaklıkta gaz, kül ve kayadan oluşan bir çığ, saatte 100 kilometreyi aşan hızla dağdan aşağı iniyor.",
        "İlk vurduğu yer Herculaneum. Kıyıdaki tekne barınaklarında, kurtarılmayı bekleyen yaklaşık 300 kişinin iskeleti bulundu.",
        "Pompeii'ye ise ertesi sabah ulaşıyor. Hâlâ şehirde olan herkes için artık kaçmak imkânsız.",
        "Bu sıcaklıkta insanlar birkaç saniye, en fazla birkaç dakika içinde hayatını kaybetti.",
        "Ve sonrasında Pompeii, metrelerce kül ve taşın altında sessizce kayboldu.",
    ]),
    dict(id="verdict", kind="verdict", music="sad", trans="fade", lines=[
        "Peki sen hayatta kalabilir miydin?",
        "Eğer ilk taşlar düştüğünde her şeyi bırakıp güneye ya da doğuya kaçtıysan, büyük ihtimalle evet.",
        "Araştırmacılar, kaçanların Napoli, Cumae ve Puteoli gibi yakın şehirlere yerleştiğine dair izler buldu.",
        "Ama eğer evinde kalıp beklemeyi seçtiysen, ne yazık ki hikâyen orada bitiyor.",
        "Bugüne kadar Pompeii'de 1.100'den fazla kişinin kalıntısı bulundu.",
    ]),
    dict(id="rediscovery", kind="rediscovery", music="sad", trans="crack", lines=[
        "Pompeii yaklaşık 1500 yıl boyunca unutuldu. Üstünde tarlalar ekildi, yeri bile bilinmiyordu.",
        "1748'de düzenli kazılar başladığında, arkeologlar zamanın donduğu bir şehirle karşılaştı.",
        "1863'te Giuseppe Fiorelli adında bir arkeolog, külün içinde insan bedenlerinin bıraktığı boşlukları fark etti.",
        "Bu boşluklara alçı döktü ve insanların son anlarını, kalıplarıyla birlikte ortaya çıkardı.",
        "Bir fırının içinde ise 81 adet ekmek bulundu. Kömürleşmişlerdi ama şekilleri, hatta dilimleri bile duruyordu.",
        "Belki de o ekmekler, senin fırınından çıkmış son ekmeklerdi.",
    ]),
    dict(id="today", kind="today", music="outro", trans="slide", tail=3.5, lines=[
        "Peki Vezüv şimdi ne yapıyor? Hâlâ aktif. En son 1944'te patladı.",
        "Ve bugün eteklerindeki tehlikeli bölgede, yaklaşık 600 bin kişi yaşıyor.",
        "Peki sen olsan ne yapardın? Bulutu gördüğün an kaçar mıydın, yoksa fırınını korumak için kalır mıydın? Cevabını yorumlarda bekliyorum.",
        "Videoyu beğendiysen abone olmayı unutma. Bir sonraki Zaman Kırığı'nda görüşmek üzere.",
    ]),
]
