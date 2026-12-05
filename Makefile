# HG1332-CustomFirmware Modular Makefile
SHELL := /bin/zsh
COMPOSE := docker compose -f docker/docker-compose.yml

.PHONY: help docker-build docker-shell verify-backup analyze-dump unpack-dump uboot-info clean-extracted

help:
	@echo "HG1332-CustomFirmware Targets:"
	@echo "  make docker-build                                    - Build native ARM64 analysis/OpenWrt container"
	@echo "  make docker-shell                                    - Open interactive shell inside container"
	@echo "  make uboot-info                                      - Safely query U-Boot (bdinfo/flinfo/printenv/help)"
	@echo "  make verify-backup D1=... D2=... D3=...              - Verify 3 flash dumps match (SHA-256 + sanity)"
	@echo "  make analyze-dump FW=dumps/dump1.bin                 - Run binwalk v3 scan & extraction in Docker"
	@echo "  make unpack-dump FW=dumps/dump1.bin                  - Split 16MB NOR dump by verified MTD layout"
	@echo "  make clean-extracted                                 - Clean extracted/ directory"

uboot-info:
	python3 scripts/uboot_console.py --cmd version --cmd bdinfo --cmd flinfo --cmd printenv --cmd help

unpack-dump:
	@if [ -z "$(FW)" ]; then \
		echo "Usage: make unpack-dump FW=dumps/dump1.bin"; \
		exit 1; \
	fi
	$(COMPOSE) run --rm hg1332-dev python3 /workspace/scripts/firmware_unpacker.py "/workspace/$(FW)"

docker-build:
	$(COMPOSE) build

docker-shell:
	$(COMPOSE) run --rm hg1332-dev /bin/bash

verify-backup:
	@if [ -z "$(D1)" ] || [ -z "$(D2)" ] || [ -z "$(D3)" ]; then \
		echo "Usage: make verify-backup D1=dumps/d1.bin D2=dumps/d2.bin D3=dumps/d3.bin"; \
		exit 1; \
	fi
	./scripts/verify_backup.sh "$(D1)" "$(D2)" "$(D3)"

analyze-dump:
	@if [ -z "$(FW)" ]; then \
		echo "Usage: make analyze-dump FW=dumps/dump1.bin"; \
		exit 1; \
	fi
	$(COMPOSE) run --rm hg1332-dev /workspace/scripts/analyze_firmware.sh "/workspace/$(FW)"

clean-extracted:
	rm -rf extracted/*
	touch extracted/.gitkeep
