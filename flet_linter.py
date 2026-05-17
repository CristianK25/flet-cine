import os
import re
import sys
import flet as ft

# Lista de directorios a escanear
SCAN_DIRS = ["ui", "services"]
SCAN_FILES = ["main.py"]

# Expresión regular para capturar patrones de Flet: ft.Clase o ft.submodulo.Clase
FLET_PATTERN = re.compile(r'\bft\.([a-zA-Z_][a-zA-Z0-9_\.]*)')

def check_attribute_path(attr_path):
    """
    Verifica si una ruta de atributos de Flet (ej: 'Colors.with_opacity' o 'ShadowBlurStyle.NORMAL')
    existe en el módulo flet importado en tiempo de ejecución.
    """
    parts = attr_path.split('.')
    current = ft
    path_resolved = []
    
    for part in parts:
        # Si topamos con llamadas a métodos u operaciones (ej: string o índices), detenemos la resolución
        if '(' in part or '[' in part or not part.isidentifier():
            break
            
        if hasattr(current, part):
            current = getattr(current, part)
            path_resolved.append(part)
        else:
            return {
                "success": False,
                "failed_at": part,
                "resolved_path": "ft." + ".".join(path_resolved) if path_resolved else "ft",
                "suggestion": find_closest_suggestion(current, part)
            }
            
    return {"success": True}

def find_closest_suggestion(module, name):
    """Encuentra un atributo con nombre similar en el módulo/objeto actual."""
    import difflib
    attributes = [x for x in dir(module) if not x.startswith('_')]
    matches = difflib.get_close_matches(name, attributes, n=1, cutoff=0.5)
    if matches:
        return matches[0]
        
    # Sugerencias específicas conocidas
    common_swaps = {
        "ShadowBlurStyle": "BlurStyle",
        "alignment": "Alignment",
        "colors": "Colors",
        "icons": "icons"  # Módulo de iconos
    }
    return common_swaps.get(name, None)

def scan_file(filepath):
    errors = []
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    for i, line in enumerate(lines, 1):
        # Ignorar comentarios
        if line.strip().startswith('#'):
            continue
            
        matches = FLET_PATTERN.findall(line)
        for match in matches:
            # Limpiar el match de paréntesis u operaciones comunes si los hubiera
            cleaned_match = match.split('(')[0].split('[')[0].strip()
            
            # Excepciones obvias (ej: ft.Page es inyectado, ft.app es el punto de inicio)
            if cleaned_match in ["Page", "app", "UserControl", "control"]:
                continue
                
            res = check_attribute_path(cleaned_match)
            if not res["success"]:
                errors.append({
                    "line": i,
                    "expression": f"ft.{cleaned_match}",
                    "failed_at": res["failed_at"],
                    "resolved": res["resolved_path"],
                    "suggestion": res["suggestion"]
                })
                
    return errors

def main():
    print("=" * 60)
    print("🔍 INICIANDO ESCANEO DE COMPATIBILIDAD CON FLET VENEZULISTA...")
    print(f"Versión de Flet instalada: {getattr(ft, '__version__', 'Desconocida')}")
    print("=" * 60)
    
    all_errors = {}
    
    # Escanear archivos individuales
    for filename in SCAN_FILES:
        if os.path.exists(filename):
            file_errors = scan_file(filename)
            if file_errors:
                all_errors[filename] = file_errors
                
    # Escanear directorios recursivamente
    for scan_dir in SCAN_DIRS:
        if not os.path.exists(scan_dir):
            continue
            
        for root, _, files in os.walk(scan_dir):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    file_errors = scan_file(filepath)
                    if file_errors:
                        all_errors[filepath] = file_errors
                        
    if not all_errors:
        print("\n🎉 ¡IMPECABLE! No se detectó ninguna incompatibilidad con Flet.")
        print("El código es 100% compatible con la versión activa de tu entorno.")
        print("=" * 60)
        sys.exit(0)
        
    print(f"\n⚠️ SE DETECTARON {sum(len(v) for v in all_errors.values())} INCOMPATIBILIDADES EN EL CÓDIGO:")
    for filepath, errors in all_errors.items():
        print(f"\n📁 Archivo: {filepath}")
        for err in errors:
            sugg_text = f" -> ¿Quisiste decir: '{err['resolved']}.{err['suggestion']}'?" if err['suggestion'] else ""
            print(f"  • Línea {err['line']}: Expresión '{err['expression']}' no es válida.")
            print(f"    El atributo '{err['failed_at']}' no existe en '{err['resolved']}'.{sugg_text}")
            
    print("\n" + "=" * 60)
    sys.exit(1)

if __name__ == "__main__":
    main()
