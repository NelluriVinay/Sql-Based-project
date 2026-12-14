"""Start the local MySQL 8.4 server on 127.0.0.1:3306."""

from pathlib import Path
import os
import subprocess
import sys


def find_mysqld():
    """Locate mysqld.exe from PATH or local MySQL84 installation."""
    local_app_data = Path(os.environ.get("LOCALAPPDATA", ""))
    candidate = (
        local_app_data
        / "MySQL84"
        / "SourceDir"
        / "PFiles64"
        / "MySQL"
        / "MySQL Server 8.4"
        / "bin"
        / "mysqld.exe"
    )
    if candidate.exists():
        return candidate

    prog_files = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
    for p in prog_files.glob("MySQL/MySQL Server */bin/mysqld.exe"):
        return p

    return None


def main():
    mysqld = find_mysqld()
    if not mysqld:
        print("Error: mysqld.exe not found.", file=sys.stderr)
        sys.exit(1)

    basedir = mysqld.parent.parent
    datadir = Path(os.environ.get("LOCALAPPDATA", "")) / "MySQL84" / "data"
    datadir.mkdir(parents=True, exist_ok=True)

    if not (datadir / "mysql").exists():
        print(f"Initializing MySQL data directory at {datadir}...")
        subprocess.run(
            [
                str(mysqld),
                "--initialize-insecure",
                f"--basedir={basedir}",
                f"--datadir={datadir}",
            ],
            check=True,
        )

    print(f"Starting MySQL Server ({mysqld}) on 127.0.0.1:3306...")
    proc = subprocess.run(
        [
            str(mysqld),
            f"--basedir={basedir}",
            f"--datadir={datadir}",
            "--port=3306",
            "--bind-address=127.0.0.1",
            "--console",
        ],
        cwd=str(basedir),
    )
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
