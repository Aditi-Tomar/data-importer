from pathlib import Path
from parsers.router import UnifiedImporter
from storage.file_saver import FileSaver
from config.logger import logger
import datetime


def test_importer():
    importer = UnifiedImporter()

    file_path = input("Enter path of file to parse: ")

    logger.info(f"Parsing: {file_path}")

    result = importer.parse(file_path)

    filename = Path(file_path).stem
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    json_filename = f"{filename}_{timestamp}.json"
    html_filename = f"{filename}_{timestamp}.json"
    csv_base_filename = f"{filename}_{timestamp}"
    
    json_path = FileSaver.save_json(result, json_filename)
    logger.info(f"Saved JSON output to: {json_path}")
    
    html_path = FileSaver.save_html(result, html_filename)
    logger.info(f"Saved HTML output to: {html_path}")
    
    if "tables" in result:
        for idx, table in enumerate(result["tables"]):
            if "rows" in table and table["rows"]:
                csv_filename = f"{csv_base_filename}_table_{idx}.csv"
                csv_path = FileSaver.save_csv(table["rows"], csv_filename, headers=table.get("columns"))
                logger.info(f"Saved CSV output to: {csv_path}")
    
    print("\n" + "="*60)
    print("PARSING COMPLETE")
    print("="*60 + "\n")
    print(f"📄 JSON:  output/json/{json_filename}")
    print(f"📊 HTML:  output/html/{Path(html_filename).stem}.html")
    print(f"📋 CSV:   output/csv/{csv_base_filename}_table_*.csv")
    print(f"\n📈 Total tables extracted: {len(result.get('tables', []))}")
    print("="*60 + "\n")

    logger.info("Parsing complete.")


if __name__ == "__main__":
    test_importer()
