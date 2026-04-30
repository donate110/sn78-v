#!/usr/bin/env python3
"""
Pre-deployment validation script.
Checks all requirements before deploying to Chutes.
"""
import sys
from pathlib import Path


def check_file(path: str, required: bool = True) -> bool:
    """Check if file exists."""
    p = Path(path)
    if p.exists():
        size = p.stat().st_size
        print(f"✅ {path} ({size:,} bytes)")
        return True
    else:
        status = "❌" if required else "⚠️ "
        print(f"{status} {path} - {'MISSING (required)' if required else 'missing (optional)'}")
        return not required


def check_env_var(name: str) -> bool:
    """Check if environment variable is set."""
    import os
    value = os.environ.get(name)
    if value:
        # Mask sensitive parts
        if len(value) > 20:
            display = value[:10] + "..." + value[-10:]
        else:
            display = value
        print(f"✅ {name}={display}")
        return True
    else:
        print(f"❌ {name} - NOT SET")
        return False


def check_chute_name_valid(name: str) -> bool:
    """Check if chute name contains 'vocence'."""
    if "vocence" in name.lower():
        print(f"✅ Chute name contains 'vocence': {name}")
        return True
    else:
        print(f"❌ Chute name must contain 'vocence' (case-insensitive): {name}")
        return False


def check_imports():
    """Check if required Python packages are installed."""
    print("\n📦 Checking Python packages...")
    
    packages = {
        "chutes": "Chutes SDK (deployment)",
        "torch": "PyTorch (TTS model)",
        "omnivoice": "OmniVoice model",
        "numpy": "Numerical arrays",
        "soundfile": "Audio I/O",
        "yaml": "Config parsing (PyYAML)",
        "huggingface_hub": "HF Hub (download)",
    }
    
    all_ok = True
    for pkg, desc in packages.items():
        try:
            if pkg == "yaml":
                __import__("yaml")
            else:
                __import__(pkg)
            print(f"✅ {pkg} - {desc}")
        except ImportError:
            print(f"❌ {pkg} - {desc} - NOT INSTALLED")
            all_ok = False
    
    return all_ok


def main():
    print("=" * 60)
    print("Vocence Miner Pre-Deployment Validation")
    print("=" * 60)
    
    # Check required files
    print("\n📁 Checking required files...")
    files_ok = all([
        check_file("miner.py", required=True),
        check_file("chute_config.yml", required=True),
        check_file("vocence_config.yaml", required=False),
        check_file("requirements.txt", required=False),
        check_file("README.md", required=False),
        check_file("vocence_chute.py", required=True),
    ])
    
    # Check environment variables
    print("\n🔧 Checking environment variables...")
    import os
    env_ok = all([
        check_env_var("VOCENCE_HF_REPO"),
        check_env_var("VOCENCE_HF_REVISION"),
        check_env_var("VOCENCE_CHUTES_USER"),
        check_env_var("VOCENCE_CHUTE_NAME"),
    ])
    
    # Validate chute name
    print("\n✏️  Validating chute name...")
    chute_name = os.environ.get("VOCENCE_CHUTE_NAME", "")
    name_ok = check_chute_name_valid(chute_name) if chute_name else False
    
    # Check Python packages
    packages_ok = check_imports()
    
    # Check miner.py structure
    print("\n🔍 Checking miner.py structure...")
    try:
        with open("miner.py") as f:
            content = f.read()
        
        if "class Miner" in content:
            print("✅ class Miner found")
        else:
            print("❌ class Miner not found")
            files_ok = False
        
        if "def __init__(self, path_hf_repo: Path)" in content:
            print("✅ __init__(path_hf_repo: Path) found")
        else:
            print("❌ __init__(path_hf_repo: Path) not found")
            files_ok = False
        
        if "def warmup(self)" in content:
            print("✅ warmup() found")
        else:
            print("⚠️  warmup() not found (optional but recommended)")
        
        if "def generate_wav(self, instruction: str, text: str)" in content:
            print("✅ generate_wav(instruction, text) found")
        else:
            print("❌ generate_wav(instruction, text) not found")
            files_ok = False
        
        # Check for disallowed imports
        if "from ." in content or "from .." in content:
            print("❌ Relative imports detected (not allowed)")
            files_ok = False
        else:
            print("✅ No relative imports")
            
    except FileNotFoundError:
        print("❌ miner.py not found")
        files_ok = False
    
    # Final summary
    print("\n" + "=" * 60)
    print("Validation Summary")
    print("=" * 60)
    
    all_ok = files_ok and env_ok and name_ok and packages_ok
    
    if all_ok:
        print("\n🎉 All checks passed! Ready to deploy.")
        print("\nNext steps:")
        print("1. Upload files to HuggingFace:")
        print("   huggingface-cli upload $VOCENCE_HF_REPO . --include '*.py' '*.yml' '*.yaml' '*.txt' '*.md'")
        print("\n2. Run deployment script:")
        print("   ./render_and_deploy.sh")
        print("\nOr see DEPLOY_NOW.md for detailed instructions.")
        return 0
    else:
        print("\n❌ Validation failed. Please fix the issues above.")
        print("\nSee DEPLOYMENT_FIXES.md for troubleshooting.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
