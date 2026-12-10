SOFFICE ?= flatpak run org.libreoffice.LibreOffice

.PHONY: docx pdf final clean

docx:
	quarto render report.qmd --to docx
	uv run --with python-docx==1.2.0 python scripts/apply_table_text_size.py report.docx

pdf: docx
	$(SOFFICE) --headless --convert-to pdf report.docx

final: pdf
	SOFFICE="$(SOFFICE)" uv run --with python-docx==1.2.0 python scripts/build_front_matter.py --out front-matter.docx
	uv run --with python-docx==1.2.0 --with docxcompose==2.2.0 python scripts/build_docx.py
	$(SOFFICE) --headless --convert-to pdf final-report.docx

clean:
	rm -f report.docx report.pdf
	rm -rf .quarto
