# OpenWrt Target Template (Tilgin HG1332)

Bu dizin yalnızca **Faz 1 (Fiziksel PCB + UART)** ve **Faz 2 (Flash Dökümü + Binwalk)** tamamlandıktan sonra doldurulmalıdır.

## Doldurulması Gereken Doğrulanmış Bilgiler
- `target`: SoC mimarisi ve OpenWrt hedefi (`TBD` — ör. `lantiq/xrx200`, `ramips/mt7620`, `bcm63xx/generic` vb.)
- `compatible`: SoC & board compatible string
- `memory`: Doğrulanmış RAM boyutu
- `partitions`: `/proc/mtd` veya `binwalk` ile doğrulanmış flash bölüm haritası (bootloader, config, rootfs, kernel, art/factory)
- `gpio-leds` & `gpio-keys`: Çalışan sistemde `/sys/class/gpio` ile taranmış pin numaraları
- `ethernet` / `dsa` / `swconfig`: Doğrulanmış switch & PHY bağlantıları
