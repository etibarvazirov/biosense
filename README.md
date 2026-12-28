# BioSense Rescue
Etibar Vəzirov • Tədqiqat prototipi • AZ / EN / RU

## Başlamaq
Windows 64-bit üçün Python 3.12 və Python Launcher quraşdırılmış olmalıdır. ZIP faylını tam çıxarın və Start_Windows.bat faylını açın. İlk açılışda paketlər internetdən yüklənir. Terminalı açıq saxlayın. Chrome və ya Edge brauzerində http://localhost:8501 ünvanına keçin.

Digər sistemlərdə Python 3.12 ilə ayrıca virtual mühitdə işlədin.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Streamlit Community Cloud üçün qovluğun içindəkiləri özəl repozitoriyaya yerləşdirin, app.py və Python 3.12 seçin. Kamera üçün səhifəni birbaşa HTTPS ilə açın. Daxili brauzerlər və başqa sayta yerləşdirilmiş pəncərələr kameranı məhdudlaşdıra bilər. Kamera işləməsə Fayl bölməsindən istifadə edin.

## Çəkiliş
- Demo rejimində uyğun videonu seçib analizi başladın.
- Kamera rejimində icazə verin. Əvvəlcə kadrı yoxlayın, sonra Çək düyməsinə basın. Müddət bitdikdə analiz avtomatik başlayır. Ləğv et çəkilişi silir. Səhifəni yeniləməyin. Nəticəni yükləyin.
- Sinə üçün 35 saniyə, əl üçün 18 saniyə. Telefon və ya noutbuk sabit olsun. Üfüqi kadr, aydın işıq və teksturalı fon seçin. Üzü göstərməyə ehtiyac yoxdur. Mikrofon aktivləşdirilmir.
- Sinə rejimində 30 saniyə, əl rejimində 15 saniyə təhlil olunur. Fayl rejimində ən azı bu qədər uzunluqda MP4, WebM və ya MOV seçin. İlk 42 saniyədən istifadə olunur. Qrafikdə vaxt mənbə videonun başlanğıcından hesablanır.
- Yaşıl sahənin düzgün yerə düşdüyünü, sarı sahədə hərəkət olmadığını yoxlayın. Hərəkət xəritəsində boş sahə kifayət qədər ölçmə olmayan xanadır. Sinə xəritəsi əvvəlki təcrübədəki 20 dövr/dəq tezliyinə aiddir. Əl xəritəsi maksimum lokal hərəkəti göstərir.
- Hesabat ZIP faylında müqayisə videosu, siqnal, xəritə cədvəli və mətn xülasəsi var.

## Sərhədlər
MediaPipe Selfie Segmentation və Hands ilk kadrda tətbiq edilir. Əl üçün şəhadət barmağının ucu seçilir. Aşkarlama alınmasa sabit sahə ilə davam edilir. Kadrlar 480 × 270, 10 fps ölçüsünə çevrilir. Lucas–Kanade üsulu ilə nöqtələr izlənir. Fonun median yerdəyişməsi çıxılır. Əl üçün 95-ci persentil, sinə üçün şaquli median və FFT istifadə olunur. Buna görə 04-dəki LR-ASPP və digər Colab nəticələri ilə tam eynilik gözlənilmir. Sağ video sinə üçün süzülmüş siqnal əsasında simulyasiyadır. 6× hədəfi yalnız mərkəzdədir, əlavə sürüşmə 18 piksel ilə məhdudlaşır. Əl üçün sağda böyüdülmüş kadr var. Ritm və piklər insanın sağ olması və ya hərəkətin səbəbi barədə məlumat vermir. Mənfi nəzarət və klinik sınaq aparılmayıb.

## Məxfilik
Paketdə iki real, səssiz demo var. İcazəsiz paylaşmayın. Yalnız razılıqla çəkin. Yerli işə salınarsa analiz həmin kompüterdədir. Hostinqdə video serverə ötürülür. Müvəqqəti analiz qovluğu iş bitdikdə bağlanır. Giriş və nəticələr sessiya yaddaşında qala bilər. Hesabatda da görüntü var. Paylaşmadan əvvəl yoxlayın.
