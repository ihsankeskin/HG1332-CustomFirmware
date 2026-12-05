# Tilgin HG1332 — Adım Adım Kurulum ve Kurtarma Rehberi

Bu rehber, Tilgin HG1332 cihazının mevcut yazılımını güvenli şekilde yedekleyip OpenWrt 24.10.0 derleme, RAM üzerinden test etme ve kalıcı olarak flash'a yazma adımlarını sırasıyla anlatır.

> **Önemli Uyarı:** Flash belleğe yazma işlemine geçmeden önce mutlaka cihazınızın kendi **16 MB tam NOR flash yedeğini** alın. Her cihazın `u-boot-env` ve fabrika ayar bölümlerinde kendine özgü MAC, seri numarası ve kalibrasyon bilgileri bulunur.

---

## 1. Gereksinimler

- **Donanım:**
  - Tilgin HG1332 modem
  - 3.3V USB-TTL UART adaptörü (`GND`, `TX`, `RX` — **VCC pinini bağlamayın**)
  - Bilgisayar ↔ modem LAN portu arasında Ethernet kablosu
- **Yazılım (Host):**
  - Docker / Docker Compose (derleme için)
  - Python 3 + `pyserial` (`pip install pyserial`)
  - TFTP sunucusu (macOS yerleşik `tftpd` veya `scripts/tftp_server.py`)

---

## 2. UART Bağlantısı ve 16 MB Tam Flash Yedeği Alma

1. Modem kapalıyken USB-TTL adaptörünü `115200 8N1` ayarında bağlayın (ör. `/dev/cu.usbserial-1430`).
2. Açılışta `Hit any key to stop autoboot: 1 0` mesajını görünce herhangi bir tuşa basarak **`TWINPASS #`** U-Boot istemine düşürün (otomatik için `scripts/uboot_console.py` kullanabilirsiniz).
3. Tam 16 MB NOR flash yedeğini (`0xb0000000`–`0xb1000000`) alın ve U-Boot `crc32` ile doğrulayın:
   ```bash
   python3 scripts/uboot_flash_dump.py --port /dev/cu.usbserial-1430 --part full --out dumps/hg1332_full_16mb_0xb0000000.bin
   ```
4. Yedeğinizi salt okunur yapın ve harici bir diske kopyalayın (`chmod 444 dumps/hg1332_full_16mb_0xb0000000.bin`).

---

## 3. Hazır İmajı Kullanma veya Sıfırdan Derleme

Doğrudan kurulum yapmak istiyorsanız derleme adımını atlayıp depodaki hazır imajı kullanabilirsiniz:
- `firmware/openwrt/openwrt-lantiq-xway-tilgin_hg1332-squashfs-sysupgrade.bin` (`8,913,702` bayt, CRC32 `b1ab3a90`)

Kendiniz sıfırdan derlemek isterseniz aşağıdaki adımları izleyin:

> **Not:** `tilgin_hg1332` profili U-Boot 1.1.5'in eski LZMA ve I-cache sınırlamaları nedeniyle `lzma-loader` (`0x82000000`) kullanacak şekilde yapılandırılmıştır (`openwrt/target/linux/lantiq/image/danube.mk`).

1. Büyük/küçük harf duyarlı (Case-Sensitive) bir dosya sisteminde OpenWrt `v24.10.0` kaynağını klonlayın ve feed'leri güncelleyin:
   ```bash
   git clone --branch v24.10.0 --depth 1 https://github.com/openwrt/openwrt.git src
   cd src
   ./scripts/feeds update -a
   ./scripts/feeds install -a
   ```
2. İsteğe bağlı olarak modern Argon temasını `package/luci-theme-argon` altına ekleyin:
   ```bash
   git clone --depth 1 https://github.com/jerrykuku/luci-theme-argon.git package/luci-theme-argon
   ```
3. Bu depodaki `openwrt/` dosyalarını OpenWrt kaynak ağacına kopyalayın:
   ```bash
   cp -r ../openwrt/target/* target/
   cp -r ../openwrt/files/* files/
   cp ../openwrt/config.seed .config
   make defconfig
   ```
4. Derlemeyi başlatın:
   ```bash
   make -j$(nproc)
   ```
   Derleme tamamlandığında çıktılar `bin/targets/lantiq/xway/` altında oluşur:
   - `openwrt-lantiq-xway-tilgin_hg1332-initramfs-kernel.bin` (RAM-only test için)
   - `openwrt-lantiq-xway-tilgin_hg1332-squashfs-sysupgrade.bin` (Kalıcı flash kurulumu için)

