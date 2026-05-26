#!/usr/bin/env python3
"""
mimo-translate - Multi-language Translation Tool
Powered by MiMo AI (Xiaomi)

Translates text between 20+ languages with context-aware translations,
batch mode, and formatting preservation.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich.markdown import Markdown

load_dotenv()

console = Console()

# Supported languages with their codes and native names
SUPPORTED_LANGUAGES = {
    "en": ("English", "English"),
    "es": ("Spanish", "Español"),
    "fr": ("French", "Français"),
    "de": ("German", "Deutsch"),
    "it": ("Italian", "Italiano"),
    "pt": ("Portuguese", "Português"),
    "ru": ("Russian", "Русский"),
    "zh": ("Chinese", "中文"),
    "ja": ("Japanese", "日本語"),
    "ko": ("Korean", "한국어"),
    "ar": ("Arabic", "العربية"),
    "hi": ("Hindi", "हिन्दी"),
    "bn": ("Bengali", "বাংলা"),
    "tr": ("Turkish", "Türkçe"),
    "vi": ("Vietnamese", "Tiếng Việt"),
    "th": ("Thai", "ภาษาไทย"),
    "nl": ("Dutch", "Nederlands"),
    "pl": ("Polish", "Polski"),
    "sv": ("Swedish", "Svenska"),
    "uk": ("Ukrainian", "Українська"),
    "fi": ("Finnish", "Suomi"),
    "el": ("Greek", "Ελληνικά"),
    "cs": ("Czech", "Čeština"),
    "ro": ("Romanian", "Română"),
    "id": ("Indonesian", "Bahasa Indonesia"),
    "ms": ("Malay", "Bahasa Melayu"),
}


class MiMoTranslator:
    """Context-aware translator powered by MiMo AI."""

    def __init__(self):
        api_key = os.getenv("MIMO_API_KEY")
        base_url = os.getenv("MIMO_BASE_URL", "https://api.xiaomimo.com/v1")
        self.model = os.getenv("MIMO_MODEL", "mimopro/mimo-v2.5")

        if not api_key:
            console.print("[bold red]Error:[/bold red] MIMO_API_KEY not set.")
            console.print("Copy .env.example to .env and add your API key.")
            sys.exit(1)

        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def translate(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "auto",
        context: str = "",
        formality: str = "neutral",
        preserve_formatting: bool = True,
    ) -> dict:
        """
        Translate text to target language.

        Returns dict with: translated_text, detected_source, confidence, notes
        """
        target_name = SUPPORTED_LANGUAGES.get(target_lang, (target_lang,))[0]
        source_name = (
            "auto-detect"
            if source_lang == "auto"
            else SUPPORTED_LANGUAGES.get(source_lang, (source_lang,))[0]
        )

        system_prompt = f"""You are an expert translator. Translate the given text into {target_name} ({target_lang}).

Rules:
- If source language is auto-detect, identify the source language first
- Maintain the original tone, style, and intent
- Formality level: {formality} (neutral, formal, informal)
- {"Preserve all original formatting including line breaks, bullet points, markdown, and special characters" if preserve_formatting else "Adapt formatting as needed for the target language"}
- For idiomatic expressions, use culturally appropriate equivalents rather than literal translations
- If context is provided, use it to disambiguate words with multiple meanings
- Preserve any technical terms, brand names, or proper nouns unless they have established translations

