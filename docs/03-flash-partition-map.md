# Tilgin HG1332 — Doğrulanmış Flash Bölüm Haritası

Kaynak: [uart_boot_20261203_023657.clean.txt](../dumps/uart_boot_20261203_023657.clean.txt)
Flash Tipi: **16 MB CFI Parallel NOR** (`Twinpass Bank 0`, AMD/Fujitsu `cfi_cmdset_0002`), Fiziksel/Uncached `kseg1` adresi: **`0xB0000000`**, Sektör düzeni: **`128 x 128 KB`** (`0x20000` bayt).

| MTD | Bölüm Adı | Başlangıç (Offset) | Fiziksel Adres (`kseg1`) | Boyut (Hex) | Boyut (İnsan) | İçerik / Not |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `mtd0` | `U-Boot` | `0x00000000` | `0xB0000000` | `0x00020000` | 128 KB | Birinci aşama U-Boot (`HEAD`) |
| `mtd1` | `U-Boot-cont` | `0x00020000` | `0xB0020000` | `0x00020000` | 128 KB | İkinci aşama LZMA U-Boot (`1.1.5-1.0.1`) |
| `mtd2` | `Environment` | `0x00040000` | `0xB0040000` | `0x00020000` | 128 KB | Birincil U-Boot env |
| `mtd3` | `Environment2` | `0x00060000` | `0xB0060000` | `0x00020000` | 128 KB | Yedek U-Boot env |
| `mtd4` | `Config-A` | `0x00080000` | `0xB0080000` | `0x00020000` | 128 KB | `/var/etc` kalıcı ayarlar (SquashFS) |
| `mtd5` | `Config-B` | `0x000A0000` | `0xB00A0000` | `0x00020000` | 128 KB | Yedek ayar bloğu |
| `mtd6` | `Config-C` | `0x000C0000` | `0xB00C0000` | `0x00020000` | 128 KB | Yedek ayar bloğu |
| `mtd7` | `Misc-A` | `0x000E0000` | `0xB00E0000` | `0x00020000` | 128 KB | `/var/miscA` (MAC/kalibrasyon/özel veri olabilir) |
| `mtd8` | `Log` | `0x00100000` | `0xB0100000` | `0x00020000` | 128 KB | `/var/log` kalıcı günlük |
| *(Yok)* | *(Boşluk / Gap)* | `0x00120000` | `0xB0120000` | `0x00060000` | 384 KB | `mtdparts` içinde tanımlı değil — dump ile kontrol edilmeli |
| `mtd9` | `rootfs` | `0x00180000` | `0xB0180000` | `0x00680000` | 6.5 MB | SquashFS 2.2 kök dosya sistemi (içinde `/linux.kernel` `uImage` var) |
| `mtd10` | `appfs` | `0x00800000` | `0xB0800000` | `0x00800000` | 8.0 MB | SquashFS 2.2 Tilgin uygulama/arayüz katmanı |

## Kritik Uyarılar
1. **Tam 16 MB Yedek:** `mtd0`..`mtd8` ve `0x120000–0x180000` boşluğu MAC adresleri, U-Boot ortam değişkenleri ve olası Atheros AR9287 kalibrasyon (`ART`/`caldata`) verisini içerebilir. Yedek alınmadan hiçbir bölüm silinmemelidir.
2. **Watchdog Riski:** Seri port üzerinden `uboot_flash_dump.py` ile okuma yaparken `danube_wdt` donanımsal watchdog'u tetiklememek için küçük bloklar (`--chunk-bytes 4096`) kullanılır.
