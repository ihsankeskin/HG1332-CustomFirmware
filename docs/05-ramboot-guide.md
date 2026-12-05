# Tilgin HG1332 — RAM Üzerinden Boot (`initramfs`) Rehberi

> **Amaç:** Flash belleğe tek bir bayt bile yazmadan OpenWrt `initramfs` çekirdeğini TFTP üzerinden RAM'e yükleyip çalıştırmak, GPIO/LED/Switch/Wi-Fi donanımını güvenle test etmek.

## Ön Koşullar
1. UART bağlı ve `115200 8N1` dinlemede olmalı.
2. Mac/PC Ethernet portu statik IP (`192.168.1.3` veya U-Boot `serverip` değerine göre) ile router LAN portuna bağlı olmalı.
3. Bilgisayarda TFTP sunucusu çalışıyor olmalı ve OpenWrt `*-initramfs-kernel.bin` (`uImage` formatında) imajı TFTP kök dizininde bulunmalı.

## U-Boot 1.1.5-1.0.1 Adımları
1. Router'ı açın ve `Hit any key to stop autoboot: 1 0` mesajında bir tuşa basarak `=>` istemine düşün (veya `python3 scripts/uboot_console.py` kullanın).
2. Önce `printenv` ile mevcut `ipaddr`, `serverip` ve `loadaddr` değerlerini kontrol edin (bootlog'da kernel cmdline `ip=192.168.1.1:192.168.1.3` görülmüştür).
3. RAM'e yükleyip başlatın (adres U-Boot `printenv`'e göre doğrulanmalıdır; tipik Danube RAM yükleme adresi `0x81000000` veya `0x80800000`, stok kernel geçici adresi `0x80500000`):
   ```text
   setenv ipaddr 192.168.1.1
   setenv serverip 192.168.1.3
   tftpboot 0x81000000 openwrt-lantiq-xway-tilgin_hg1332-initramfs-kernel.bin
   bootm 0x81000000
   ```
4. **Sadece RAM'de çalışır:** Yeniden başlatıldığında cihaz orijinal Tilgin firmware ile açılmaya devam eder.
