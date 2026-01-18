"""Проверка всех листов в Excel файле"""
import pandas as pd
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

try:
    # Получить все листы
    xl_file = pd.ExcelFile(file_path)
    sheets = xl_file.sheet_names
    
    print("Листы в файле 'Финмодель JOIS.xlsx':")
    print("=" * 60)
    for i, sheet in enumerate(sheets):
        print(f"{i+1}. {sheet}")
    
    print()
    print("=" * 60)
    print("ПРОВЕРКА КАЖДОГО ЛИСТА:")
    print("=" * 60)
    
    for sheet in sheets:
        print(f"\nЛист: {sheet}")
        df = pd.read_excel(file_path, sheet_name=sheet, header=None)
        print(f"  Размер: {df.shape[0]} rows x {df.shape[1]} columns")
        
        # Ищем числа 28533888450 или 38246356734
        target_numbers = [28533888450, 38246356734, 28533888, 38246356, 9665468244]
        
        found_anything = False
        for idx, row in df.iterrows():
            for col_idx, val in enumerate(row):
                if pd.notna(val) and isinstance(val, (int, float)):
                    for target in target_numbers:
                        if abs(val - target) < 1000:
                            print(f"    НАЙДЕНО! Row {idx}, Col {col_idx}: {val:,.0f}")
                            found_anything = True
        
        if not found_anything:
            # Показать примеры данных
            print("    Примеры данных (первые 5 строк, 3 столбца):")
            for i in range(min(5, len(df))):
                sample = df.iloc[i, :3].tolist()
                print(f"      Row {i}: {[str(v)[:20] for v in sample]}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

