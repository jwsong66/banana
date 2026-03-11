Param()
Set-StrictMode -Version Latest

$Image = 'neo4j:5.14'
$Out = 'neo4j_5.14.tar'

Write-Host "Pulling $Image..."
docker pull $Image

Write-Host "Saving $Image to $Out..."
docker save -o $Out $Image

$info = Get-Item $Out
Write-Host "Saved: $Out (size=$($info.Length) bytes)"
Get-FileHash -Path $Out -Algorithm SHA256 | Format-List

Write-Host "Done. Transfer $Out to the target machine (SCP / USB / file share)."
