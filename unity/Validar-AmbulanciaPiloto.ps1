param(
    [Parameter(Mandatory=$true)][string]$Preview,
    [Parameter(Mandatory=$true)][string]$Evidence,
    [ValidateSet('URP','HDRP')][string[]]$Pipelines = @('URP','HDRP'),
    [string]$Editor = 'C:/Program Files/Unity/Hub/Editor/6000.6.9f1/Editor/Unity.exe'
)

$ErrorActionPreference = 'Stop'
$repository = Split-Path $PSScriptRoot
$previewPath = (Resolve-Path -LiteralPath $Preview).Path
$evidencePath = Join-Path $repository "Catalogo/registro/evidencias/$Evidence"
$expected = (Get-FileHash -LiteralPath (Join-Path $previewPath 'city-280/model.fbx')).Hash
$old = @{}
foreach ($key in 'CITY_VEHICLE_PREVIEW','CITY_ASSET_IDS','CITY_EVIDENCIA','CITY_LOD_ASSET_IDS') {
    $old[$key] = [Environment]::GetEnvironmentVariable($key, 'Process')
}

try {
    $env:CITY_VEHICLE_PREVIEW = $previewPath
    $env:CITY_ASSET_IDS = 'city-280'
    $env:CITY_EVIDENCIA = $Evidence
    $env:CITY_LOD_ASSET_IDS = 'city-280'
    New-Item -ItemType Directory -Force -Path $evidencePath | Out-Null
    foreach ($pipeline in $Pipelines) {
        $project = Join-Path $PSScriptRoot $pipeline
        $generated = Join-Path $project 'Assets/City/Generated/ReferenceVehiclePilot'
        $importedFbx = Join-Path $generated 'Models/city-280.fbx'
        if (!(Test-Path -LiteralPath (Join-Path $generated 'Prefabs/city-226.prefab'))) {
            throw "Importá el compacto del piloto en $pipeline antes de verificar el recorrido."
        }
        $log = Join-Path $evidencePath "importar-$pipeline.log"
        $report = Join-Path $evidencePath "validacion-$pipeline.json"
        $since = [DateTime]::UtcNow
        unity run $project --timeout 200 --log-file $log --no-tail -- -nographics `
            -executeMethod CityCatalog.Editor.CityCatalogTools.ImportReferenceVehiclePilot
        if ($LASTEXITCODE -ne 0) { throw "Falló la importación en $pipeline. Ver $log" }
        $actual = (Get-FileHash -LiteralPath $importedFbx).Hash
        if ($actual -ne $expected) { throw "Unity importó otro FBX en $pipeline" }
        if ((Get-Item -LiteralPath $report).LastWriteTimeUtc -lt $since) { throw "Informe U1 anterior a esta corrida en $pipeline" }
        $u1 = Get-Content -LiteralPath $report -Raw | ConvertFrom-Json
        if ($u1.conProblemas -ne 0 -or $u1.prefabs.Count -ne 1 -or $u1.prefabs[0].prefab -ne 'city-280') {
            throw "El prefab no pasó U1 en $pipeline. Ver $report"
        }
        "$pipeline  city-280  SHA256 $actual" | Set-Content -Encoding utf8 (Join-Path $evidencePath "fbx-$pipeline.txt")
        Write-Host "$pipeline U1: 1 prefab, 0 problemas, FBX $actual"

        $log = Join-Path $evidencePath "juego-$pipeline.log"
        $process = Start-Process -PassThru -FilePath $Editor -ArgumentList @(
            '-batchmode','-nographics','-projectPath',"`"$project`"",'-executeMethod',
            'CityCatalog.Editor.CityVehiclePilotVerification.Run','-logFile',"`"$log`""
        )
        if (!$process.WaitForExit(150000)) {
            Stop-Process -Id $process.Id
            throw "Play Mode agotó el plazo en $pipeline. Ver $log"
        }
        if ($process.ExitCode -ne 0) { throw "Falló la prueba jugable en $pipeline. Ver $log" }
        Get-Content -LiteralPath (Join-Path $evidencePath "recorrido-humo-$pipeline.txt")

        $log = Join-Path $evidencePath "lod-$pipeline.log"
        unity run $project --timeout 150 --log-file $log --no-tail -- -force-d3d11 `
            -executeMethod CityCatalog.Editor.CityVehiclePilotVerification.VerifyAutomaticLods
        if ($LASTEXITCODE -ne 0) { throw "Falló el LOD automático en $pipeline. Ver $log" }
        $lods = Import-Csv -Delimiter ';' -LiteralPath (Join-Path $evidencePath "lod-auto-$pipeline.csv")
        if ($lods.Count -ne 6 -or ($lods | Where-Object { $_.id -ne 'city-280' -or $_.esperado -ne $_.detectado })) {
            throw "El informe de LOD automático no coincide con la ambulancia en $pipeline"
        }
        Write-Host "$pipeline LOD automático: $($lods.Count)/6 muestras correctas."
    }
}
finally {
    foreach ($key in $old.Keys) { [Environment]::SetEnvironmentVariable($key, $old[$key], 'Process') }
}
