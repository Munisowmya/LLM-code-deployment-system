from typing import Dict, Any
from app.models import TaskTemplate, Attachment


def generate_task_template(template_id: str, seed: str, round_num: int = 1) -> Dict[str, Any]:
    """Generate a task template with seeded parameters"""
    
    templates = {
        "sum-of-sales": {
            "round1": {
                "brief": f"Publish a single-page site that fetches data.csv from attachments, sums its sales column, sets the title to 'Sales Summary {seed}', displays the total inside #total-sales, and loads Bootstrap 5 from jsdelivr.",
                "attachments": [
                    Attachment(
                        name="data.csv",
                        url=f"data:text/csv;base64,{seed}"
                    )
                ],
                "checks": [
                    f"js: document.title === `Sales Summary {seed}`",
                    "js: !!document.querySelector(\"link[href*='bootstrap']\")",
                    f"js: Math.abs(parseFloat(document.querySelector(\"#total-sales\").textContent) - {hash(seed) % 10000}) < 0.01"
                ]
            },
            "round2": [
                {
                    "brief": f"Add a Bootstrap table #product-sales that lists each product with its total sales and keeps #total-sales accurate after render.",
                    "checks": [
                        "js: document.querySelectorAll(\"#product-sales tbody tr\").length >= 1",
                        f"js: (() => {{ const rows = [...document.querySelectorAll(\"#product-sales tbody tr td:last-child\")]; const sum = rows.reduce((acc, cell) => acc + parseFloat(cell.textContent), 0); return Math.abs(sum - {hash(seed) % 10000}) < 0.01; }})()"
                    ]
                },
                {
                    "brief": f"Introduce a currency select #currency-picker that converts the computed total using rates.json from attachments and mirrors the active currency inside #total-currency.",
                    "attachments": [
                        Attachment(
                            name="rates.json",
                            url=f"data:application/json;base64,{seed}"
                        )
                    ],
                    "checks": [
                        "js: !!document.querySelector(\"#currency-picker option[value='USD']\")",
                        "js: !!document.querySelector(\"#total-currency\")"
                    ]
                }
            ]
        },
        
        "markdown-to-html": {
            "round1": {
                "brief": f"Publish a static page that converts input.md from attachments to HTML with marked, renders it inside #markdown-output, and loads highlight.js for code blocks.",
                "attachments": [
                    Attachment(
                        name="input.md",
                        url=f"data:text/markdown;base64,{seed}"
                    )
                ],
                "checks": [
                    "js: !!document.querySelector(\"script[src*='marked']\")",
                    "js: !!document.querySelector(\"script[src*='highlight.js']\")",
                    "js: document.querySelector(\"#markdown-output\").innerHTML.includes(\"<h\")"
                ]
            },
            "round2": [
                {
                    "brief": f"Add tabs #markdown-tabs that switch between rendered HTML in #markdown-output and the original Markdown in #markdown-source while keeping content in sync.",
                    "checks": [
                        "js: document.querySelectorAll(\"#markdown-tabs button\").length >= 2",
                        "js: document.querySelector(\"#markdown-source\").textContent.trim().length > 0"
                    ]
                },
                {
                    "brief": f"Support loading Markdown from a ?url= parameter when present and fall back to the attachment otherwise, showing the active source in #markdown-source-label.",
                    "checks": [
                        "js: document.querySelector(\"#markdown-source-label\").textContent.length > 0",
                        "js: !!document.querySelector(\"script\").textContent.includes(\"fetch(\")"
                    ]
                }
            ]
        },
        
        "github-user-created": {
            "round1": {
                "brief": f"Publish a Bootstrap page with form id='github-user-{seed}' that fetches a GitHub username, optionally uses ?token=, and displays the account creation date in YYYY-MM-DD UTC inside #github-created-at.",
                "checks": [
                    f"js: document.querySelector(\"#github-user-{seed}\").tagName === \"FORM\"",
                    "js: document.querySelector(\"#github-created-at\").textContent.includes(\"20\")",
                    "js: !!document.querySelector(\"script\").textContent.includes(\"https://api.github.com/users/\")"
                ]
            },
            "round2": [
                {
                    "brief": f"Show an aria-live alert #github-status that reports when a lookup starts, succeeds, or fails.",
                    "checks": [
                        "js: document.querySelector(\"#github-status\").getAttribute(\"aria-live\") === \"polite\"",
                        f"js: !!document.querySelector(\"script\").textContent.includes(\"github-status\")"
                    ]
                },
                {
                    "brief": f"Display the account age in whole years inside #github-account-age alongside the creation date.",
                    "checks": [
                        "js: parseInt(document.querySelector(\"#github-account-age\").textContent, 10) >= 0",
                        "js: document.querySelector(\"#github-account-age\").textContent.toLowerCase().includes(\"years\")"
                    ]
                }
            ]
        }
    }
    
    if template_id not in templates:
        raise ValueError(f"Unknown template: {template_id}")
    
    template = templates[template_id]
    
    if round_num == 1:
        return template["round1"]
    elif round_num == 2 and "round2" in template:
        # Randomly select one of the round2 options
        import random
        round2_options = template["round2"]
        selected_option = random.choice(round2_options)
        return selected_option
    else:
        raise ValueError(f"Invalid round number: {round_num}")


def get_available_templates() -> list:
    """Get list of available template IDs"""
    return ["sum-of-sales", "markdown-to-html", "github-user-created"]
