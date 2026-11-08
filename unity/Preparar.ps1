$ErrorActionPreference = 'Stop'
$base = $PSScriptRoot
foreach ($project in @('URP', 'HDRP')) {
    $destination = Join-Path $base "$project/Assets/City"
    New-Item -ItemType Directory -Force -Path $destination | Out-Null
    Copy-Item -Recurse -Force -Path (Join-Path $base 'Shared/Assets/City/*') -Destination $destination
}
Write-Host 'Código compartido copiado a los proyectos URP y HDRP.'
