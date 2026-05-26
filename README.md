# 🌐 MiMo Translate

> Multi-language translation tool powered by **MiMo AI** (Xiaomi) with context-aware translations, batch processing, and formatting preservation.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![MiMo](https://img.shields.io/badge/AI-MiMo-orange.svg)

---

## ✨ Features

- **20+ Languages** — Translate between English, Spanish, French, Chinese, Japanese, Korean, Arabic, Hindi, and more
- **Context-Aware** — Provide context to disambiguate words with multiple meanings
- **Batch Mode** — Translate multiple texts in a single run
- **File Translation** — Translate entire files while preserving formatting (TXT, MD, JSON)
- **Formality Control** — Choose between formal, neutral, or informal tone
- **Interactive Mode** — Conversational translation experience
- **Rich CLI** — Beautiful terminal output with progress bars and color coding

## 🚀 Quick Start

### Installation

```bash
# Clone and enter the project
cd mimo-translate

# Install dependencies
pip install -r requirements.txt

# Configure your API key
cp .env.example .env
# Edit .env with your MiMo API key
```

### Basic Usage

```bash
# Translate text
python main.py "Hello, world!" -t es
# → "¡Hola, mundo!"

# Translate with context
python main.py "The bank was steep" -t fr --context "referring to a river bank"

# Translate from specific language
python main.py "Bonjour le monde" -t en -s fr

# See all supported languages
python main.py --languages
```

### Batch Translation

```bash
python main.py --batch "Hello" "How are you?" "Good morning" -t ja
```

### File Translation

```bash
# Translate a file
python main.py -f document.txt -t de -o document_de.txt

# Translate a JSON file (preserves structure)
python main.py -f config.json -t zh -o config_zh.json
```

### Interactive Mode

```bash
python main.py --interactive
```

### JSON Output

```bash
python main.py "Hello" -t fr --json
```

## 🌍 Supported Languages

| Code | Language   | Code | Language  | Code | Language |
|------|-----------|------|----------|------|---------|
| en   | English   | ja   | Japanese | ar   | Arabic  |
| es   | Spanish   | ko   | Korean   | hi   | Hindi   |
| fr   | French    | zh   | Chinese  | tr   | Turkish |
| de   | German    | pt   | Portuguese | vi  | Vietnamese |
| it   | Italian   | ru   | Russian  | th   | Thai    |
| nl   | Dutch     | pl   | Polish   | sv   | Swedish |
| uk   | Ukrainian | fi   | Finnish  | el   | Greek   |
| cs   | Czech     | ro   | Romanian | id   | Indonesian |

## ⚙️ Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `MIMO_API_KEY` | Your MiMo API key | *required* |
| `MIMO_BASE_URL` | API endpoint | `https://api.xiaomimo.com/v1` |
| `MIMO_MODEL` | Model to use | `mimopro/mimo-v2.5` |

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
