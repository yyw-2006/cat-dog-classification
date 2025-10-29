# =================================================================
# 猫狗识别系统 - Windows Server 管理脚本
# =================================================================

param(
    [Parameter(Mandatory=$false)]
    [string]$Action = "help",
    
    [Parameter(Mandatory=$false)]
    [string]$Service = "all"
)

# 配置变量
$ProjectDir = "C:\CatDogApp"
$ServiceName = "CatDogRecognition"

# 颜色输出函数
function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    Write-Host $Message -ForegroundColor $Color
}

function Write-Info {
    param([string]$Message)
    Write-ColorOutput "[INFO] $Message" "Green"
}

function Write-Warn {
    param([string]$Message)
    Write-ColorOutput "[WARN] $Message" "Yellow"
}

function Write-Error {
    param([string]$Message)
    Write-ColorOutput "[ERROR] $Message" "Red"
}

function Write-Step {
    param([string]$Message)
    Write-ColorOutput "[STEP] $Message" "Cyan"
}

# 显示帮助信息
function Show-Help {
    Write-Host ""
    Write-ColorOutput "==================================================" "Blue"
    Write-ColorOutput "   猫狗识别系统 - Windows Server 管理工具" "Blue"
    Write-ColorOutput "==================================================" "Blue"
    Write-Host ""
    Write-Host "使用方法: .\manage_windows.ps1 -Action <action> [-Service <service>]"
    Write-Host ""
    Write-Host "可用操作:"
    Write-Host "  status     - 查看服务状态"
    Write-Host "  start      - 启动服务"
    Write-Host "  stop       - 停止服务"
    Write-Host "  restart    - 重启服务"
    Write-Host "  logs       - 查看日志"
    Write-Host "  monitor    - 实时监控"
    Write-Host "  backup     - 备份数据"
    Write-Host "  cleanup    - 清理日志"
    Write-Host "  update     - 更新应用"
    Write-Host "  health     - 健康检查"
    Write-Host "  install    - 安装为Windows服务"
    Write-Host "  uninstall  - 卸载Windows服务"
    Write-Host ""
    Write-Host "服务选项:"
    Write-Host "  all        - 所有服务 (默认)"
    Write-Host "  web        - Web应用"
    Write-Host "  nginx      - Nginx反向代理"
    Write-Host "  redis      - Redis缓存"
    Write-Host ""
    Write-Host "示例:"
    Write-Host "  .\manage_windows.ps1 -Action status"
    Write-Host "  .\manage_windows.ps1 -Action restart -Service web"
    Write-Host "  .\manage_windows.ps1 -Action logs -Service nginx"
    Write-Host ""
}

