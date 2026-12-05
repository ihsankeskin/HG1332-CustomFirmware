# Tilgin HG1332 OpenWrt 24.10.0 Özel Firmware Projesi

**Tilgin HG1332** (Türk Telekom) router cihazı için geliştirilmiş açık kaynaklı **OpenWrt 24.10.0 (Linux 6.6.73)** portu, donanım araştırması, flash yedekleme/kurtarma araçları ve canlı sahne/ağ optimizasyonlarını içeren kapsamlı proje deposudur.

> **Güvenlik İlkesi:** Bu depo yalnızca kaynak kodları, cihaz ağacı (DTS) tanımlarını, yapılandırma betiklerini, Docker derleme ortamını ve yedekleme/yükleme araçlarını içerir. Cihaza özel kalibrasyon, MAC/seri numarası, şifre veya tam flash dökümleri (`.gitignore` ile hariç tutulmuştur) **kesinlikle** paylaşılmaz.

---

## Donanım Özellikleri (UART & U-Boot ile Doğrulandı)

| Bileşen | Donanım / Değer |
| :--- | :--- |
| **SoC / Platform** | Lantiq Twinpass/Danube (`SoC: Twinpass rev 1.5`, `lantiq/xway`) |
| **CPU** | MIPS 24KEc (`00019641`) @ 333 MHz |
| **RAM** | 64 MB DDR-DRAM (`0x80000000` – `0x84000000`) |
| **Flash** | 16 MB CFI Parallel NOR (`AMD 29GL128`, `0xB0000000`, `128 × 128 KB` sektör) |
| **Ethernet Switch** | Lantiq PSB6970 TANTOS (`port 0..3` LAN, `port 4` WAN, `port 6` CPU `eth0`) |
| **Wi-Fi** | Atheros AR9287 (`PCI 168c:002d`, `ath9k`, 2.4 GHz 802.11n 2x2) |
| **Donanım Kripto** | Infineon DEU (`ifxdeu`: AES, DES, SHA1, MD5 donanım hızlandırma) |
| **USB** | USB 2.0 Host (`dwc2`, `1e101000.usb`) |
| **Bootloader** | Tilgin 128kb-uniform U-Boot `1.1.5-1.0.1` (`TWINPASS #` istemi) |
| **UART Konsol** | `115200 8N1` (`ASC1` / `ttyLTQ0`, `0x1e100c00`) |

---

## Flash Bölümleme Haritası (16 MB NOR)

| Bölüm | Adres Aralığı | Boyut | Açıklama |
| :--- | :--- | :--- | :--- |
| `u-boot` / `u-boot-cont` | `0x000000` – `0x040000` | 256 KB | **Dokunulmaz** bootloader |
| `u-boot-env` / `env2` | `0x040000` – `0x080000` | 256 KB | U-Boot ortam değişkenleri ve fabrika MAC (`ID_MAC_0`) |
| `config-a/b/c`, `misc-a`, `log` | `0x080000` – `0x120000` | 640 KB | Stok ayar ve fabrika bölümleri |
| `firmware` (OpenWrt) | `0x180000` – `0x1000000` | 14.5 MB | OpenWrt `kernel` + `squashfs` + kalıcı JFFS2 `rootfs_data` |

---

## Öne Çıkan Yazılım ve Sahne Özellikleri

- **OpenWrt 24.10.0 (`Linux 6.6.73`):** Güncel çekirdek, `fw4` (nftables) ve `zram-swap` (26 MB sıkıştırılmış takas alanı) desteği.
- **Yeni Nesil Türkçe Web Arayüzü:**
  - `luci` + `luci-ssl` (HTTP/HTTPS erişim, yerel ağda düşük gecikme için `uhttpd` `max_requests=16` ve `redirect_https=0`).
  - **`luci-theme-argon`** (açık/koyu mod destekli modern tema) ve **`luci-theme-material`** seçenekleri.
  - **`luci-mod-dashboard`** (canlı sistem, ağ ve istemci özet kartları) ve **`luci-app-nlbwmon`** (istemci bazlı trafik takibi).
  - **`luci-app-commands`** ile web arayüzünden tek tıkla Switch VLAN, Wi-Fi istemci, bellek ve donanım kripto kontrolü.
