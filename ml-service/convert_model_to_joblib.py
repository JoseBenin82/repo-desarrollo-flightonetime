#!/usr/bin/env python3
"""
Script para convertir/re-guardar un modelo usando joblib.
Útil si el modelo original fue guardado con pickle estándar.
"""

import joblib
import pickle
import sys
import os

def convert_model_to_joblib(input_path: str, output_path: str, compression: int = 3):
    """
    Convierte un modelo de pickle a formato joblib optimizado.
    
    Args:
        input_path: Ruta al archivo .pkl original
        output_path: Ruta donde guardar el nuevo archivo .pkl con joblib
        compression: Nivel de compresión (0-9, donde 0=sin compresión, 9=máxima)
    """
    
    print(f"[INFO] Cargando modelo desde: {input_path}")
    
    try:
        # Intentar cargar con joblib primero (recomendado)
        try:
            model = joblib.load(input_path)
            print("[OK] Modelo cargado exitosamente con joblib")
            was_joblib = True
        except Exception as e1:
            print(f"[INFO] No se pudo cargar con joblib, intentando con pickle: {e1}")
            # Si falla, intentar con pickle estándar
            try:
                with open(input_path, 'rb') as f:
                    model = pickle.load(f)
                print("[OK] Modelo cargado exitosamente con pickle")
                was_joblib = False
            except Exception as e2:
                print(f"[ERROR] No se pudo cargar el modelo: {e2}")
                return False
        
        # Verificar que es un modelo válido
        if not hasattr(model, 'predict'):
            print("[ERROR] El archivo no parece ser un modelo de scikit-learn")
            return False
        
        print(f"[INFO] Tipo de modelo: {type(model).__name__}")
        
        # Guardar con joblib (optimizado)
        print(f"[INFO] Guardando modelo con joblib en: {output_path}")
        print(f"[INFO] Compresión: nivel {compression}")
        
        joblib.dump(model, output_path, compress=compression)
        
        # Verificar tamaño de archivos
        original_size = os.path.getsize(input_path) / (1024 * 1024)  # MB
        new_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
        
        print(f"\n[RESULTADO]")
        print(f"  Original: {original_size:.2f} MB")
        print(f"  Nuevo:    {new_size:.2f} MB")
        print(f"  Reducción: {((original_size - new_size) / original_size * 100):.1f}%")
        print(f"\n[OK] Modelo convertido exitosamente")
        
        if was_joblib:
            print("[INFO] El modelo original ya usaba joblib, solo se optimizó la compresión")
        else:
            print("[INFO] El modelo fue convertido de pickle a joblib")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error durante la conversión: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python convert_model_to_joblib.py <modelo_entrada.pkl> <modelo_salida.pkl> [compresion]")
        print("\nEjemplo:")
        print("  python convert_model_to_joblib.py random_forest_v1.pkl random_forest_v1_joblib.pkl 3")
        print("\nNiveles de compresión:")
        print("  0: Sin compresión (más rápido, archivo grande)")
        print("  3: Balanceado (recomendado)")
        print("  9: Máxima compresión (más lento, archivo pequeño)")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    compression = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    
    if not os.path.exists(input_file):
        print(f"[ERROR] No se encontró el archivo: {input_file}")
        sys.exit(1)
    
    success = convert_model_to_joblib(input_file, output_file, compression)
    sys.exit(0 if success else 1)
