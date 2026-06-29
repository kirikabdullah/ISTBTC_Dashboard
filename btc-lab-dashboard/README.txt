========================================================================
             İSTANBUL BTC LAB MANAGEMENT SYSTEM - AD INTEGRATED
========================================================================

Bu proje, Active Directory (AD) entegrasyonlu ve rol tabanlı çalışan modern,
şık ve dinamik bir Laboratuvar Yönetim Dashboard'udur.

------------------------------------------------------------------------
1. KURULUM VE BAŞLATMA ADIMLARI
------------------------------------------------------------------------
Projeyi çalıştırmadan önce Python'ın bilgisayarınızda yüklü olduğundan emin olun.

1. Komut Satırını (Terminal / PowerShell) açın.
2. Bu dizine gidin:
   cd C:\Users\hadro\Desktop\btc-lab-dashboard

3. Gerekli kütüphaneleri yükleyin:
   pip install -r requirements.txt

4. Sunucuyu başlatın:
   python app.py

5. Tarayıcınızda şu adresi açın:
   http://127.0.0.1:8000

------------------------------------------------------------------------
2. TEST KULLANICI BİLGİLERİ (DEVELOPMENT_MODE = True için)
------------------------------------------------------------------------
Uygulama ilk açıldığında simülasyon modundadır (Active Directory sunucusu 
gerekmeden doğrudan çalışabilir). Aşağıdaki test hesaplarını kullanabilirsiniz:

HOCA HESAPLARI (Yönetici yetkileri ile tüm sınıfları ve öğrencileri görür):
- Kullanıcı Adı: hoca.ahmet
- Şifre: Password123!

- Kullanıcı Adı: hoca.ayse
- Şifre: Password123!

ÖĞRENCİ HESAPLARI (Sadece kendi bilgilerini, şifresini ve hocaların notlarını görür):
- Kullanıcı Adı: abdullah.kirik
- Şifre: Password123!

- Kullanıcı Adı: yusuf.kaya
- Şifre: Password123!

- Kullanıcı Adı: ece.yilmaz
- Şifre: Password123!

------------------------------------------------------------------------
3. GERÇEK ACTIVE DIRECTORY / LDAP ENTEGRASYONU
------------------------------------------------------------------------
Gerçek Active Directory sunucunuza bağlamak için:
1. `config.py` dosyasını açın.
2. `DEVELOPMENT_MODE = False` yapın.
3. `AD_SERVER`, `AD_BIND_USER`, `AD_BIND_PASSWORD` ve `AD_SEARCH_BASE`
   alanlarını kendi Active Directory sunucu ayarlarınıza göre doldurun.
4. E-posta ile şifre sıfırlama (SSPR OTP) akışını aktif etmek isterseniz 
   `SMTP_ENABLED = True` yapıp e-posta bilgilerinizi girebilirsiniz.
========================================================================
