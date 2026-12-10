# Build the portable CityEvents executable in dist/ with a Windows x64 Python.
param(
    [string]$Python = "$PSScriptRoot/.venv/Scripts/python.exe"
)

$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    & $Python -m PyInstaller --noconfirm --clean --onefile --windowed --noupx `
        --name CityEvents-Windows-x64 `
        --specpath build `
        --collect-data flet_desktop `
        --recursive-copy-metadata fastapi `
        --recursive-copy-metadata flet `
        --recursive-copy-metadata flet-desktop `
        --recursive-copy-metadata httpx `
        --recursive-copy-metadata uvicorn `
        --add-data "$PSScriptRoot/cityevents_backend/app/data:cityevents_backend/app/data" `
        --add-data "$PSScriptRoot/cityevents_backend/app/assets:cityevents_backend/app/assets" `
        --add-data "${PSScriptRoot}/PHOTO_CREDITS.md:." `
        cityevents.py
    if ($LASTEXITCODE -ne 0) {
        throw 'CityEvents build failed.'
    }
} finally {
    Pop-Location
}
