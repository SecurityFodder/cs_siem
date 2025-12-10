#!/usr/bin/env python3
"""
Documentation Generator
"""
import yaml
import os
import sys

# Configuration
RULES_DIR = os.path.join(os.path.dirname(__file__), '../rules')
DOCS_DIR = os.path.join(os.path.dirname(__file__), '../docs/detections')

TEMPLATE = """# {name}

**ID**: `{unique_id}`
**Severity**: {severity}
**Status**: {status}

## Description
{description}

## Technical Details
*   **Tactic**: {tactic}
*   **Technique**: {technique}

## Query
```
{query}
```

---
"""

def generate_doc(rule, filename):
    # Extract query safely
    query = rule.get('search', {}).get('filter', 'N/A')
    
    content = TEMPLATE.format(
        name=rule.get('name', 'Unknown'),
        unique_id=rule.get('unique_id', 'N/A'),
        severity=rule.get('severity', 'N/A'),
        status=rule.get('status', 'N/A'),
        description=rule.get('description', 'No description provided.'),
        tactic=rule.get('tactic', 'N/A'),
        technique=rule.get('technique', 'N/A'),
        query=query
    )
    
    # Save to docs dir
    out_path = os.path.join(DOCS_DIR, filename.replace('.yaml', '.md').replace('.yml', '.md'))
    with open(out_path, 'w') as f:
        f.write(content)
    return rule.get('name')

def main():
    if not os.path.isdir(RULES_DIR):
        print(f"Error: Rules directory not found at {RULES_DIR}")
        sys.exit(1)

    # Ensure docs dir exists
    os.makedirs(DOCS_DIR, exist_ok=True)

    files = [f for f in os.listdir(RULES_DIR) if f.endswith('.yaml') or f.endswith('.yml')]
    rules_generated = []

    for f in files:
        file_path = os.path.join(RULES_DIR, f)
        try:
            with open(file_path, 'r') as fh:
                rule = yaml.safe_load(fh)
                name = generate_doc(rule, f)
                rules_generated.append(f"[{name}]({f.replace('.yaml', '.md').replace('.yml', '.md')})")
                print(f"Generated doc for {f}")
        except Exception as e:
            print(f"Failed to process {f}: {e}")

    # Generate Index
    with open(os.path.join(DOCS_DIR, 'index.md'), 'w') as f:
        f.write("# Detection Rules Registry\n\n")
        for link in sorted(rules_generated):
            f.write(f"* {link}\n")

if __name__ == "__main__":
    main()
