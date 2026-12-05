# Tilgin HG1332 (Türk Telekom) Custom Firmware Araştırma Raporu

> **Önemli İlke:** Bu belgede yalnızca kamuya açık kaynaklarda doğrudan doğrulanan bilgiler "Doğrulanmış" olarak işaretlenmiştir. Tilgin HG1332'ye ait doğrulanmamış donanım detayları (SoC, RAM, Flash tipi/boyutu, Wi-Fi yongası, UART pin sırası) **varsayılmamıştır** ve fiziksel PCB / UART / flash dökümü incelemesi gerektirmektedir.
> **Güvenlik Kuralı:** Orijinal flash belleğin en az 3 kez okunup SHA-256 sağlama toplamları doğrulanmış tam yedeği alınmadan **hiçbir kalıcı yazma işlemi yapılmamalıdır.**

---

## 1. HG1332 Donanım Revizyonları, SoC, RAM, Flash ve Wi-Fi Chipsetleri

Tilgin HG1332 için kamuya açık bileşen düzeyinde dokümantasyon (OpenWrt Table of Hardware, WikiDevi, TechInfoDepot, DeviWiki, FCC kayıtları, `dmesg` veya `/proc/cpuinfo` çıktıları) **bulunmamaktadır**.

### Doğrulanmış Bilgiler (Tilgin HG1332)
* **Ürün Ailesi ve Kullanım Amacı:** Tilgin **HG1300 serisi** IP konut ağ geçidi (Home Gateway / HGW). Türkiye'de **Türk Telekom / TTNET** tarafından FTTH/FTTB fiber aboneliklerinde (harici ONT cihazına Ethernet WAN üzerinden bağlanacak şekilde) dağıtılmıştır.
* **Kablolu Ağ Portları:** 1x Ethernet WAN + 4x Ethernet LAN portu. Portlar **10/100 Mbps (Fast Ethernet)** hız ile sınırlıdır (100 Mbps üzeri fiber paketlerde ~94–95 Mbps kablolu hız sınırı kullanıcılar tarafından doğrulanmıştır).
* **Kablosuz Ağ (Wi-Fi):** Dahili **802.11n** (2.4 GHz) kablosuz erişim noktası (çoklu SSID, WPS destekli).
* **Telefon (VoIP):** **2x FXS (RJ-11)** analog telefon portu (SIP/MGCP).
* **USB:** **1x USB 2.0** host portu.

### Doğrulanmamış / Bilinmeyen Bilgiler (Fiziksel İnceleme Gerektirir)
* **Donanım Revizyonları ve PCB İşaretleri:** HG1332 için kamuya açık revizyon (Rev A/B vb.) veya PCB silkscreen bilgisi yoktur.
* **SoC ve CPU Mimarisi:** **Bilinmiyor.** HG1332'nin Broadcom, Lantiq/Intel, Ralink/MediaTek veya Realtek yonga setlerinden hangisini kullandığı doğrulanmamıştır. *(Not: Başka bir model olan Tilgin HG2381/HG2384'ün Lantiq/Intel VR9 kullandığı `systemcrash/openwrt-tilgin-2381` deposunda belgelenmiştir; ancak bu bilgi HG1332 için geçerli kabul edilemez.)*
* **RAM ve Flash (SPI NOR / NAND / Kapasite):** **Bilinmiyor.** Yonga parça numaraları, kapasiteleri ve flash tipi (SPI NOR vs. NAND) fiziksel olarak PCB açılıp okunmadan doğrulanamaz.
* **Wi-Fi / Ethernet Switch Chipsetleri:** **Bilinmiyor.**

---

## 2. Orijinal Firmware, GPL Kaynak Kodları ve Bootloader

### Doğrulanmış Bilgiler
* **Orijinal Firmware ve Yönetim:**
  * Tilgin HGA (Tilgin Home Application) tabanlı özelleştirilmiş gömülü Linux firmware çalıştırır.
  * Uzaktan **TR-069 (CWMP) / VCM (Tilgin Configuration Manager)** üzerinden yönetilir ve güncellenir. Son kullanıcıya açık resmi bir firmware indirme portalı veya web arayüzünden manuel firmware yükleme seçeneği sunulmamaktadır.
  * Yerel web arayüzü varsayılan olarak `192.168.1.1` adresindedir (standart kullanıcı `admin`/`admin`); VLAN ID, PPPoE şifresi ve tam köprü modu gibi gelişmiş ayarlar ISP tarafından gizlenmiştir.
