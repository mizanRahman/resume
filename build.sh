#!/usr/bin/env bash

docker build -t sb2nov/latex .
# docker run --rm -i -v "$PWD":/data sb2nov/latex pdflatex sourabh_bajaj_resume.tex
# docker run --rm -i -v "$PWD":/data sb2nov/latex pdflatex mizanur_gemini.tex
docker run --rm -i -v "$PWD":/data sb2nov/latex pdflatex mizanur_rahman_khan_resume.tex
