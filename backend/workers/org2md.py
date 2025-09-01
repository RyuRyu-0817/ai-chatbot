from pathlib import Path
import subprocess
import sys
import json

def org2md(org_path: Path) -> str:    
    """
    orgをmarkdownにconvert
    
    Args:
        org_path(Path) : 変換対象のorgファイルのパス

    Returns: 
        md_text: pandocで変換されたMarkdownテキスト

    Raises:
        FileNotFoundError : 入力ファイルが存在しない場合        
        SystemExit : pandocが存在しない、または変換に失敗した場合
    """    
    
    org_path = org_path.expanduser().resolve()

    if not org_path.exists():
        raise FileNotFoundError(f"{org_path} が存在しません")

    try:
        out = subprocess.check_output(
            ["pandoc", "-f", "org", "-t", "markdown", str(org_path)],            
        )        
    except subprocess.CalledProcessError as e:
        msg = e.output.decode("utf-8", errors="ignore")
        print(f"[ERROR] {org_path} 変換失敗:\n{msg}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print("pandoc が見つかりません。インストールしてください。", file=sys.stderr)
        sys.exit(2)

    md_text = out.decode("utf-8")
    return md_text

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python org2md.py <orgファイルのパス> [gfm|markdown|commonmark]")
        sys.exit(1)

    org_file = Path(sys.argv[1])
    md_text = org2md(org_file)


    result = {
        "org_path": str(org_file.expanduser().resolve()),
        "markdown": md_text
    }
    print(json.dumps(result))
