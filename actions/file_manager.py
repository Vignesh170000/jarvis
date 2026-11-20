import os
from pathlib import Path
from typing import List, Dict, Any

USER_PROFILE = Path.home()
SEARCH_ROOTS = [
    USER_PROFILE / "Desktop",
    USER_PROFILE / "Documents",
    USER_PROFILE / "Downloads",
    USER_PROFILE / "Pictures",
    USER_PROFILE / "Videos"
]

def search_files(query: str, max_results: int = 10) -> List[Dict[str, Any]]:
    """Searches for files matching query in standard user directories."""
    results = []
    query_lower = query.lower()

    for root_dir in SEARCH_ROOTS:
        if not root_dir.exists():
            continue
        try:
            for item in root_dir.rglob(f"*{query_lower}*"):
                if item.is_file():
                    stat = item.stat()
                    results.append({
                        "name": item.name,
                        "path": str(item),
                        "size_kb": round(stat.st_size / 1024, 1),
                        "modified": stat.st_mtime
                    })
                    if len(results) >= max_results:
                        return results
        except PermissionError:
            continue
        except Exception:
            continue

    return results

def get_recent_downloads(count: int = 5) -> List[Dict[str, Any]]:
    """Retrieves the most recently downloaded files."""
    downloads = USER_PROFILE / "Downloads"
    if not downloads.exists():
        return []

    try:
        files = [f for f in downloads.iterdir() if f.is_file()]
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return [{"name": f.name, "path": str(f)} for f in files[:count]]
    except Exception:
        return []
