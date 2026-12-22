# Windows Server checks: password history and the three firewall profiles.
# The numbers are those of the CIS Microsoft Windows Server 2022 Benchmark v5.1.0.
# Author: Ali AlEnezi

Write-Host "Windows Server checks, numbers of the CIS Microsoft Windows Server 2022 Benchmark v5.1.0" -ForegroundColor Cyan
Write-Host ""

# 1.1.1 - Enforce password history
Write-Host "[1.1.1] Checking password history policy..." -ForegroundColor Yellow
$pwHistory = (net accounts | Select-String "Length of password history").ToString().Split(":")[-1].Trim() -as [int]
if ($pwHistory -ge 24) {
    Write-Host "PASS: Password history is $pwHistory" -ForegroundColor Green
} else {
    Write-Host "FAIL: Password history is $([int]$pwHistory) (should be 24 or more)" -ForegroundColor Red
}

# 9.1.1, 9.2.1, 9.3.1 - Firewall state of each profile
$firewall = [ordered]@{ "9.1.1" = "Domain"; "9.2.1" = "Private"; "9.3.1" = "Public" }
foreach ($id in $firewall.Keys) {
    $name = $firewall[$id]
    Write-Host "[$id] Checking the $name firewall profile..." -ForegroundColor Yellow
    if ((Get-NetFirewallProfile -Name $name).Enabled -eq "True") {
        Write-Host "PASS: The $name profile is on" -ForegroundColor Green
    } else {
        Write-Host "FAIL: The $name profile is off" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Done" -ForegroundColor Cyan
