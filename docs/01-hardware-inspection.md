# Faz 1: Fiziksel Donanım ve UART İnceleme Kontrol Listesi

> **Kural:** Tilgin HG1332'nin SoC, RAM, Flash ve UART pinout bilgileri kamuya açık kaynaklarda doğrulanmamıştır. Hiçbir değeri varsaymayın; aşağıdaki adımları fiziksel kart üzerinde ölçerek doldurun.

## 1. PCB & Entegre (IC) Envanteri

Kasayı açın (kauçuk ayaklar veya etiket altındaki vidaları kontrol edin) ve soğutucu varsa dikkatlice kaldırıp aşağıdaki alanları doldurun:

| Bileşen | PCB İşareti (Silkscreen) | Üretici & Parça Numarası | Doğrulanan Özellik |
| :--- | :--- | :--- | :--- |
| **Ana PCB Revizyonu** | `HG1332_A1G` (`boardrev=2`) | Tilgin `HG1330` ailesi | `ID_ProductID=HG1332`, `RootFS: HG132x_HG133x_CSx000-01_09_07_32` |
| **Ana SoC / CPU** | `TBD` (Soğutucu altı) | **Infineon (Lantiq) Danube / Twinpass** | **MIPS 24KEc** (`00019641`) @ **333 MHz**, `ifxdeu`, `dwc_otg` USB |
| **RAM** | `TBD` | **Hynix H5DU5162ETR-E3C / Etron EM6AB160TSC-5G** | **64 MB DDR-DRAM** (`0x04000000`, 1 MB VoIP CP1 için ayrılmış) |
| **Flash Bellek** | `TBD` | **AMD 29GL128** (`Twinpass Bank 0`, CFI NOR) | **16 MB** (`0x01000000`, `128x128KB` sektör `SA0~SA127`, `0xB0000000`) |
| **Ethernet Switch / PHY** | `TBD` | **Tantos Switch** + Twinpass MAC | `eth0` / `eth1`, PPA firmware `2.2.1.4.0.55` |
| **Wi-Fi (2.4 GHz)** | `TBD` | **Atheros AR9287** (PCI `168c:002d` rev 01) | 802.11ng (`ath9k` ile uyumlu, IRQ 22) |
| **VoIP SLIC (FXS)** | `TBD` | **Infineon TAPI / VMMC** (`ifx_mps`) | TAPI `3.7.1.5`, VMMC `1.3.0.5` |

## 2. UART Seri Konsol Tespiti (Multimetre ile)

**UYARI:** Pin sırasını asla tahmin etmeyin. 5V veya RS-232 adaptör kullanmayın (yalnızca **3.3V TTL**).

1. **GND (Güç Kapalı):** Multimetre süreklilik modunda siyah probu Ethernet/USB metal kalkanına koyun, öten pini **GND** olarak işaretleyin.
2. **VCC (Güç Açık):** DC Voltaj modunda GND'ye göre sabit **3.3V** (veya 1.8V) okunan pini **VCC** olarak işaretleyin. **Adaptörün VCC pinini bağlamayın.**
3. **TX / RX:** Cihazı açarken GND'ye göre voltajı dalgalanan (~2.2V–2.7V) pin **Router TX**, sabit kalan pin **Router RX**'tir.
4. **Bağlantı:**
   - `Adaptör TX` $\leftrightarrow$ `Router RX`
   - `Adaptör RX` $\leftrightarrow$ `Router TX`
   - `Adaptör GND` $\leftrightarrow$ `Router GND`
5. **macOS Host Üzerinden Bağlantı:**
   ```bash
   ls /dev/tty.usb*
   picocom -b 115200 /dev/tty.usbserial-XXXX
   ```

## 3. UART Boot Logundan Toplanacak Veriler
- [ ] Bootloader türü ve sürümü (U-Boot / CFE / diğer)
- [ ] Bootloader kesme tuşu (`Ctrl+C`, `Enter`, `Space`, vb.) ve TFTP komut desteği
- [ ] `/proc/cpuinfo` çıktısı
- [ ] `cat /proc/mtd` veya kernel `mtdparts` çıktısı
- [ ] `dmesg` tam çıktısı