# 检查管理员权限
function Test-Administrator {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# 切换到项目目录
function Set-ProjectDirectory {
    if (-not (Test-Path $ProjectDir)) {
        Write-Error "项目目录不存在: $ProjectDir"
        exit 1
    }
    Set-Location $ProjectDir
}

# 查看服务状态
function Get-ServiceStatus {
    Write-Step "查看服务状态..."
    
    Set-ProjectDirectory
    
    Write-Host ""
    Write-ColorOutput "=== Docker 容器状态 ===" "Yellow"
    docker-compose -f docker-compose.production.yml ps
    
    Write-Host ""
    Write-ColorOutput "=== 系统资源使用 ===" "Yellow"
    $cpu = Get-Counter "\Processor(_Total)\% Processor Time" -SampleInterval 1 -MaxSamples 1
    $memory = Get-Counter "\Memory\Available MBytes" -SampleInterval 1 -MaxSamples 1
    $cpuUsage = [math]::Round($cpu.CounterSamples.CookedValue, 2)
    $memoryAvailable = [math]::Round($memory.CounterSamples.CookedValue, 2)
    
    Write-Host "CPU 使用率: $cpuUsage%"
    Write-Host "可用内存: $memoryAvailable MB"
    
    Write-Host ""
    Write-ColorOutput "=== 磁盘使用情况 ===" "Yellow"
    Get-WmiObject -Class Win32_LogicalDisk | Where-Object {$_.DriveType -eq 3} | ForEach-Object {
        $usedPercent = [math]::Round((($_.Size - $_.FreeSpace) / $_.Size) * 100, 2)
        Write-Host "$($_.DeviceID) 使用率: $usedPercent% (可用: $([math]::Round($_.FreeSpace/1GB, 2)) GB)"
    }
    
    Write-Host ""
    Write-ColorOutput "=== 网络连接 ===" "Yellow"
    $connections = netstat -an | Select-String ":80 |:443 |:5000 " | Measure-Object
    Write-Host "活跃连接数: $($connections.Count)"
}

# 启动服务
function Start-Services {
    param([string]$ServiceType = "all")
    
    Write-Step "启动服务..."
    Set-ProjectDirectory
    
    if ($ServiceType -eq "all") {
        docker-compose -f docker-compose.production.yml up -d
    } else {
        docker-compose -f docker-compose.production.yml up -d $ServiceType
    }
    
    Write-Info "服务启动完成"
}

# 停止服务
function Stop-Services {
    param([string]$ServiceType = "all")
    
    Write-Step "停止服务..."
    Set-ProjectDirectory
    
    if ($ServiceType -eq "all") {
        docker-compose -f docker-compose.production.yml down
    } else {
        docker-compose -f docker-compose.production.yml stop $ServiceType
    }
    
    Write-Info "服务停止完成"
}

# 重启服务
function Restart-Services {
    param([string]$ServiceType = "all")
    
    Write-Step "重启服务..."
    Set-ProjectDirectory
    
    if ($ServiceType -eq "all") {
        docker-compose -f docker-compose.production.yml restart
    } else {
        docker-compose -f docker-compose.production.yml restart $ServiceType
    }
    
    Write-Info "服务重启完成"
}

# 查看日志
function Show-Logs {
    param([string]$ServiceType = "all")
    
    Write-Step "查看日志..."
    Set-ProjectDirectory
    
    if ($ServiceType -eq "all") {
        docker-compose -f docker-compose.production.yml logs -f --tail=100
    } else {
        docker-compose -f docker-compose.production.yml logs -f --tail=100 $ServiceType
    }
}

# 实时监控
function Start-Monitor {
    Write-Step "启动实时监控..."
    
    while ($true) {
        Clear-Host
        Write-ColorOutput "=== 实时监控 $(Get-Date) ===" "Blue"
        
        # 容器状态
        Write-ColorOutput "容器状态:" "Yellow"
        docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"
        
        # 系统资源
        Write-Host ""
        Write-ColorOutput "系统资源:" "Yellow"
        $cpu = Get-Counter "\Processor(_Total)\% Processor Time" -SampleInterval 1 -MaxSamples 1
        $memory = Get-WmiObject -Class Win32_OperatingSystem
        $cpuUsage = [math]::Round($cpu.CounterSamples.CookedValue, 2)
        $memoryUsed = [math]::Round((($memory.TotalVisibleMemorySize - $memory.FreePhysicalMemory) / $memory.TotalVisibleMemorySize) * 100, 2)
        
        Write-Host "CPU: $cpuUsage%"
        Write-Host "内存: $memoryUsed%"
        
        Write-Host ""
        Write-ColorOutput "按 Ctrl+C 停止监控" "Gray"
        Start-Sleep -Seconds 5
    }
}

# 备份数据
function Backup-Data {
    Write-Step "备份重要数据..."
    Set-ProjectDirectory
    
    $backupDir = "backups\$(Get-Date -Format 'yyyyMMdd_HHmmss')"
    New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
    
    # 备份数据库
    if (Test-Path "cat_dog_production.db") {
        Copy-Item "cat_dog_production.db" "$backupDir\"
        Write-Info "数据库已备份"
    }
    
    # 备份上传文件
    if (Test-Path "uploads") {
        Compress-Archive -Path "uploads\*" -DestinationPath "$backupDir\uploads.zip"
        Write-Info "上传文件已备份"
    }
    
    # 备份模型文件
    if (Test-Path "models") {
        Compress-Archive -Path "models\*" -DestinationPath "$backupDir\models.zip"
        Write-Info "模型文件已备份"
    }
    
    # 备份配置文件
    $configFiles = @(".env", "docker-compose.production.yml")
    foreach ($file in $configFiles) {
        if (Test-Path $file) {
            Copy-Item $file "$backupDir\"
        }
    }
    
    # 创建最终备份包
    $finalBackup = "backups\backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').zip"
    Compress-Archive -Path "$backupDir\*" -DestinationPath $finalBackup
    Remove-Item -Path $backupDir -Recurse -Force
    
    Write-Info "备份完成: $finalBackup"
}

# 清理日志
function Cleanup-Logs {
    Write-Step "清理日志文件..."
    Set-ProjectDirectory
    
    # 清理应用日志（保留最近7天）
    $cutoffDate = (Get-Date).AddDays(-7)
    Get-ChildItem -Path "logs" -Filter "*.log" | Where-Object {$_.LastWriteTime -lt $cutoffDate} | Remove-Item -Force
    
    # 清理 Docker 日志
    docker system prune -f
    
    Write-Info "日志清理完成"
}

# 健康检查
function Test-Health {
    Write-Step "执行健康检查..."
    Set-ProjectDirectory
    
    $healthReport = @{
        Overall = $true
        Checks = @{}
    }
    
    # 检查容器状态
    try {
        $containers = docker-compose -f docker-compose.production.yml ps --services
        foreach ($container in $containers) {
            $status = docker-compose -f docker-compose.production.yml ps $container
            if ($status -match "Up") {
                $healthReport.Checks[$container] = "✅ 运行正常"
            } else {
                $healthReport.Checks[$container] = "❌ 状态异常"
                $healthReport.Overall = $false
            }
        }
    } catch {
        $healthReport.Checks["Docker"] = "❌ Docker 服务异常"
        $healthReport.Overall = $false
    }
    
    # 检查 HTTP 服务
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:5000" -UseBasicParsing -TimeoutSec 10
        if ($response.StatusCode -eq 200) {
            $healthReport.Checks["HTTP"] = "✅ HTTP 服务正常"
        } else {
            $healthReport.Checks["HTTP"] = "❌ HTTP 状态码: $($response.StatusCode)"
            $healthReport.Overall = $false
        }
    } catch {
        $healthReport.Checks["HTTP"] = "❌ HTTP 服务无响应"
        $healthReport.Overall = $false
    }
    
    # 显示结果
    Write-Host ""
    if ($healthReport.Overall) {
        Write-ColorOutput "🎉 系统健康状态: 良好" "Green"
    } else {
        Write-ColorOutput "⚠️ 系统健康状态: 异常" "Red"
    }
    
    Write-Host ""
    Write-ColorOutput "详细检查结果:" "Yellow"
    foreach ($check in $healthReport.Checks.GetEnumerator()) {
        Write-Host "  $($check.Key): $($check.Value)"
    }
}

