param([string]$Directory = '../Sprite_sheet/Hero_basic_combo_demo_v2',
      [string[]]$Names = @('hero_basic_combo', 'basic_combo_fx'),
      [int[]]$RowEdges = @())
# PNG를 수정하지 않고 런타임 클리핑/발 피벗용 메타데이터만 추출한다.
Add-Type -AssemblyName System.Drawing
$assetRoot = Join-Path $PSScriptRoot $Directory
$sheets = @{}
foreach ($name in $Names) {
    $bitmap = [System.Drawing.Bitmap]::new((Join-Path $assetRoot ($name + '.png')))
    try {
        $frames = @()
        for ($row = 0; $row -lt 3; $row++) {
            for ($col = 0; $col -lt 3; $col++) {
                $left = [int][Math]::Floor($col * $bitmap.Width / 3)
                $top = if ($RowEdges.Length -eq 4) { $RowEdges[$row] } else { [int][Math]::Floor($row * $bitmap.Height / 3) }
                $right = [int][Math]::Floor(($col+1) * $bitmap.Width / 3)
                $bottom = if ($RowEdges.Length -eq 4) { $RowEdges[$row+1] } else { [int][Math]::Floor(($row+1) * $bitmap.Height / 3) }
                $minX = $right; $minY = $bottom; $maxX = $left; $maxY = $top
                for ($y = $top; $y -lt $bottom; $y++) {
                    for ($x = $left; $x -lt $right; $x++) {
                        if ($bitmap.GetPixel($x,$y).A -ge 96) {
                            $minX = [Math]::Min($minX,$x); $maxX = [Math]::Max($maxX,$x)
                            $minY = [Math]::Min($minY,$y); $maxY = [Math]::Max($maxY,$y)
                        }
                    }
                }
                $footLeft = $right; $footRight = $left
                for ($y = [Math]::Max($top,$maxY-8); $y -le $maxY; $y++) {
                    for ($x = $left; $x -lt $right; $x++) {
                        if ($bitmap.GetPixel($x,$y).A -ge 96) {
                            $footLeft = [Math]::Min($footLeft,$x); $footRight = [Math]::Max($footRight,$x)
                        }
                    }
                }
                $frames += @{
                    cell = @($left,$top,($right-$left),($bottom-$top))
                    content = @($minX,$minY,($maxX-$minX+1),($maxY-$minY+1))
                    foot = @((($footLeft+$footRight+1)/2),($maxY+1))
                }
            }
        }
        $sheets[$name] = @{size=@($bitmap.Width,$bitmap.Height); frames=$frames}
    } finally { $bitmap.Dispose() }
}
$json = $sheets | ConvertTo-Json -Depth 8
[System.IO.File]::WriteAllText((Join-Path $assetRoot 'atlas.json'),$json,[System.Text.UTF8Encoding]::new($false))
Write-Output $json
