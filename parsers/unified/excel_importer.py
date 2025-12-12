import pandas as pd
from parsers.unified.normalize import normalize_table
from config.logger import logger


class ExcelImporter:
    def parse(self, path: str) -> dict:
        """
        Parse an Excel file into unified format.
        Cleans up empty columns and rows, and extracts structured tables.
        """
        logger.info(f"Parsing Excel file: {path}")
        df = pd.read_excel(path)

        df = self._clean_dataframe(df)
        
        if df.empty:
            return {"tables": []}
        
        tables = self._extract_tables(df)
        return {"tables": tables}

    @staticmethod
    def _clean_dataframe(df):
        """Remove completely empty columns and rows"""
        df = df.dropna(axis=1, how='all')
        df = df.dropna(axis=0, how='all')
        df = df.reset_index(drop=True)
        return df

    @staticmethod
    def _extract_tables(df):
        """Extract meaningful tables from the dataframe"""
        tables = []
        
        df_filled = df.fillna("")
        sections = []
        current_section = None
        section_rows = []

        for idx, row in df_filled.iterrows():
            row_values = row.tolist()
            row_str = " ".join(str(v).strip() for v in row_values if str(v).strip())
            
            is_header = any(keyword in row_str for keyword in 
                           ["SERVICES", "MATERIALS", "PURCHASE", "TOTAL", "ORDER"])
            is_empty = not any(str(v).strip() for v in row_values)
            
            if is_header and section_rows:
                sections.append((current_section, section_rows))
                current_section = row_str[:50]
                section_rows = []
            elif not is_empty:
                if not current_section:
                    current_section = "Data"
                section_rows.append(row)
        
        if section_rows:
            sections.append((current_section, section_rows))
        
        for section_name, rows in sections:
            if rows:
                table = normalize_table(list(df.columns), 
                                      [row.tolist() for row in rows])
                table["section"] = section_name
                tables.append(table)
        
        if not tables:
            table = normalize_table(df.columns.tolist(), 
                                  df.values.tolist())
            tables.append(table)
        
        return tables
