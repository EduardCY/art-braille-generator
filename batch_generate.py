import os
import subprocess
from pathlib import Path

# Configuración
SOURCE_DIR = Path("images")
SCRIPT_PATH = Path("img2braille/script.py")
WIDTHS = [30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150]
EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}

def main():
    if not SOURCE_DIR.exists():
        print(f"Error: La carpeta '{SOURCE_DIR}' no existe.")
        return

    # Buscar imágenes
    images = [
        f for f in SOURCE_DIR.iterdir() 
        if f.is_file() and f.suffix.lower() in EXTENSIONS
    ]

    print(f"Encontradas {len(images)} imágenes.")

    for img_path in images:
        print(f"Procesando: {img_path.name}")
        
        # Crear estructura de carpetas: images/nombre_imagen/
        base_name = img_path.stem
        output_dir = SOURCE_DIR / base_name
        
        folders = {
            "color": output_dir / "color",
            "bw": output_dir / "bw",
            "bw_inverted": output_dir / "bw_inverted"
        }

        for folder in folders.values():
            folder.mkdir(parents=True, exist_ok=True)

        for width in WIDTHS:
            # Definir comandos y salidas para cada variante
            
            # 1. Color (htmlall)
            out_color = folders["color"] / f"{base_name}_w{width}.html"
            cmd_color = [
                "python", str(SCRIPT_PATH),
                str(img_path),
                "--dither",
                "--color", "htmlall",
                "--width", str(width),
                "-o", str(out_color)
            ]

            # 2. BW (Standard - Light is Dot)
            out_bw = folders["bw"] / f"{base_name}_w{width}.html"
            cmd_bw = [
                "python", str(SCRIPT_PATH),
                str(img_path),
                "--dither",
                "--width", str(width),
                "-o", str(out_bw)
            ]

            # 3. BW Inverted (Dark is Dot - --noinvert)
            out_bw_inv = folders["bw_inverted"] / f"{base_name}_w{width}.html"
            cmd_bw_inv = [
                "python", str(SCRIPT_PATH),
                str(img_path),
                "--dither",
                "--noinvert",
                "--width", str(width),
                "-o", str(out_bw_inv)
            ]

            tasks = [
                (out_color, cmd_color, "Color"),
                (out_bw, cmd_bw, "BW"),
                (out_bw_inv, cmd_bw_inv, "BW Inverted")
            ]

            for output_file, cmd, label in tasks:
                if output_file.exists():
                    # print(f"  [Skip] {label} w{width} ya existe.")
                    continue
                
                print(f"  [Generando] {label} w{width}...")
                try:
                    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                except subprocess.CalledProcessError as e:
                    print(f"Error generando {output_file}: {e}")

if __name__ == "__main__":
    main()
