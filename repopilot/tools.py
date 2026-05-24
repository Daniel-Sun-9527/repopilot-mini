from pathlib import Path


SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".next",
}

TEXT_EXTENSIONS = {
    ".c",
    ".cc",
    ".cpp",
    ".cxx",
    ".h",
    ".hpp",
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".json",
    ".toml",
    ".yaml",
    ".yml",
    ".md",
    ".txt",
    ".cmake",
}

TEXT_FILENAMES = {
    "README",
    "README.md",
    "CMakeLists.txt",
    "Makefile",
    "Dockerfile",
    "pyproject.toml",
    "package.json",
}

MAX_FILE_SIZE_BYTES = 1_000_000


def _resolve_root(root: str = ".") -> Path:
    resolved_root = Path(root).resolve()
    if not resolved_root.exists():
        raise FileNotFoundError(f"Root not found: {root}")
    if not resolved_root.is_dir():
        raise ValueError(f"Root is not a directory: {root}")
    return resolved_root


def _resolve_within_root(path: str, root: Path) -> Path:
    target = (root / path).resolve()
    try:
        target.relative_to(root)
    except ValueError as error:
        raise ValueError(f"Refusing to access path outside project root: {path}") from error
    return target


def _is_skipped(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def _is_text_file(path: Path) -> bool:
    return path.name in TEXT_FILENAMES or path.suffix.lower() in TEXT_EXTENSIONS


def _iter_project_files(root: Path):
    for path in root.rglob("*"):
        if _is_skipped(path):
            continue
        if not path.is_file():
            continue
        if not _is_text_file(path):
            continue
        try:
            file_size = path.stat().st_size
        except OSError:
            continue
        if file_size > MAX_FILE_SIZE_BYTES:
            continue
        yield path


def list_files(path: str = ".", root: str = ".") -> list[str]:
    project_root = _resolve_root(root)
    root_path = _resolve_within_root(path, project_root)
    if not root_path.is_dir():
        raise ValueError(f"Path is not a directory: {path}")
    return [str(file.relative_to(project_root)) for file in _iter_project_files(root_path)]


def read_file(path: str, root: str = ".") -> str:
    project_root = _resolve_root(root)
    file = _resolve_within_root(path, project_root)
    if not file.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not file.is_file():
        raise ValueError(f"Path is not a file: {path}")
    if not _is_text_file(file):
        raise ValueError(f"Refusing to read non-text file: {path}")
    try:
        file_size = file.stat().st_size
    except OSError as error:
        raise ValueError(f"Unable to inspect file: {path}") from error
    if file_size > MAX_FILE_SIZE_BYTES:
        raise ValueError(f"Refusing to read file larger than {MAX_FILE_SIZE_BYTES} bytes: {path}")
    try:
        return file.read_text(encoding="utf-8", errors="ignore")
    except OSError as error:
        raise ValueError(f"Unable to read file: {path}") from error


def search_code(query: str, path: str = ".", root: str = ".") -> list[str]:
    project_root = _resolve_root(root)
    root_path = _resolve_within_root(path, project_root)
    if not root_path.is_dir():
        raise ValueError(f"Path is not a directory: {path}")
    matches = []
    for file in _iter_project_files(root_path):
        try:
            text = file.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for line_number, line in enumerate(text.splitlines(), start=1):
            if query in line:
                relative_path = file.relative_to(project_root)
                matches.append(f"{relative_path}:{line_number}: {line.strip()}")
    return matches
