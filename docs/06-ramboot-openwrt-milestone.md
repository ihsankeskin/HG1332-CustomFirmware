# Faz 3: OpenWrt 24.10.0 (`Linux 6.6.73`) RAM Üzerinden Başlatma Raporu

Tarih: 2026-12-04
Günlük Dosyası: [openwrt_hg1332_lzmaloader.log](../dumps/openwrt_hg1332_lzmaloader.log)

## 1. Çözülen Bootloader Engelleri
1. **`LZMA ERROR 1` (8 MB Sözlük Sorunu):** OpenWrt 24.10'un varsayılan `uImage lzma` çıktısı 8 MB LZMA sözlüğü kullandığı için `U-Boot 1.1.5-1.0.1` tarafından açılamadı.
2. **I-Cache/D-Cache Senkronizasyon Sorunu:** `13.8 MB` sıkıştırılmamış `vmlinux` doğrudan `0x80002000` adresine açıldığında `U-Boot 1.1.5` `start_kernel` (`0x809d1798`) bölgesini I-cache ile senkronize etmediğinden `head.S` sonrası takılma yaşandı.
3. **Kesin Çözüm (`lzma-loader` @ `0x82000000`):** `tilgin_hg1332` profilinde `KERNEL_LOADADDR := 0x82000000` ve `KERNEL_INITRAMFS := kernel-bin | append-dtb | lzma | loader-kernel | uImage none` kullanılarak OpenWrt'nin kendi `lzma-loader` önyükleyicisi devreye alındı.

## 2. Doğrulanan Donanımlar (`root@OpenWrt:~#`)
- **Çekirdek & Mimari:** `Linux OpenWrt 6.6.73` (`SoC: Twinpass rev 1.5`, `MIPS 24KEc` @ `333 MHz`, `64 MB` RAM, `zram0` `26.6 MB` aktif)
- **Seri Konsol:** `1e100c00.serial: ttyLTQ0` (`115200 8N1`)
- **Flash:** `ltq_nor` `16 MB` (`AMD 29GL128`, `0x000001:0x002101`), 10 bölüm (`mtd0`–`mtd9`)
- **Ethernet Switch:** `eth0: psb6970 switch driver attached.` (`swconfig dev switch0 show` Port 0–6 algılandı)
- **USB:** `dwc2 1e101000.usb` (`DWC OTG Controller`, 1 port)

## 3. Sıradaki Geliştirme Maddeleri
1. **Wi-Fi (Atheros AR9287 `168c:002d`):** İlk minimal DTS'de `pinctrl-0 = <&pci_gnt1_pins>, <&pci_req1_pins>`, `req-mask` ve `reset-gpios` tanımlanmadığı için `/sys/bus/pci/devices/` boş döndü; stok firmware ayrıştırmasından (`09_rootfs.bin` / `10_appfs_fs`) PCI reset GPIO'su ve kalibrasyon (`caldata` / EEPROM) kaynağı çıkarılacak.
2. **MAC Adresi & Ağ:** `eth0` için `u-boot-env` (`ethaddr`) veya `board.d/02_network` üzerinden kalıcı MAC/VLAN yapılandırması eklenecek.
3. **LED & Butonlar:** Stok firmware veya `/sys/class/gpio` taramasıyla `gpio-leds` ve `gpio-keys-polled` pinleri eklenecek.
4. **Hata Ayıklama Yamalarını Temizleme:** `head.S`, `init/main.c`, `setup.c` ve `prom.c` içindeki geçici `prom_putchar` izleme noktaları temizlenecek.
