#!/usr/bin/env bash

set -e  # Exit on error

echo "🔨 Building resume..."

# Generate PDF using Docker and LaTeX
echo "📄 Generating PDF..."
docker build -t sb2nov/latex .
# docker run --rm -i -v "$PWD":/data sb2nov/latex pdflatex mizanur_rahman_khan_resume.tex
docker run --rm -i -v "$PWD":/data sb2nov/latex pdflatex mizanur_gemini.tex

# Generate Markdown using transpiler
echo "📝 Generating Markdown..."
python3 tex_to_md.py mizanur_rahman_khan_resume.tex mizanur_rahman_khan_resume.md

echo "✅ Build complete!"
echo "   PDF: mizanur_rahman_khan_resume.pdf"
echo "   Markdown: mizanur_rahman_khan_resume.md"