Respond in this exact JSON format:
{{
    "translated_text": "the translation",
    "detected_source_lang": "language code or name",
    "confidence": 0.0-1.0,
    "notes": "any translator notes about ambiguity, cultural adaptation, etc. (empty string if none)"
}}"""

        user_msg = f"Translate the following text"
        if context:
            user_msg += f"\n\nContext: {context}"
        if source_lang != "auto":
            user_msg += f"\n\nSource language: {source_name} ({source_lang})"
        user_msg += f"\n\nText to translate:\n{text}"

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_msg},
                ],
                temperature=0.3,
                response_format={"type": "json_object"},
            )

            result = json.loads(response.choices[0].message.content)
            return result

        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_msg},
                ],
                temperature=0.3,
            )
            return {
                "translated_text": response.choices[0].message.content,
                "detected_source_lang": source_lang,
                "confidence": 0.9,
                "notes": "",
            }

    def batch_translate(
        self, texts: list[str], target_lang: str, **kwargs
    ) -> list[dict]:
        """Translate multiple texts."""
        results = []
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Translating...", total=len(texts))
            for text in texts:
                if text.strip():
                    result = self.translate(text.strip(), target_lang, **kwargs)
                    results.append(result)
                progress.advance(task)
        return results

    def translate_file(
        self,
        input_path: str,
        target_lang: str,
        output_path: str = None,
        **kwargs,
    ) -> str:
        """Translate a file, preserving structure."""
        path = Path(input_path)
        if not path.exists():
            console.print(f"[red]File not found: {input_path}[/red]")
            sys.exit(1)

        content = path.read_text(encoding="utf-8")

        # Detect if file has structured content (JSON, CSV, etc.)
        if path.suffix.lower() == ".json":
            return self._translate_json(content, target_lang, output_path, **kwargs)

        # For text/markdown files, translate paragraph by paragraph
        paragraphs = content.split("\n\n")
        translated_paragraphs = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task(
                f"Translating {path.name}...", total=len(paragraphs)
            )
            for para in paragraphs:
                if para.strip():
                    result = self.translate(para.strip(), target_lang, **kwargs)
                    translated_paragraphs.append(result["translated_text"])
                else:
                    translated_paragraphs.append("")
                progress.advance(task)

        translated = "\n\n".join(translated_paragraphs)

        if output_path:
            Path(output_path).write_text(translated, encoding="utf-8")
            console.print(f"[green]✓ Saved to {output_path}[/green]")

        return translated

    def _translate_json(
        self, content: str, target_lang: str, output_path: str = None, **kwargs
    ) -> str:
        """Translate JSON values while preserving structure."""
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            console.print("[red]Invalid JSON file[/red]")
            sys.exit(1)

        translated = self._translate_json_recursive(data, target_lang, **kwargs)
        result = json.dumps(translated, ensure_ascii=False, indent=2)

        if output_path:
            Path(output_path).write_text(result, encoding="utf-8")
            console.print(f"[green]✓ Saved to {output_path}[/green]")

        return result

    def _translate_json_recursive(self, obj, target_lang, **kwargs):
        """Recursively translate JSON string values."""
        if isinstance(obj, str):
            result = self.translate(obj, target_lang, **kwargs)
            return result["translated_text"]
        elif isinstance(obj, list):
            return [self._translate_json_recursive(item, target_lang, **kwargs) for item in obj]
        elif isinstance(obj, dict):
            return {
                key: self._translate_json_recursive(value, target_lang, **kwargs)
                for key, value in obj.items()
            }
        return obj


def show_languages():
    """Display supported languages in a table."""
    table = Table(title="🌐 Supported Languages", show_lines=True)
    table.add_column("Code", style="cyan bold", width=6)
    table.add_column("Language", style="green")
    table.add_column("Native Name", style="yellow")

    codes = list(SUPPORTED_LANGUAGES.keys())
    for code in codes:
        eng, native = SUPPORTED_LANGUAGES[code]
        table.add_row(code, eng, native)

    console.print(table)


def display_translation(result: dict, target_lang: str):
    """Display a translation result in a rich panel."""
    target_name = SUPPORTED_LANGUAGES.get(target_lang, (target_lang,))[0]

    panel_content = f"[bold green]{result['translated_text']}[/bold green]"

    if result.get("notes"):
        panel_content += f"\n\n[dim italic]📝 {result['notes']}[/dim italic]"

    confidence = result.get("confidence", 0)
    conf_color = "green" if confidence > 0.8 else "yellow" if confidence > 0.6 else "red"

    console.print(
        Panel(
            panel_content,
            title=f"🌐 Translation → {target_name}",
            subtitle=f"Detected: {result.get('detected_source_lang', 'unknown')} | "
            f"Confidence: [{conf_color}]{confidence:.0%}[/{conf_color}]",
            border_style="blue",
        )
    )


def interactive_mode(translator: MiMoTranslator):
    """Run interactive translation mode."""
    console.print(
        Panel(
            "[bold]MiMo Translate[/bold] - Interactive Mode\n"
            "[dim]Type 'quit' to exit, 'lang' to see supported languages[/dim]",
            border_style="blue",
        )
    )

    # Get target language
    target = Prompt.ask(
        "Target language code",
        default="es",
        choices=list(SUPPORTED_LANGUAGES.keys()),
    )

    while True:
        console.print()
        text = Prompt.ask("[bold cyan]Enter text to translate[/bold cyan]")

        if text.lower() in ("quit", "exit", "q"):
            console.print("[yellow]Goodbye![/yellow]")
            break

        if text.lower() == "lang":
            show_languages()
            continue

        with console.status("[bold blue]Translating..."):
            result = translator.translate(text, target)

        display_translation(result, target)

        if Confirm.ask("Translate another?", default=True):
            continue
        else:
            break


def main():
    parser = argparse.ArgumentParser(
        description="🌐 MiMo Translate - AI-Powered Multi-Language Translator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "Hello, world!" -t es
  %(prog)s "Bonjour le monde" -t en
  %(prog)s -f document.txt -t ja -o document_ja.txt
  %(prog)s --batch "Hello" "How are you?" "Good morning" -t fr
  %(prog)s --interactive
  %(prog)s --languages
        """,
    )

    parser.add_argument("text", nargs="?", help="Text to translate")
    parser.add_argument(
        "-t", "--target", required=False, default="es", help="Target language code (default: es)"
    )
    parser.add_argument(
        "-s", "--source", default="auto", help="Source language code (default: auto-detect)"
    )
    parser.add_argument(
        "-f", "--file", help="Input file to translate"
    )
    parser.add_argument(
        "-o", "--output", help="Output file path (prints to console if not specified)"
    )
    parser.add_argument(
        "--batch", nargs="+", help="Batch translate multiple texts"
    )
    parser.add_argument(
        "--context", default="", help="Context to help with ambiguous translations"
    )
    parser.add_argument(
        "--formality",
        choices=["formal", "neutral", "informal"],
        default="neutral",
        help="Translation formality level",
    )
    parser.add_argument(
        "-i", "--interactive", action="store_true", help="Run in interactive mode"
    )
    parser.add_argument(
        "-l", "--languages", action="store_true", help="Show supported languages"
    )
    parser.add_argument(
        "--json", action="store_true", help="Output raw JSON result"
    )

    args = parser.parse_args()

    if args.languages:
        show_languages()
        return

    translator = MiMoTranslator()

    if args.interactive:
        interactive_mode(translator)
        return

    if args.file:
        result = translator.translate_file(
            args.file,
            args.target,
            output_path=args.output,
            source_lang=args.source,
            context=args.context,
            formality=args.formality,
        )
        if not args.output:
            console.print(result)
        return

    if args.batch:
        results = translator.batch_translate(
            args.batch,
            args.target,
            source_lang=args.source,
            context=args.context,
            formality=args.formality,
        )

        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            for i, (original, result) in enumerate(zip(args.batch, results), 1):
                console.print(f"\n[bold cyan]#{i}[/bold cyan] [dim]{original}[/dim]")
                display_translation(result, args.target)
        return

    if args.text:
        with console.status("[bold blue]Translating..."):
            result = translator.translate(
                args.text,
                args.target,
                source_lang=args.source,
                context=args.context,
                formality=args.formality,
            )

        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            display_translation(result, args.target)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
