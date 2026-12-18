# 在未安装 Windows 服务、且没有管理员权限时，以普通用户身份启动本地 MySQL 8.4
# 用法：在 PowerShell 中执行  .\start_mysql.ps1
$base = "C:\Program Files\MySQL\MySQL Server 8.4"
$data = Join-Path $env:USERPROFILE "mysql-data"

if (-not (Test-Path (Join-Path $data "ibdata1"))) {
    Write-Host "数据目录未初始化，正在执行 mysqld --initialize-insecure ..."
    & "$base\bin\mysqld.exe" --initialize-insecure --basedir="$base" --datadir="$data"
}

$listening = Get-NetTCPConnection -LocalPort 3306 -State Listen -ErrorAction SilentlyContinue
if ($listening) {
    Write-Host "MySQL 已在 127.0.0.1:3306 运行。"
    exit 0
}

Write-Host "正在启动 mysqld（127.0.0.1:3306，utf8mb4）..."
Start-Process -FilePath "$base\bin\mysqld.exe" -ArgumentList @(
    "--datadir=$data",
    "--basedir=$base",
    "--port=3306",
    "--bind-address=127.0.0.1",
    "--character-set-server=utf8mb4",
    "--collation-server=utf8mb4_unicode_ci"
) -WindowStyle Hidden

Start-Sleep -Seconds 3
if (Get-NetTCPConnection -LocalPort 3306 -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "MySQL 启动成功，端口 3306 正在监听。"
} else {
    Write-Host "MySQL 启动失败，请查看错误日志。"
}
