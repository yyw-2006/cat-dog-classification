# =================================================================
# 猫狗识别系统 - Windows to Ubuntu 文件传输脚本
# =================================================================

param(
    [Parameter(Mandatory=$true)]
    [string]$ServerIP,
    
    [Parameter(Mandatory=$false)]
    [string]$Username = "ubuntu",
    
    [Parameter(Mandatory=$false)]
    [string]$RemoteDir = "/data/cat-dog-project"
)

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

Write-Host ""
Write-ColorOutput "=================================================================" "Blue"
Write-ColorOutput "     猫狗识别系统 Windows to Ubuntu 文件传输工具" "Blue"
Write-ColorOutput "=================================================================" "Blue"
Write-Host ""
Write-Info "目标服务器: $Username@$ServerIP"
Write-Info "远程目录: $RemoteDir"
Write-Host ""

# 检查必要文件
function Test-RequiredFiles {
    Write-Info "检查必要文件..."
    
    $missingFiles = @()
    
    if (-not (Test-Path "run.py")) { $missingFiles += "run.py" }
    if (-not (Test-Path "requirements.txt")) { $missingFiles += "requirements.txt" }
    if (-not (Test-Path "app")) { $missingFiles += "app/" }
    if (-not (Test-Path "ml")) { $missingFiles += "ml/" }
    if (-not (Test-Path "config")) { $missingFiles += "config/" }
    if (-not (Test-Path "templates")) { $missingFiles += "templates/" }
    
    if ($missingFiles.Count -gt 0) {
        Write-Error "缺少必要文件: $($missingFiles -join ', ')"
        exit 1
    }
    
    Write-Info "文件检查通过"
}

# 检查SSH工具
function Test-SSHTools {
    Write-Info "检查SSH工具..."
    
    # 检查是否有scp命令
    try {
        $null = Get-Command scp -ErrorAction Stop
        Write-Info "找到scp命令"
        return "scp"
    }
    catch {
        Write-Warn "未找到scp命令"
    }
    
    # 检查是否有pscp命令（PuTTY）
    try {
        $null = Get-Command pscp -ErrorAction Stop
        Write-Info "找到pscp命令（PuTTY）"
        return "pscp"
    }
    catch {
        Write-Warn "未找到pscp命令"
    }
    
    Write-Error "未找到可用的SSH传输工具"
    Write-Info "请安装以下工具之一："
    Write-Info "1. Git for Windows (包含SSH工具)"
    Write-Info "2. PuTTY (包含pscp)"
    Write-Info "3. OpenSSH for Windows"
    exit 1
}

