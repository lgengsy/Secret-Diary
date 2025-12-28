$port = 8888
$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:$port/")

try {
    $listener.Start()
} catch {
    Write-Host "错误: 端口 $port 已被占用或权限不足。" -ForegroundColor Red
    pause
    exit
}

Write-Host "-------------------------------------------" -ForegroundColor Cyan
Write-Host "   秘密日记便携后台已启动! " -ForegroundColor Green
Write-Host "   正在自动打开浏览器... " -ForegroundColor Gray
Write-Host "-------------------------------------------" -ForegroundColor Cyan

# 创建图片目录
if (!(Test-Path -Path "images")) { 
    New-Item -ItemType Directory -Path "images" | Out-Null 
}

# 启动浏览器
Start-Process "http://localhost:$port/index.html"

while ($listener.IsListening) {
    try {
        $context = $listener.GetContext()
        $request = $context.Request
        $response = $context.Response

        $path = $request.Url.LocalPath
        if ($path -eq "/") { $path = "/index.html" }
        
        # 1. 处理图片上传 (POST /upload)
        if ($path -eq "/upload" -and $request.HttpMethod -eq "POST") {
            $reader = New-Object System.IO.StreamReader($request.InputStream)
            $body = $reader.ReadToEnd()
            
            # 从JSON中提取Base64图片数据 (简单匹配模式)
            if ($body -match '"image":"(data:[^"]+)"') {
                $fullData = $Matches[1]
                $base64 = $fullData -replace '^data:image\/[a-zA-Z]+;base64,', ''
                $bytes = [System.Convert]::FromBase64String($base64)
                
                $fileName = [System.Guid]::NewGuid().ToString() + ".jpg"
                $filePath = Join-Path "images" $fileName
                [System.IO.File]::WriteAllBytes($filePath, $bytes)
                
                $result = @{ url = "images/$fileName" } | ConvertTo-Json
                $buffer = [System.Text.Encoding]::UTF8.GetBytes($result)
                $response.ContentType = "application/json"
                $response.ContentLength64 = $buffer.Length
                $response.OutputStream.Write($buffer, 0, $buffer.Length)
            }
        }
        else {
            # 2. 静态文件服务 (GET)
            $localFile = Join-Path $PSScriptRoot ($path.TrimStart('/').Replace('/', '\'))
            
            if (Test-Path $localFile -PathType Leaf) {
                $ext = [System.IO.Path]::GetExtension($localFile).ToLower()
                $contentType = switch ($ext) {
                    ".html" { "text/html; charset=utf-8" }
                    ".js"   { "application/javascript" }
                    ".css"  { "text/css" }
                    ".json" { "application/json" }
                    ".png"  { "image/png" }
                    ".jpg"  { "image/jpeg" }
                    ".jpeg" { "image/jpeg" }
                    ".svg"  { "image/svg+xml" }
                    default { "application/octet-stream" }
                }
                
                $buffer = [System.IO.File]::ReadAllBytes($localFile)
                $response.ContentType = $contentType
                $response.ContentLength64 = $buffer.Length
                $response.OutputStream.Write($buffer, 0, $buffer.Length)
            }
            else {
                $response.StatusCode = 404
            }
        }
    }
    catch {
        Write-Host "请求处理异常: $_" -ForegroundColor Yellow
    }
    finally {
        if ($null -ne $response) { $response.Close() }
    }
}
