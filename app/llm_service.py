import base64
import json
from typing import Dict, List, Any
import openai
from app.config import settings
from app.models import Attachment


class LLMService:
    def __init__(self):
        openai.api_key = settings.openai_api_key
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
    
    async def generate_app(self, brief: str, attachments: List[Attachment], checks: List[str], task_id: str) -> Dict[str, str]:
        """Generate a complete web application based on the brief"""
        
        # Process attachments
        attachment_data = {}
        for attachment in attachments:
            if attachment.url.startswith('data:'):
                # Extract data from data URI
                header, data = attachment.url.split(',', 1)
                attachment_data[attachment.name] = {
                    'content': base64.b64decode(data).decode('utf-8'),
                    'type': header.split(';')[0].split(':')[1]
                }
        
        # Create the prompt for the LLM
        prompt = self._create_generation_prompt(brief, attachment_data, checks, task_id)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert web developer who creates complete, functional web applications. Always return valid JSON with the file structure."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=4000
            )
            
            # Parse the response
            content = response.choices[0].message.content
            app_files = self._parse_llm_response(content, attachment_data)
            
            return app_files
            
        except Exception as e:
            # Fallback to template-based generation
            return self._generate_fallback_app(brief, attachment_data, checks, task_id)
    
    def _create_generation_prompt(self, brief: str, attachment_data: Dict, checks: List[str], task_id: str) -> str:
        """Create a detailed prompt for the LLM"""
        
        prompt = f"""
Create a complete web application based on this brief:

BRIEF: {brief}

REQUIREMENTS (checks that will be performed):
{chr(10).join(f"- {check}" for check in checks)}

ATTACHMENTS PROVIDED:
{json.dumps(attachment_data, indent=2) if attachment_data else "None"}

TASK ID: {task_id}

Please create a complete web application that:
1. Fulfills the brief requirements
2. Passes all the specified checks
3. Has a professional, modern UI
4. Is fully functional and self-contained
5. Includes proper error handling
6. Has a comprehensive README.md

Return your response as a JSON object with this structure:
{{
  "index.html": "complete HTML content",
  "style.css": "CSS content (if needed)",
  "script.js": "JavaScript content (if needed)",
  "README.md": "comprehensive README content",
  "LICENSE": "MIT license content"
}}

The HTML should be complete and self-contained. Include all necessary CDN links for external libraries.
Make sure the application works immediately when deployed to GitHub Pages.
"""
        return prompt
    
    def _parse_llm_response(self, content: str, attachment_data: Dict) -> Dict[str, str]:
        """Parse the LLM response and extract file contents"""
        try:
            # Try to extract JSON from the response
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                files = json.loads(json_str)
                
                # Ensure we have the required files
                if 'index.html' not in files:
                    files['index.html'] = self._create_basic_html()
                
                if 'README.md' not in files:
                    files['README.md'] = self._create_basic_readme()
                
                if 'LICENSE' not in files:
                    files['LICENSE'] = self._create_mit_license()
                
                # Process attachments into the files
                self._inject_attachments(files, attachment_data)
                
                return files
            else:
                raise ValueError("No JSON found in response")
                
        except Exception as e:
            print(f"Error parsing LLM response: {e}")
            return self._generate_fallback_app("", attachment_data, [], "")
    
    def _inject_attachments(self, files: Dict[str, str], attachment_data: Dict):
        """Inject attachment data into the appropriate files"""
        for filename, data in attachment_data.items():
            if data['type'] in ['text/csv', 'application/json', 'text/markdown']:
                # Inject as JavaScript data
                if 'script.js' in files:
                    files['script.js'] += f"\n\n// Attachment: {filename}\n"
                    files['script.js'] += f"const {filename.replace('.', '_').replace('-', '_')} = {json.dumps(data['content'])};"
                else:
                    files['script.js'] = f"// Attachment: {filename}\n"
                    files['script.js'] += f"const {filename.replace('.', '_').replace('-', '_')} = {json.dumps(data['content'])};"
    
    def _generate_fallback_app(self, brief: str, attachment_data: Dict, checks: List[str], task_id: str) -> Dict[str, str]:
        """Generate a fallback app if LLM fails"""
        return {
            "index.html": self._create_basic_html(),
            "README.md": self._create_basic_readme(),
            "LICENSE": self._create_mit_license(),
            "script.js": "// Fallback JavaScript\nconsole.log('App loaded');"
        }
    
    def _create_basic_html(self) -> str:
        """Create a basic HTML template"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LLM Generated App</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container mt-5">
        <div class="row">
            <div class="col-md-8 mx-auto">
                <h1 class="text-center mb-4">LLM Generated Application</h1>
                <div class="card">
                    <div class="card-body">
                        <p class="card-text">This application was generated using LLM technology.</p>
                        <button class="btn btn-primary" onclick="runApp()">Run Application</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="script.js"></script>
</body>
</html>"""
    
    def _create_basic_readme(self) -> str:
        """Create a basic README template"""
        return """# LLM Generated Application

This application was automatically generated using Large Language Model technology.

## Overview

This is a web application created based on specific requirements and briefs.

## Setup

1. Clone this repository
2. Open `index.html` in a web browser
3. Or deploy to GitHub Pages for live hosting

## Usage

Simply open the application in your web browser and follow the on-screen instructions.

## Technical Details

- Built with HTML5, CSS3, and JavaScript
- Uses Bootstrap 5 for styling
- Deployed on GitHub Pages

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Code Explanation

The application consists of:
- `index.html`: Main HTML structure
- `style.css`: Custom styling (if present)
- `script.js`: Application logic
- `README.md`: This documentation

## Contributing

This is an automatically generated application. For modifications, please refer to the original requirements.
"""
    
    def _create_mit_license(self) -> str:
        """Create MIT license content"""
        return """MIT License

Copyright (c) 2024 LLM Code Deployment

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
