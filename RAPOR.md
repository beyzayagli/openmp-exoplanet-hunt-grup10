# Ötegezegen Avı: Grup 10 Raporu

| Alan | Değer |
| --- | --- |
| Grup | 10 |
| Sözcü öğrenci no | 23***557 |
| Depo | https://github.com/beyzayagli/openmp-exoplanet-hunt-grup10 |
| Gerçek veri | Sektör 61, `grup10.lcb` |

## 1. Özet

Tek OpenMP takımı içinde task/taskloop, 512 periyotluk bloklar ve SIMD=2 nihai strateji olarak seçilmiştir. G2 için sekiz thread ile GCC 6,42, Clang 8,28 kat hızlanma sağlamıştır. D kümesinde geri bulma 95/124 (%76,6), yanlış alarm 1/70 (%1,4) olmuştur. Sektör 61 taramasında 718 yıldızdan 84 güçlü aday belirlenmiştir.

## 2. Paralelleştirme stratejisi

### Z1 – Dış yıldız paralelliği

Yıldız döngüsü `omp parallel for schedule(runtime)` ile dağıtılmıştır. Static, dynamic,1 ve guided karşılaştırılmıştır; az ve heterojen yıldızlarda dış paralellik sınırlıdır.

### Z2 – İç periyot paralelliği

Periyot döngüsü `omp parallel` ve `omp for schedule(runtime)` ile dağıtılmış, S/C tamponları thread’e özel tutulmuştur. G3 ön deneyinde dynamic,32 seçilmiştir; `Z2_ONLY` bağımsız ölçüm sağlar.

### Z3 – Reduction ve argmax

Toplamlarda reduction, maksimum güç ve indeks için `ArgMax` ve `declare reduction` kullanılmıştır. Eşitlikte küçük indeks seçilir.

### Spektrum düzeltme

Statik dağıtım ve özel medyan tamponları kullanılmıştır. GCC 11.5, p=2 G3 ön deneyinde 2,784422 → 2,716871 s (%2,43) ölçülmüştür.

### Z4 – İç içe paralellik ve görevler

A (`Z4=1`) dış takım min(yıldız,p), iç takım p/dış olacak biçimde iki aktif seviye kullanır; `Z4_IC` ayarlanabilir. B (`Z4=2`) tek takımda yıldız task ve periyot taskloop grainsize(1), bloklara özel S/C kullanır. G2 yük dengesizliği nedeniyle B ve 512 blok seçilmiştir.

### İ1 – SIMD

1024 elemanlık bloklarda faz/kutu indeksleri SIMD ile hesaplanır; tampon toplaması seridir. SIMD=2 ayrıca maksimum güç reduction ve ikinci indeks taraması kullanır. GCC 11.5 derleyici çıktısında maksimum güç reduction döngüsünün 16 baytlık vektörlerle vektörleştirildiği görülmüştür. Derleyici çıktısı sonuc/laptop_i1_vector_report_bayraksiz.txt dosyasındadır.

### İ2 – LPT

Yıldızlar n × T tahmini maliyetine göre azalan sırada dynamic,1 ile dağıtılır. Ön deneyde G2 p=2 süresi %19,22 azalmıştır.

### İ3 – Ön kutulama

Mevcut --onbin ile 0–30 dakika denenmiştir. 10 dakika aynı toplam geri bulma ve yanlış alarm ile ön deney süresini %57,25 azaltmıştır.

### İ4 – Paralel detrend

Pencere sınırları seri, medyanlar statik dağıtım ve özel tamponlarla hesaplanır; sıkıştırma, MAD ve ortalama korunur. Aktif paralel bölgede yeni aktif takım kurulmaz; nihai I4=0.

### İ5 – Thread bağlama

cores/threads ve close/spread karşılaştırılmıştır. Mustafa’nın 51 koşusu referansla uyumludur. WSL2 sanal topolojisi fiziksel yerleşimi garanti etmez; Beyza’nın 2 vCPU deneyinde fark %3’ten azdır.

## 3. Ölçüm ortamı

**Tablo 1. Ölçüm ortamı**

