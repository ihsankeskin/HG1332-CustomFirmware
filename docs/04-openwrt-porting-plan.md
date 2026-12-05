# Tilgin HG1332 — OpenWrt Portlama Planı (`lantiq/xway`)

## 1. OpenWrt Hedefi ve Referans Cihazlar
- **OpenWrt Target / Subtarget:** `lantiq/xway` (veya düşük bellek/flash optimizasyonu için `lantiq/xway_legacy`).
- **Destek Durumu:** `lantiq/xway` ve `lantiq/xway_legacy` OpenWrt 19.07, 21.02, 22.03, 23.05 ve **24.10 (Linux 6.6)** sürümlerinde aktif olarak sürdürülmektedir.
- **Referans Cihaz:** **Arcadyan / Astoria ARV7518PW** (Lantiq XWAY Danube 333 MHz, 64 MB RAM, Atheros `ath9k`, 100M Ethernet, USB 2.0 — OpenWrt 24.10.8'de destekli) ve `EASY50712` (`danube.dtsi`).

## 2. Sürücü Eşleştirmesi
- **CPU / SoC:** Lantiq XWAY Danube / Twinpass (`MIPS 24KEc` @ 333 MHz).
- **Ethernet MAC:** `lantiq,etop-xway` (`ltq_etop`) + `ltq_mii` MDIO.
- **Ethernet Switch:** **Lantiq PSB6970 (TANTOS)** — OpenWrt'te `swconfig` tabanlı `psb6970.c` (`kmod-switch-psb6970`) sürücüsü ile desteklenir. *Not: PSB6970 için upstream Linux DSA sürücüsü yoktur.*
- **Wi-Fi:** **Atheros AR9287** (`168c:002d`) — `ath9k` sürücüsü ile doğrudan desteklenir. Kalibrasyon verisi (EEPROM) PCI kartta değil flash içinde (`Misc-A` veya `gap`) saklanıyorsa DTS'de `qca,no-eeprom` + `owl-loader` gerekir (flash dökümü sonrası kesinleşecek).
- **Kripto & USB:** `ltq-deu` (Infineon DEU), `dwc2` (`dwc_otg`).
- **VoIP (FXS):** `IFX TAPI/VMMC` kapalı kaynak olduğu için OpenWrt'de desteklenmez.

## 3. 64 MB RAM ve 16 MB Flash Bütçesi
- **RAM (64 MB):** Modern OpenWrt'de (23.05/24.10) `ath9k` + LuCI ile 64 MB RAM sınırdadır ("8/64 uyarısı"). Kararlılık için `zram-swap` (`lz4`) etkinleştirilmeli ve gereksiz servisler Image Builder ile çıkarılmalıdır.
- **Flash (16 MB):** Orijinal `rootfs` (6.5 MB) tek başına modern `lantiq/xway` imajları (~6.5–8.9 MB) için dardır. Kalıcı port aşamasında U-Boot'un izin verdiği sınırlar içinde `rootfs` + `appfs` (`0x180000–0x1000000`, toplam **14.5 MB**) tek bir `firmware` bölümü olarak birleştirilebilir (ancak bu adım yalnızca tam flash yedeği alındıktan ve U-Boot `bootcmd` doğrulandıktan sonra planlanır).
