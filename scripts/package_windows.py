"""Monta o pacote distribuível sem banco, senhas ou ferramentas de desenvolvimento."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def package(destination: Path, wheels: Path, launcher: Path):
    files = [ROOT / name for name in ("Instalar.bat", "Backup.bat", "Parar.bat", "requirements.txt")]
    dist = ROOT / "frontend" / "dist"
    if not (dist / "index.html").is_file():
        raise FileNotFoundError("Compile a interface antes de empacotar.")
    files.extend((ROOT / "app").rglob("*.py"))
    files.extend(ROOT / "scripts" / name for name in ("__init__.py", "desktop.py", "local.py", "manage.py"))
    files.extend(path for path in dist.rglob("*") if path.is_file())
    dependencies = sorted(wheels.glob("*.whl"))
    if not dependencies:
        raise FileNotFoundError("Baixe previamente os wheels para Windows x64.")
    if not launcher.is_file():
        raise FileNotFoundError("Compile o inicializador FleetFlow.exe antes de empacotar.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        for path in sorted(files):
            relative = path.relative_to(ROOT).as_posix()
            if path.suffix == ".bat":
                archive.writestr(relative, path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
            else:
                archive.write(path, relative)
        archive.write(launcher, "FleetFlow.exe")
        archive.write(ROOT / "docs" / "windows.md", "LEIA-ME.md")
        for wheel in dependencies:
            archive.write(wheel, f"wheels/{wheel.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destino", type=Path)
    parser.add_argument("wheels", type=Path)
    parser.add_argument("launcher", type=Path)
    args = parser.parse_args()
    package(args.destino, args.wheels, args.launcher)
