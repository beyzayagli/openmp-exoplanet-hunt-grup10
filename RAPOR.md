# Ötegezegen Avı: Grup 10 Raporu

> Bu dosya bir şablondur. Köşeli parantez içindeki açıklamalar silinip yerine grubun metni yazılmalıdır. Tablolar dışındaki metin toplamda en çok 1500 kelime olmalıdır. Şekiller `sekil/` klasörüne konmalı ve rapora `![Şekil 1](sekil/...)` biçiminde eklenmelidir.

| Alan | Değer |
|---|---|
| Grup | 10 |
| Sözcü öğrenci no | 23\*\*\*490 biçiminde |
| Depo | https://github.com/beyzayagli/openmp-exoplanet-hunt-grup10 |
| Gerçek veri | Sektör 61, `grup10.lcb` |

## 1. Özet

[3–5 cümle: seçilen son strateji, G2'de p = P_fiz için elde edilen hızlanma, D kümesindeki geri bulma oranı ve dilimde bulunan güçlü aday sayısı.]

## 2. Paralelleştirme stratejisi

### Z2 – İç periyot paralelliği

`yildiz_ara()` fonksiyonundaki periyot döngüsü `omp parallel` ve `omp for schedule(runtime)` kullanılarak paralelleştirilmiştir. Thread'lerin aynı S ve C tamponlarını kullanmasından kaynaklanabilecek veri yarışını önlemek için her thread'e ayrı tampon oluşturulmuştur. İşlemler tamamlandıktan sonra bu tamponlar serbest bırakılmıştır.

Her periyodun hesaplama süresi aynı olmadığından dinamik zamanlama tercih edilmiştir. G3 veri setinde farklı chunk boyutları denenmiş ve en düşük süre chunk=32 ile elde edilmiştir. Z2'nin diğer paralelleştirme yöntemlerinden bağımsız olarak test edilmesi için `Z2_ONLY` seçeneği kullanılmıştır.

### Z3 – Reduction ve argmax

Toplam hesaplarında OpenMP `reduction` kullanılmıştır. En yüksek gücün değeriyle birlikte indeksini korumak için `ArgMax` yapısı ve `declare reduction` tanımlanmıştır. Eşit güç durumunda küçük indeks seçilerek seri taramanın eşitlik davranışı korunmuştur.

### Spektrum düzeltme

Spektrum düzeltme döngüsü `omp for schedule(static)` kullanılarak paralelleştirilmiştir. Medyan hesabında kullanılan geçici tampon her thread için ayrı oluşturulmuştur. Böylece veri yarışı önlenmiştir.

G3-uzun girdisinde GCC 11.5 ve p=2 ile yapılan yerel ölçümlerde spektrum düzeltmesinin paralelleştirilmesiyle süre 2,784422 saniyeden 2,716871 saniyeye düşmüştür.
Yaklaşık %2,43 süre azalması elde edilmiş ve tüm ölçümlerde seri referansla uyum sağlanmıştır. Elde edilen performans farkı sınırlıdır.

### İ1 – SIMD vektörleştirme

`bls_periyot()` fonksiyonunda faz ve kutu indeksi hesaplamaları ile S ve C tamponlarına toplama işlemleri birbirinden ayrılmıştır. Faz ve kutu indeksleri 1024 elemanlık bloklar hâlinde `omp simd` kullanılarak hesaplanmıştır. Tamponlara toplama işlemi ise seri olarak bırakılmıştır.

Maksimum BLS gücünü bulmak için `omp simd reduction(max:yerel_max)` kullanılmıştır. Maksimum değerin hangi indekste bulunduğunu belirlemek için ikinci bir tarama yapılmıştır.

Yapılan değişikliklerin performansa etkisini görmek için üç farklı seçenek oluşturulmuştur:

- `SIMD=0`: SIMD optimizasyonları kapalıdır.
- `SIMD=1`: Sadece faz ve kutu indeksi hesaplamaları vektörleştirilmiştir.
- `SIMD=2`: Faz ve kutu indeksi hesaplamaları ile maksimum güç hesabı vektörleştirilmiştir.

`-fopt-info-vec` seçeneği ile nihai sürümün derleyici çıktısı incelenmiştir.
GCC 11.5 ortamında maksimum güç reduction satırına ilişkin 16 baytlık vektörleştirme bildirimi elde edilmiştir. Tüm G1/G2/G3 doğruluk testleri başarılıdır. 
Derleyici çıktısı `sonuc/laptop_i1_vector_report_bayraksiz.txt` dosyasına kaydedilmiştir.

### İ3 – Ön kutulama

Mevcut `--onbin` seçeneğiyle 0, 5, 10, 20 ve 30 dakikalık kutular denenmiştir. 10 dakika, yerel deneyde geri bulma ve yanlış alarm sayılarını değiştirmeden süreyi %57,25 azaltmıştır.

### İ4 – Paralel detrend

Kayan medyan pencerelerinin sınırları seri hesaplanmış, medyan işlemleri `omp for schedule(static)` ve thread'e özel tamponlarla paralelleştirilmiştir. Sonlu değerlerin sıkıştırılması, MAD filtresi ve ortalama hesabı korunmuştur. `I4=0` varsayılandır. `if(!omp_in_parallel())` koşulu nedeniyle Z4'ün aktif paralel bölgesinde yeni aktif takım kurulmaz.

[Z1–Z4 adımlarının nasıl gerçeklendiği anlatılmalıdır. Z4 kararı ölçümle gerekçelendirilmelidir: hangi strateji neden seçilmiştir, diğerleri hangi girdide neden geride kalmıştır. Yapılan ileri adımlar (İ1–İ5) belirtilmelidir.]

## 3. Ölçüm ortamı

**Tablo 1. Ölçüm ortamı**

| Alan | Değer |
|---|---|
| Sunucu / işlemci modeli | |
| Fiziksel çekirdek / mantıksal işlemci / NUMA düğümü | |
| Çekirdek türleri (ör. P/E) ve frekans | |
| Derleyiciler ve sürümleri | |
| Derleme bayrakları | |
| `OMP_PLACES` / `OMP_PROC_BIND` | |
| Tekrar sayısı / raporlanan istatistik | |

## 4. Süre ve hızlanma

**Tablo 2. Süre (s), girdi: ______ , derleyici: ______** (G1, G2, G3 için ayrı tablo)

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 4 | | | | | |
| 8 | | | | | |
| 16 | | | | | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | | | | | | |
| G2-karisik | | | | | | |
| G3-uzun | | | | | | |

**Tablo 4. Verim hızı, p = P_fiz = 8, son strateji (GCC 13.3).** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi      | yıldız/s  | katlama hızı (10⁹ nokta·periyot/s) |
|---         |---        |---                                 |
| G1-ffi     | 69,405058 | 1,433234                           |
| G2-karisik | 4,327854  | 2,781943                           | 
| G3-uzun    | 0,866846  | 2,437351                           |

En yüksek yıldız işleme hızı G1'de, en yüksek katlama hızı ise G2'de elde edilmiştir.

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | | | |
| 4 | | | |
| 8 | | | |
| P_fiz | | | |

**Tablo 6. Schedule ve strateji karşılaştırması, p = P_fiz, süre (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| Dış, `static` | | | |
| Dış, `dynamic,1` | | | |
| Dış, `guided` | | | |
| Dış, LPT + `dynamic,1` (İ2) | | | |
| İç, chunk = ____ | | | |
| İç içe / task + taskloop (Z4) | | | |
| + `simd` (İ1) | | | |

[Tabloların yorumu: hızlanmanın nerede doygunluğa ulaştığı, Karp–Flatt e değerinin p ile nasıl değiştiği ve bunun nedeni.]

### Destekleyici yerel deneyler

Betül'ün WSL ortamında GCC 15.2, `OMP_PLACES=cores`, `OMP_PROC_BIND=close` kullanılmıştır. İ4 ve Karp–Flatt deneyleri `--olc` medyanlarına dayanır; tekrarlanan medyanlar aritmetik ortalamayla birleştirilmiştir. İ3 süreleri tek çalıştırmadır.

| p  | G2 Z4 task (s) | G2 e   | G3 Z2 (s) | G3 Z2+İ4 (s) | G3 Z2 e | G3 Z2+İ4 e |
|---:|---:            |---:    |---:       |---:          |---:     |---:        |
| 2  | 9.325382       | 0.5295 | 3.600640  | 3.517284     | 0.2127  | 0.1846     |
| 4  | 5.272563       | 0.2432 | 2.378863  | 2.350165     | 0.2008  | 0.1944     |
| 8  | 3.607209       | 0.1952 | 1.748361  | 1.575575     | 0.1936  | 0.1604     |
| 12 | 3.262196       | 0.2009 | 1.575460  | 1.398471     | 0.1985  | 0.1660     |

Seri referanslar G2 için 12,194078 s, G3 için 5,938238 s'dir. G2 deneyinde SIMD ve İ4 kapalıdır. G2'de e önce düşmüş, p=12'de hafif artmıştır; bu metrik seri işin yanında paralelleştirme ek yüklerini de içerir. G3'te İ4, p=8 ve p=12 için süreyi sırasıyla %9,88 ve %11,23 azaltmıştır.

| Z4=2, SIMD=2, p=8 | İ4 kapalı (s) | İ4 açık (s) | Süre azalması |
|---|---:|---:|---:|
| G2 | 2,404270 | 2,375637 | %1,19 |
| G3 | 1,416513 | 1,412995 | %0,25 |

Z4 ile belirgin İ4 kazancı gözlenmemiştir; küçük farklar ölçüm dalgalanması olabilir. Tüm bu karşılaştırmalarda referans doğrulaması başarılıdır.

![G2 Karp–Flatt](sekil/g2_karp_flatt.png)
![G3 Karp–Flatt](sekil/i4_karp_flatt.png)
![İ4 süre](sekil/i4_sure.png)
![İ4 hızlanma](sekil/i4_speedup.png)
### Beyza'nın yerel deneyleri

Deneyler Rocky Linux sanal makinesinde 2 vCPU ve GCC 11.5 kullanılarak yapılmıştır. İ5 dışındaki deneylerde `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` kullanılmıştır.

**Z2 – Chunk boyutu karşılaştırması (G3, p=2)**

| Chunk | Süre (s) |
|---|---:|
| 1 | 2.671600 |
| 8 | 2.667224 |
| 16 | 2.718336 |
| 32 | 2.659978 |
| 64 | 2.792023 |

En düşük süre chunk=32 ile elde edildiği için bu değer tercih edilmiştir. Seri sürüme göre yaklaşık 1,92 kat hızlanma sağlanmıştır. Chunk=1, 8 ve 32 arasındaki süre farkı düşüktür. Tüm ölçümlerde doğruluk korunmuştur.

![Z2 chunk boyutu karşılaştırması](sekil/z2_chunk.png)

**Spektrum düzeltmesi (G3, p=2)**

![Spektrum düzeltmesi öncesi ve sonrası](sekil/z2_spektrum.png)

**İ1 – SIMD karşılaştırması**

| Girdi | p | SIMD=0 (s) | SIMD=1 (s) | SIMD=2 (s) |
|---|---:|---:|---:|---:|
| G1 | 1 | 9.156198 | 7.866500 | 5.246722 |
| G2 | 1 | 11.018138 | 9.257569 | 8.383992 |
| G3 | 1 | 5.598327 | 4.615673 | 4.240545 |
| G1 | 2 | 4.448049 | 4.160005 | 2.648903 |
| G2 | 2 | 10.898736 | 8.846535 | 8.305831 |
| G3 | 2 | 5.436869 | 4.296102 | 4.205962 |

Tüm deneylerde en düşük süre SIMD=2 ile elde edilmiştir. İki thread ile SIMD=0 durumuna göre G1'de %40,4, G2'de %23,8 ve G3'te %22,6 süre azalması sağlanmıştır. Tüm ölçümlerde seri referansla uyum sağlanmıştır.

![İ1 SIMD karşılaştırması](sekil/i1_simd.png)

**İ5 – Destekleyici bağlama deneyleri (G3, p=2)**

| OMP_PLACES | OMP_PROC_BIND | Süre (s) |
|---|---|---:|
| cores | spread | 2.197639 |
| threads | close | 2.136014 |
| threads | spread | 2.143664 |
| cores | close | 2.168121 |

Bağlama ayarları arasında belirgin bir süre farkı gözlemlenmemiştir. Sanal makine kullanıldığı için fiziksel çekirdek yerleşiminin etkisi tam olarak incelenememiştir.

Ölçüm sonuçları `sonuc/laptop_z2.csv`, `sonuc/laptop_z2_spektrum.csv`, `sonuc/laptop_i1.csv` ve `sonuc/laptop_i5.csv` dosyalarında bulunmaktadır. Grafikler `kod/grafik_beyza.py` ile oluşturulmuştur.

## 5. Doğruluk ve geri bulma

**Tablo 7. Geri bulma (D-dogrulama, SDE ≥ 7)**

| Sürüm                       | S/N 5–10 | S/N 10–15 | S/N 15–25 | Tümü           | Yanlış alarm | Süre (s), p = P_fiz |
|---                          |---       |---        |---        |---             |---           |---                 |
| Seri referans               | 12/27    | 31/36     | 52/61     | 95/124 (%76,6) | 1/70 (%1,4) | — |
| Paralel (son strateji)      | 12/27    | 31/36     | 52/61     | 95/124 (%76,6) | 1/70 (%1,4) | Bekleniyor |
| Paralel + `--onbin 10` (İ3) | 12/27    | 31/36     | 52/61     | 95/124 (%76,6) | 1/70 (%1,4) | Bekleniyor |

Yerel D deneyinde Z4=2, SIMD=2, p=4 ile 240/240 yıldız referansla uyumludur. İ4'ün Z2 sürümündeki D çıktısı seri CSV ile bayt düzeyinde aynıdır. Z4+SIMD için referans uyumu, bayt düzeyinde eşitlik iddiası değildir.

| Ön kutu (dk) | Yerel süre (s), p=4 | Geri bulma | Yanlış alarm |
|---:|---:|---:|---:|
| 0 | 46,912 | 95/124 | 1/70 |
| 5 | 23,883 | 95/124 | 2/70 |
| 10 | 20,056 | 95/124 | 1/70 |
| 20 | 14,206 | 92/124 | 1/70 |
| 30 | 12,745 | 91/124 | 1/70 |

10 dakika yaklaşık 2,34 kat ek hızlanma sağlamıştır. Daha geniş kutular geri bulmayı azaltmıştır; aynı toplam geri bulma, aday değerlerinin birebir aynı olduğu anlamına gelmez.

![İ3 süre](sekil/i3_onbin_sure.png)
![İ3 geri bulma](sekil/i3_onbin_dogruluk.png)

## 6. Gerçek veri sonucu

**Tablo 8. Dilim sonucu**

| Alan                                         | Sentetik prova      | Gerçek sektör                  |
|----------------------------------------------|---------------------|--------------------------------|
| Grup / sektör                                | 10 / sentetik       | 10 / 61                        |
| Dilimdeki TIC sayısı / indirilen / atlanan   | 100 sentetik yıldız | 718 / 718 paketlenen / 0 eksik |
| Toplam nokta sayısı                          | 1.557.083           | 11.195.179                     |
| Süre (s), p = P_fiz                          |                     | 196,922 (p=2, VM, tek koşu)    |
| Güçlü aday sayısı                            |                     | 84                             |
| Bilinen TOI geri bulma (bulunan / dilimdeki) | 31/39               | 22/29                          |
| `yanlis_pozitif_adayi` / `incelenecek`       | 10 / 18             | 52 / 15                        |





**Tablo 9. İnceleme formları özeti**

| TIC | Periyot (g) | Derinlik (ppm) | SDE | Bayraklar | Grubun kararı | Diğer grubun kararı |
|---|---|---|---|---|---|---|
| | | | | | | |
| | | | | | | |

Sentetik provada p=4 yerel süre 25,058 s, geri bulma 41/60 ve yanlış alarm 1/26'dır. Normal yıldızlarda 41/51, aktif yıldızlarda 0/9 gezegen bulunmuştur.
İncelenecek 18 aday için form üretilmiştir.

TESS'in 61. sektörüne ait 718 yıldız ve 11.195.179 gözlem noktası p=2 ile 196,922 saniyede taranmıştır. Eksik veya tekrarlanan TIC bulunmamıştır.
Her 20 yıldızda bir seçilen 36 yıldızlık örneklemde seri referansla tam uyum sağlanmıştır.
Tarama sonucunda 84 güçlü aday belirlenmiş ve bilinen TOI geri bulma oranı 22/29 (%75,86) olarak hesaplanmıştır.
Grup kataloğunda 52 yanlış pozitif adayı ve incelenmesi gereken 15 aday belirlenmiştir.

[Dilimde öne çıkan adaylar ve inceleme formlarındaki kararların gerekçesi.]

## 7. Tartışma

Aktif yıldızlardaki düşük geri bulma, detrend ve sinyal ayrıştırma yöntemlerinin geliştirilmesi gerektiğini göstermektedir. İ4'ün kazancı paralel mimariye bağlıdır. Yerel deneylerin resmi sunucuda GCC ve Clang ile tekrarlanması ve SIMD seçeneklerinin doğruluk açısından ayrıntılı karşılaştırılması gerekmektedir.

## 8. Görev dağılımı

**Tablo 10. Görev dağılımı**

| Öğrenci (ad, no: ilk 2 ve son 3 hane, ör. 23\*\*\*490) | Üstlendiği adımlar (Z/İ) | Ortak işe katkısı (indirme, prova, inceleme) |
|---|---|---|
| Betül Yağlı 23\*\*\*558     | Z3, İ3, İ4 | Karp–Flatt, D doğrulama, sentetik prova, grafikler ve rapor |
| Beyza Yağlı 23\*\*\*557     | Z2, İ1, İ5 (ortak), spektrum düzeltmesi | Gerçek veri taraması, seri referans doğrulaması, TOI eşleştirmesi, aday formları, Tablo 4, grafikler ve rapor |
| Mustafa Bozkurt 22\*\*\* | | |

## 9. Hazır kod ve yapay zekâ beyanı

Betül, ChatGPT'den `kod/bls_paralel.c` dosyasındaki Z3 ve İ4 tasarımı/kod düzenlemeleri, deney komutları, `kod/grafik_betul.py`, sonuç yorumlama, inceleme formu taslakları ve `RAPOR.md` metni için destek almıştır. Derleme ve yerel doğrulama deneyleri öğrenci tarafından yürütülmüştür.
Beyza, ChatGPT'den bls_paralel.c dosyasındaki Z2, spektrum düzeltme kod düzenlemeleri, kod/grafik_beyza.py, aday incelemesi, sonuçların yorumlanma konusunda destek almıştır. Test ve doğrulamalar öğrenci tarafından gerçekleştirilmiştir.
[Hazır koddan ya da yapay zekâ araçlarından alınan her parça burada belirtilmelidir: hangi dosya, hangi kısım, hangi araç. Kullanılmadıysa "Kullanılmamıştır." yazılmalıdır.]


## Kaynaklar ve teşekkür

- TESS SPOC 2 dakikalık ışık eğrileri, MAST: doi:10.17909/t9-nmc8-f686
- G. R. Ricker vd., "Transiting Exoplanet Survey Satellite (TESS)," JATIS, 1(1), 014003, 2015.
- J. M. Jenkins vd., "The TESS science processing operations center," Proc. SPIE 9913, 2016.

This work includes data collected by the TESS mission. Funding for the TESS mission is provided by NASA's Science Mission Directorate.

This research has made use of the Exoplanet Follow-up Observation Program (ExoFOP; doi:10.26134/ExoFOP5) website, which is operated by the California Institute of Technology, under contract with the National Aeronautics and Space Administration under the Exoplanet Exploration Program.