| Alan | Değer |
| --- | --- |
| Makine | DESKTOP-V1OMILN; Intel i7-11800H, WSL2 Ubuntu 24.04, Windows 11; RAM 7,6 GiB, yüksek performans güç modu (şarjda) |
| Fiziksel / mantıksal / NUMA | 8 / 16 / 1 |
| Çekirdek ve frekans | Tek tür, HT; 2,3–4,6 GHz |
| Derleyici | GCC 13.3.0 libgomp; Clang 18.1.3 libomp |
| Temel bayraklar | `-O3 -march=native -fopenmp -Wall -Wextra` |
| Nihai ek bayraklar | `-DZ4=2 -DZ4_BLOK=512 -DSIMD=2 -DI4=0` |
| Bağlama | cores / close |
| İstatistik | 1 ısınma + 5 tekrar, medyan (`--olc`) |

Ortak sunucu sağlanmadığından ölçümler kişisel dizüstünde alınmıştır. Güncel Makefile’da `-fno-trapping-math` yoktur.

## 4. Süre ve hızlanma

**Tablo 2. G1-ffi, gcc-13.3 — süre (s)**

| p | Seri | Dış static | Dış dynamic,1 | İç periyot | Son Z4 |
| --- | --- | --- | --- | --- | --- |
| 1 | 7,486699 | 7,241869 | 7,193954 | 7,206578 | 5,153227 |
| 2 | — | 4,032912 | 4,018566 | 3,828473 | 2,759887 |
| 4 | — | 2,371487 | 2,235778 | 2,033609 | 1,736423 |
| 8 (P_fiz) | — | 1,327677 | 1,290838 | 1,277153 | 0,922123 |
| 16 (P_mant) | — | 0,892628 | 0,898446 | 1,038993 | 0,666361 |

**Tablo 2. G2-karisik, gcc-13.3 — süre (s)**

| p | Seri | Dış static | Dış dynamic,1 | İç periyot | Son Z4 |
| --- | --- | --- | --- | --- | --- |
| 1 | 11,861376 | 11,696404 | 11,654494 | 11,485241 | 10,587616 |
| 2 | — | 10,421817 | 8,103143 | 6,601706 | 7,111291 |
| 4 | — | 7,302874 | 6,416373 | 3,994432 | 3,407036 |
| 8 (P_fiz) | — | 6,390792 | 6,471580 | 2,607653 | 1,848491 |
| 16 (P_mant) | — | 6,682855 | 6,527381 | 2,139509 | 1,443037 |

**Tablo 2. G3-uzun, gcc-13.3 — süre (s)**

| p | Seri | Dış static | Dış dynamic,1 | İç periyot | Son Z4 |
| --- | --- | --- | --- | --- | --- |
| 1 | 6,116222 | 5,979532 | 5,919246 | 5,961044 | 5,395628 |
| 2 | — | 5,778048 | 5,938056 | 3,584400 | 3,038602 |
| 4 | — | 5,999104 | 5,964663 | 2,106840 | 1,892313 |
| 8 (P_fiz) | — | 5,920456 | 5,926894 | 1,247876 | 1,153608 |
| 16 (P_mant) | — | 5,946430 | 5,965075 | 0,969674 | 0,947362 |

**Tablo 2. G1-ffi, clang-18.1 — süre (s)**

| p | Seri | Dış static | Dış dynamic,1 | İç periyot | Son Z4 |
| --- | --- | --- | --- | --- | --- |
| 1 | 5,991648 | — | — | — | 5,186672 |
| 2 | — | — | — | — | 2,921057 |
| 4 | — | — | — | — | 1,654574 |
| 8 (P_fiz) | — | — | — | — | 0,914670 |
| 16 (P_mant) | — | — | — | — | 0,756490 |

**Tablo 2. G2-karisik, clang-18.1 — süre (s)**

| p | Seri | Dış static | Dış dynamic,1 | İç periyot | Son Z4 |
| --- | --- | --- | --- | --- | --- |
| 1 | 10,518665 | — | — | — | 6,823103 |
| 2 | — | — | — | — | 3,625344 |
| 4 | — | — | — | — | 2,049727 |
| 8 (P_fiz) | — | — | — | — | 1,270193 |
| 16 (P_mant) | — | — | — | — | 0,998245 |

**Tablo 2. G3-uzun, clang-18.1 — süre (s)**

| p | Seri | Dış static | Dış dynamic,1 | İç periyot | Son Z4 |
| --- | --- | --- | --- | --- | --- |
| 1 | 5,247017 | — | — | — | 3,417959 |
| 2 | — | — | — | — | 2,228817 |
| 4 | — | — | — | — | 1,281937 |
| 8 (P_fiz) | — | — | — | — | 0,814631 |
| 16 (P_mant) | — | — | — | — | 0,795823 |

