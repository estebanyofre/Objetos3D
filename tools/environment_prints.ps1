$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path $PSScriptRoot
$folder=Join-Path $root 'descargas/environment-prints'
New-Item -ItemType Directory -Force $folder | Out-Null
$rng=[Random]::new(595)
function Brush($r,$g,$b,$a=255) { [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb($a,$r,$g,$b)) }
function Text($g,$text,$size,$x,$y,$brush,$family='Georgia') {
    $font=[Drawing.Font]::new($family,$size,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
    $g.DrawString($text,$font,$brush,$x,$y); $font.Dispose()
}
foreach($kind in @('diario','revista','folleto','grafiti0','grafiti1','grafiti2','grafiti3','grafiti4','grafiti5')) {
    $wall=$kind.StartsWith('grafiti')
    $res=if($wall){4096}else{2048}
    $bmp=[Drawing.Bitmap]::new($res,$res,[Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g=[Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $ink=Brush 43 43 39; $paper=Brush 202 192 165
    if($wall) {
        $g.Clear([Drawing.Color]::Transparent)
        $i=[int]$kind.Substring(7)
        $words=@('BARRIO','SUR','LUPULO','CALLE','VIVIR','PATIO')
        $path=[Drawing.Drawing2D.GraphicsPath]::new()
        $path.AddString($words[$i],[Drawing.FontFamily]::new('Arial'),[int][Drawing.FontStyle]::Bold,760,[Drawing.PointF]::new(130,1400),[Drawing.StringFormat]::GenericDefault)
        $skew=[Drawing.Drawing2D.Matrix]::new()
        $skew.Shear(.13,0);$skew.Rotate(-5)
        $path.Transform($skew);$skew.Dispose()
        $shadow=[Drawing.Pen]::new([Drawing.Color]::FromArgb(225,30,34,38),110)
        $outline=[Drawing.Pen]::new([Drawing.Color]::FromArgb(245,203,183,120),55)
        $g.DrawPath($shadow,$path); $g.DrawPath($outline,$path)
        $paint=Brush (52+23*$i) (115+8*$i) (130-13*$i)
        $g.FillPath($paint,$path)
        for($j=0;$j -lt 90;$j++) {
            $x=$rng.Next(170,3900);$y=$rng.Next(1400,2300)
            $g.FillEllipse((Brush 45 48 42 ($rng.Next(30,110))),$x,$y,$rng.Next(2,12),$rng.Next(2,12))
        }
        for($j=0;$j -lt 18;$j++) {
            $x=$rng.Next(200,3500); $y=$rng.Next(1850,2100)
            $g.FillRectangle((Brush (52+23*$i) (115+8*$i) (130-13*$i) 150),$x,$y,$rng.Next(3,10),$rng.Next(70,380))
        }
        Text $g 'sur / 26' 130 2600 2400 $ink 'Segoe Script'
        if($i -eq 3) { Text $g 'NOCHE' 450 190 420 (Brush 190 62 45) 'Segoe Script'; Text $g '26' 650 2400 2600 (Brush 67 67 65) 'Segoe Script' }
        if($i -eq 4) { $g.FillRectangle((Brush 167 159 144 210),500,1530,2500,550) }
        if($i -eq 5) { $g.FillRectangle($paper,2800,330,600,900); Text $g 'EN VIVO' 110 2820 400 $ink 'Arial'; Text $g 'SABADO' 90 2830 600 $ink 'Arial'; Text $g '21:00' 160 2820 800 $ink 'Arial' }
        $path.Dispose(); $shadow.Dispose();$outline.Dispose();$paint.Dispose()
    } else {
        $g.Clear([Drawing.Color]::FromArgb(214,207,183))
        if($kind -eq 'diario') {
            Text $g 'EL DIARIO DEL BARRIO' 127 60 60 $ink
            Text $g 'EDICION LOCAL  /  MARTES 10 NOVIEMBRE 2026' 29 75 235 $ink 'Arial'
            $g.FillRectangle($ink,60,305,1920,8)
            Text $g 'La plaza vuelve a encontrarnos' 86 65 330 $ink
            Text $g 'Arboles, cultura y nuevos espacios para la ciudad' 42 70 450 $ink
        } elseif($kind -eq 'revista') {
            $g.Clear([Drawing.Color]::FromArgb(51,75,76))
            Text $g 'URBANA' 360 60 30 (Brush 224 207 160) 'Arial'
            Text $g 'CULTURA / DISEÑO / CIUDAD' 48 90 410 (Brush 218 210 192) 'Arial'
            $photoPath=Join-Path $root 'Catalogo/assets/city-298/thumbnail.png'
            if(Test-Path $photoPath) { $photo=[Drawing.Image]::FromFile($photoPath);$g.DrawImage($photo,80,560,1880,1100);$photo.Dispose() }
            Text $g 'Patios que se viven' 150 80 1690 (Brush 234 219 188)
            Text $g 'Nuevas rutas del barrio / Edicion 26' 54 80 1900 (Brush 234 219 188) 'Arial'
        } else {
            $g.Clear([Drawing.Color]::FromArgb(180,143,83))
            Text $g 'PATIO' 460 170 80 $ink 'Arial'
            Text $g 'CERVEZA ARTESANAL' 120 130 600 $ink 'Arial'
            Text $g 'MUSICA EN VIVO' 160 110 920 $ink 'Arial'
            Text $g 'VIERNES / DESDE LAS 19' 100 110 1250 $ink 'Arial'
            Text $g 'Entrada libre - Barrio Sur' 90 110 1650 $ink 'Arial'
        }
        if($kind -eq 'diario') {
            $photoPath=Join-Path $root 'Catalogo/assets/city-411/thumbnail.png'
            if(Test-Path $photoPath) { $photo=[Drawing.Image]::FromFile($photoPath);$g.DrawImage($photo,65,560,1240,600);$photo.Dispose() }
            foreach($column in 0..4) {
                $start=if($column -lt 3){1210}else{560}
                for($y=$start;$y -lt 1970;$y+=25) {
                    $x=65+$column*390
                    for($w=0;$w -lt 5;$w++) { $length=$rng.Next(28,68); $g.FillRectangle((Brush 62 60 52),$x,$y,$length,4); $x+=$length+10 }
                }
            }
        }
        # Marcas de humedad, salpicaduras y abrasión sobre el diseño impreso.
        for($j=0;$j -lt 1900;$j++) {
            $r=$rng.Next(1,12);$g.FillEllipse((Brush 77 66 44 ($rng.Next(5,25))),$rng.Next(2048),$rng.Next(2048),$r,$r)
        }
        $pen=[Drawing.Pen]::new([Drawing.Color]::FromArgb(70,92,70,43),5)
        $g.DrawEllipse($pen,1310,1350,370,360);$pen.Dispose()
    }
    $bmp.Save((Join-Path $folder "$kind.png"),[Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose();$bmp.Dispose();$ink.Dispose();$paper.Dispose()
    Write-Host "IMPRESO $kind"
}
