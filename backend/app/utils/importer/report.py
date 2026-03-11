import datetime
import json
import os
from typing import Dict, List, Any

class ImportReporter:
    def __init__(self):
        self.categories_added = 0
        self.categories_updated = 0
        self.ingredients_added = 0
        self.ingredients_updated = 0
        self.recipes_added = 0
        self.recipes_skipped = []
        self.errors_count = {}

    def log_skip(self, title_ru: str, reason: str, index: int):
        self.recipes_skipped.append({
            "title_ru": title_ru,
            "reason": reason,
            "index": index
        })
        self.errors_count[reason] = self.errors_count.get(reason, 0) + 1

    def generate_markdown(self) -> str:
        report = "# Import Report\n\n"
        report += f"**Date:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        report += "## Summary\n\n"
        report += f"- Categories: {self.categories_added} added, {self.categories_updated} updated\n"
        report += f"- Ingredients: {self.ingredients_added} added, {self.ingredients_updated} updated\n"
        report += f"- Recipes: {self.recipes_added} added\n"
        report += f"- Recipes skipped: {len(self.recipes_skipped)}\n\n"
        
        if self.errors_count:
            report += "## Top Skip Reasons\n\n"
            sorted_errors = sorted(self.errors_count.items(), key=lambda x: x[1], reverse=True)
            for reason, count in sorted_errors[:10]:
                report += f"- **{reason}**: {count}\n"
            report += "\n"

        if self.recipes_skipped:
            report += "## Skipped Recipes Details (First 50)\n\n"
            report += "| Index | Title RU | Reason |\n"
            report += "|-------|----------|--------|\n"
            for skip in self.recipes_skipped[:50]:
                report += f"| {skip['index']} | {skip['title_ru']} | {skip['reason']} |\n"
            
            if len(self.recipes_skipped) > 50:
                report += f"\n... and {len(self.recipes_skipped) - 50} more skipped recipes.\n"

        return report

    def save_report(self):
        content = self.generate_markdown()
        with open("report_import.md", "w", encoding="utf-8") as f:
            f.write(content)
        print("Report saved to report_import.md")

class JsonlLogger:
    def __init__(self, folder: str):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)
        filename = f"import_log_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        self.path = os.path.join(folder, filename)

    def log(self, level: str, event: str, recipe_title_ru: str, message: str, index: int):
        entry = {
            "level": level,
            "event": event,
            "recipe_title_ru": recipe_title_ru,
            "message": message,
            "index": index,
            "timestamp": datetime.datetime.now().isoformat()
        }
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
