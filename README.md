# Restaurant Local SEO Builder

**A command-line tool and local web app that helps a restaurant rank for 10 local searches on Google Maps, Google Search and AI answers.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini_API-8E75B2?logo=googlegemini&logoColor=white)

Give it a restaurant's menu, location and current rankings. It picks 10 target keywords, compares the profile with nearby competitors, and produces a report with ready-to-use page content, structured data (schema.org) and a 30-day plan.

The built-in restaurants, competitors and demo rankings are fictional sample data. Use your own CSV files for real results.

## Getting started

Requires Python 3. The offline mode needs no API key.

```bash
git clone https://github.com/NaavyaV/restaurant-local-seo-builder.git
cd restaurant-local-seo-builder
python3 page_one_builder.py --offline demo     # build a sample report and open it
```

To generate content with Gemini, run `cp .env.example .env` and add your `GEMINI_API_KEY`.

## Usage

| Command | What it does |
| --- | --- |
| `python3 page_one_builder.py serve` | Open the web interface on port 8765 |
| `python3 page_one_builder.py list` | List the available restaurants |
| `python3 page_one_builder.py keywords -r chettinad` | Generate 10 keywords and a rankings template |
| `python3 page_one_builder.py build -r chettinad --rankings out/chettinad/rankings.csv` | Build the report from your rankings |

Put `--offline` or `--csv restaurants.csv` before the command. Output goes to `out/`, which Git ignores.

## Project structure

```
page_one_builder.py    Keywords, gap analysis, content, report and web interface
.env.example           Gemini settings
```

## Author

Built by [Naavya Vig](https://github.com/NaavyaV).
