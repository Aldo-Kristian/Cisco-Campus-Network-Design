SOFFICE ?= flatpak run org.libreoffice.LibreOffice

.PHONY: docx pdf clean

docx:
	quarto render report.qmd --to docx
	uv run --with python-docx==1.2.0 python scripts/apply_table_text_size.py report.docx

pdf: docx
	$(SOFFICE) --headless --convert-to pdf report.docx

clean:
	rm -f report.docx report.pdf
	rm -rf .quarto
