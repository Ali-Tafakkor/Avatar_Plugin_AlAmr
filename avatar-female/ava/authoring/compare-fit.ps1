param(
    [Parameter(Mandatory)][string]$Before,
    [Parameter(Mandatory)][string]$After,
    [Parameter(Mandatory)][string]$Frames,
    [string]$Evidence=(Join-Path $PSScriptRoot '../evidence')
)
Add-Type -AssemblyName System.Drawing
$ErrorActionPreference='Stop'
$frameFolder=New-Item -ItemType Directory -Force -Path $Frames
$format=[Drawing.StringFormat]::new([Drawing.StringFormatFlags]::DirectionRightToLeft)
$format.Alignment=[Drawing.StringAlignment]::Center
$format.LineAlignment=[Drawing.StringAlignment]::Center
$ink=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(45,43,41))
$font=[Drawing.Font]::new('Tahoma',20,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
function Pair($Filename,$Target,$Width,$Height,$Crop,$CurrentLabel,$PreviousLabel) {
    $current=[Drawing.Image]::FromFile((Resolve-Path (Join-Path $After $Filename)))
    $prior=[Drawing.Image]::FromFile((Resolve-Path (Join-Path $Before $Filename)))
    $sheet=[Drawing.Bitmap]::new((2*$Width+30),($Height+60))
    $g=[Drawing.Graphics]::FromImage($sheet)
    try {
        $g.Clear([Drawing.Color]::FromArgb(246,244,240))
        $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
        $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $g.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::Half
        for($i=0;$i -lt 2;$i++){
            $x=10+$i*($Width+10)
            $label=@($CurrentLabel,$PreviousLabel)[$i]
            $im=@($current,$prior)[$i]
            $g.DrawString($label,$font,$ink,[Drawing.RectangleF]::new($x,3,$Width,42),$format)
            $g.DrawImage($im,[Drawing.RectangleF]::new($x,48,$Width,$Height),$Crop,[Drawing.GraphicsUnit]::Pixel)
        }
        $sheet.Save([IO.Path]::GetFullPath($Target),[Drawing.Imaging.ImageFormat]::Png)
    } finally {foreach($resource in @($g,$sheet,$current,$prior)){$resource.Dispose()}}
}
try {
    Pair 'feet-quarter.png' (Join-Path $Evidence 'shoe-comparison.png') 615 323 ([Drawing.RectangleF]::new(0,83,920,483)) 'کفش اصلاح‌شدهٔ آوا' 'کفش قبلی آوا'
    foreach($frame in (Get-ChildItem -LiteralPath $After -Filter 'gait-*.png' | Sort-Object Name)){
        $action=if($frame.Name -match 'Walk'){'راه‌رفتن'}else{'دویدن'}
        Pair $frame.Name (Join-Path $frameFolder.FullName $frame.Name) 368 526 ([Drawing.RectangleF]::new(0,0,368,526)) ("$action  ·  پس از اصلاح") ("$action  ·  پیش از اصلاح")
    }
} finally {foreach($resource in @($font,$ink,$format)){$resource.Dispose()}}
