# Read alpha bounds only; never rewrite generated PNGs.
Add-Type -AssemblyName System.Drawing
$assetRoot = Join-Path $PSScriptRoot '../Sprite_sheet/Portal/stone_altar_demo_v1'
$result = @{}
foreach ($name in @('portal_atlas','props','chests')) {
    $bitmap = [System.Drawing.Bitmap]::new((Join-Path $assetRoot ($name+'.png')))
    try {
        $edges = if ($name -eq 'props') { @(0,0.46,0.71,1) } else { @(0,0.5,1) }
        $rows = if ($name -eq 'chests') { @(0,0.45,1) } else { @(0,1) }
        $frames = @()
        for ($row=0; $row -lt $rows.Count-1; $row++) {
        for ($i=0; $i -lt $edges.Count-1; $i++) {
            $left=[int][Math]::Floor($edges[$i]*$bitmap.Width)
            $right=[int][Math]::Floor($edges[$i+1]*$bitmap.Width)
            $minX=$right; $maxX=$left; $minY=$bitmap.Height; $maxY=0
            for ($y=[int]($rows[$row]*$bitmap.Height); $y -lt [int]($rows[$row+1]*$bitmap.Height); $y++) {
                for ($x=$left; $x -lt $right; $x++) {
                    if ($bitmap.GetPixel($x,$y).A -ge 96) {
                        $minX=[Math]::Min($minX,$x); $maxX=[Math]::Max($maxX,$x)
                        $minY=[Math]::Min($minY,$y); $maxY=[Math]::Max($maxY,$y)
                    }
                }
            }
            $frames+=,@($minX,$minY,($maxX-$minX+1),($maxY-$minY+1))
        }
        }
        $result[$name]=@{size=@($bitmap.Width,$bitmap.Height);frames=$frames}
    } finally { $bitmap.Dispose() }
}
$json=$result | ConvertTo-Json -Depth 8
[System.IO.File]::WriteAllText((Join-Path $assetRoot 'atlas.json'),$json,[System.Text.UTF8Encoding]::new($false))
Write-Output $json
