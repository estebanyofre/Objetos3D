param(
    [ValidateSet('Build','Prepare','Review','URP','HDRP','All')][string]$Stage = 'All',
    [string]$Blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe',
    [string]$Unity = 'C:/Program Files/Unity/Hub/Editor/6000.6.9f1/Editor/Unity.exe'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
Set-Location $root
$evidence = Join-Path $root 'Catalogo/registro/evidencias/nautica-655-670'
New-Item -ItemType Directory -Force $evidence | Out-Null
$selection = foreach ($number in 655..670) { '--id'; "$number" }
$ids = 655..670 | ForEach-Object { "city-$_" }

function Invoke-BlenderStep($script, $arguments, $log) {
    & $Blender -b --factory-startup --python-exit-code 1 --python "tools/$script" -- @arguments *> (Join-Path $evidence $log)
    if ($LASTEXITCODE -ne 0) { throw "Falló $script, revisar $log" }
    Write-Host "OK $script"
}

if ($Stage -in @('Build','All')) {
    Invoke-BlenderStep 'catalog.py' ($selection + '--force') 'construccion-final.log'
}
if ($Stage -in @('Prepare','All')) {
    Invoke-BlenderStep 'profile_materials.py' $selection 'perfiles.log'
    Invoke-BlenderStep 'verify_fbx.py' ($selection + @('--output', "$evidence/validacion-blender.json")) 'validar-blender.log'
    Invoke-BlenderStep 'measure_texel_density.py' (@("$evidence/texel-1024.json") + $ids) 'densidad-texel.log'
    Invoke-BlenderStep 'export_web.py' $selection 'exportar-web.log'
    if (Select-String -LiteralPath "$evidence/exportar-web.log" -Pattern 'ERROR WEB' -Quiet) {
        throw 'Falló una exportación web'
    }
}
if ($Stage -in @('Review','All')) {
    Invoke-BlenderStep 'render_review.py' (@("$evidence/revision") + $ids) 'revision.log'
}
if ($Stage -in @('URP','HDRP','All')) {
    & "$root/unity/Preparar.ps1"
    $previousEvidence = $env:CITY_EVIDENCIA
    $env:CITY_EVIDENCIA = 'nautica-655-670'
    try {
        $pipelines = if ($Stage -eq 'All') { @('URP','HDRP') } else { @($Stage) }
        foreach ($pipeline in $pipelines) {
            $arguments = @('-batchmode', '-force-d3d11', '-profiler-enable', '-projectPath', "`"$root/unity/$pipeline`"",
                '-executeMethod', 'CityCatalog.Editor.CityMarinaVerification.Run', '-logFile', "`"$evidence/unity-$pipeline.log`"")
            $start = Get-Date
            $process = Start-Process -FilePath $Unity -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait
            $result = Get-Item -LiteralPath "$evidence/recorrido-$pipeline/recorrido.txt" -ErrorAction SilentlyContinue
            if ($process.ExitCode -ne 0 -or !$result -or $result.LastWriteTime -lt $start) {
                throw "Falló la verificación de $pipeline ($($process.ExitCode)). Revisar unity-$pipeline.log"
            }
            Write-Host "OK $pipeline"
        }
    } finally {
        $env:CITY_EVIDENCIA = $previousEvidence
    }
}