* **GPL Kaynak Kodları:**
  * Tilgin kılavuzları açık kaynak/GPL bileşenlerin kullanıldığını belirtir.
  * Tilgin geçmişte `ftp.opensource.tilgin.com` / `opensource.tilgin.com` adreslerinde GPL paketleri barındırmış olsa da bu portallar artık aktif değildir ve HG1332'ye özel kamuya açık bir GPL arşivi veya GitHub aynası bulunmamaktadır. Resmi kaynak kodu talebi için Tilgin / Genexis üzerinden GPL uyumluluk başvurusu yapılması gerekir.

### Doğrulanmamış / Bilinmeyen Bilgiler
* **Bootloader:** **Bilinmiyor** (U-Boot, Broadcom CFE veya başka bir bootloader kullanımı SoC doğrulamasına bağlıdır).
* **Firmware İmaj Formatı ve İmza Kontrolü:** **Bilinmiyor** (Header CRC/MD5 veya dijital imza doğrulaması olup olmadığı döküm/UART analizi gerektirir).

---

## 3. GitHub ve OpenWrt Üzerindeki Tilgin Portlama Çalışmaları

* **OpenWrt Resmi / Topluluk Desteği:** **Yok.** `HG1332`, `HG1311`, `HG2331` ve `HG1521` modelleri OpenWrt Table of Hardware, `git.openwrt.org`, `lists.openwrt.org` veya `forum.openwrt.org` üzerinde desteklenmemektedir.
* **İlgili GitHub Çalışmaları (Farklı Tilgin Modelleri / ISP Analizleri):**
  1. **`systemcrash/openwrt-tilgin-2381`** (`https://github.com/systemcrash/openwrt-tilgin-2381`): Tilgin **HG2381 / HG238x** (Lantiq/Intel VR9 / GRX389, 128 MiB NAND, 128 MiB RAM) için deneysel OpenWrt/LEDE araştırma deposu. UART pinout (`J1`), U-Boot/TFTP kurtarma ve MTD/UBI bölümleme örnekleri içerir ancak günlük kullanıma hazır tam bir port değildir (özellikle FXS/VoIP sürücüleri eksiktir).
  2. **`linuxgemini/hgw-sec-turk-telekom-style`** (`https://github.com/linuxgemini/hgw-sec-turk-telekom-style`): Türk Telekom'un dağıttığı HGW cihazları (Tilgin HG2331 dahil) üzerinde TR-069 ve root/PPPoE/VLAN kimlik bilgisi çıkarımını belgeleyen güvenlik analizi deposu.

---

## 4. UART, JTAG, SPI/NAND Flash Erişimi ve Firmware Yedekleme Yöntemleri

### UART Seri Konsol (Pin Sırasını Varsaymayın)
* HG1332 için kamuya açık doğrulanmış bir UART pinout şeması **yoktur**.
* **Güvenli Tespit Prosedürü:**
  1. PCB üzerinde SoC veya Ethernet magnetics yakınındaki 3 veya 4 pinli boş header'ı bulun.
  2. **GND Tespiti (Güç Kapalı):** Multimetreyi süreklilik (continuity) moduna alın; siyah probu metal Ethernet/USB kalkanına değdirip öten pini **GND** olarak işaretleyin.
  3. **VCC Tespiti (Güç Açık):** Multimetreyi DC Voltaj moduna alın; siyah prob GND'deyken diğer pinleri ölçün. Sabit **3.3V** (nadiren 1.8V) okunan pin **VCC**'dir. **USB-UART adaptörünün VCC pinini kesinlikle bağlamayın.**
  4. **TX / RX Ayrımı:** Router açılırken siyah prob GND'de iken kalan iki pini ölçün. Boot logları akarken voltajı dalgalanan (~2.2V–2.7V ortalama) pin **Router TX**, sabit kalan pin **Router RX**'tir.
  5. **Bağlantı:** 3.3V TTL USB-UART adaptörü (FT232RL, CP2102, CH340G — RS-232 veya 5V kullanmayın) ile çapraz bağlayın (`Adapter TX ↔ Router RX`, `Adapter RX ↔ Router TX`, `GND ↔ GND`). Standart ayar: **`115200` 8N1**.

### JTAG / EJTAG
* Bootloader bozulduğunda düşük seviye kurtarma için kullanılır (genellikle 12/14/20 pinli boş header). **OpenOCD** + FT2232H adaptörü ile erişilir; ancak bazı SoC/bootloader yapılandırmaları açılış sonrası JTAG pinlerini devre dışı bırakabilir.

