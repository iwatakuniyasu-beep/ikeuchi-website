# 作品写真の「小さい版」（サムネイル）を作る。
#   元の写真：rental_office-aile/assets/photo/*.jpg
#   小さい版：rental_office-aile/assets/photo/thumb/*.jpg（短い辺 240px・画質 80）
# 写真を足したり差し替えたりしたら、このあと build_pages.py を実行し直す。
# 使い方（リポジトリのいちばん上のフォルダで）： powershell -ExecutionPolicy Bypass -File tools/make_thumbs.ps1
Add-Type -AssemblyName System.Drawing
$src = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot "..\rental_office-aile\assets\photo"))
$dst = Join-Path $src "thumb"
New-Item -ItemType Directory -Force $dst | Out-Null
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq "image/jpeg" }
$prm = New-Object System.Drawing.Imaging.EncoderParameters 1
$prm.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 80L
$short = 240
Get-ChildItem -Path "$src\*" -File -Include *.jpg, *.jpeg, *.png | ForEach-Object {
  $out = Join-Path $dst ($_.BaseName + ".jpg")
  if ((Test-Path $out) -and (Get-Item $out).LastWriteTime -ge $_.LastWriteTime) { return }
  $img = [System.Drawing.Image]::FromFile($_.FullName)
  try {
    # 写真の向き（EXIF）を反映
    if ($img.PropertyIdList -contains 0x0112) {
      switch ($img.GetPropertyItem(0x0112).Value[0]) {
        3 { $img.RotateFlip("Rotate180FlipNone") } 6 { $img.RotateFlip("Rotate90FlipNone") } 8 { $img.RotateFlip("Rotate270FlipNone") }
      }
    }
    $k = $short / [Math]::Min($img.Width, $img.Height)
    if ($k -gt 1) { $k = 1 }
    $w = [int][Math]::Round($img.Width * $k); $h = [int][Math]::Round($img.Height * $k)
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = "HighQualityBicubic"; $g.SmoothingMode = "HighQuality"; $g.PixelOffsetMode = "HighQuality"
    $g.Clear([System.Drawing.Color]::White)
    $g.DrawImage($img, 0, 0, $w, $h)
    $bmp.Save($out, $codec, $prm)
    $g.Dispose(); $bmp.Dispose()
    "made  thumb/$($_.BaseName).jpg  ${w}x${h}"
  } finally { $img.Dispose() }
}
