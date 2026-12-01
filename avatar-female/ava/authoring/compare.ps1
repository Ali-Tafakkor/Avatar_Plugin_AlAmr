param(
    [Parameter(Mandatory)][string]$PortraitDirectory,
    [string]$OutputPath = (Join-Path $PSScriptRoot '../evidence/reference-comparison.png')
)
Add-Type -AssemblyName System.Drawing
$ErrorActionPreference='Stop'
$ref=[Drawing.Image]::FromFile((Resolve-Path (Join-Path $PSScriptRoot '../reference.png')))
$front=[Drawing.Image]::FromFile((Resolve-Path (Join-Path $PortraitDirectory 'portrait-front.png')))
$profile=[Drawing.Image]::FromFile((Resolve-Path (Join-Path $PortraitDirectory 'portrait-side.png')))
$sheet=[Drawing.Bitmap]::new(1176,1436)
$canvas=[Drawing.Graphics]::FromImage($sheet)
$font=[Drawing.Font]::new('Tahoma',23,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
$ink=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(45,42,40))
$fmt=[Drawing.StringFormat]::new([Drawing.StringFormatFlags]::DirectionRightToLeft)
$fmt.Alignment=[Drawing.StringAlignment]::Center
$fmt.LineAlignment=[Drawing.StringAlignment]::Center
function Panel($Image,$SourceX,$X,$Y,$Text){
    $caption=[Drawing.RectangleF]::new($X,$Y,560,40)
    $canvas.DrawString($Text,$font,$ink,$caption,$fmt)
    $dest=[Drawing.RectangleF]::new($X,($Y+46),560,644)
    $src=[Drawing.RectangleF]::new($SourceX,44,640,736)
    $canvas.DrawImage($Image,$dest,$src,[Drawing.GraphicsUnit]::Pixel)
}
try {
    $canvas.Clear([Drawing.Color]::FromArgb(246,244,240))
    $canvas.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $canvas.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::Half
    $canvas.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    Panel $ref 64 598 12 'تصویر انتخابی  ·  روبه‌رو'
    Panel $front 64 18 12 'رندر آوا  ·  روبه‌رو'
    Panel $ref (768+16) 598 725 'تصویر انتخابی  ·  نیم‌رخ'
    Panel $profile 16 18 725 'رندر آوا  ·  نیم‌رخ'
    $sheet.Save([IO.Path]::GetFullPath($OutputPath),[Drawing.Imaging.ImageFormat]::Png)
} finally {
    foreach($item in @($fmt,$ink,$font,$canvas,$sheet,$profile,$front,$ref)){$item.Dispose()}
}
