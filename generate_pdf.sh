#!/usr/bin/env bash
#
# PTEAC Paper PDF Generation Script (Linux/macOS)
# 
# Usage: ./generate_pdf.sh [--install] [--html-only]
#

set -e

# Configuration
PAPER_SOURCE="pteac_paper_draft.md"
PAPER_TITLE="PTEAC: Bio-Evo-Cognitive AGI System with Phase Transition-Enabled Adaptive Cognition"
OUTPUT_PDF="pteac_paper.pdf"
OUTPUT_LATEX="pteac_paper.tex"

echo "========================================="
echo "PTEAC Paper PDF Generator"
echo "========================================="

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check dependencies
check_dependencies() {
    local missing=()
    
    if ! command_exists pandoc; then
        missing+=("pandoc")
    fi
    
    if ! command_exists pdflatex; then
        missing+=("texlive-latex-base")
    fi
    
    if [ ${#missing[@]} -gt 0 ]; then
        echo "Missing dependencies: ${missing[*]}"
        echo "Please install them first."
        return 1
    fi
    
    return 0
}

# Install dependencies (Ubuntu/Debian)
install_dependencies() {
    echo "Installing dependencies..."
    sudo apt-get update
    sudo apt-get install -y pandoc texlive-latex-base texlive-fonts-recommended \
        texlive-latex-extra latexmk
    echo "Dependencies installed successfully."
}

# Generate PDF
generate_pdf() {
    echo "Generating PDF..."
    
    pandoc "$PAPER_SOURCE" \
        -o "$OUTPUT_PDF" \
        --from=markdown \
        --to=pdf \
        --standalone \
        --metadata=title="$PAPER_TITLE" \
        --pdf-engine=pdflatex \
        -V geometry:"left=0.625in,right=0.625in,top=0.75in,bottom=0.75in" \
        -V classoption=twocolumn \
        -V fontsize=10pt
    
    if [ $? -eq 0 ]; then
        echo "✓ PDF generated: $OUTPUT_PDF"
        ls -lh "$OUTPUT_PDF"
    else
        echo "✗ PDF generation failed"
        exit 1
    fi
}

# Generate LaTeX only
generate_latex() {
    echo "Generating LaTeX..."
    
    pandoc "$PAPER_SOURCE" \
        -o "$OUTPUT_LATEX" \
        --from=markdown \
        --to=latex \
        --standalone \
        --metadata=title="$PAPER_TITLE"
    
    if [ $? -eq 0 ]; then
        echo "✓ LaTeX generated: $OUTPUT_LATEX"
    else
        echo "✗ LaTeX generation failed"
        exit 1
    fi
}

# Main
main() {
    case "${1:-}" in
        --install)
            install_dependencies
            ;;
        --latex)
            check_dependencies && generate_latex
            ;;
        --html)
            echo "Generating HTML..."
            pandoc "$PAPER_SOURCE" \
                -o "${OUTPUT_PDF%.pdf}.html" \
                --from=markdown \
                --to=html \
                --standalone \
                --metadata=title="$PAPER_TITLE"
            echo "✓ HTML generated"
            ;;
        *)
            if check_dependencies; then
                generate_pdf
            else
                echo ""
                echo "To generate PDF, install dependencies:"
                echo "  Ubuntu/Debian: sudo apt install pandoc texlive-latex-base"
                echo "  macOS: brew install pandoc mactex"
                echo "  Windows: https://pandoc.org/ + https://miktex.org/"
                echo ""
                echo "Or run: $0 --install"
                exit 1
            fi
            ;;
    esac
}

main "$@"
