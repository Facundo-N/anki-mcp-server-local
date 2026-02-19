# Script para instalar FFmpeg localmente
$ffmpegUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
$zipFile = "ffmpeg.zip"
$extractPath = "."

Write-Host "Descargando FFmpeg..."
Invoke-WebRequest -Uri $ffmpegUrl -OutFile $zipFile

Write-Host "Extrayendo..."
Expand-Archive -Path $zipFile -DestinationPath $extractPath -Force

# Mover binarios a la raíz o carpeta tools
$extractedFolder = Get-ChildItem -Path $extractPath -Filter "ffmpeg-*-essentials_build" | Select-Object -First 1
if ($extractedFolder) {
    Move-Item -Path "$($extractedFolder.FullName)\bin\ffmpeg.exe" -Destination . -Force
    Move-Item -Path "$($extractedFolder.FullName)\bin\ffprobe.exe" -Destination . -Force
    Remove-Item -Path $extractedFolder.FullName -Recurse -Force
}

Remove-Item -Path $zipFile -Force
Write-Host "¡FFmpeg instalado! Puedes borrar este script."
