"""
Universal Multi-Drive Fuzzy File Search Tool for Personal AI Assistant.
Enables cross-user, cross-drive file discovery with fuzzy matching, glob patterns,
and intelligent caching for zero-latency repeated queries.
"""

import difflib
import os
from pathlib import Path
import re
import string
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple


class FileSearchEngine:
    """
    Universal file search engine supporting:
    - Multi-drive fuzzy name matching (>85% similarity threshold)
    - Glob and regex pattern matching
    - Parallel search threads per drive
    - 5-minute intelligent cache with TTL
    - Cross-user compatibility with Path.home() and environment variables
    """

    def __init__(self):
        self._cache: Dict[str, Tuple[List[Dict[str, Any]], float]] = {}
        self._cache_ttl = 300.0  # 5 minutes
        self._lock = threading.Lock()
        self._max_workers = 4  # Parallel threads for multi-drive search

    def _get_available_drives(self) -> List[str]:
        """Detect all available drive letters on Windows."""
        drives = []
        if os.name == 'nt':
            for letter in string.ascii_uppercase:
                drive = f"{letter}:\\"
                if os.path.exists(drive):
                    drives.append(drive)
        else:
            drives = ["/"]  # Unix fallback
        return drives

    def _get_priority_search_paths(self) -> List[Path]:
        """Return high-priority search locations (user directories)."""
        priority_paths = []
        home = Path.home()

        # User directories (highest priority)
        for subdir in ["Desktop", "Documents", "Downloads", "Pictures", "Videos", "Music"]:
            path = home / subdir
            if path.exists():
                priority_paths.append(path)

        # Environment-based paths
        for env_var in ["USERPROFILE", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP"]:
            env_path = os.environ.get(env_var)
            if env_path and os.path.exists(env_path):
                priority_paths.append(Path(env_path))

        return priority_paths

    def _fuzzy_match_score(self, search_name: str, file_name: str) -> float:
        """
        Compute fuzzy match similarity score between search query and filename.
        Returns score 0.0-1.0 where 1.0 is exact match.
        """
        search_clean = search_name.lower().strip()
        file_clean = file_name.lower().strip()

        # Exact match
        if search_clean == file_clean:
            return 1.0

        # Substring match
        if search_clean in file_clean or file_clean in search_clean:
            return 0.95

        # Sequence matcher (difflib)
        return difflib.SequenceMatcher(None, search_clean, file_clean).ratio()

    def _search_directory_fuzzy(
        self,
        root_path: Path,
        search_name: str,
        max_results: int,
        min_score: float = 0.85
    ) -> List[Dict[str, Any]]:
        """
        Search a directory tree for files matching fuzzy name.
        Returns list of match dicts with path, name, score, size.
        """
        results = []
        search_name_clean = search_name.lower().strip()

        try:
            for dirpath, dirnames, filenames in os.walk(root_path):
                # Skip system directories for performance
                dirnames[:] = [d for d in dirnames if d.lower() not in {
                    '$recycle.bin', 'system volume information', 'windows',
                    'program files', 'program files (x86)', 'programdata',
                    'appdata', 'node_modules', '.git', '__pycache__'
                }]

                for filename in filenames:
                    score = self._fuzzy_match_score(search_name_clean, filename)

                    if score >= min_score:
                        filepath = Path(dirpath) / filename
                        try:
                            stat = filepath.stat()
                            results.append({
                                "path": str(filepath),
                                "name": filename,
                                "score": score,
                                "size_bytes": stat.st_size,
                                "modified": stat.st_mtime
                            })

                            # Early termination if we found enough high-quality matches
                            if len(results) >= max_results and score > 0.95:
                                return sorted(results, key=lambda x: x['score'], reverse=True)
                        except Exception:
                            continue

                # Early exit if we have enough results
                if len(results) >= max_results * 2:
                    break

        except Exception as e:
            print(f"[FileSearchEngine] Warning during search in {root_path}: {e}")

        return sorted(results, key=lambda x: x['score'], reverse=True)[:max_results]

    def _search_directory_pattern(
        self,
        root_path: Path,
        pattern: str,
        max_results: int,
        is_regex: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Search directory tree using glob pattern or regex.
        """
        results = []

        try:
            if is_regex:
                regex = re.compile(pattern, re.IGNORECASE)
                for dirpath, dirnames, filenames in os.walk(root_path):
                    # Skip system directories
                    dirnames[:] = [d for d in dirnames if d.lower() not in {
                        '$recycle.bin', 'system volume information', 'windows',
                        'program files', 'program files (x86)', 'programdata'
                    }]

                    for filename in filenames:
                        if regex.search(filename):
                            filepath = Path(dirpath) / filename
                            try:
                                stat = filepath.stat()
                                results.append({
                                    "path": str(filepath),
                                    "name": filename,
                                    "size_bytes": stat.st_size,
                                    "modified": stat.st_mtime
                                })
                                if len(results) >= max_results:
                                    return results
                            except Exception:
                                continue
            else:
                # Glob pattern matching
                for match in root_path.rglob(pattern):
                    if match.is_file():
                        try:
                            stat = match.stat()
                            results.append({
                                "path": str(match),
                                "name": match.name,
                                "size_bytes": stat.st_size,
                                "modified": stat.st_mtime
                            })
                            if len(results) >= max_results:
                                return results
                        except Exception:
                            continue
        except Exception as e:
            print(f"[FileSearchEngine] Warning during pattern search in {root_path}: {e}")

        return results[:max_results]

    def find_file_fuzzy(
        self,
        name: str,
        drives: Optional[List[str]] = None,
        max_results: int = 10,
        search_priority_only: bool = False
    ) -> Dict[str, Any]:
        """
        Search for files matching the given name with fuzzy matching.

        Args:
            name: Filename to search for (fuzzy match)
            drives: List of drive letters to search (e.g., ['C:', 'D:']). If None, searches all.
            max_results: Maximum number of results to return
            search_priority_only: If True, only search user directories (faster)

        Returns:
            Dict with success, results list, and search metadata
        """
        if not name or not name.strip():
            return {"success": False, "message": "Search name cannot be empty.", "results": []}

        cache_key = f"fuzzy:{name.lower()}:{search_priority_only}"

        # Check cache
        with self._lock:
            if cache_key in self._cache:
                cached_results, cached_time = self._cache[cache_key]
                if time.time() - cached_time < self._cache_ttl:
                    return {
                        "success": True,
                        "results": cached_results,
                        "count": len(cached_results),
                        "message": f"Found {len(cached_results)} cached matches for '{name}'.",
                        "cached": True
                    }

        # Priority search (user directories)
        all_results = []
        search_start = time.time()

        if search_priority_only:
            priority_paths = self._get_priority_search_paths()
            for path in priority_paths:
                results = self._search_directory_fuzzy(path, name, max_results)
                all_results.extend(results)
                if len(all_results) >= max_results:
                    break
        else:
            # Multi-drive parallel search
            if drives is None:
                drives = self._get_available_drives()

            # Start with priority paths, then full drives
            priority_paths = self._get_priority_search_paths()

            with ThreadPoolExecutor(max_workers=self._max_workers) as executor:
                futures = []

                # Submit priority paths first
                for path in priority_paths:
                    future = executor.submit(self._search_directory_fuzzy, path, name, max_results)
                    futures.append(future)

                # Submit full drive searches
                for drive in drives:
                    drive_path = Path(drive)
                    if drive_path.exists():
                        future = executor.submit(self._search_directory_fuzzy, drive_path, name, max_results)
                        futures.append(future)

                # Collect results as they complete
                for future in as_completed(futures, timeout=10.0):
                    try:
                        results = future.result(timeout=2.0)
                        all_results.extend(results)

                        # Early termination if we found excellent matches
                        if any(r['score'] > 0.98 for r in all_results):
                            if len(all_results) >= 3:
                                break
                    except Exception as e:
                        print(f"[FileSearchEngine] Search thread error: {e}")
                        continue

        # Deduplicate and sort by score
        seen_paths = set()
        unique_results = []
        for result in sorted(all_results, key=lambda x: x['score'], reverse=True):
            if result['path'] not in seen_paths:
                seen_paths.add(result['path'])
                unique_results.append(result)
                if len(unique_results) >= max_results:
                    break

        search_duration = time.time() - search_start

        # Cache results
        with self._lock:
            self._cache[cache_key] = (unique_results, time.time())

        if not unique_results:
            return {
                "success": False,
                "results": [],
                "count": 0,
                "message": f"No files found matching '{name}' (searched for {search_duration:.1f}s).",
                "search_duration": search_duration
            }

        return {
            "success": True,
            "results": unique_results,
            "count": len(unique_results),
            "message": f"Found {len(unique_results)} matches for '{name}' in {search_duration:.1f}s.",
            "search_duration": search_duration,
            "cached": False
        }

    def find_file_by_pattern(
        self,
        pattern: str,
        start_path: Optional[str] = None,
        max_results: int = 20,
        use_regex: bool = False
    ) -> Dict[str, Any]:
        """
        Search for files using glob pattern or regex.

        Args:
            pattern: Glob pattern (e.g., "*.pdf", "assignment*.docx") or regex
            start_path: Directory to start search from. If None, searches priority paths.
            max_results: Maximum number of results
            use_regex: If True, treat pattern as regex instead of glob

        Returns:
            Dict with success, results list, and search metadata
        """
        if not pattern or not pattern.strip():
            return {"success": False, "message": "Search pattern cannot be empty.", "results": []}

        cache_key = f"pattern:{pattern}:{start_path}:{use_regex}"

        # Check cache
        with self._lock:
            if cache_key in self._cache:
                cached_results, cached_time = self._cache[cache_key]
                if time.time() - cached_time < self._cache_ttl:
                    return {
                        "success": True,
                        "results": cached_results,
                        "count": len(cached_results),
                        "message": f"Found {len(cached_results)} cached matches for pattern '{pattern}'.",
                        "cached": True
                    }

        search_start = time.time()

        if start_path:
            search_paths = [Path(start_path).expanduser().resolve()]
        else:
            search_paths = self._get_priority_search_paths()

        all_results = []
        for path in search_paths:
            if not path.exists():
                continue
            results = self._search_directory_pattern(path, pattern, max_results, use_regex)
            all_results.extend(results)
            if len(all_results) >= max_results:
                break

        search_duration = time.time() - search_start

        # Cache results
        with self._lock:
            self._cache[cache_key] = (all_results, time.time())

        if not all_results:
            return {
                "success": False,
                "results": [],
                "count": 0,
                "message": f"No files found matching pattern '{pattern}' (searched for {search_duration:.1f}s).",
                "search_duration": search_duration
            }

        return {
            "success": True,
            "results": all_results[:max_results],
            "count": len(all_results[:max_results]),
            "message": f"Found {len(all_results[:max_results])} matches for pattern '{pattern}' in {search_duration:.1f}s.",
            "search_duration": search_duration,
            "cached": False
        }

    def clear_cache(self) -> None:
        """Clear the search result cache."""
        with self._lock:
            self._cache.clear()


# Singleton instance
file_search_engine = FileSearchEngine()