### SPI NOR vs. SPI NAND Flash Erişimi ve Zorunlu Yedekleme
* **SPI NOR Flash (SOIC8/SOIC16/WSON8):** Bayt adreslenebilir, ECC gerektirmez. `flashrom` veya `flashprog` ile okunur/yazılır.
  * *CH341A Uyarısı:* Klasik siyah/yeşil CH341A kartları veri/saat hatlarında **5V** verebilir; multimetre ile ölçülüp 3.3V modifikasyonu veya seviye dönüştürücü kullanılmalıdır. **FT2232H** yerel 3.3V sunar ve daha güvenilirdir.
  * *1.8V Flash Uyarısı:* 1.8V çiplere (ör. `W25Q64FW`) 3.3V vermek çipi kalıcı olarak bozar.
  * *WSON8 Paket:* Alt yüzey pedli olduğu için test klipsi tutmaz; sıcak hava ile sökülüp WSON8-to-DIP8 sokete alınması gerekir.
* **SPI NAND Flash:** Sayfa/blok tabanlıdır, donanımsal **ECC** ve **bad-block** yönetimi gerektirir. Standart `flashrom` yerine **`SNANDer`** veya `nander-rs` gibi araçlar kullanılır; SoC'nin ECC/OOB düzeniyle uyuşmayan ham yazımlar cihazı açılmaz hale getirir.
* **Zorunlu Tam Yedekleme Prosedürü (Yazma Öncesi):**
  ```bash
  flashrom -p <programlayıcı> -r dump1.bin
  flashrom -p <programlayıcı> -r dump2.bin
  flashrom -p <programlayıcı> -r dump3.bin
  sha256sum dump1.bin dump2.bin dump3.bin
  ```
  Üç okumanın SHA-256 özeti **birebir aynı** olmadan ve yedekler güvenli bir ortama alınmadan hiçbir silme/yazma işlemi yapılmaz.

---

## 5. Binwalk ile Firmware Ayrıştırma, Düzenleme ve Yeniden Paketleme

* **Binwalk v2 vs. v3:** Python tabanlı `binwalk` v2 artık EOL durumundadır. Rust ile yeniden yazılan **Binwalk v3 (`ReFirmLabs/binwalk`)** çok çekirdekli, çok daha hızlı ve yanlış pozitif oranı düşüktür.
* **Yardımcı Araçlar:**
  * `onekey-sec/sasquatch`: Üretici tarafından özelleştirilmiş SquashFS imajlarını açmak için güncel çatal (eski `devttys0/sasquatch` yerine tercih edilmelidir).
  * `sviehb/jefferson`: JFFS2 dosya sistemi çıkarıcı.
  * `onekey-sec/ubi_reader`: NAND flash üzerindeki UBI/UBIFS bölümlerini ayıklamak için.
  * `squashfs-tools` (`unsquashfs` / `mksquashfs`): Standart SquashFS açma ve yeniden paketleme.
  * *Not:* `firmware-mod-kit` artık güncel değildir ve modern UBIFS/özel header'lı imajlarda sıkça hata verir; bunun yerine `binwalk` + `dd` + `mksquashfs` iş akışı kullanılır.
* **Mac mini M4 (ARM64) Docker Uyumluluğu:**
  * `linux/amd64` QEMU emülasyonu yerine doğrudan **`--platform linux/arm64`** native imajlar kullanılmalıdır.
  * Hedef router'dan çıkarılan MIPS/ARM ikili dosyalarını konteyner içinde çalıştırmak için `qemu-user-static` (`qemu-mips-static` vb.) gereklidir.
  * macOS üzerinde Docker VM'i USB cihazları doğrudan geçirmediğinden, fiziksel UART (`picocom`) ve SPI programlayıcı (`flashrom`) komutlarının macOS host tarafında Homebrew üzerinden çalıştırılması önerilir.

---

## 6. Mevcut Firmware Modifikasyonu ve OpenWrt Portlama Seçenekleri

* **OpenWrt Portlama:** HG1332 için sıfırdan (greenfield) bir port çalışmasıdır. İlk adım fiziksel PCB ve UART dökümü ile SoC, RAM ve Flash kapasitesini doğrulamaktır.
  * Eğer SoC OpenWrt tarafından desteklenen bir aile ise (ör. Lantiq VR9 veya destekli bir MediaTek/Qualcomm), temel yönlendirme, Ethernet ve Wi-Fi (donanıma bağlı) için yeni bir DTS ve target profili yazılabilir.
  * **Kısıt:** 2x FXS (VoIP) portları için kullanılan SLIC/DSP sürücüleri üreticiye özel kapalı kaynak (proprietary blob) olduğundan OpenWrt üzerinde büyük olasılıkla çalışmayacaktır.
