$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$evidence = Join-Path $root 'Catalogo/registro/evidencias/ambiente-595-654'
New-Item -ItemType Directory -Force $evidence | Out-Null
$records = @()
function Save-Source($entry, $destination) {
    New-Item -ItemType Directory -Force (Split-Path $destination) | Out-Null
    if (!(Test-Path -LiteralPath $destination)) {
        Invoke-WebRequest $entry.url -OutFile $destination
    }
    $hash = (Get-FileHash -LiteralPath $destination -Algorithm MD5).Hash.ToLower()
    if ($hash -ne $entry.md5) { throw "Checksum incorrecto: $destination" }
    [pscustomobject]@{path=$destination.Substring($root.Length+1);url=$entry.url;md5=$hash;bytes=(Get-Item -LiteralPath $destination).Length}
}
foreach ($source in @('trashbag','cardboard_box_01','moss_01')) {
    $meta = Invoke-RestMethod "https://api.polyhaven.com/files/$source"
    $entry = $meta.gltf.'2k'.gltf
    $folder = Join-Path $root "descargas/polyhaven/$source"
    $records += Save-Source $entry (Join-Path $folder "$($source)_2k.gltf")
    foreach ($file in $entry.include.PSObject.Properties) {
        $records += Save-Source $file.Value (Join-Path $folder $file.Name)
    }
    if ($source -eq 'moss_01') {
        $alpha = $meta.Alpha.'2k'.png
        if ($null -eq $alpha) { $alpha = $meta.Alpha.'2k'.jpg }
        $records += Save-Source $alpha (Join-Path $folder "textures/moss_01_alpha_2k$([IO.Path]::GetExtension($alpha.url))")
    }
    Write-Host "MODELO CC0 $source"
}
foreach ($source in @('dry_decay_leaves','forest_leaves_03','brown_mud_leaves_01','concrete_moss')) {
    $meta = Invoke-RestMethod "https://api.polyhaven.com/files/$source"
    $folder = Join-Path $root "descargas/polyhaven/$source"
    foreach ($kind in @('diff','nor_gl','rough','ao')) {
        $apiKind = @{diff='Diffuse';nor_gl='nor_gl';rough='Rough';ao='AO'}[$kind]
        $entry = $meta.$apiKind.'2k'.jpg
        if ($null -eq $entry) { $entry = $meta.$apiKind.'2k'.png }
        if ($null -eq $entry) { throw "Falta $kind en $source" }
        $records += Save-Source $entry (Join-Path $folder "$($source)_$kind$([IO.Path]::GetExtension($entry.url))")
    }
    Write-Host "TEXTURA CC0 $source"
}
$leafFolder = Join-Path $root 'descargas/ambientcg/LeafSet028'
New-Item -ItemType Directory -Force $leafFolder | Out-Null
$leafZip = Join-Path $leafFolder 'LeafSet028_4K-JPG.zip'
$leafUrl = 'https://ambientcg.com/get?file=LeafSet028_4K-JPG.zip'
if (!(Test-Path -LiteralPath $leafZip)) { Invoke-WebRequest $leafUrl -OutFile $leafZip }
$leafHash = (Get-FileHash -LiteralPath $leafZip -Algorithm SHA256).Hash.ToLower()
if ($leafHash -ne 'f20196b2192bcf5ea9df73c0d3d66328390759d8fc4ac4f61fe4e07b3dd61ccc') { throw 'Checksum incorrecto en LeafSet028' }
Expand-Archive -LiteralPath $leafZip -DestinationPath $leafFolder -Force
$records += [pscustomobject]@{path=$leafZip.Substring($root.Length+1);url=$leafUrl;sha256=$leafHash;bytes=(Get-Item $leafZip).Length}
@{license='CC0';licenseUrls=@('https://polyhaven.com/license','https://docs.ambientcg.com/license/');files=$records} | ConvertTo-Json -Depth 8 | Set-Content (Join-Path $evidence 'fuentes.json')
