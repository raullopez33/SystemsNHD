import pandas as pd
from io import BytesIO

def to_excel(df_dict):
    """
    Convert multiple DataFrames into a single Excel file (with multiple sheets).
    df_dict should be a dict: { "SheetName": DataFrame }
    """
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        for sheet, df in df_dict.items():
            df.to_excel(writer, index=False, sheet_name=sheet)

            # Auto-adjust column width
            worksheet = writer.sheets[sheet]
            for i, col in enumerate(df.columns):
                col_width = max(df[col].astype(str).map(len).max(), len(col)) + 2
                worksheet.set_column(i, i, col_width)

    return output.getvalue()
