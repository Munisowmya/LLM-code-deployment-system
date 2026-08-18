---
title: LLM Code Deployment System
emoji: 🚀
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
license: mit
app_port: 7860
---

# LLM Code Deployment System

A comprehensive system for automated application building, deployment, and evaluation using Large Language Models. This system allows students to submit app briefs, automatically generates and deploys applications to GitHub Pages, and performs comprehensive evaluation.

## 🚀 Features

- **Automated App Generation**: Uses LLM to generate complete web applications from natural language briefs
- **GitHub Integration**: Automatically creates repositories, pushes code, and enables GitHub Pages
- **Multi-Round Evaluation**: Supports initial build (Round 1) and revision (Round 2) phases
- **Comprehensive Testing**: Static checks, dynamic Playwright tests, and LLM-based code quality evaluation
- **Template System**: Parametrizable task templates for consistent evaluation
- **Secret Management**: Secure student authentication system
- **Background Processing**: Asynchronous task processing for scalability

## 📋 API Endpoints

### Build Application (Round 1)
```bash
curl -X POST https://your-space-url.hf.space/api/build \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "secret": "student_secret",
    "task": "calculator-app-123",
    "round": "1",
    "nonce": "unique-nonce",
    "brief": "Create a calculator that can add, subtract, multiply, and divide",
    "checks": ["Has working buttons", "Shows results correctly"],
    "evaluation_url": "https://your-space-url.hf.space/evaluate",
    "attachments": []
  }'
```

### Revise Application (Round 2)
```bash
curl -X POST https://your-space-url.hf.space/api/revise \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "secret": "student_secret",
    "task": "calculator-app-123",
    "round": "2",
    "nonce": "unique-nonce",
    "brief": "Add support for decimal numbers",
    "checks": ["Handles decimal input", "Shows decimal results"],
    "evaluation_url": "https://your-space-url.hf.space/evaluate",
    "attachments": []
  }'
```

### Evaluation Endpoint
```bash
curl -X POST https://your-space-url.hf.space/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "task": "calculator-app-123",
    "round": "1",
    "nonce": "unique-nonce",
    "repo_url": "https://github.com/user/repo",
    "commit_sha": "abc123",
    "pages_url": "https://user.github.io/repo/"
  }'
```

## 🔧 Configuration

This application requires the following environment variables to be set in Hugging Face Spaces secrets:

- `GITHUB_TOKEN`: Your GitHub Personal Access Token (with repo permissions)
- `GITHUB_USERNAME`: Your GitHub username
- `OPENAI_API_KEY`: Your OpenAI API key
- `SECRET_KEY`: A secret key for the application

## 🏗️ Architecture

The system implements a complete LLM Code Deployment workflow:

1. **Build**: Students submit app briefs, system generates and deploys applications
2. **Evaluate**: Automated checks on student submissions
3. **Revise**: Update applications based on feedback and new requirements

## 📊 Task Templates

The system includes several built-in task templates:

- **Sum of Sales**: Create apps that process CSV data
- **Markdown to HTML**: Convert markdown to web pages  
- **GitHub User Lookup**: Create apps that fetch GitHub user data

## 🧪 Testing

The system supports comprehensive testing:
- **Static Checks**: MIT License, README quality, code structure
- **Dynamic Tests**: Playwright-based functional testing
- **LLM Evaluation**: Code quality and documentation assessment

## 📄 License

This project is licensed under the MIT License.