# 创建部署包
function New-DeploymentPackage {
    Write-Info "创建部署包..."
    
    $tempDir = [System.IO.Path]::GetTempPath()
    $packageDir = Join-Path $tempDir "cat-dog-project-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    
    New-Item -ItemType Directory -Path $packageDir -Force | Out-Null
    
    # 复制核心文件
    Write-Info "打包核心文件..."
    
    # Flask应用核心
    Copy-Item -Path "app" -Destination $packageDir -Recurse -Force
    Copy-Item -Path "ml" -Destination $packageDir -Recurse -Force
    Copy-Item -Path "config" -Destination $packageDir -Recurse -Force
    Copy-Item -Path "templates" -Destination $packageDir -Recurse -Force
    
    # 模型文件（如果存在）
    if (Test-Path "models") {
        Copy-Item -Path "models" -Destination $packageDir -Recurse -Force
    }
    
    # 核心文件
    Copy-Item -Path "run.py" -Destination $packageDir
    Copy-Item -Path "requirements.txt" -Destination $packageDir
    if (Test-Path ".env") {
        Copy-Item -Path ".env" -Destination $packageDir
    }
    if (Test-Path "init_db.py") {
        Copy-Item -Path "init_db.py" -Destination $packageDir
    }
    
    # 部署脚本
    Copy-Item -Path "deploy_ubuntu.sh" -Destination $packageDir
    Copy-Item -Path "manage_ubuntu.sh" -Destination $packageDir
    
    Write-Info "部署包创建完成: $packageDir"
    
    # 计算包大小
    $size = (Get-ChildItem $packageDir -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB
    Write-Info "包大小: $([math]::Round($size, 2)) MB"
    
    return $packageDir
}

# 使用SCP传输文件
function Copy-WithSCP {
    param(
        [string]$PackageDir
    )
    
    Write-Info "使用SCP传输文件..."
    
    try {
        # 在服务器上创建目录
        ssh "$Username@$ServerIP" "mkdir -p $RemoteDir"
        
        # 传输文件
        scp -r "$PackageDir/*" "$Username@${ServerIP}:$RemoteDir/"
        
        if ($LASTEXITCODE -eq 0) {
            Write-Info "文件传输成功"
            return $true
        }
        else {
            Write-Error "文件传输失败"
            return $false
        }
    }
    catch {
        Write-Error "SCP传输过程中出现错误: $($_.Exception.Message)"
        return $false
    }
}

# 使用PSCP传输文件
function Copy-WithPSCP {
    param(
        [string]$PackageDir
    )
    
    Write-Info "使用PSCP（PuTTY）传输文件..."
    
    try {
        # 创建远程目录
        plink "$Username@$ServerIP" "mkdir -p $RemoteDir"
        
        # 传输文件
        pscp -r "$PackageDir\*" "$Username@${ServerIP}:$RemoteDir/"
        
        if ($LASTEXITCODE -eq 0) {
            Write-Info "文件传输成功"
            return $true
        }
        else {
            Write-Error "文件传输失败"
            return $false
        }
    }
    catch {
        Write-Error "PSCP传输过程中出现错误: $($_.Exception.Message)"
        return $false
    }
}

# 在服务器上执行部署
function Invoke-RemoteDeployment {
    Write-Info "在服务器上执行部署..."
    
    $deployScript = @"
cd $RemoteDir
chmod +x deploy_ubuntu.sh manage_ubuntu.sh
echo '开始在服务器上部署...'
./deploy_ubuntu.sh
"@
    
    try {
        # 使用SSH执行远程命令
        ssh "$Username@$ServerIP" $deployScript
    }
    catch {
        Write-Error "远程部署执行失败: $($_.Exception.Message)"
    }
}

# 清理临时文件
function Remove-TempFiles {
    param([string]$PackageDir)
    
    if (Test-Path $PackageDir) {
        Remove-Item -Path $PackageDir -Recurse -Force
        Write-Info "清理临时文件完成"
    }
}

# 主函数
function Main {
    $packageDir = $null
    
    try {
        Test-RequiredFiles
        
        $sshTool = Test-SSHTools
        
        $packageDir = New-DeploymentPackage
        
        $success = $false
        
        switch ($sshTool) {
            "scp" {
                $success = Copy-WithSCP -PackageDir $packageDir
            }
            "pscp" {
                $success = Copy-WithPSCP -PackageDir $packageDir
            }
            default {
                Write-Error "不支持的传输工具: $sshTool"
                exit 1
            }
        }
        
        if ($success) {
            Write-Host ""
            Write-ColorOutput "==================================" "Green"
            Write-ColorOutput "文件传输完成！" "Green"
            Write-ColorOutput "==================================" "Green"
            Write-Host ""
            Write-Info "远程文件位置: $Username@${ServerIP}:$RemoteDir"
            Write-Host ""
            Write-Info "下一步："
            Write-Info "1. 登录服务器: ssh $Username@$ServerIP"
            Write-Info "2. 进入目录: cd $RemoteDir"
            Write-Info "3. 执行部署: ./deploy_ubuntu.sh"
            Write-Host ""
            
            $autoDeployChoice = Read-Host "是否立即在服务器上执行部署？(y/N)"
            if ($autoDeployChoice -eq 'y' -or $autoDeployChoice -eq 'Y') {
                Invoke-RemoteDeployment
            }
        }
    }
    catch {
        Write-Error "执行过程中出现错误: $($_.Exception.Message)"
    }
    finally {
        if ($packageDir) {
            Remove-TempFiles -PackageDir $packageDir
        }
    }
}

# 检查参数
if (-not $ServerIP) {
    Write-Error "请提供服务器IP地址"
    Write-Host "使用方法: .\Copy-ToUbuntu.ps1 -ServerIP [IP地址] [-Username [用户名]]"
    Write-Host "示例: .\Copy-ToUbuntu.ps1 -ServerIP 192.168.1.100 -Username ubuntu"
    exit 1
}

# 执行主函数
Main