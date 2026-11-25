$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression
$root = 'C:\Users\Usuario\Documents\cosas-ia\TRABAJO COLONIAS'
$source = Join-Path $root 'Live_2_Smell_Plantilla_37_Paginas_Editable.pptx.pptx'
$output = Join-Path $root 'Live_2_Smell_en_progreso.pptx'
$images = @(
  @{ id='001'; file='001 Kill Bill - CK One difuminada.png'; x=121034; y=754890 },
  @{ id='002'; file='002 Kill Bill II - CK Everyone.png'; x=6224911; y=759333 },
  @{ id='003'; file='003 Waterworld - Cool Water.png'; x=121034; y=3412874 },
  @{ id='004'; file='004 American Beauty - Agua Fresca.png'; x=6210938; y=3426847 }
)
Copy-Item -LiteralPath $source -Destination $output -Force
$zip = [IO.Compression.ZipFile]::Open($output, [IO.Compression.ZipArchiveMode]::Update)
try {
  $entry = $zip.GetEntry('ppt/slides/slide1.xml')
  $reader = [IO.StreamReader]::new($entry.Open()); [xml]$slide = $reader.ReadToEnd(); $reader.Dispose()
  $ns = [Xml.XmlNamespaceManager]::new($slide.NameTable)
  $ns.AddNamespace('p','http://schemas.openxmlformats.org/presentationml/2006/main')
  $ns.AddNamespace('a','http://schemas.openxmlformats.org/drawingml/2006/main')
  $ns.AddNamespace('r','http://schemas.openxmlformats.org/officeDocument/2006/relationships')
  foreach ($item in $images) {
  $group = $slide.SelectNodes('//p:grpSp',$ns) | Where-Object { $_.InnerText -match 'AÑADE TU FOTO' -and $_.SelectSingleNode('./p:grpSpPr/a:xfrm/a:off',$ns).x -eq $item.x -and $_.SelectSingleNode('./p:grpSpPr/a:xfrm/a:off',$ns).y -eq $item.y } | Select-Object -First 1
  if (-not $group) { throw "No se encuentra el hueco de la ficha $($item.id)" }
  $transform = $group.SelectSingleNode('./p:grpSpPr/a:xfrm',$ns)
  $extent = $transform.SelectSingleNode('./a:ext',$ns)
  $extent.SetAttribute('cy',$extent.cx)
  $fill = $group.SelectSingleNode('.//a:blip',$ns)
  [void]$fill.SetAttribute('embed','http://schemas.openxmlformats.org/officeDocument/2006/relationships',"rIdGenerated$($item.id)")
  $stretch = $group.SelectSingleNode('.//a:stretch/a:fillRect',$ns)
  foreach ($v in @('l','t','r','b')) { $stretch.SetAttribute($v,'0') }
  $label = $group.SelectNodes('./p:sp',$ns) | Where-Object { $_.InnerText -match 'AÑADE TU FOTO' } | Select-Object -First 1
  [void]$group.RemoveChild($label)
  }
  $entry.Delete(); $entry=$zip.CreateEntry('ppt/slides/slide1.xml'); $writer=[IO.StreamWriter]::new($entry.Open(),[Text.UTF8Encoding]::new($false)); $slide.Save($writer); $writer.Dispose()
  $entry=$zip.GetEntry('ppt/slides/_rels/slide1.xml.rels'); $reader=[IO.StreamReader]::new($entry.Open()); [xml]$rels=$reader.ReadToEnd(); $reader.Dispose()
  foreach ($item in $images) {
    $rel=$rels.CreateElement('Relationship','http://schemas.openxmlformats.org/package/2006/relationships'); $rel.SetAttribute('Id',"rIdGenerated$($item.id)"); $rel.SetAttribute('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'); $rel.SetAttribute('Target',"../media/generated$($item.id).png"); [void]$rels.DocumentElement.AppendChild($rel)
    [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,(Join-Path $root "nuevas colonias\$($item.file)"),"ppt/media/generated$($item.id).png") | Out-Null
  }
  $entry.Delete(); $entry=$zip.CreateEntry('ppt/slides/_rels/slide1.xml.rels'); $writer=[IO.StreamWriter]::new($entry.Open(),[Text.UTF8Encoding]::new($false)); $rels.Save($writer); $writer.Dispose()
} finally { $zip.Dispose() }
Write-Output $output
