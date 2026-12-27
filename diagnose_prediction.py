from backend.prediction import predict_patient
import traceback

try:
    result = predict_patient("TCGA-A2-A1FX")
    print("\nSUCCESS!")
    print(result)

except Exception:
    print("\nPREDICTION ERROR:")
    traceback.print_exc()