# 安装 Windows 服务
function Install-WindowsService {
    if (-not (Test-Administrator)) {
        Write-Error "安装 Windows 服务需要管理员权限"
        return
    }
    
    Write-Step "安装 Windows 服务..."
    
    $servicePath = "$ProjectDir\start_service.bat"
    $serviceDescription = "AI-powered cat and dog recognition web service"
    
    # 创建服务启动脚本
    @"
@echo off
cd /d "$ProjectDir"
docker-compose -f docker-compose.production.yml up -d
"@ | Out-File -FilePath $servicePath -Encoding ASCII
    
    # 创建服务
    try {
        New-Service -Name $ServiceName -DisplayName "Cat Dog Recognition Service" -Description $serviceDescription -BinaryPathName $servicePath -StartupType Automatic
        Write-Info "Windows 服务安装成功"
    } catch {
        Write-Error "Windows 服务安装失败: $($_.Exception.Message)"
    }
}

# 卸载 Windows 服务
function Uninstall-WindowsService {
    if (-not (Test-Administrator)) {
        Write-Error "卸载 Windows 服务需要管理员权限"
        return
    }
    
    Write-Step "卸载 Windows 服务..."
    
    try {
        $service = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
        if ($service) {
            Stop-Service -Name $ServiceName -Force
            Remove-Service -Name $ServiceName
            Write-Info "Windows 服务卸载成功"
        } else {
            Write-Warn "Windows 服务不存在"
        }
    } catch {
        Write-Error "Windows 服务卸载失败: $($_.Exception.Message)"
    }
}

# 主函数
function Main {
    switch ($Action.ToLower()) {
        "help" { Show-Help }
        "status" { Get-ServiceStatus }
        "start" { Start-Services -ServiceType $Service }
        "stop" { Stop-Services -ServiceType $Service }
        "restart" { Restart-Services -ServiceType $Service }
        "logs" { Show-Logs -ServiceType $Service }
        "monitor" { Start-Monitor }
        "backup" { Backup-Data }
        "cleanup" { Cleanup-Logs }
        "health" { Test-Health }
        "install" { Install-WindowsService }
        "uninstall" { Uninstall-WindowsService }
        default {
            Write-Error "未知操作: $Action"
            Show-Help
        }
    }
}

# 执行主函数
Main