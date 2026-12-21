RMDIR /S /Q docfx-generated
RMDIR /S /Q docfx-documentation
dotnet tool restore
python -m pip install -r .github/scripts/requirements-docfx.txt
node .github/scripts/generate-docfx-regions.js
dotnet docfx metadata
dotnet docfx build
python .github/scripts/build_docfx_pdf.py