from pathlib import Path
import sqlite3
import pandas as pd
from openpyxl.utils import get_column_letter


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )
    return df


def format_excel_sheets(excel_path: Path) -> None:
    from openpyxl import load_workbook

    wb = load_workbook(excel_path)
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        for col_idx in range(1, ws.max_column + 1):
            col_letter = get_column_letter(col_idx)
            max_len = max(
                len(str(ws.cell(row=r, column=col_idx).value or ""))
                for r in range(1, min(ws.max_row + 1, 200))
            )
            ws.column_dimensions[col_letter].width = min(max(max_len + 4, 14), 38)
    wb.save(excel_path)


def run_audit(raw_csv: Path, clean_csv: Path, db_path: Path, excel_path: Path) -> None:
    if not raw_csv.exists():
        raise FileNotFoundError(f"No se encontró el archivo crudo: {raw_csv}")

    df = pd.read_csv(raw_csv, encoding="latin1")
    df = normalize_columns(df).drop_duplicates().copy()

    for col in ["order_date", "ship_date"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    for col in ["sales", "profit", "discount", "quantity"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["sales", "profit"]).copy()
    df["discount"] = df["discount"].fillna(0.0) if "discount" in df.columns else 0.0
    df["quantity"] = df["quantity"].fillna(0).astype(int) if "quantity" in df.columns else 0

    # Reglas de auditoría
    df["flag_margen_negativo"] = df["profit"] < 0
    df["flag_descuento_alto"] = df["discount"] > 0.30
    df["margen_pct"] = (df["profit"] / df["sales"].replace(0, pd.NA)).astype(float)
    df["flag_margen_critico"] = (df["margen_pct"] < 0.05) & (df["discount"] > 0.15)

    df["fuga_estimada"] = df["profit"].apply(lambda x: round(abs(float(x)), 2) if x < 0 else 0.0)
    df["alerta_auditoria"] = (
        df["flag_margen_negativo"]
        | df["flag_descuento_alto"]
        | df["flag_margen_critico"]
    )

    # Guardar CSV limpio y SQLite
    clean_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_csv, index=False)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    df_sql = df.copy()
    for bcol in ["flag_margen_negativo", "flag_descuento_alto", "flag_margen_critico", "alerta_auditoria"]:
        df_sql[bcol] = df_sql[bcol].astype(int)

    with sqlite3.connect(db_path) as conn:
        df_sql.to_sql("orders_audit", conn, if_exists="replace", index=False)

    # 1. Hoja KPIs ejecutivos
    total_ventas = float(df["sales"].sum())
    total_utilidad = float(df["profit"].sum())
    total_fuga = float(df["fuga_estimada"].sum())
    total_alertas = int(df["alerta_auditoria"].sum())

    kpis = pd.DataFrame(
        [
            {"indicador": "Total registros auditados", "valor": int(len(df))},
            {"indicador": "Ventas totales ($)", "valor": round(total_ventas, 2)},
            {"indicador": "Utilidad neta ($)", "valor": round(total_utilidad, 2)},
            {"indicador": "Fuga estimada por margen negativo ($)", "valor": round(total_fuga, 2)},
            {"indicador": "Fuga sobre ventas (%)", "valor": round(100.0 * total_fuga / total_ventas, 2) if total_ventas else 0.0},
            {"indicador": "Total líneas con alerta", "valor": total_alertas},
            {"indicador": "% líneas con alerta", "valor": round(100.0 * total_alertas / len(df), 2) if len(df) else 0.0},
        ]
    )

    # 2. Hoja resumen por región y categoría
    group_cols = [c for c in ["region", "category"] if c in df.columns]
    resumen_rc = (
        df.groupby(group_cols, as_index=False)
        .agg(
            lineas=("sales", "count"),
            unidades=("quantity", "sum"),
            ventas_totales=("sales", "sum"),
            utilidad_neta=("profit", "sum"),
            fuga_estimada=("fuga_estimada", "sum"),
            alertas=("alerta_auditoria", "sum"),
        )
        .sort_values("fuga_estimada", ascending=False)
    )
    for col in ["ventas_totales", "utilidad_neta", "fuga_estimada"]:
        resumen_rc[col] = resumen_rc[col].round(2)

    # 3. Hoja resumen por subcategoría
    resumen_sub = (
        df.groupby(["category", "sub_category"], as_index=False)
        .agg(
            lineas=("sales", "count"),
            ventas_totales=("sales", "sum"),
            utilidad_neta=("profit", "sum"),
            fuga_estimada=("fuga_estimada", "sum"),
            alertas=("alerta_auditoria", "sum"),
        )
        .sort_values("fuga_estimada", ascending=False)
    )
    for col in ["ventas_totales", "utilidad_neta", "fuga_estimada"]:
        resumen_sub[col] = resumen_sub[col].round(2)

    # 4. Hoja detalle de alertas
    alertas_df = df[df["alerta_auditoria"]].sort_values("fuga_estimada", ascending=False).copy()
    for col in ["sales", "profit", "margen_pct"]:
        if col in alertas_df.columns:
            alertas_df[col] = alertas_df[col].round(4 if col == "margen_pct" else 2)

    excel_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        kpis.to_excel(writer, sheet_name="KPIs_Ejecutivos", index=False)
        resumen_rc.to_excel(writer, sheet_name="Fugas_Region_Categoria", index=False)
        resumen_sub.to_excel(writer, sheet_name="Fugas_Subcategoria", index=False)
        alertas_df.to_excel(writer, sheet_name="Detalle_Alertas", index=False)

    format_excel_sheets(excel_path)
    print(f"Auditoría completada -> {excel_path}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    run_audit(
        raw_csv=root / "data" / "raw" / "superstore.csv",
        clean_csv=root / "data" / "processed" / "orders_clean.csv",
        db_path=root / "data" / "processed" / "audit.db",
        excel_path=root / "reports" / "reporte_auditoria.xlsx",
    )