#!/usr/bin/env python3
"""
Script para analizar el modelo ML random_forest_intento4_version2.joblib
y obtener información sobre las características esperadas.
"""

import joblib
import pandas as pd
import sys
import warnings

# Suprimir advertencias de versión por ahora
warnings.filterwarnings('ignore', category=UserWarning)

def feature_engineering(*args, **kwargs):
    """
    Función stub para poder cargar modelos que fueron entrenados con esta función.
    Esta es una función placeholder que se requiere para deserializar el modelo.
    """
    # Esta función no se usará realmente, solo es necesaria para deserializar
    pass

def analyze_model_v2(model_path='random_forest_intento4_version2.joblib'):
    """Analiza el modelo ML y extrae información sobre las características."""
    
    print("=" * 80)
    print("ANÁLISIS DEL MODELO ML: random_forest_intento4_version2.joblib")
    print("=" * 80)
    
    try:
        # Cargar el modelo (necesita feature_engineering en el módulo)
        print(f"\n[INFO] Cargando modelo desde: {model_path}")
        loaded_data = joblib.load(model_path)
        print("[OK] Datos cargados exitosamente\n")
        
        # Información básica del modelo
        print("=" * 80)
        print("ESTRUCTURA DE DATOS CARGADA")
        print("=" * 80)
        print(f"Tipo: {type(loaded_data).__name__}")
        
        # Si es un diccionario, intentar obtener el modelo real
        if isinstance(loaded_data, dict):
            print(f"\n[INFO] Los datos son un diccionario con las siguientes claves:")
            for key in loaded_data.keys():
                print(f"  - {key}: {type(loaded_data[key]).__name__}")
            
            # Buscar el modelo real en el diccionario
            model = None
            possible_keys = ['model', 'classifier', 'rf', 'random_forest', 'estimator', 'pipeline']
            for key in possible_keys:
                if key in loaded_data:
                    model = loaded_data[key]
                    print(f"\n[INFO] Usando la clave '{key}' como modelo")
                    break
            
            # Si no encontramos por nombre, buscar el primer objeto que tenga método predict
            if model is None:
                for key, value in loaded_data.items():
                    if hasattr(value, 'predict'):
                        model = value
                        print(f"\n[INFO] Usando la clave '{key}' como modelo (tiene método predict)")
                        break
            
            # Si aún no encontramos, usar el primer valor que no sea string o int
            if model is None:
                for key, value in loaded_data.items():
                    if hasattr(value, '__call__') or hasattr(value, 'fit'):
                        model = value
                        print(f"\n[INFO] Usando la clave '{key}' como modelo")
                        break
            
            if model is None:
                print("\n[ERROR] No se pudo identificar el modelo en el diccionario")
                print("Contenido completo del diccionario:")
                for key, value in loaded_data.items():
                    print(f"  {key}: {value}")
                return None
        else:
            model = loaded_data
        
        print("\n" + "=" * 80)
        print("INFORMACIÓN BÁSICA DEL MODELO")
        print("=" * 80)
        print(f"Tipo de modelo: {type(model).__name__}")
        
        # Si es un Pipeline, obtener el modelo final
        if hasattr(model, 'steps') or hasattr(model, 'named_steps'):
            print("\n[INFO] El modelo es un Pipeline")
            if hasattr(model, 'named_steps'):
                print(f"Pasos del pipeline: {list(model.named_steps.keys())}")
                # Intentar obtener el modelo final
                for step_name, step_obj in model.named_steps.items():
                    if hasattr(step_obj, 'predict'):
                        model = step_obj
                        print(f"[INFO] Usando el paso '{step_name}' como modelo final")
                        break
        
        if hasattr(model, 'n_estimators'):
            print(f"Número de estimadores (árboles): {model.n_estimators}")
        if hasattr(model, 'max_depth'):
            print(f"Profundidad máxima: {model.max_depth}")
        if hasattr(model, 'random_state'):
            print(f"Random state: {model.random_state}")
        if hasattr(model, 'max_features'):
            print(f"Max features: {model.max_features}")
        
        # Obtener nombres de características esperadas
        print("\n" + "=" * 80)
        print("CARACTERÍSTICAS ESPERADAS POR EL MODELO")
        print("=" * 80)
        
        if hasattr(model, 'feature_names_in_'):
            feature_names = model.feature_names_in_
            print(f"\n[OK] El modelo tiene {len(feature_names)} características definidas:")
            print("\nOrden de las características:")
            print("-" * 80)
            for i, name in enumerate(feature_names, 1):
                print(f"{i:2d}. {name}")
            
            print(f"\n[Lista completa para copiar]:")
            print(f"[{', '.join([repr(name) for name in feature_names])}]")
            
        elif hasattr(model, 'feature_importances_'):
            # Si no tiene feature_names_in_, intentar obtener número de features
            n_features = len(model.feature_importances_)
            print(f"\n[WARN] El modelo no tiene feature_names_in_ definido")
            print(f"   Número de características: {n_features}")
            print(f"   [WARN] Necesitas especificar manualmente los nombres en el mismo orden")
            
        else:
            print("\n[ERROR] No se pudo determinar información sobre las características")
        
        # Información adicional del modelo
        print("\n" + "=" * 80)
        print("INFORMACIÓN ADICIONAL")
        print("=" * 80)
        
        if hasattr(model, 'classes_'):
            print(f"\nClases del modelo: {model.classes_}")
        
        if hasattr(model, 'feature_importances_'):
            print(f"\nNúmero de características: {len(model.feature_importances_)}")
            
            # Si tenemos nombres, mostrar importancia de cada feature
            if hasattr(model, 'feature_names_in_'):
                print("\nImportancia de características (ordenadas por importancia):")
                print("-" * 80)
                importances = list(zip(model.feature_names_in_, model.feature_importances_))
                importances.sort(key=lambda x: x[1], reverse=True)
                for name, importance in importances:
                    print(f"{name:30s}: {importance:.6f}")
            else:
                print("\nImportancia de características (sin nombres, solo índices):")
                print("-" * 80)
                for i, importance in enumerate(sorted(model.feature_importances_, reverse=True), 1):
                    print(f"Feature {i:2d}: {importance:.6f}")
        
        # Versión de scikit-learn
        import sklearn
        print(f"\nVersión de scikit-learn instalada: {sklearn.__version__}")
        print("[WARN] El modelo fue entrenado con scikit-learn 1.6.1")
        print("[WARN] Considera actualizar scikit-learn para evitar incompatibilidades")
        
        return model
        
    except FileNotFoundError:
        print(f"[ERROR] No se encontró el archivo {model_path}")
        return None
    except AttributeError as e:
        if 'feature_engineering' in str(e):
            print(f"\n[ERROR] El modelo requiere la función 'feature_engineering'")
            print(f"   Esto indica que el modelo fue entrenado con un pipeline personalizado")
            print(f"   Necesitas tener acceso al código de entrenamiento original")
            print(f"\n   Error completo: {e}")
        else:
            print(f"[ERROR] Error de atributo: {e}")
            import traceback
            traceback.print_exc()
        return None
    except Exception as e:
        print(f"[ERROR] Error al analizar el modelo: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    model_path = sys.argv[1] if len(sys.argv) > 1 else 'random_forest_intento4_version2.joblib'
    
    # Asegurar que feature_engineering esté disponible en el módulo
    import __main__
    __main__.feature_engineering = feature_engineering
    
    model = analyze_model_v2(model_path)
    
    if model:
        print("\n" + "=" * 80)
        print("[OK] ANÁLISIS COMPLETADO")
        print("=" * 80)