---

## 4. Kalıcı Flash Kurulumu (`squashfs-sysupgrade.bin`)

> **Neden `squashfs-sysupgrade`?** Cihazda 64 MB RAM bulunduğu için LuCI + Argon + Adblock + DoH + WireGuard + SQM içeren tam imaj `initramfs` (RAM disk) olarak açıldığında 54.4 MB kullanılabilir RAM sınırını aşar. Flash'a `squashfs` olarak yazıldığında rootfs RAM'e kopyalanmaz ve cihazda ~20 MB boş RAM + 26 MB ZRAM kalır.

1. Bilgisayarınızın Ethernet arayüzüne `10.10.10.3/24` IP'sini atayın ve `openwrt-lantiq-xway-tilgin_hg1332-squashfs-sysupgrade.bin` dosyasını TFTP kök dizinine (`/private/tftpboot/` vb.) koyun.
2. Modemi **güçten çekip takarak (soğuk açılış)** `TWINPASS #` U-Boot istemine girin. *(Yazılımsal `reset` sonrası Tantos switch TFTP aktarımını ~512 KB'da kesebilir; her zaman soğuk açılış önerilir.)*
3. İmajı RAM'e indirin ve **CRC32** değerini bilgisayarınızdaki dosyanın CRC32 değeriyle karşılaştırın:
   ```text
   TWINPASS # setenv ipaddr 10.10.10.1
   TWINPASS # setenv serverip 10.10.10.3
   TWINPASS # tftpboot 0x81000000 openwrt-lantiq-xway-tilgin_hg1332-squashfs-sysupgrade.bin
   TWINPASS # crc32 0x81000000 ${filesize}
   ```
4. CRC32 eşleştikten sonra `firmware` (`0xb0180000`–`0xb0ffffff`, 116 sektör) alanını silip yazın ve **flash CRC32** kontrolü yapın:
   ```text
   TWINPASS # protect off 0xb0180000 0xb0ffffff
   TWINPASS # erase 0xb0180000 0xb0ffffff
   TWINPASS # cp.b 0x81000000 0xb0180000 ${filesize}
   TWINPASS # crc32 0xb0180000 ${filesize}
   ```
5. Flash CRC32 değeri birebir aynıysa U-Boot açılış komutunu ayarlayıp kaydedin ve başlatın *(eski `flash_flash` değişkeni korunur)*:
   ```text
   TWINPASS # setenv bootcmd 'bootm 0xb0180000'
   TWINPASS # saveenv
   TWINPASS # bootm 0xb0180000
   ```

---

## 5. İlk Açılış ve Web Arayüzü Erişimi

1. İlk açılışta arka planda JFFS2 `rootfs_data` (~6.5 MB kalıcı ayar alanı) formatlanır. Yaklaşık 60–90 saniye içinde servisler açılır; ardından kalıcı overlay bölümünün bağlanması için bir kez `reboot` atın.
2. **Kablolu Erişim:** Bilgisayarınızın Ethernet arayüzünü DHCP'ye alın (veya `192.168.1.3/24` verin) ve tarayıcıdan **`http://192.168.1.1`** (veya `https://192.168.1.1`) adresini açın.
3. **Kablosuz Erişim:** `HG1332-OpenWrt` ağına bağlanın (ilk kurulumdan sonra *Ağ → Kablosuz* ve *Sistem → Yönetim* altından Wi-Fi ve `root` şifrelerini mutlaka değiştirin).
4. **Önerilen İlk Ayarlar:**
   - **AdGuard DoH:** *Servisler → HTTPS DNS Proxy* altında `https://dns.adguard-dns.com/dns-query` seçili gelir.
   - **Reklam Engelleme:** *Servisler → Adblock Fast* altından engelleme listelerini etkinleştirin.
   - **VPN:** *Ağ → Arayüzler → Yeni arayüz ekle → WireGuard VPN*.

---

## 6. Orijinal (Stok) Yazılıma Geri Dönüş

U-Boot (`0xb0000000`–`0xb0080000`) hiç değiştirilmediği için istediğiniz zaman `TWINPASS #` isteminden yedeğinizdeki `rootfs` (`0x180000`, 6.5 MB) ve `appfs` (`0x800000`, 8 MB) bölümlerini geri yükleyip `setenv bootcmd 'run flash_flash'; saveenv` komutuyla stok yazılıma dönebilirsiniz.
