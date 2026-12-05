# Faz 2: Zorunlu Flash Yedekleme Politikası

> **KRİTİK:** Orijinal flash yedeği **3 kez okunup SHA-256 özetleri birebir eşleşmeden** cihaz üzerine kalıcı hiçbir yazma (`flashrom -w`, `mtd write`, `sysupgrade`, U-Boot `nand write` / `cp.b`) **yapılmayacaktır**.

## Neden?
- Bootloader (`u-boot`/`cfe`), MAC adresleri ve Wi-Fi kalibrasyon (`ART` / `factory` / `nvram`) bölümleri flash içinde yer alır.
- Yanlış yazım cihazı kalıcı olarak açılmaz (brick) hale getirebilir ve kalibrasyon verisi kaybolursa Wi-Fi bir daha düzgün çalışmaz.

## SPI NOR Flash Yedekleme Adımları (macOS Host)

1. Router'ın güç kablosunu tamamen çıkarın.
2. Flash çipinin voltajını doğrulayın (**3.3V** vs **1.8V** — 1.8V çipe 3.3V vermeyin).
3. CH341A kullanıyorsanız veri hatlarının 3.3V olduğundan emin olun; tercihen FT2232H kullanın.
4. Çipi algılayın ve 3 kez okuyun:
   ```bash
   flashrom -p ft2232_spi:type=2232H,port=A -r dumps/dump1.bin
   flashrom -p ft2232_spi:type=2232H,port=A -r dumps/dump2.bin
   flashrom -p ft2232_spi:type=2232H,port=A -r dumps/dump3.bin
   ```
5. Doğrulama betiğini çalıştırın:
   ```bash
   make verify-backup D1=dumps/dump1.bin D2=dumps/dump2.bin D3=dumps/dump3.bin
   ```
6. Doğrulama başarılı olduktan sonra `dumps/dump1.bin` dosyasını salt okunur (`chmod 444`) yapın ve harici bir konuma da kopyalayın.

## SPI NAND Flash Notu
Eğer PCB incelemesinde çip **SPI NAND** çıkarsa standart `flashrom` yerine ECC/OOB destekli `SNANDer` veya U-Boot/Linux `nanddump` yöntemleri kullanılmalıdır.