* **Mevcut (Stock) Firmware Modifikasyonu:** Flash dökümü alındıktan sonra SquashFS kök dosya sistemini açıp SSH/Telnet etkinleştirmek veya TR-069 (`cwmpd`) servisini devre dışı bırakmak teorik olarak mümkündür. Ancak bootloader'ın CRC32/MD5 veya kriptografik imza doğrulaması yapması durumunda imzalanmamış imajlar cihazı **brick** edebilir.

---

## 7. DTS, Ethernet, Wi-Fi, VLAN, GPIO ve LED Sürücüleri

*(HG1332'nin SoC'si henüz doğrulanmadığı için aşağıdaki bilgiler OpenWrt mimarisi referansıdır)*

* **DTS (Device Tree Source):** `target/linux/<arch>/dts/` altında yer alır; bellek, MTD/UBI flash bölümleri, Ethernet MAC/MDIO, GPIO ve LED tanımlarını çekirdeğe aktarır.
* **Ethernet ve VLAN (`DSA` vs `swconfig`):** Modern OpenWrt (21.02+) ana çekirdek **DSA (Distributed Switch Architecture)** alt sistemini kullanır; fiziksel portlar `lan1`, `lan2`, `wan` olarak ayrılır ve VLAN'lar VLAN-aware `br-lan` köprüsü üzerinden yönetilir. Eski hedeflerde `swconfig` (`switch0`) kullanılır.
* **Wi-Fi (`mac80211`):** SoC/radyo yongasına göre `mt76` (MediaTek), `ath9k`/`ath10k` (Qualcomm Atheros) veya `b43`/`brcmfmac` (Broadcom) sürücüleri kullanılır.
* **GPIO & LED:** Butonlar ve LED'ler DTS içinde `gpio-keys` ve `gpio-leds` düğümleriyle tanımlanır; donanım şeması yoksa çalışan sistemde `/sys/class/gpio` üzerinden pin taraması yapılabilir.

---

## 8. RAM Üzerinden Boot ve Brick Recovery Yöntemleri