- **Donanım & Ağ Optimizasyonu:**
  - **Infineon DEU (`kmod-ltq-deu-danube`)** donanım kripto hızlandırıcısı aktif (`ifxdeu-gcm(aes)`, `ifxdeu-ctr(aes)`, `ifxdeu-sha1`, `ifxdeu-md5`).
  - `u-boot-env` (`mtd2`) içindeki `ID_MAC_0` adresinden LAN/WAN MAC adreslerinin otomatik okunması.
  - **CAKE / SQM (`luci-app-sqm` + `kmod-sched-cake`):** Canlı sahne ve yoğun ağlarda gecikme/bufferbloat kontrolü.
  - **Sahne & Teşhis Araçları:** `iperf3`, `ethtool`, `tcpdump-mini`, `igmpproxy` (multicast / sACN / Art-Net uyumu), hafif `avahi-nodbus-daemon` (mDNS/Bonjour cihaz keşfi).
- **Gizlilik, DNS ve VPN:**
  - **AdGuard Benzeri DNS Engelleme:** `adblock-fast` + `luci-app-adblock-fast` (`dnsmasq` tabanlı, düşük RAM kullanımı).
  - **DNS-over-HTTPS (DoH):** `https-dns-proxy` + `luci-app-https-dns-proxy` (varsayılan **AdGuard DNS DoH** `https://dns.adguard-dns.com/dns-query`).
  - **VPN:** **WireGuard 1.0.0** (`kmod-wireguard`, `wireguard-tools`, `luci-proto-wireguard`).

---

## Depo Yapısı

```text
HG1332-CustomFirmware/
├── Makefile                    # Yardımcı derleme ve yedekleme hedefleri
├── README.md                   # Proje ve donanım genel bakışı
├── KURULUM.md                  # Adım adım yedekleme, derleme ve kurulum rehberi
├── docker/                     # ARM64/Linux OpenWrt derleme Docker ortamı
├── docs/                       # RESEARCH.md, donanım inceleme ve flash haritası
├── firmware/
│   ├── openwrt/                # Doğrudan yüklenebilir OpenWrt 24.10.0 sysupgrade imajı
│   └── stock/                  # Kişisel veri içermeyen orijinal stok rootfs + appfs imajları
├── openwrt/
│   ├── config.seed             # OpenWrt paket ve hedef seçim listesi
│   ├── files/etc/uci-defaults/ # İlk açılış (tema, Türkçe, DoH, sysctl, Wi-Fi) betiği
│   └── target/linux/lantiq/    # Tilgin HG1332 DTS, danube.mk ve 02_network yamaları
└── scripts/                    # UART logger, U-Boot konsol, TFTP ve flash yedekleme araçları
```

---

## Hazır Firmware Dosyaları

- **OpenWrt 24.10.0 (Doğrudan Yüklenebilir):** [`firmware/openwrt/openwrt-lantiq-xway-tilgin_hg1332-squashfs-sysupgrade.bin`](firmware/openwrt/openwrt-lantiq-xway-tilgin_hg1332-squashfs-sysupgrade.bin) (`8,913,702` bayt, CRC32 `b1ab3a90`) — `SHA256SUMS` ve paket manifesti aynı klasörde yer alır.
- **Orijinal Stok Bölümler (Kişisel Veri İçermez):** [`firmware/stock/hg1332_stock_rootfs.bin`](firmware/stock/hg1332_stock_rootfs.bin) (`6,815,744` bayt) ve [`firmware/stock/hg1332_stock_appfs.bin`](firmware/stock/hg1332_stock_appfs.bin) (`8,388,608` bayt). *(Not: `u-boot-env`, `Config-A/B/C` ve `Log` bölümleri cihaza özel gizli veriler içerdiği için paylaşılmaz.)*

---

## Adım Adım Kurulum

Tüm yedekleme, derleme ve flash kurulumu adımları için **[KURULUM.md](KURULUM.md)** dosyasına, ayrıntılı donanım analizi için **[docs/RESEARCH.md](docs/RESEARCH.md)** dosyasına bakın.