—: ölçülmedi veya seri referans için uygulanmaz. Clang yalnız seri ve nihai strateji; guided, LPT ve SIMD’siz Z4 yalnız p=8 ölçülmüştür. 95 kaydın tamamında dogru=1; 89 paralel kayıt ve 6 seri referans vardır.

**Tablo 3. GCC, p=8: hızlanma S ve verim E (%)**

| Girdi | Dış S | Dış E | İç S | İç E | Z4 S | Z4 E |
| --- | --- | --- | --- | --- | --- | --- |
| G1-ffi | 5,800 | 72,50 | 5,862 | 73,28 | 8,119 | 101,49 |
| G2-karisik | 1,833 | 22,91 | 4,549 | 56,86 | 6,417 | 80,21 |
| G3-uzun | 1,032 | 12,90 | 4,901 | 61,27 | 5,302 | 66,27 |

**Tablo 4. GCC, p=8: işlem hacmi**

| Girdi | Yıldız/s | Katlama (10⁹ nokta·periyot/s) |
| --- | --- | --- |
| G1-ffi | 69,405058 | 1,433234 |
| G2-karisik | 4,327854 | 2,781943 |
| G3-uzun | 0,866846 | 2,437351 |

Katlama hızı Σ(n_kullanilan × n_periyot)/süre olarak hesaplanmıştır.

**Tablo 5. GCC: Karp–Flatt e = (1/S − 1/p)/(1 − 1/p)**

| p | G2 Z4 | G3 iç | G3 iç+İ4 |
| --- | --- | --- | --- |
| 2 | 0,1991 | 0,1721 | 0,0761 |
| 4 | 0,0497 | 0,1260 | 0,0402 |
| 8 | 0,0352 | 0,0903 | 0,0507 |
| 16 | 0,0631 | 0,1024 | 0,0751 |

