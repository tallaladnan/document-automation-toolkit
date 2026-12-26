for f in ./*.pdf; do
    ocrmypdf --force-ocr "$f" "${f%.pdf}_ocr.pdf"
done
