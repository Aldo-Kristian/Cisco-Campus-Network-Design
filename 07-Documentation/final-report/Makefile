SOFFICE ?= flatpak run org.libreoffice.LibreOffice

.PHONY: docx pdf clean

docx:
	quarto render report.qmd --to docx

pdf: docx
	$(SOFFICE) --headless --convert-to pdf report.docx

clean:
	rm -f report.docx report.pdf
	rm -rf .quarto