**Tablo 6. GCC, p=8: strateji süreleri (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
| --- | --- | --- | --- |
| Dış static | 1,327677 | 6,390792 | 5,920456 |
| Dış dynamic,1 | 1,290838 | 6,471580 | 5,926894 |
| Dış guided | 1,275130 | 6,587855 | 5,941204 |
| LPT + dynamic,1 | 1,278212 | 6,356529 | 5,935162 |
| İç dynamic,32 | 1,277153 | 2,607653 | 1,247876 |
| Z4 SIMD’siz | 1,270309 | 2,179377 | 1,187299 |
| Z4 + SIMD | 0,922123 | 1,848491 | 1,153608 |

G1 dış paralellikten yararlanırken G3 tek yıldız nedeniyle dış dağıtımda doygundur. G2’de Z4 p=8 hızlanması 6,42, p=16 8,22’dir; e önce düşüp sonra artar. G3 iç+İ4 p=16 (0,813 s), GCC Z4’ten (0,947 s) hızlıdır; Z4 genel amaçlı seçimdir. Negatif e değerleri farklı optimizasyonlar ve süperlineer hızlanma nedeniyle oluşabilir; gerçek negatif seri pay değildir.

### Destekleyici deneyler


| p  | G2 Z4 task (s) | G2 e   | G3 Z2 (s) | G3 Z2+İ4 (s) | G3 Z2 e | G3 Z2+İ4 e |
|---:|---:            |---:    |---:       |---:          |---:     |---:        |
| 2  | 9.325382       | 0.5295 | 3.600640  | 3.517284     | 0.2127  | 0.1846     |
| 4  | 5.272563       | 0.2432 | 2.378863  | 2.350165     | 0.2008  | 0.1944     |
| 8  | 3.607209       | 0.1952 | 1.748361  | 1.575575     | 0.1936  | 0.1604     |
| 12 | 3.262196       | 0.2009 | 1.575460  | 1.398471     | 0.1985  | 0.1660     |


| Z4=2, SIMD=2, p=8 | İ4 kapalı (s) | İ4 açık (s) | Süre azalması |
|---|---:|---:|---:|
| G2 | 2,404270 | 2,375637 | %1,19 |
| G3 | 1,416513 | 1,412995 | %0,25 |


![G2 Karp–Flatt](sekil/g2_karp_flatt.png)
![G3 Karp–Flatt](sekil/i4_karp_flatt.png)
![İ4 süre](sekil/i4_sure.png)
![İ4 hızlanma](sekil/i4_speedup.png)
### Beyza'nın yerel deneyleri


**Z2 – Chunk boyutu karşılaştırması (G3, p=2)**

| Chunk | Süre (s) |
|---|---:|
| 1 | 2.671600 |
| 8 | 2.667224 |
| 16 | 2.718336 |
| 32 | 2.659978 |
| 64 | 2.792023 |


G3 girdisinde p=2 ile en düşük süre chunk=32 kullanıldığında elde edilmiştir. Chunk=1 ve 8 ile arasındaki süre farkı düşük olsa da bu ölçüme göre chunk=32 tercih edilmiştir.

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


![İ1 SIMD karşılaştırması](sekil/i1_simd.png)

**İ5 – Destekleyici bağlama deneyleri (G3, p=2)**

| OMP_PLACES | OMP_PROC_BIND | Süre (s) |
|---|---|---:|
| cores | spread | 2.197639 |
| threads | close | 2.136014 |
| threads | spread | 2.143664 |
| cores | close | 2.168121 |


**Z1: Mustafa'nın yerel ölçümleri (GCC 13.3, cores,close), süre (s)**

| p | G1 static | G1 dynamic,1 | G1 guided | G2 static | G2 dynamic,1 | G2 guided |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 7,250 | 7,798 | 7,267 | 11,574 | 12,379 | 11,878 |
| 2 | 3,910 | 4,136 | 4,053 | 10,317 | 8,920 | 10,451 |
| 4 | 2,369 | 2,254 | 2,238 | 7,868 | 6,843 | 7,040 |
| 8 | 1,454 | 1,366 | 1,298 | 7,180 | 6,446 | 6,365 |
| 16 | 1,239 | 0,984 | 0,843 | 6,950 | 6,431 | 6,335 |


**İ2: Mustafa'nın yerel ölçümleri (GCC 13.3, bağlama ayarsız), süre (s)**

| Girdi | p | Dynamic,1 | LPT + dynamic,1 | Süre azalması (%) |
|---|---:|---:|---:|---:|
| G1 | 2 | 4,151667 | 4,203043 | -1,24 |
| G1 | 4 | 2,449447 | 2,427421 | 0,90 |
| G1 | 8 | 1,476869 | 1,485068 | -0,56 |
| G2 | 2 | 8,478066 | 6,848248 | 19,22 |
| G2 | 4 | 6,772123 | 6,704290 | 1,00 |
| G2 | 8 | 6,627101 | 6,615934 | 0,17 |


**Z4: Mustafa'nın yerel WSL ölçümleri (i7-11800H, 8 fiziksel/16 mantıksal, GCC 13.3, bağlama ayarsız, `--olc` medyanı), p=8**

| Girdi | Seri (s) | A (s) | A 1×p (s) | B (s) | B hızlanma |
|---|---:|---:|---:|---:|---:|
| G1 | 7,11 | 1,47 | 1,44 | 1,48 | 4,79 |
| G2 | 11,51 | 6,73 | 2,65 | 2,34 | 4,91 |
| G3 | 6,04 | 1,48 | 1,31 | 1,35 | 4,46 |

| B blok boyu, p=8 | G1 (s) | G2 (s) | G3 (s) |
|---:|---:|---:|---:|
| 256 | 1,46 | 6,65 | 1,33 |
| 512 | 1,48 | 2,34 | 1,35 |
| 1024 | 1,45 | 2,47 | 1,39 |
| 2048 | 1,43 | 2,54 | 1,46 |


**İ5: bağlama ayarlarına göre süre (s), Mustafa'nın WSL2 ortamı (i7-11800H, 8 fiziksel/16 mantıksal), GCC 13.3, `--olc` medyanı**

| Girdi | p | cores,close | cores,spread | threads,close | threads,spread |
|---|---:|---:|---:|---:|---:|
| G1 | 8 | 1,002 | 1,011 | 1,003 | 1,016 |
| G1 | 16 | 0,674 | 0,664 | 0,655 | 0,655 |
| G2 | 8 | 2,076 | 2,272 | 2,113 | 2,190 |
| G2 | 16 | 1,422 | 1,566 | 1,470 | 1,625 |
| G3 | 8 | 1,322 | 1,271 | 1,297 | 1,318 |
| G3 | 16 | 0,998 | 0,981 | 0,991 | 0,929 |


Ön deneyler farklı WSL/VM ortamlarında yapılmıştır; ana 95 ölçümle birleştirilmemiştir. Betül GCC 15.2, Beyza GCC 11.5 (2 vCPU), Mustafa GCC 13.3 kullanmıştır. İ4 Z4 ile sınırlı kazanç sağlamıştır.

### Nihai performans grafikleri

**G1-ffi**

![G1-ffi - hizlanma](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G1-ffi_cores_close_hizlanma.png)
![G1-ffi - karp_flatt](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G1-ffi_cores_close_karp_flatt.png)
[G1-ffi - katlama_10e9_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G1-ffi_cores_close_katlama_10e9_s.png)
[G1-ffi - sure_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G1-ffi_cores_close_sure_s.png)
![G1-ffi - verim](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G1-ffi_cores_close_verim.png)
[G1-ffi - yildiz_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G1-ffi_cores_close_yildiz_s.png)

**G2-karisik**

![G2-karisik - hizlanma](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G2-karisik_cores_close_hizlanma.png)
![G2-karisik - karp_flatt](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G2-karisik_cores_close_karp_flatt.png)
[G2-karisik - katlama_10e9_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G2-karisik_cores_close_katlama_10e9_s.png)
[G2-karisik - sure_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G2-karisik_cores_close_sure_s.png)
![G2-karisik - verim](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G2-karisik_cores_close_verim.png)
[G2-karisik - yildiz_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G2-karisik_cores_close_yildiz_s.png)

**G3-uzun**

![G3-uzun - hizlanma](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G3-uzun_cores_close_hizlanma.png)
![G3-uzun - karp_flatt](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G3-uzun_cores_close_karp_flatt.png)
[G3-uzun - katlama_10e9_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G3-uzun_cores_close_katlama_10e9_s.png)
[G3-uzun - sure_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G3-uzun_cores_close_sure_s.png)
![G3-uzun - verim](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G3-uzun_cores_close_verim.png)
[G3-uzun - yildiz_s](sekil/nihai/kolektif_otegezegen_DESKTOP-V1OMILN_G3-uzun_cores_close_yildiz_s.png)

## 5. Doğruluk ve geri bulma

**Tablo 7. D-dogrulama, SDE ≥ 7; yerel tek koşular**

| Sürüm | p | S/N 5–10 | S/N 10–15 | S/N 15–25 | Tümü | Yanlış alarm | Süre (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Seri | 1 | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | 203,982 |
| Z4+SIMD (önceki derleme) | 4 | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | 48,163 |
| Z4+SIMD (nihai derleme) | 4 | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | 71,028 |
| Z4+SIMD + onbin 10 (önceki derleme) | 4 | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | 20,808 |

Nihai derlemede (Z4=2, SIMD=2, I4=0, blok=512) p=4 ile 240/240 referans uyumu sağlanmıştır. Seri referans, nihai çıktı ve sonuc/D_adaylar.csv bayt düzeyinde aynıdır. Örten çiftlerin 27/27’si, sistematiklerin 14/19’u belirlenmiştir. İ4 Z2 D çıktısı seri CSV ile bayt düzeyinde aynıdır. Süreler güncel 95 ölçümün parçası değildir. Ön kutulamada aynı toplam geri bulma, aday değerlerinin eşitliği anlamına gelmez.

| Ön kutu (dk)| Yerel süre (s), p=4 | Geri bulma | Yanlış alarm |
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

| Alan | Sentetik prova | Gerçek sektör |
| --- | --- | --- |
| Grup / sektör | 10 / sentetik | 10 / 61 |
| TIC / indirilen / atlanan | 100 sentetik | 718 / 718 / 0 |
| Nokta | 1.557.083 | 11.195.179 |
| Süre (s), tek koşu | 25,058 (p=4) | 196,922 (p=2, VM) |
| Güçlü aday | 53 | 84 |
| TOI geri bulma | 31/39 | 22/29 |
| Yanlış pozitif adayı / incelenecek | 10 / 18 | 52 / 15 |

**Tablo 9. İnceleme formları özeti**

| TIC | Periyot (g) | Derinlik (ppm) | SDE | Bayraklar | Grup kararı |
| --- | --- | --- | --- | --- | --- |
| 107860878 | 0.5735544 | 743.8 | 7.8958 | yok | Aletsel sistematik / yıldız değişkenliği |
| 108655743 | 0.6396896 | 2994.2 | 8.1095 | yok | Aletsel sistematik / yıldız değişkenliği |
| 127648836 | 0.6513409 | 5397.2 | 7.1111 | yok | Aletsel sistematik / yıldız değişkenliği |
| 157570498 | 0.5722054 | 5965.3 | 9.5504 | yok | Aletsel sistematik / yıldız değişkenliği |
| 170400314 | 0.5822600 | 194.9 | 8.0146 | yok | Aletsel sistematik / yıldız değişkenliği |
| 231487228 | 0.6872312 | 190.6 | 7.5871 | yok | Belirsiz |
| 238036242 | 0.6627447 | 13154.5 | 7.0428 | yok | Aletsel sistematik / yıldız değişkenliği |
| 266614706 | 0.5957733 | 6194.3 | 9.0118 | yok | Aletsel sistematik / yıldız değişkenliği |
| 289596375 | 7.2572270 | 22438.7 | 7.3232 | yok | Örten çift yıldız |
| 300244770 | 11.8280871 | 8446.1 | 7.8718 | yok | Belirsiz |
| 30848598 | 0.7540603 | 665.1 | 8.3412 | yok | Belirsiz |
| 309787691 | 0.5506150 | 96.8 | 7.0516 | yok | Belirsiz |
| 340985103 | 0.5769891 | 6410.1 | 7.3244 | yok | Aletsel sistematik / yıldız değişkenliği |
| 391809072 | 0.6132089 | 855.4 | 8.4379 | yok | Aletsel sistematik / yıldız değişkenliği |
| 456797679 | 0.5469376 | 17944.9 | 8.1213 | yok | Aletsel sistematik / yıldız değişkenliği |

Gruplar arası karşılaştırma öğretim üyesi tarafından toplu koşumda yapılacaktır.

Sentetik provada geri bulma 41/60, yanlış alarm 1/26; normal yıldızlarda 41/51, aktiflerde 0/9. Gerçek taramada 36 yıldızlık örneklem seri referansla uyumludur. 15 formda 10 sistematik/değişkenlik, 4 belirsiz ve 1 örten çift kararı vardır. Sinüzoidal profiller, net geçiş eksikliği ve komşu kaynak riski değerlendirilmiştir. Kararlar ön değerlendirmedir; centroid testi yapılmamıştır.

## 7. Tartışma

Aktif yıldızlarda detrend ve sinyal ayrıştırma geliştirilmelidir. WSL/VM sonuçları fiziksel sunucuya genellenemez. SIMD ve görev dağıtımının etkisi girdiye ve derleyiciye bağlıdır. 10 dakikalık ön kutulama isteğe bağlıdır.

## 8. Görev dağılımı

**Tablo 10. Görev dağılımı**

| Öğrenci | Adımlar | Ortak katkı |
| --- | --- | --- |
| Betül Yağlı 23***558 | Z3, İ3, İ4 | D doğrulama, prova, Karp–Flatt, analiz, beş form, rapor |
| Beyza Yağlı 23***557 | Z2, İ1, İ5, spektrum | Gerçek tarama, TOI, doğrulama, formlar, grafikler, rapor |
| Mustafa Bozkurt 22***323 | Z1, Z4, İ2, İ5 | Performans ölçümleri, aday formları |

## 9. Hazır kod ve yapay zekâ beyanı

Betül ChatGPT’den bls_paralel.c Z3/İ4, grafik_betul.py, analiz_final.py, deney komutları, aday formları ve rapor için destek almıştır. Beyza ChatGPT’den Z2, spektrum, grafik_beyza.py, aday inceleme ve yorumlama için destek almıştır. Mustafa Claude’dan bls_paralel.c dosyasındaki Z1, İ2 ve Z4 kodu, Makefile, çalıştırma ve ölçüm betikleri, İ5 deney planı, sonuçların yorumlanması, rapor notları, beş aday formu ve D çıktısının kontrolü için destek almıştır. Strateji seçimleri grupça ölçümlere göre yapılmış, performans ölçümlerini kendi bilgisayarında çalıştırmıştır. Test ve ölçümler öğrencilerce yürütülmüştür.

## Kaynaklar ve teşekkür

- TESS SPOC 2 dakikalık ışık eğrileri, MAST: doi:10.17909/t9-nmc8-f686
- G. R. Ricker vd., "Transiting Exoplanet Survey Satellite (TESS)," JATIS, 1(1), 014003, 2015.
- J. M. Jenkins vd., "The TESS science processing operations center," Proc. SPIE 9913, 2016.

This work includes data collected by the TESS mission. Funding for the TESS mission is provided by NASA's Science Mission Directorate.

This research has made use of the Exoplanet Follow-up Observation Program (ExoFOP; doi:10.26134/ExoFOP5) website, which is operated by the California Institute of Technology, under contract with the National Aeronautics and Space Administration under the Exoplanet Exploration Program.
