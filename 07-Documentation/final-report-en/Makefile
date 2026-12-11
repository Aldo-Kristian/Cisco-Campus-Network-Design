.PHONY: pdf clean

pdf:
	TEXINPUTS=".:../../02-Architecture:" latexmk -lualatex -interaction=nonstopmode -halt-on-error final-report.tex

clean:
	latexmk -c final-report.tex
