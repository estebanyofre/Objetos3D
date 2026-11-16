param(
    [ValidateSet('Build','Prepare','Review','URP','HDRP','All')][string]$Stage='All',
    [int[]]$ChangedIds=@()
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
Set-Location $root
$blender='C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
$unity='C:/Program Files/Unity/Hub/Editor/6000.6.9f1/Editor/Unity.exe'
$evidence=Join-Path $root 'Catalogo/registro/evidencias/ambiente-595-654'
New-Item -ItemType Directory -Force $evidence | Out-Null
$selection=@(); $ids=@()
foreach($id in 595..654){$selection+=@('--id',"$id");$ids+="city-$id"}
$changed=@(); $changedAssetIds=@()
foreach($id in $ChangedIds){
    if($id -lt 595 -or $id -gt 654){throw "ID fuera del lote: $id"}
    $changed+=@('--id',"$id"); $changedAssetIds+="city-$id"
}
if(!$changed){$changed=$selection; $changedAssetIds=$ids}
function Blender-Step($script,$arguments,$log) {
    & $blender -b --factory-startup --python-exit-code 1 --python "tools/$script" -- @arguments *> (Join-Path $evidence $log)
    if($LASTEXITCODE -ne 0){throw "Falló $script; revisar $log"}
    Write-Host "OK $script"
}
if($Stage -in @('Build','All')) {
    Blender-Step 'catalog.py' ($changed+@('--force')) 'construccion.log'
}
if($Stage -in @('Prepare','All')) {
    Blender-Step 'profile_materials.py' $changed 'perfiles.log'
    Blender-Step 'verify_fbx.py' ($selection+@('--output',"$evidence/validacion-blender.json")) 'verificar-blender.log'
    Blender-Step 'measure_texel_density.py' (@("$evidence/texel-1024.json")+$ids) 'densidad-texel.log'
    Blender-Step 'export_web.py' $changed 'exportar-web.log'
    if(Select-String -LiteralPath "$evidence/exportar-web.log" -Pattern 'ERROR WEB' -Quiet){throw 'Falló una exportación web'}
    Blender-Step 'labels.py' $changed 'carteles.log'
    Blender-Step 'thumb_grid.py' (@("$evidence/galeria-ambiente.png",'8')+$ids) 'galeria.log'
}
if($Stage -in @('Review','All')) {
    Blender-Step 'render_review.py' (@("$evidence/revision")+$changedAssetIds) 'revision.log'
}
if($Stage -in @('URP','HDRP','All')) {
    & "$root/unity/Preparar.ps1"
    $env:CITY_EVIDENCIA='ambiente-595-654'
    $env:CITY_ASSET_IDS=$ids -join ','
    try {
        $pipelines=if($Stage -eq 'All'){@('URP','HDRP')}else{@($Stage)}
        foreach($pipeline in $pipelines){
            $arguments=@('-batchmode','-projectPath',"`"$root/unity/$pipeline`"",'-executeMethod',
                'CityCatalog.Editor.CityEnvironmentVerification.Run','-logFile',"`"$evidence/unity-$pipeline.log`"")
            $process=Start-Process -FilePath $unity -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait
            if($process.ExitCode -ne 0){throw "Falló Unity $pipeline ($($process.ExitCode))"}
            if(!(Test-Path "$evidence/recorrido-$pipeline/recorrido.csv")){throw "Falta recorrido $pipeline"}
            Write-Host "OK Unity $pipeline"
        }
    } finally {
        Remove-Item Env:CITY_EVIDENCIA,Env:CITY_ASSET_IDS -ErrorAction SilentlyContinue
    }
}
