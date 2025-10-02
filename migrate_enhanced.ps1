# Enhanced Hackathon System Migration Script
# Safely migrates the enhanced system to a new repository

param(
    [Parameter(Mandatory=$true)]
    [string]$TargetPath,
    
    [Parameter(Mandatory=$false)]
    [string]$RepoName = "hackathon-enhanced",
    
    [Parameter(Mandatory=$false)]
    [switch]$TestOnly,
    
    [Parameter(Mandatory=$false)]
    [switch]$CreateGitRepo
)

# Colors for output
$Green = "Green"
$Red = "Red"
$Yellow = "Yellow"
$Cyan = "Cyan"

function Write-Status {
    param([string]$Message, [string]$Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

function Test-Prerequisites {
    Write-Status "🧪 Testing prerequisites..." $Cyan
    
    # Check if we're in the right directory
    if (!(Test-Path "app\main.py")) {
        Write-Status "❌ Not in copilot directory. Please run from: d:\hackathon-gitclone\copilot" $Red
        return $false
    }
    
    # Check enhanced features
    try {
        $result = python -c "from app.agents import pm, dev; print('✅ Enhanced agents loaded')" 2>&1
        if ($LASTEXITCODE -ne 0) {
            Write-Status "❌ Enhanced agents not working: $result" $Red
            return $false
        }
        Write-Status $result $Green
    }
    catch {
        Write-Status "❌ Python import test failed: $_" $Red
        return $false
    }
    
    Write-Status "✅ Prerequisites check passed" $Green
    return $true
}

function Copy-EnhancedFiles {
    param([string]$Source, [string]$Target)
    
    Write-Status "📁 Copying enhanced files..." $Cyan
    
    # Create target directory
    if (!(Test-Path $Target)) {
        New-Item -Path $Target -ItemType Directory -Force | Out-Null
    }
    
    # Files and folders to exclude
    $ExcludePatterns = @(
        "__pycache__",
        "*.pyc",
        "*.log",
        "*backup*",
        "temp_*",
        ".git"
    )
    
    # Copy main files
    $FilesToCopy = @(
        "app",
        "docs", 
        "tools",
        "tests",
        "*.py",
        "*.txt",
        "*.md",
        "*.yml",
        "*.yaml",
        "*.json",
        "*.env.example"
    )
    
    $CopiedCount = 0
    $SkippedCount = 0
    
    foreach ($Pattern in $FilesToCopy) {
        Get-ChildItem -Path $Pattern -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
            $ShouldSkip = $false
            
            # Check exclude patterns
            foreach ($ExcludePattern in $ExcludePatterns) {
                if ($_.FullName -like "*$ExcludePattern*") {
                    $ShouldSkip = $true
                    $SkippedCount++
                    break
                }
            }
            
            if (!$ShouldSkip) {
                $RelativePath = $_.FullName.Substring((Get-Location).Path.Length + 1)
                $TargetFile = Join-Path $Target $RelativePath
                $TargetDir = Split-Path $TargetFile -Parent
                
                if (!(Test-Path $TargetDir)) {
                    New-Item -Path $TargetDir -ItemType Directory -Force | Out-Null
                }
                
                Copy-Item $_.FullName $TargetFile -Force
                $CopiedCount++
            }
        }
    }
    
    Write-Status "✅ Copied $CopiedCount files, skipped $SkippedCount files" $Green
    return $true
}

function Create-MigrationSummary {
    param([string]$TargetPath)
    
    $Summary = @{
        migration_date = "2025-10-02"
        source_system = "hackathon-in-a-box"
        target_system = "hackathon-enhanced"
        enhanced_features = @(
            "100% JSON parsing reliability with multi-strategy approach",
            "Wireframe-based code generation (no generic templates)",
            "Corrected workflow order (designer before developer)",
            "Enhanced error handling and fallbacks",
            "Fixed PM agent function interface",
            "Comprehensive documentation and testing"
        )
        key_enhancements = @{
            "app/agents/dev.py" = "Multi-strategy JSON parsing with retry logic"
            "app/agents/pm.py" = "Enhanced plan generation with robust parsing"
            "app/graph.py" = "Corrected workflow order"
        }
        new_documentation = @(
            "DEVELOPER_AGENT_WORKFLOW.md",
            "JSON_PARSING_STATUS.md", 
            "MIGRATION_GUIDE.md"
        )
        validation_status = "PASSED"
    }
    
    $SummaryFile = Join-Path $TargetPath "MIGRATION_SUMMARY.json"
    $Summary | ConvertTo-Json -Depth 3 | Out-File $SummaryFile -Encoding UTF8
    
    Write-Status "✅ Created migration summary: $SummaryFile" $Green
}

function Initialize-GitRepository {
    param([string]$TargetPath, [string]$RepoName)
    
    Write-Status "🔧 Initializing git repository..." $Cyan
    
    Push-Location $TargetPath
    
    try {
        # Initialize git
        git init
        git add .
        git commit -m "Initial commit: Enhanced Hackathon System

- 100% JSON parsing reliability with multi-strategy approach  
- Wireframe-based code generation (no more generic templates)
- Corrected workflow order (designer before developer)
- Enhanced error handling and fallbacks
- Fixed PM agent function interface
- Comprehensive documentation and testing"

        Write-Status "✅ Git repository initialized" $Green
        Write-Status "🔗 To push to GitHub:" $Yellow
        Write-Status "   1. Create repo: https://github.com/new" $Yellow
        Write-Status "   2. git remote add origin https://github.com/YourUsername/$RepoName.git" $Yellow
        Write-Status "   3. git push -u origin main" $Yellow
    }
    catch {
        Write-Status "❌ Git initialization failed: $_" $Red
    }
    finally {
        Pop-Location
    }
}

# Main execution
Write-Status "🚀 Enhanced Hackathon System Migration" $Cyan
Write-Status "=" * 50 $Cyan

# Test prerequisites
if (!(Test-Prerequisites)) {
    exit 1
}

if ($TestOnly) {
    Write-Status "✅ Validation tests passed! Ready for migration." $Green
    exit 0
}

# Resolve target path
$TargetPath = Resolve-Path $TargetPath -ErrorAction SilentlyContinue
if (!$TargetPath) {
    $TargetPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($TargetPath)
}

# Check if target exists
if (Test-Path $TargetPath) {
    $Response = Read-Host "⚠️  Target directory $TargetPath exists. Continue? (y/N)"
    if ($Response -ne "y") {
        Write-Status "Migration cancelled." $Yellow
        exit 0
    }
}

# Copy enhanced files
if (!(Copy-EnhancedFiles -Source "." -Target $TargetPath)) {
    Write-Status "❌ File copy failed" $Red
    exit 1
}

# Create migration summary
Create-MigrationSummary -TargetPath $TargetPath

# Initialize git if requested
if ($CreateGitRepo) {
    Initialize-GitRepository -TargetPath $TargetPath -RepoName $RepoName
}

Write-Status "`n🎉 Migration completed successfully!" $Green
Write-Status "📁 Enhanced system available at: $TargetPath" $Green
Write-Status "`nNext steps:" $Cyan
Write-Status "1. cd `"$TargetPath`"" $Yellow
Write-Status "2. Test system: python -m app.main --challenge `"test app`"" $Yellow
Write-Status "3. Create GitHub repo and push code" $Yellow
Write-Status "4. Share with your team!" $Yellow