* **RAM Üzerinden Boot (`initramfs` via TFTP):**
  * Flash belleğe hiçbir şey yazmadan `*-initramfs-kernel.bin` imajını TFTP ile RAM'e yükleyip çalıştırma yöntemidir. Yeni port geliştirirken güvenli test için standarttır.
  * U-Boot örneği: `tftpboot <RAM_ADDR> <image.bin>` ve `bootm <RAM_ADDR>` (adresler SoC'ye özgüdür).
  * CFE (Broadcom) örneği: Reset basılı tutularak kurtarma web arayüzü (`192.168.1.1`) veya TFTP PUT üzerinden yükleme.
* **Brick Recovery Katmanları:**
  1. **Failsafe Modu:** Sadece JFFS2 overlay/ayarlar bozulduysa.
  2. **UART + TFTP Kurtarma:** Bootloader sağlam, kernel/rootfs bozuksa.
  3. **Harici SPI/NAND Programlayıcı:** Bootloader silindi/bozulduysa SOIC8/WSON8 üzerinden doğrudan tam flash yedeğinin geri yazılması.

---

## Kaynak Bağlantıları

* Mert Sarıca – Tilgin HG1332 Türk Telekom Analizi ("Esaretten Kaçış"): https://www.mertsarica.com/esaretten-kacis/
* Tilgin HG1300/HG2300 Configuration Guide (Scribd): https://www.scribd.com/document/172686067/HG320-HG1110-HG1210-HG1300-HG1500-HG2300-Configuration-Guide
* Tilgin User Manuals (Manuals+): https://manuals.plus/tilgin/user-manuals
* Tilgin HG2381/HG2384 Deneysel OpenWrt Araştırması: https://github.com/systemcrash/openwrt-tilgin-2381
* Türk Telekom HGW Güvenlik ve TR-069 Analizi (HG2331 vb.): https://github.com/linuxgemini/hgw-sec-turk-telekom-style
* OpenWrt Serial Port Dokümantasyonu: https://openwrt.org/docs/techref/hardware/port.serial
* OpenWrt JTAG Port Dokümantasyonu: https://openwrt.org/docs/techref/hardware/port.jtag
* OpenWrt Bootloader & Generic Debrick Rehberleri:
  * https://openwrt.org/docs/techref/bootloader
  * https://openwrt.org/docs/guide-user/troubleshooting/generic.debrick
  * https://openwrt.org/docs/guide-user/troubleshooting/failsafe_and_factory_reset
  * https://openwrt.org/docs/guide-user/troubleshooting/openwrt_debricking
* Araçlar ve Depolar:
  * Binwalk v3 (ReFirmLabs): https://github.com/ReFirmLabs/binwalk
  * Sasquatch (ONEKEY Fork): https://github.com/onekey-sec/sasquatch
  * Jefferson (JFFS2): https://github.com/sviehb/jefferson
  * UBI Reader (ONEKEY Fork): https://github.com/onekey-sec/ubi_reader
  * Flashrom: https://www.flashrom.org/
  * Flashprog: https://flashprog.org/
  * SNANDer (SPI NAND): https://github.com/McMCCRU/SNANDer
  * Firmware Mod Kit (Legacy): https://github.com/rampageX/firmware-mod-kit

---

## 9. UART Bootlog Doğrulaması (HG1332) ve Lantiq Danube OpenWrt Araştırması

> **Kaynak:** Doğrudan cihaz üzerinden yakalanan UART açılış günlüğü ([uart_boot_20261203_023657.clean.txt](HG1332-CustomFirmware/dumps/uart_boot_20261203_023657.clean.txt)) ve OpenWrt/Lantiq araştırmaları.

### Cihazdan Doğrulanan Donanım Özellikleri
* **Platform / SoC:** Infineon (Lantiq) **Danube / Twinpass** (`MIPS 24KEc`, `00019641` @ **333 MHz**, `ifxdeu` donanım kripto, `dwc_otg` USB 2.0, `IFX TAPI/VMMC` VoIP).
* **RAM:** **64 MB DDR-DRAM** (`Hynix H5DU5162ETR-E3C, Etron EM6AB160TSC-5G`; 1 MB CP1 VoIP DSP için ayrılmış, 63 MB Linux kullanılabilir).
* **Flash:** **16 MB CFI Parallel NOR** (`Twinpass Bank 0`, `0xB0000000`, `128x128KB` sektör, 11 `mtdparts` bölümü: `U-Boot`, `U-Boot-cont`, `Environment`, `Environment2`, `Config-A/B/C`, `Misc-A`, `Log`, `rootfs` 6.5 MB, `appfs` 8 MB).
* **Ethernet Switch:** **Lantiq PSB6970 (TANTOS)** (`Tantos Switch detected`, `twinpass Switch`).
* **Wi-Fi:** **Atheros AR9287** (PCI `168c:002d` rev 01, `irq=22`).
* **Bootloader & Stok OS:** `Tilgin 128kb-uniform U-Boot 1.1.5-1.0.1`, `Linux 2.4.31_mvl31` (gcc 3.3.6), `Squashfs 2.2`, `HG132x_HG133x_CSx000-01_09_07_32`, `boardrev=2`, `UART: 115200 8N1` (`ttyS1`).

### OpenWrt `lantiq/xway` ve PSB6970 Bulguları
* **Hedef ve Çekirdek Durumu:** OpenWrt'de Lantiq Danube kartları `lantiq/xway` ve `lantiq/xway_legacy` (`small_flash`) alt hedefleri altında 19.07'den **24.10 (Linux 6.6)** sürümüne kadar aktif olarak sürdürülmektedir.
* **Benzer Referans Cihazlar:** **Arcadyan ARV7518PW** (Danube 333 MHz, 64 MB RAM, `ath9k`, 100M Ethernet, USB 2.0 — OpenWrt 24.10.8'de destekli), `EASY50712`, `ARV752DPW`.
* **PSB6970 TANTOS Switch:** OpenWrt'de `swconfig` tabanlı `psb6970.c` (`kmod-switch-psb6970`, `ltq_mii` MDIO) ile desteklenir; upstream Linux **DSA sürücüsü yoktur**.
* **64 MB RAM ve Flash Kısıtları:** `ath9k` ile 64 MB RAM'de OOM önlemek için `zram-swap` (`lz4`) ve yalın Image Builder imajları önerilir. Modern `lantiq/xway` imajları ~6.5–8.9 MB olduğundan stok 6.5 MB `rootfs` yerine `rootfs` + `appfs` (14.5 MB) birleşik alanı hedeflenmelidir.
* **Ek Kaynak Bağlantıları:**
  * OpenWrt `lantiq/xway` 24.10: https://downloads.openwrt.org/releases/24.10.x/targets/lantiq/xway/
  * OpenWrt Arcadyan ARV7518PW: https://openwrt.org/toh/astoria/arv7518pw
  * OpenWrt Firmware Selector (ARV7518PW 24.10.8): https://firmware-selector.openwrt.org/?version=24.10.8&target=lantiq%2Fxway&device=arcadyan_arv7518pw
