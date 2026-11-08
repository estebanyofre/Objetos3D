$ErrorActionPreference = 'Stop'
$project = 'D:\PROYECTOS\Games\Objetos3D\unity\HDRP'
$library = 'D:\PROYECTOS\Games\Objetos3D\unity\HDRP\Library'
$source = 'D:\PROYECTOS\Games\Objetos3D\unity\HDRP\Library\DataStore'
$target = 'C:\Users\Esteban\AppData\Local\Unity\cache\Objetos3D-HDRP\DataStore'

function Assert-HdrpClosed {
    $active = @(Get-CimInstance Win32_Process -Filter "Name='Unity.exe'" | Where-Object {
        $_.CommandLine -and $_.CommandLine.Replace('/', '\').Contains($project, [StringComparison]::OrdinalIgnoreCase)
    })
    if ($active.Count -gt 0) { throw 'HDRP todavía tiene un editor o importador activo.' }
}

Assert-HdrpClosed
$info = Get-Item -LiteralPath $source
if ((Resolve-Path -LiteralPath $library).Path -ne $library -or $info.FullName -ne $source -or
    ($info.Attributes -band [IO.FileAttributes]::ReparsePoint) -or (Test-Path -LiteralPath $target)) {
    throw 'La ruta de origen o destino no coincide con la caché esperada.'
}
$items = @(Get-ChildItem -LiteralPath $source -Force -Recurse)
if ($items.Count -eq 0 -or @($items | Where-Object {
    !$_.FullName.StartsWith($source + '\', [StringComparison]::OrdinalIgnoreCase) -or ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)
}).Count -gt 0) {
    throw 'La estructura de la caché es distinta a la esperada.'
}
$dirs = @($items | Where-Object PSIsContainer | Sort-Object { $_.FullName.Length })
$files = @($items | Where-Object { !$_.PSIsContainer })
New-Item -Path $target -ItemType Directory | Out-Null
if ((Resolve-Path -LiteralPath $target).Path -ne $target) { throw 'El destino no es la carpeta de caché prevista.' }
foreach ($dir in $dirs) {
    New-Item -Path (Join-Path $target ([IO.Path]::GetRelativePath($source, $dir.FullName))) -ItemType Directory | Out-Null
}
foreach ($file in $files) {
    $copy = Join-Path $target ([IO.Path]::GetRelativePath($source, $file.FullName))
    Copy-Item -LiteralPath $file.FullName -Destination $copy
    if ((Get-FileHash -LiteralPath $file.FullName).Hash -ne (Get-FileHash -LiteralPath $copy).Hash) {
        throw "La copia de $($file.Name) no coincide; la caché original sigue intacta."
    }
}
Assert-HdrpClosed
$backupName = 'DataStore.antes-del-traslado-' + [guid]::NewGuid().ToString('N')
$backup = Join-Path $library $backupName
Rename-Item -LiteralPath $source -NewName $backupName
try {
    $junction = New-Item -Path $source -ItemType Junction -Target $target
    if ($junction.LinkType -ne 'Junction' -or $junction.Target -ne $target) {
        throw 'La unión no apunta a la copia verificada de la caché.'
    }
} catch {
    if (!(Test-Path -LiteralPath $source)) { Rename-Item -LiteralPath $backup -NewName 'DataStore' }
    throw
}
if ((Resolve-Path -LiteralPath $backup).Path -ne $backup) { throw 'La carpeta anterior no coincide con la esperada.' }
foreach ($file in $files) {
    Remove-Item -LiteralPath (Join-Path $backup ([IO.Path]::GetRelativePath($source, $file.FullName))) -Force
}
foreach ($dir in ($dirs | Sort-Object { $_.FullName.Length } -Descending)) {
    $oldDir = Join-Path $backup ([IO.Path]::GetRelativePath($source, $dir.FullName))
    if (@(Get-ChildItem -LiteralPath $oldDir -Force).Count -gt 0) { throw 'Se encontró un archivo nuevo en la caché anterior.' }
    Remove-Item -LiteralPath $oldDir
}
Remove-Item -LiteralPath $backup
Write-Output "Caché de HDRP trasladada y verificada: $target"
Write-Output ('Espacio disponible en D: {0:N2} GiB' -f ((Get-PSDrive D).Free / 1GB))
