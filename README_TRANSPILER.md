# Resume Build System

This repository contains a LaTeX resume with an automatic transpiler that generates both PDF and Markdown versions from a single source file.

## Quick Start

Build both PDF and Markdown versions:

```bash
./build.sh
```

This will generate:
- `mizanur_rahman_khan_resume.pdf` - Professional PDF version
- `mizanur_rahman_khan_resume.md` - Markdown version for GitHub/web

## Files

- **`mizanur_rahman_khan_resume.tex`** - Source LaTeX file (edit this)
- **`tex_to_md.py`** - LaTeX to Markdown transpiler
- **`build.sh`** - Build script that generates both formats
- **`Dockerfile`** - Docker container for LaTeX compilation

## How It Works

### Build Process

1. **PDF Generation**: Uses Docker with LaTeX (`pdflatex`) to compile the `.tex` file
2. **Markdown Generation**: Python transpiler parses the `.tex` file and converts it to Markdown

### Transpiler Features

The `tex_to_md.py` transpiler:
- Parses LaTeX resume structure
- Converts LaTeX commands to Markdown equivalents
- Extracts contact information, sections, and formatting
- Handles common LaTeX commands (`\textbf`, `\href`, `\section`, etc.)
- Preserves content structure and hierarchy

### Supported LaTeX Commands

The transpiler handles:
- **Formatting**: `\textbf{...}` → **bold**, `\textit{...}` → *italic*
- **Links**: `\href{url}{text}` → `[text](url)`
- **Sections**: `\section{Name}` → `## Name`
- **Custom commands**: `\resumeSubheading`, `\resumeItem`, `\resumeSubItem`
- **Special characters**: `\%`, `\&`, `\$`, etc.

## Usage

### Manual Build

Build only PDF:
```bash
docker build -t sb2nov/latex .
docker run --rm -i -v "$PWD":/data sb2nov/latex pdflatex mizanur_rahman_khan_resume.tex
```

Build only Markdown:
```bash
python3 tex_to_md.py mizanur_rahman_khan_resume.tex mizanur_rahman_khan_resume.md
```

### Editing the Resume

1. Edit `mizanur_rahman_khan_resume.tex`
2. Run `./build.sh`
3. Both PDF and Markdown will be automatically updated

## Transpiler Customization

To modify the transpiler for different LaTeX templates:

1. **Edit parsing methods** in `tex_to_md.py`:
   - `parse_heading()` - Contact information
   - `parse_summary()` - Summary/objective section
   - `parse_experience()` - Work experience
   - `parse_projects()` - Projects section
   - `parse_education()` - Education section

2. **Add new sections**: Create a new `parse_*()` method and call it in `transpile()`

3. **Handle custom commands**: Update `clean_latex_commands()` to handle your LaTeX macros

## Requirements

- **Docker**: For PDF compilation
- **Python 3**: For Markdown transpiler (no additional packages needed)

## Benefits

1. **Single Source of Truth**: Edit only the `.tex` file
2. **Multiple Formats**: Get PDF for applications and Markdown for web/GitHub
3. **Automated**: No manual conversion needed
4. **Consistent**: Both versions always match
5. **Version Control Friendly**: Markdown in git shows diffs clearly

## Example Output

**PDF**: Professional formatted document ready for job applications
**Markdown**: Clean text suitable for:
- GitHub profiles
- Personal websites
- Online job portals
- Copy-paste into web forms

## Troubleshooting

**PDF not generating**:
- Ensure Docker is installed and running
- Check Docker has permission to access the directory

**Markdown formatting issues**:
- Check that LaTeX commands are properly closed (`{...}`)
- Verify custom commands match the transpiler's expectations
- Run `python3 tex_to_md.py` with `-v` flag (if implemented) for debug output

## License

This build system is based on the open-source resume template by Sourabh Bajaj (MIT License).
